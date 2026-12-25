"""TOOLRAND.py - 加权随机工具 (从 Muta 逆向重建, Python 3 版)

这是整个作曲引擎"生成式"的核心: 所有选择都走加权概率表。
"""

# ---------------------------------------------------------------------------
# Copyright (C) 2026 mzhzyx
# QQ: 2807043960 | Email: zyx7263@qq.com | GitHub: github.com/mzhzyx
# Muta 作曲引擎逆向移植 (Python 3) - 仅供研究学习
# ---------------------------------------------------------------------------

import random


def RandPercent(percent_list, choice_list):
    """按 percent_list 的权重从 choice_list 中选一项。
    返回 (命中索引, 选中元素)。权重之和为分母。
    """
    rtn = None
    if len(percent_list) != len(choice_list):
        return (-1, rtn)
    sum_percent = sum(percent_list)
    if sum_percent <= 0:
        return (-1, None)
    num_choice = len(percent_list)
    r_int = random.randint(0, sum_percent - 1)
    new_percent_list = []
    for i in range(num_choice):
        new_percent_list.append(sum(percent_list[:i + 1]))

    i = -1
    for i in range(num_choice):
        if r_int < new_percent_list[i]:
            rtn = choice_list[i]
            break
    return (i, rtn)


def RandPercentIndex(percent_list):
    rtn = None
    if not percent_list:
        return rtn
    num_choice = len(percent_list)
    choice_list = list(range(num_choice))
    return RandPercent(percent_list, choice_list)


def RandInt100():
    return random.randint(0, 99)


def RandInt(max_int):
    return random.randint(0, max_int)


def RandIntRange(a, b):
    return random.randint(a, b)


def RandChoice(randlist):
    return random.choice(randlist)


def RandShuffle(randlist):
    tmp_list = randlist[:]
    random.shuffle(tmp_list)
    return tmp_list


def RandNewList(candidate_list, count, must_include_index_list=None):
    """随机取 count 个元素; must_include_index_list 中的值至少出现一次。
    注意: 原版这里按"值"而非"索引"判定, 保持行为一致。
    """
    if must_include_index_list is None:
        must_include_index_list = []
    rtn_list = []
    for i in range(count):
        x = random.choice(candidate_list)
        rtn_list.append(x)

    if len(must_include_index_list) > 0:
        must_included = False
        for x in rtn_list:
            if x in must_include_index_list:
                must_included = True
                break
        if not must_included:
            i = random.randint(0, count - 1)
            x = random.choice(must_include_index_list)
            rtn_list[i] = x
    return rtn_list


if __name__ == '__main__':
    for i in range(10):
        print(RandPercent([25, 50, 25], ['a', 'b', 'c']))
    a = [17, 18, 19, 20, 21]
    a = RandShuffle(a)
    print(a)
