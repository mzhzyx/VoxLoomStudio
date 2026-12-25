"""CHORD.py - 和弦模板库 (从 Muta main.pyc 逆向重建, Python 3 版)
数据来自字节码常量(反编译器数值不可靠, 已按字节码修正)。
"""

# ---------------------------------------------------------------------------
# Copyright (C) 2026 mzhzyx
# QQ: 2807043960 | Email: zyx7263@qq.com | GitHub: github.com/mzhzyx
# Muta 作曲引擎逆向移植 (Python 3) - 仅供研究学习
# ---------------------------------------------------------------------------

import random

CHORD_COUNT = 26

# 主歌(zhuge): 26 个模板, 每个 32 个和弦(8小节x4拍)
CHORD_ZHUGE_4_LIST = [
    ('C', 'C', 'C', 'C', 'F', 'F', 'F', 'F', 'G', 'G', 'G', 'G', 'C', 'C', 'C', 'C', 'C', 'C', 'C', 'C', 'F', 'F', 'F', 'F', 'G', 'G', 'G', 'G', 'C', 'C', 'C', 'C'),
    ('C', 'C', 'C', 'C', 'Dm', 'Dm', 'Dm', 'Dm', 'G', 'G', 'G', 'G', 'C', 'C', 'C', 'C', 'C', 'C', 'C', 'C', 'Dm', 'Dm', 'Dm', 'Dm', 'G', 'G', 'G', 'G', 'C', 'C', 'C', 'C'),
    ('Am', 'Am', 'Am', 'Am', 'Dm', 'Dm', 'Dm', 'Dm', 'E', 'E', 'E', 'E', 'Am', 'Am', 'Am', 'Am', 'Am', 'Am', 'Am', 'Am', 'Dm', 'Dm', 'Dm', 'Dm', 'E', 'E', 'E', 'E', 'Am', 'Am', 'Am', 'Am'),
    ('Am', 'Am', 'Am', 'Am', 'Dm', 'Dm', 'Dm', 'Dm', 'G', 'G', 'G', 'G', 'Am', 'Am', 'Am', 'Am', 'Am', 'Am', 'Am', 'Am', 'Dm', 'Dm', 'Dm', 'Dm', 'G', 'G', 'G', 'G', 'Am', 'Am', 'Am', 'Am'),
    ('C', 'C', 'G', 'G', 'Am', 'Am', 'Am', 'Am', 'F', 'F', 'C', 'C', 'Dm', 'Dm', 'G', 'G', 'C', 'C', 'Em', 'Em', 'Am', 'Am', 'Am', 'Am', 'F', 'F', 'G', 'G', 'C', 'C', 'C', 'C'),
    ('C', 'C', 'C', 'C', 'G', 'G', 'Em', 'Em', 'Am', 'Am', 'Am', 'Am', 'Em', 'Em', 'Em', 'Em', 'F', 'F', 'G', 'G', 'Em', 'Em', 'Am', 'Am', 'F', 'F', 'G', 'G', 'C', 'C', 'C', 'C'),
    ('C', 'C', 'C', 'C', 'G', 'G', 'G', 'G', 'Am', 'Am', 'Am', 'Am', 'Em', 'Em', 'Em', 'Em', 'F', 'F', 'F', 'F', 'C', 'C', 'Am', 'Am', 'Dm', 'Dm', 'Dm', 'Dm', 'G', 'G', 'G', 'G'),
    ('C', 'C', 'C', 'C', 'C', 'C', 'C', 'C', 'Am', 'Am', 'Am', 'Am', 'Am', 'Am', 'Am', 'Am', 'Dm', 'Dm', 'Dm', 'Dm', 'Dm', 'Dm', 'Dm', 'Dm', 'G', 'G', 'G', 'G', 'G', 'G', 'G', 'G'),
    ('C', 'C', 'G', 'G', 'Am', 'Am', 'Am', 'Am', 'F', 'F', 'F', 'F', 'G', 'G', 'G', 'G', 'F', 'F', 'G', 'G', 'C', 'G', 'Am', 'Am', 'F', 'F', 'G', 'G', 'C', 'C', 'C', 'C'),
    ('C', 'C', 'C', 'C', 'Em', 'Em', 'Em', 'Em', 'C', 'C', 'C', 'C', 'Am', 'Am', 'Am', 'Am', 'Dm', 'Dm', 'Dm', 'Dm', 'G', 'G', 'G', 'G', 'C', 'C', 'C', 'C', 'G', 'G', 'G', 'G'),
    ('C', 'C', 'G', 'G', 'F', 'F', 'C', 'C', 'F', 'F', 'C', 'C', 'Dm', 'Dm', 'G', 'G', 'C', 'C', 'G', 'G', 'F', 'F', 'F', 'F', 'C', 'C', 'Am', 'Am', 'Dm', 'Dm', 'G', 'G'),
    ('C', 'C', 'C', 'C', 'Am', 'Am', 'Am', 'Am', 'G', 'G', 'G', 'G', 'Em', 'Em', 'Em', 'Em', 'Am', 'Am', 'Am', 'Am', 'F', 'F', 'F', 'F', 'Dm', 'Dm', 'Dm', 'Dm', 'G', 'G', 'G', 'G'),
    ('C', 'C', 'G', 'G', 'F', 'F', 'Am', 'Am', 'F', 'F', 'G', 'G', 'F', 'F', 'G', 'G', 'C', 'C', 'G', 'G', 'F', 'F', 'Am', 'Am', 'F', 'F', 'G', 'G', 'F', 'F', 'G', 'G'),
    ('C', 'C', 'Am', 'Am', 'G', 'G', 'Em', 'Em', 'Am', 'Am', 'F', 'F', 'G', 'G', 'C', 'C', 'C', 'C', 'Am', 'Am', 'G', 'G', 'Em', 'Em', 'Am', 'Am', 'F', 'F', 'G', 'G', 'C', 'C'),
    ('C', 'C', 'C', 'C', 'Am', 'Am', 'Am', 'Am', 'Dm', 'Dm', 'Dm', 'Dm', 'G', 'G', 'G', 'G', 'Em', 'Em', 'Em', 'Em', 'Am', 'Am', 'Am', 'Am', 'Dm', 'Dm', 'Dm', 'Dm', 'G', 'G', 'G', 'G'),
    ('C', 'C', 'C', 'C', 'Am', 'Am', 'Am', 'Am', 'F', 'F', 'F', 'F', 'G', 'G', 'G', 'G', 'Em', 'Em', 'Em', 'Em', 'Am', 'Am', 'Am', 'Am', 'Dm', 'Dm', 'G', 'G', 'C', 'C', 'C', 'C'),
    ('C', 'C', 'G', 'G', 'C', 'C', 'C', 'C', 'F', 'F', 'Dm', 'Dm', 'G', 'G', 'G', 'G', 'C', 'C', 'G', 'G', 'C', 'C', 'C', 'C', 'F', 'F', 'Dm', 'Dm', 'G', 'G', 'G', 'G'),
    ('C', 'C', 'C', 'C', 'Am', 'Am', 'Am', 'Am', 'F', 'F', 'C', 'C', 'Dm', 'Dm', 'G', 'G', 'Am', 'Am', 'Am', 'Am', 'F', 'F', 'C', 'C', 'Dm', 'Dm', 'G', 'G', 'C', 'C', 'C', 'C'),
    ('Am', 'Am', 'Am', 'Am', 'C', 'C', 'C', 'C', 'Em', 'Em', 'Em', 'Em', 'G', 'G', 'G', 'G', 'Am', 'Am', 'Am', 'Am', 'C', 'C', 'C', 'C', 'G', 'G', 'G', 'G', 'Dm', 'Dm', 'Dm', 'Dm'),
    ('Am', 'Am', 'Am', 'Am', 'Dm', 'Dm', 'Am', 'Am', 'C', 'C', 'G', 'G', 'Am', 'Am', 'Am', 'Am', 'C', 'C', 'G', 'G', 'Am', 'Am', 'Am', 'Am', 'Dm', 'Dm', 'G', 'G', 'C', 'C', 'C', 'C'),
    ('C', 'C', 'C', 'C', 'Am', 'Am', 'Am', 'Am', 'Dm', 'Dm', 'Dm', 'Dm', 'G', 'G', 'G', 'G', 'Em', 'Em', 'Em', 'Em', 'Am', 'Am', 'Am', 'Am', 'Dm', 'Dm', 'G', 'G', 'C', 'C', 'C', 'C'),
    ('Am', 'Am', 'Em', 'Em', 'Am', 'Am', 'Am', 'Am', 'G', 'G', 'G', 'G', 'C', 'C', 'C', 'C', 'F', 'Dm', 'C', 'C', 'G', 'G', 'Am', 'Am', 'Em', 'Em', 'Em', 'Em', 'Am', 'Am', 'Am', 'Am'),
    ('Am', 'Am', 'Am', 'Am', 'Em', 'Em', 'Em', 'Em', 'Dm', 'Dm', 'Dm', 'Dm', 'C', 'C', 'C', 'C', 'Dm', 'Dm', 'Dm', 'Dm', 'Am', 'Am', 'Am', 'Am', 'Dm', 'Dm', 'Em', 'Em', 'Am', 'Am', 'Am', 'Am'),
    ('C', 'C', 'Am', 'Am', 'Dm', 'Dm', 'Dm', 'Dm', 'F', 'F', 'G', 'G', 'C', 'C', 'C', 'C', 'C', 'C', 'Am', 'Am', 'Dm', 'Dm', 'Dm', 'Dm', 'F', 'F', 'G', 'G', 'C', 'C', 'C', 'C'),
    ('C', 'C', 'C', 'C', 'Am', 'Am', 'Am', 'Am', 'F', 'F', 'F', 'F', 'G', 'G', 'G', 'G', 'Am', 'Am', 'Em', 'Em', 'Am', 'Am', 'Em', 'Em', 'F', 'F', 'F', 'F', 'G', 'G', 'G', 'G'),
    ('C', 'C', 'G', 'G', 'C', 'C', 'Am', 'Am', 'F', 'F', 'C', 'C', 'G', 'G', 'G', 'G', 'C', 'C', 'F', 'F', 'Am', 'Am', 'Em', 'Em', 'C', 'C', 'Em', 'Em', 'Am', 'Am', 'Am', 'Am'),
]

