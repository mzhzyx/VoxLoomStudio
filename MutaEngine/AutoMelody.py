"""AutoMelody.py - 自动作曲调度器 (从 Muta 逆向重建, Python 3 版)

串起"主歌 N 句 + 副歌 M 句": 为每句生成节奏(RhythmMaker)与旋律(MelodyMaker),
输出统一事件列表 [midi音高, 起始64分音符, 时长, 力度/标记]。
"""

# ---------------------------------------------------------------------------
# Copyright (C) 2026 mzhzyx
# QQ: 2807043960 | Email: zyx7263@qq.com | GitHub: github.com/mzhzyx
# Muta 作曲引擎逆向移植 (Python 3) - 仅供研究学习
# ---------------------------------------------------------------------------

import random
from TOOLRAND import *
from GLOBAL import *
from CHORD import *
from MelodyMaker import *
from RhythmMaker import *


class AutoMelody:

    def __init__(self, is_debug=False):
        # 原版默认 True(仅调试用, GUI 下不可见); 库化后默认关闭以免污染输出
        self.is_debug = is_debug
        self.chord_per_sentence = 8
        self.sentence_count = 8
        self.note_num_list = [2, 2, 2, 2, 1, 1, 1, 1]
        self.has_weak_start = True
        self.weak_beat_count = 1
        self.key_index = 0
        self.scale_index = 0
        self.chord_str_list = []
        self.weak_note_num_list = []
        self.melody_note_list = []

    def initAM(self, zhuge_sentence_count, fuge_sentence_count, zhuge_note_num_list, fuge_note_num_list,
               has_weak_start, weak_beat_count, chord_index):
        """初始化"""
        self.sentence_count = zhuge_sentence_count + fuge_sentence_count
        self.note_num_list = zhuge_note_num_list + fuge_note_num_list
        self.has_weak_start = has_weak_start
        self.weak_beat_count = weak_beat_count
        self.fuge_start_sentence = zhuge_sentence_count
        zhuge_chord_str_list = GetChord4Zhuge(chord_index, zhuge_sentence_count)
        fuge_chord_str_list = GetChord4Fuge(chord_index, fuge_sentence_count)
        self.chord_str_list = zhuge_chord_str_list + fuge_chord_str_list
        self.key_index = GetKey(chord_index)
        self.scale_index = GetScale(chord_index)

        # 每个句子的弱起音符数量
        # 原版: self.weak_note_num_list = [x[1] for x in range(len(note_num_list)] 是笔误,
        # 实际意图是初始化为 0 列表; 此处按字节码语义修正。
        self.weak_note_num_list = [0 for _ in range(len(self.note_num_list))]
        if self.weak_beat_count > 0 and len(self.note_num_list) > 0:
            avg_note_num = sum(self.note_num_list) / len(self.note_num_list)
            if self.weak_beat_count == 1:
                base_num = RandChoice((1, 2))
                for (i, num_note) in enumerate(self.note_num_list):
                    if num_note >= avg_note_num:
                        self.weak_note_num_list[i] = base_num
                    else:
                        self.weak_note_num_list[i] = base_num - 1
                    if self.weak_note_num_list[i] >= self.note_num_list[i]:
                        self.weak_note_num_list[i] = self.note_num_list[i] - 1
            elif self.weak_beat_count == 2:
                base_num = RandChoice((1, 2, 3, 4))
                for (i, num_note) in enumerate(self.note_num_list):
                    if num_note > avg_note_num:
                        self.weak_note_num_list[i] = base_num
                    else:
                        self.weak_note_num_list[i] = base_num - 1
                    if self.weak_note_num_list[i] >= self.note_num_list[i]:
                        self.weak_note_num_list[i] = self.note_num_list[i] - 1

    def do(self):
        """自动作曲"""
        rm = RhythmMaker()
        mm = MelodyMaker()
        self.melody_note_list = []
        self.acc_note_list = []
        for i in range(self.sentence_count):
            if i < self.fuge_start_sentence:
                is_zhuge = True
                is_first_sentence = i == 0
                is_last_sentence = i == self.fuge_start_sentence - 1
            else:
                is_zhuge = False
                is_first_sentence = i == self.fuge_start_sentence
                is_last_sentence = i == self.sentence_count - 1
            note_count = self.note_num_list[i]
            chord_str_list = self.chord_str_list[i * self.chord_per_sentence:(i + 1) * self.chord_per_sentence]
            weak_note_num = self.weak_note_num_list[i]
            last_midino = 0 if len(self.melody_note_list) == 0 else self.melody_note_list[-1][0]
            rm.initRhythm(note_count, weak_beat_count=self.weak_beat_count, weak_note_num=weak_note_num)
            rhythm_list = rm.do()
            mm.initMelody(chord_str_list, rhythm_list, self.key_index, self.scale_index,
                          weak_note_num=weak_note_num, is_first_sentence=is_first_sentence,
                          is_last_sentence=is_last_sentence, last_midino=last_midino, is_zhuge=is_zhuge)
            melody_list = mm.do()
            if len(melody_list) != len(rhythm_list):
                print('Error: len(melody_list) != len(rhythm_list)', len(melody_list), len(rhythm_list))
                raise RuntimeError('error')
            offset = 128 * i + 64
            for k in range(len(melody_list)):
                midi_no = melody_list[k]
                rhythm_note = rhythm_list[k]
                start = rhythm_note.start_64note
                length = rhythm_note.len_64note
                self.melody_note_list.append([midi_no, start + offset, length, 10])
        if self.is_debug:
            print('melody_done =', self.melody_note_list)
        return

    def getMelodyList(self):
        return self.melody_note_list


def make(zhuge_sentence_count=4, fuge_sentence_count=4, chord_type=None, seed=None):
    """一步生成一段旋律。参数留空则随机。
    @chord_type: 0=随机大和弦, 1=随机小和弦, None=任意
    @seed: 传入整数可复现
    """
    if seed is not None:
        random.seed(seed)
    am = AutoMelody()
    zhuge_note_num_list = [random.randint(4, 11) for _ in range(zhuge_sentence_count)]
    fuge_note_num_list = [random.randint(4, 11) for _ in range(fuge_sentence_count)]
    has_weak_start = random.choice((0, 1))
    if has_weak_start == 1:
        weak_beat_count = random.choice((1, 2))
    else:
        weak_beat_count = 0
    if chord_type == 0:
        chord_index = GetAMajorChord()
    elif chord_type == 1:
        chord_index = GetAMinorChord()
    else:
        chord_index = GetAChord()
    am.initAM(zhuge_sentence_count, fuge_sentence_count, zhuge_note_num_list, fuge_note_num_list,
              has_weak_start, weak_beat_count, chord_index)
    am.do()
    return am.getMelodyList()


if __name__ == '__main__':
    print(make(seed=42))
