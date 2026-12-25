"""GLOBAL.py - 乐理基础表与和弦/音阶工具 (从 Muta 逆向重建, Python 3 版)

常量与函数均按字节码校核, 与原版一致。
"""

# ---------------------------------------------------------------------------
# Copyright (C) 2026 mzhzyx
# QQ: 2807043960 | Email: zyx7263@qq.com | GitHub: github.com/mzhzyx
# Muta 作曲引擎逆向移植 (Python 3) - 仅供研究学习
# ---------------------------------------------------------------------------

NOTE64_PER_BEAT = 16
CHORD_PER_BAR = 4
CHORD_PER_BEAT = 1

KEY_LIST = ('C', '#C', 'D', '#D', 'E', 'F', '#F', 'G', '#G', 'A', '#A', 'B')
CHORD_ROOT = ('C', '#C', 'D', '#D', 'E', 'F', '#F', 'G', '#G', 'A', '#A', 'B')
CHORD_TYPE = ('', 'm', 'm7', '7', 'M7', 'maj7')

# 各和弦类型包含的音程(相对根音, 单位半音)
chord_type_in = (
    (0, 4, 7, 12, 16, 19),   # 大三和弦
    (0, 3, 7, 12, 15, 19),   # 小三和弦
    (0, 3, 7, 10),           # m7
    (0, 4, 7, 10),           # 属七
    (0, 4, 7, 11),           # M7
    (0, 4, 7, 11),           # maj7
)

# 大调(0) / 小调(1) 音阶的音程集合(两个八度)
scale_content = (
    (0, 2, 4, 5, 7, 9, 11, 12, 14, 16, 17, 19, 21, 23),
    (0, 2, 3, 5, 7, 8, 10, 12, 14, 15, 17, 19, 20, 22),
)


def keyStr2KeyIndex(key_str):
    try:
        return KEY_LIST.index(key_str)
    except Exception:
        return -1


def chordStr2RootAndType(chord_str):
    """把和弦字符串(如 'Am', '#Cm7') 转成 (根音索引, 类型索引)"""
    try:
        if chord_str.startswith('#'):
            if len(chord_str) >= 3:
                root = CHORD_ROOT.index(chord_str[0:2])
                type_ = CHORD_TYPE.index(chord_str[2:])
            else:
                root = CHORD_ROOT.index(chord_str)
                type_ = 0
        elif len(chord_str) >= 2:
            root = CHORD_ROOT.index(chord_str[0:1])
            type_ = CHORD_TYPE.index(chord_str[1:])
        else:
            root = CHORD_ROOT.index(chord_str)
            type_ = 0
        return (root, type_)
    except Exception:
        return -1


def inChordPitchByChordStr(chord_str, count=6):
    (root, type_) = chordStr2RootAndType(chord_str)
    return inChordPitchByChordRootType(root, type_, count)


def inChordPitchByChordRootType(root, type_, count=6):
    """返回和弦内音(取模 12)的列表"""
    in_chord_list = []
    for x in chord_type_in[type_][:count]:
        p = (root + x) % 12
        if p not in in_chord_list:
            in_chord_list.append(p)
    return in_chord_list


def getPitch12InScale(scale_index, key_index, need_sort=False):
    """返回指定调式/调号下的音级集合(取模 12)"""
    pitch_12_list = []
    for midi_no in scale_content[scale_index]:
        shift_midi_no = (midi_no + key_index) % 12
        if shift_midi_no not in pitch_12_list:
            pitch_12_list.append(shift_midi_no)
    if need_sort:
        pitch_12_list.sort()
    return pitch_12_list


if __name__ == '__main__':
    print(chordStr2RootAndType('#Cm'))
    print(inChordPitchByChordStr('Am'))
    print(getPitch12InScale(0, 0))
    print(getPitch12InScale(1, 9))
