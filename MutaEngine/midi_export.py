"""midi_export.py - 把引擎输出的旋律事件写成标准 MIDI 文件 (Python 3)

引擎输出格式: [midi音高, 起始64分音符, 时长(64分音符), 力度/标记]
本模块把 64 分音符时间轴转换为 MIDI tick 时间轴, 并用 tempo 控制速度。

不依赖任何第三方库, 直接手写 SMF (Standard MIDI File) 格式。
"""

# ---------------------------------------------------------------------------
# Copyright (C) 2026 mzhzyx
# QQ: 2807043960 | Email: zyx7263@qq.com | GitHub: github.com/mzhzyx
# Muta 作曲引擎逆向移植 (Python 3) - 仅供研究学习
# ---------------------------------------------------------------------------

import struct

# 64 分音符 -> MIDI tick。1 拍(四分音符) = 16 个 64 分音符, 令 tick/quarter = 480
TICKS_PER_QUARTER = 480
TICKS_PER_64 = TICKS_PER_QUARTER // 16  # = 30


def _varlen(n):
    """MIDI 可变长度量编码"""
    if n < 0:
        n = 0
    buf = [n & 0x7F]
    n >>= 7
    while n:
        buf.append((n & 0x7F) | 0x80)
        n >>= 7
    return bytes(reversed(buf))


def notes_to_midi(note_list, out_path, bpm=100, program=0, channel=0, add_chord=False):
    """把引擎的旋律事件写成 MIDI。
    @note_list: [(pitch, start64, len64, vel_or_flag), ...]
    @bpm: 每分钟四分音符数(引擎本身不含速度, 这是外部参数)
    @add_chord: 若为 True, 会在每个和弦位置补一条伴奏轨(仅根音/和弦音)
    """
    ticks_per_beat = TICKS_PER_QUARTER
    # 按开始时间排序
    events = sorted(note_list, key=lambda x: x[1])

    track = bytearray()
    # tempo meta: 微秒/四分音符
    us_per_quarter = int(round(60_000_000 / bpm))
    track += _varlen(0) + b'\xFF\x51\x03' + struct.pack('>I', us_per_quarter)[1:]
    # 音轨名
    track += _varlen(0) + b'\xFF\x03' + bytes([len('Muta-Melody')]) + b'Muta-Melody'
    # 拍号 4/4
    track += _varlen(0) + b'\xFF\x58\x04\x04\x02\x18\x08'

    # 生成 note on/off 事件
    ev = []
    for (pitch, start64, len64, flag) in events:
        t_on = int(start64 * TICKS_PER_64)
        t_off = int((start64 + len64) * TICKS_PER_64)
        vel = 100 if flag else 90
        ev.append((t_on, 0x90 | channel, pitch, vel))     # note on
        ev.append((t_off, 0x80 | channel, pitch, 0))       # note off
    # 同一 tick: note off 先于 note on
    ev.sort(key=lambda e: (e[0], 0 if (e[1] & 0xF0) == 0x80 else 1))

    last = 0
    for (t, status, d1, d2) in ev:
        delta = t - last
        last = t
        track += _varlen(delta) + bytes([status, d1, d2])
    track += _varlen(0) + b'\xFF\x2F\x00'  # end of track

    # 组装文件头
    header = b'MThd' + struct.pack('>IHHH', 6, 1, 1, ticks_per_beat)  # format 1, 1 track
    chunk = b'MTrk' + struct.pack('>I', len(track)) + bytes(track)
    with open(out_path, 'wb') as f:
        f.write(header + chunk)
    return out_path


def pitch_name(midi_no):
    names = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
    return '%s%d' % (names[midi_no % 12], midi_no // 12 - 1)


if __name__ == '__main__':
    import AutoMelody
    notes = AutoMelody.make(seed=7)
    notes_to_midi(notes, 'demo_muta.mid', bpm=100)
    print('wrote demo_muta.mid, notes =', len(notes))
    print('first notes:', [pitch_name(n[0]) for n in notes[:10]])