# 副歌(fuge): 26 个模板
CHORD_FUGE_4_LIST = [
    ('C', 'C', 'C', 'C', 'F', 'F', 'F', 'F', 'G', 'G', 'G', 'G', 'C', 'C', 'C', 'C', 'C', 'C', 'C', 'C', 'F', 'F', 'F', 'F', 'G', 'G', 'G', 'G', 'C', 'C', 'C', 'C'),
    ('C', 'C', 'C', 'C', 'Dm', 'Dm', 'Dm', 'Dm', 'G', 'G', 'G', 'G', 'C', 'C', 'C', 'C', 'C', 'C', 'C', 'C', 'Dm', 'Dm', 'Dm', 'Dm', 'G', 'G', 'G', 'G', 'C', 'C', 'C', 'C'),
    ('Am', 'Am', 'Am', 'Am', 'Dm', 'Dm', 'Dm', 'Dm', 'E', 'E', 'E', 'E', 'Am', 'Am', 'Am', 'Am', 'Am', 'Am', 'Am', 'Am', 'Dm', 'Dm', 'Dm', 'Dm', 'E', 'E', 'E', 'E', 'Am', 'Am', 'Am', 'Am'),
    ('Am', 'Am', 'Am', 'Am', 'Dm', 'Dm', 'Dm', 'Dm', 'G', 'G', 'G', 'G', 'Am', 'Am', 'Am', 'Am', 'Am', 'Am', 'Am', 'Am', 'Dm', 'Dm', 'Dm', 'Dm', 'G', 'G', 'G', 'G', 'Am', 'Am', 'Am', 'Am'),
    ('F', 'F', 'G', 'G', 'Em', 'Em', 'Am', 'Am', 'F', 'F', 'G', 'G', 'C', 'C', 'C', 'C', 'F', 'F', 'G', 'G', 'Em', 'Em', 'Am', 'Am', 'F', 'F', 'G', 'G', 'C', 'C', 'C', 'C'),
    ('C', 'C', 'C', 'C', 'G', 'G', 'Em', 'Em', 'Am', 'Am', 'Am', 'Am', 'F', 'F', 'F', 'F', 'F', 'F', 'Em', 'Em', 'Em', 'Em', 'Am', 'Am', 'Dm', 'Dm', 'G', 'G', 'C', 'C', 'C', 'C'),
    ('C', 'C', 'G', 'G', 'Em', 'Em', 'Am', 'Am', 'F', 'F', 'F', 'F', 'G', 'G', 'G', 'G', 'C', 'C', 'G', 'G', 'Em', 'Em', 'Am', 'Am', 'F', 'F', 'G', 'G', 'C', 'C', 'C', 'C'),
    ('C', 'C', 'C', 'C', 'Am', 'Am', 'Am', 'Am', 'Em', 'Em', 'Em', 'Em', 'Am', 'Am', 'Am', 'Am', 'F', 'F', 'F', 'F', 'Em', 'Em', 'Em', 'Em', 'Am', 'Am', 'Em', 'Em', 'C', 'C', 'C', 'C'),
    ('F', 'F', 'G', 'G', 'Em', 'Em', 'Am', 'Am', 'F', 'F', 'G', 'G', 'C', 'C', 'C', 'C', 'F', 'F', 'G', 'G', 'Em', 'Em', 'Am', 'Am', 'F', 'F', 'G', 'G', 'C', 'C', 'C', 'C'),
    ('C', 'C', 'Em', 'Em', 'Am', 'Am', 'G', 'G', 'Dm', 'Dm', 'G', 'G', 'C', 'C', 'C', 'C', 'Em', 'Em', 'Em', 'Em', 'Am', 'Am', 'Am', 'Am', 'Dm', 'Dm', 'G', 'G', 'C', 'C', 'C', 'C'),
    ('C', 'C', 'G', 'G', 'F', 'F', 'C', 'C', 'C', 'C', 'Am', 'Am', 'Dm', 'Dm', 'G', 'G', 'C', 'C', 'G', 'G', 'F', 'F', 'C', 'C', 'C', 'C', 'G', 'G', 'C', 'C', 'C', 'C'),
    ('Am', 'Am', 'G', 'G', 'Em', 'Em', 'Am', 'Am', 'Dm', 'Dm', 'G', 'G', 'C', 'C', 'C', 'C', 'Am', 'Am', 'G', 'G', 'Em', 'Em', 'Am', 'Am', 'Dm', 'Dm', 'G', 'G', 'C', 'C', 'C', 'C'),
    ('F', 'F', 'Am', 'Am', 'Dm', 'Dm', 'G', 'G', 'C', 'C', 'Am', 'Am', 'Dm', 'Dm', 'G', 'G', 'F', 'F', 'Am', 'Am', 'Dm', 'Dm', 'G', 'G', 'C', 'C', 'G', 'G', 'C', 'C', 'C', 'C'),
    ('Am', 'Am', 'G', 'G', 'Am', 'Am', 'G', 'G', 'Em', 'Em', 'Am', 'Am', 'F', 'F', 'G', 'G', 'Am', 'Am', 'G', 'G', 'Am', 'Am', 'G', 'G', 'Em', 'Em', 'Am', 'Am', 'F', 'G', 'C', 'C'),
    ('C', 'C', 'C', 'C', 'Am', 'Am', 'Am', 'Am', 'Dm', 'Dm', 'Dm', 'Dm', 'G', 'G', 'G', 'G', 'Em', 'Em', 'Em', 'Em', 'Am', 'Am', 'Am', 'Am', 'Dm', 'Dm', 'G', 'G', 'C', 'C', 'C', 'C'),
    ('C', 'C', 'C', 'C', 'Am', 'Am', 'Am', 'Am', 'F', 'F', 'F', 'F', 'G', 'G', 'G', 'G', 'C', 'C', 'C', 'C', 'Am', 'Am', 'Am', 'Am', 'F', 'F', 'G', 'G', 'C', 'C', 'C', 'C'),
    ('Am', 'Am', 'G', 'G', 'F', 'F', 'G', 'G', 'Am', 'Am', 'G', 'G', 'F', 'F', 'G', 'G', 'Am', 'Am', 'G', 'G', 'F', 'F', 'G', 'G', 'Am', 'Am', 'G', 'G', 'F', 'G', 'C', 'C'),
    ('C', 'C', 'Am', 'Am', 'F', 'F', 'Em', 'Em', 'Am', 'Am', 'Dm', 'Dm', 'G', 'G', 'G', 'G', 'C', 'C', 'Am', 'Am', 'F', 'F', 'Em', 'Em', 'Am', 'Am', 'G', 'G', 'C', 'C', 'C', 'C'),
    ('Am', 'Am', 'Am', 'Am', 'C', 'C', 'C', 'C', 'Am', 'Am', 'Am', 'Am', 'G', 'G', 'G', 'G', 'Am', 'Am', 'Am', 'Am', 'C', 'C', 'C', 'C', 'Am', 'Am', 'G', 'G', 'Am', 'Am', 'Am', 'Am'),
    ('F', 'F', 'F', 'F', 'C', 'C', 'C', 'C', 'F', 'F', 'F', 'F', 'C', 'C', 'C', 'C', 'F', 'F', 'G', 'G', 'C', 'G', 'Am', 'Am', 'Dm', 'Dm', 'Dm', 'Dm', 'G', 'G', 'C', 'C'),
    ('Am', 'Am', 'Dm', 'Dm', 'Am', 'Am', 'Dm', 'Dm', 'Am', 'Am', 'Dm', 'Dm', 'G', 'G', 'G', 'G', 'Dm', 'Dm', 'Em', 'Em', 'Dm', 'Dm', 'Em', 'Em', 'Dm', 'Dm', 'G', 'G', 'C', 'C', 'C', 'C'),
    ('C', 'C', 'G', 'G', 'C', 'C', 'C', 'C', 'G', 'G', 'G', 'G', 'C', 'C', 'C', 'C', 'F', 'Dm', 'C', 'C', 'F', 'Dm', 'C', 'C', 'Am', 'Am', 'Em', 'Em', 'Am', 'Am', 'Am', 'Am'),
    ('Am', 'Am', 'Am', 'Am', 'Am', 'Am', 'Am', 'Am', 'G', 'G', 'G', 'G', 'G', 'G', 'G', 'G', 'F', 'F', 'F', 'F', 'Em', 'Em', 'Em', 'Em', 'Am', 'Am', 'Am', 'Am', 'Am', 'Am', 'Am', 'Am'),
    ('F', 'F', 'G', 'G', 'C', 'C', 'C', 'C', 'F', 'F', 'G', 'G', 'C', 'C', 'C', 'C', 'F', 'F', 'G', 'G', 'C', 'Em', 'Am', 'Am', 'Dm', 'Dm', 'G', 'G', 'C', 'C', 'C', 'C'),
    ('C', 'C', 'G', 'G', 'Am', 'Am', 'Em', 'Em', 'F', 'F', 'Em', 'Em', 'F', 'F', 'G', 'G', 'C', 'C', 'G', 'G', 'Am', 'Am', 'Em', 'Em', 'F', 'F', 'Em', 'Em', 'F', 'G', 'C', 'C'),
    ('C', 'C', 'G', 'G', 'C', 'C', 'Am', 'Am', 'F', 'F', 'C', 'C', 'G', 'G', 'G', 'G', 'C', 'C', 'F', 'F', 'Am', 'Am', 'Em', 'Em', 'C', 'C', 'Em', 'Em', 'Am', 'Am', 'Am', 'Am'),
]

# 每个和弦模板对应的调号索引 (0=C大调, 9=A小调)
KEY_LIST = [0, 0, 9, 9, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 9, 9, 0, 9, 9, 0, 0, 0]

# 每个和弦模板对应的音阶 (0=大调, 1=小调)
SCALE_LIST = [0, 0, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 0, 1, 1, 0, 0, 0]

MAJOR_INDEX_LIST = [0, 1, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 20, 23, 24, 25]
MINOR_INDEX_LIST = [2, 3, 18, 19, 21, 22]


def GetAChord():
    return random.randint(0, CHORD_COUNT - 1)


def GetAMajorChord():
    return random.choice(MAJOR_INDEX_LIST)


def GetAMinorChord():
    return random.choice(MINOR_INDEX_LIST)


def GetChord4Zhuge(chord_index, sentence_count):
    if chord_index < 0 or chord_index >= CHORD_COUNT:
        return None
    full = CHORD_ZHUGE_4_LIST[chord_index]
    if sentence_count == 4:
        return list(full)
    if sentence_count == 2:
        return list(full[:8] + full[-8:])
    if sentence_count == 1:
        return list(full[:8])
    return None


def GetChord4Fuge(chord_index, sentence_count):
    if chord_index < 0 or chord_index >= CHORD_COUNT:
        return None
    full = CHORD_FUGE_4_LIST[chord_index]
    if sentence_count == 4:
        return list(full)
    if sentence_count == 2:
        return list(full[:8] + full[-8:])
    if sentence_count == 1:
        return list(full[:8])
    return None


def GetKey(chord_index):
    return KEY_LIST[chord_index]


def GetScale(chord_index):
    return SCALE_LIST[chord_index]


if __name__ == '__main__':
    print(GetChord4Zhuge(0, 4))
    print(GetKey(0), GetScale(0))
