"""RhythmMaker.py - 节奏生成 (从 Muta 逆向重建, Python 3 版)

一句 = 2 小节 = 8 拍。长度以 64 分音符为单位: 1 拍 = 16。
按歌词字数(2~13)递归切分, 走加权概率模板, 再做平滑修正。
"""

# ---------------------------------------------------------------------------
# Copyright (C) 2026 mzhzyx
# QQ: 2807043960 | Email: zyx7263@qq.com | GitHub: github.com/mzhzyx
# Muta 作曲引擎逆向移植 (Python 3) - 仅供研究学习
# ---------------------------------------------------------------------------

from TOOLRAND import RandPercent

LEN_64NOTE = 1
LEN_32NOTE = 2
LEN_16NOTE = 4
LEN_8NOTE = 8
LEN_4NOTE = 16
LEN_2NOTE = 32
LEN_1NOTE = 64
LEN_2BARs = 128


class RhythmNote:

    def __init__(self, start_64note, len_64note):
        self.start_64note = start_64note
        self.len_64note = len_64note
        self.end_64note = start_64note + len_64note

    def setLen64note(self, len_64note):
        self.len_64note = len_64note
        self.end_64note = self.start_64note + len_64note

    def __repr__(self):
        return '[%d,%d,%d]' % (self.start_64note, self.len_64note, self.end_64note)


def printRhythm(rhythm_list):
    for rhythm in rhythm_list:
        print('|', end='')
        for i in range(int(rhythm.len_64note / 2) - 2):
            print('_', end='')
        print('|', end='')
    print('')


class RhythmMaker():

    def __init__(self):
        self.num_note = 0
        self.is_debug = False
        self.weak_start_64note = 0
        self.STRONG_64NOTE = LEN_2NOTE
        self.SHORTEST_64NOTE = LEN_8NOTE
        self.weak_beat_count = 0
        self.weak_note_num = 0

    def initRhythm(self, num_note, weak_beat_count=0, weak_note_num=0):
        self.num_note = num_note
        self.weak_beat_count = weak_beat_count
        self.weak_note_num = weak_note_num
        if weak_note_num > num_note:
            self.weak_note_num = num_note - 1

    def do(self):
        """制作节奏。返回 RhythmNote 列表(含负起始值的弱起音符)。"""
        if self.num_note > 13 or self.num_note < 2:
            print('Error : num_note out of range:', self.num_note)
            return None
        has_weak = self.weak_beat_count > 0 and self.weak_note_num > 0
        if has_weak:
            num_main_note = self.num_note - self.weak_note_num
            weak_rhythm_list = self.__rhythmWeakTemplate(self.weak_note_num)
        else:
            num_main_note = self.num_note
            weak_rhythm_list = []
        if num_main_note <= 0:
            return None
        elif num_main_note == 1:
            main_rhythm_list = self.__rhythmTemplate1(0, LEN_2BARs, has_weak)
        elif num_main_note == 2:
            main_rhythm_list = self.__rhythmTemplate2(0, LEN_2BARs)
        else:
            main_rhythm_list = self._structDispatcher(num_main_note, 0, LEN_2BARs, need_expand=False)
        main_rhythm_list = self._smoothRhythm(main_rhythm_list)
        rhythm_list = weak_rhythm_list + main_rhythm_list
        return rhythm_list

    def _structDispatcher(self, num_note, start_64note, len_64note, need_expand=False):
        """节奏结构模板: 把一段长度按概率拆成 num_note 个音符。"""
        rhythm_list = []
        if num_note == 1:
            rhythm_list = self.__rhythmPattern1(start_64note, len_64note, need_expand)
        elif num_note == 2:
            rhythm_list = self.__rhythmPattern2(start_64note, len_64note, need_expand)
        else:
            rhythm_template_list = self._structDispatcher(2, start_64note, len_64note, need_expand=True)
            if rhythm_template_list is None or len(rhythm_template_list) != 2:
                print("shouldn't be here... num_note=%d " % num_note)
                raise RuntimeError("shouldn't be here...")
            note1 = rhythm_template_list[0]
            note2 = rhythm_template_list[1]

            # 各音符数对应的 (part1, part2) 切分概率表
            tables = {
                3:  ((70, 30), ((2, 1), (1, 2))),
                4:  ((60, 30, 10), ((3, 1), (2, 2), (1, 3))),
                5:  ((5, 20, 50, 25), ((1, 4), (2, 3), (3, 2), (4, 1))),
                6:  ((0, 20, 50, 25, 5), ((1, 5), (2, 4), (3, 3), (4, 2), (5, 1))),
                7:  ((0, 0, 50, 30, 15, 5), ((1, 6), (2, 5), (3, 4), (4, 3), (5, 2), (6, 1))),
                8:  ((0, 0, 5, 50, 35, 10, 0), ((1, 7), (2, 6), (3, 5), (4, 4), (5, 3), (6, 2), (7, 1))),
                9:  ((0, 0, 0, 15, 50, 30, 5, 0), ((1, 8), (2, 7), (3, 6), (4, 5), (5, 4), (6, 3), (7, 2), (8, 1))),
                10: ((0, 0, 0, 5, 50, 30, 10, 5, 0), ((1, 9), (2, 8), (3, 7), (4, 6), (5, 5), (6, 4), (7, 3), (8, 2), (9, 1))),
                11: ((0, 0, 0, 0, 15, 40, 30, 10, 5, 0), ((1, 10), (2, 9), (3, 8), (4, 7), (5, 6), (6, 5), (7, 4), (8, 3), (9, 2), (10, 1))),
                12: ((0, 0, 0, 0, 15, 40, 30, 10, 5, 0, 0), ((1, 11), (2, 10), (3, 9), (4, 8), (5, 7), (6, 6), (7, 5), (8, 4), (9, 3), (10, 2), (11, 1))),
                13: ((0, 0, 0, 0, 0, 10, 50, 25, 10, 5, 0, 0), ((1, 12), (2, 11), (3, 10), (4, 9), (5, 8), (6, 7), (7, 6), (8, 5), (9, 4), (10, 3), (11, 2), (12, 1))),
            }
            (probability_list, choice_list) = tables[num_note]
            (i, (part1_note_num, part2_note_num)) = RandPercent(probability_list, choice_list)

            while note1.len_64note // part1_note_num < self.SHORTEST_64NOTE:
                part1_note_num -= 1
                part2_note_num += 1
            while note2.len_64note // part2_note_num < self.SHORTEST_64NOTE:
                part2_note_num -= 1
                part1_note_num += 1

            tmp_list1 = self._structDispatcher(part1_note_num, note1.start_64note, note1.len_64note)
            tmp_list2 = self._structDispatcher(part2_note_num, note2.start_64note, note2.len_64note)
            rhythm_list.extend(tmp_list1)
            rhythm_list.extend(tmp_list2)
        return rhythm_list

    def __rhythmPattern1(self, start_64note, len_64note, need_expand):
        return [RhythmNote(start_64note, len_64note)]

    def __rhythmPattern2(self, start_64note, len_64note, need_expand):
        c1 = self.__splitHalf(start_64note, len_64note)
        c2 = self.__splitHalf31(start_64note, len_64note)
        c3 = self.__splitHalf13(start_64note, len_64note)
        if c2[1].len_64note < self.SHORTEST_64NOTE:
            c2 = c1
        if c3[0].len_64note < self.SHORTEST_64NOTE:
            c3 = c1
        choice_list = (c1, c2, c3)
        if need_expand:
            probability_list = (100, 0, 0)
        else:
            probability_list = (50, 30, 20)
        (i, rhythm_list) = RandPercent(probability_list, choice_list)
        return rhythm_list

    def _smoothRhythm(self, rhythm_list):
        """节奏平滑: 收尾回归弱起位置, 把不对齐 16 分音符的起点吸附。"""
        if rhythm_list is None or len(rhythm_list) <= 2:
            return rhythm_list
        next_weak_start_64 = LEN_2BARs - self.weak_beat_count * LEN_4NOTE
        while rhythm_list[-1].start_64note >= next_weak_start_64:
            rhythm_list = rhythm_list[:-1]
            self.__splitLongestNote(rhythm_list)

        last_note = rhythm_list[-1]
        if last_note.end_64note >= next_weak_start_64:
            last_note.setLen64note(last_note.len_64note - (last_note.end_64note - next_weak_start_64))
        while len(rhythm_list) >= 3 and (rhythm_list[-1].len_64note <= LEN_4NOTE or rhythm_list[-1].start_64note > 96):
            last_note = rhythm_list[-1]
            last_2_note = rhythm_list[-2]
            last_2_note.setLen64note(last_2_note.len_64note + last_note.len_64note)
            rhythm_list = rhythm_list[:-2]
            self.__splitLongestNote(rhythm_list)
            rhythm_list.append(last_2_note)

        last_note = rhythm_list[-1]
        if len(rhythm_list) >= 3 and last_note.end_64note == LEN_2BARs:
            if last_note.len_64note > LEN_2NOTE + LEN_4NOTE:
                last_note.setLen64note(last_note.len_64note - (LEN_4NOTE + LEN_8NOTE))
            elif last_note.len_64note > LEN_2NOTE:
                last_note.setLen64note(last_note.len_64note - LEN_4NOTE)
            elif last_note.len_64note > LEN_4NOTE:
                last_note.setLen64note(last_note.len_64note - LEN_8NOTE)
            rhythm_list[-1] = last_note
        i = 0
        while i < len(rhythm_list):
            if rhythm_list[i].start_64note % LEN_16NOTE != 0:
                off = rhythm_list[i].start_64note % LEN_16NOTE
                if i == 0:
                    rhythm_list[i].start_64note -= off
                    rhythm_list[i].setLen64note(rhythm_list[i].len_64note + off)
                else:
                    pre_len = rhythm_list[i - 1].len_64note
                    cur_len = rhythm_list[i].len_64note
                    if pre_len >= cur_len or off >= rhythm_list[i].len_64note:
                        rhythm_list[i - 1].setLen64note(rhythm_list[i].len_64note - off)
                        rhythm_list[i].start_64note -= off
                        rhythm_list[i].setLen64note(rhythm_list[i].len_64note + off)
                    else:
                        rhythm_list[i - 1].setLen64note(rhythm_list[i].len_64note + off)
                        rhythm_list[i].start_64note += off
                        rhythm_list[i].setLen64note(rhythm_list[i].len_64note - off)
            i += 1
        return rhythm_list

    def modifyCacheRhythm(self, cache_rhythm_list, cache_melody_list, new_num_note):
        """按新字数调整缓存节奏(处理同一句歌词字数变化)。"""
        cache_num_note = len(cache_rhythm_list)
        if cache_num_note == new_num_note:
            pass
        elif cache_num_note > new_num_note:
            while len(cache_rhythm_list) > new_num_note:
                self.__joinShortestCacheNote(cache_rhythm_list, cache_melody_list)
        else:
            while len(cache_rhythm_list) < new_num_note:
                self.__splitLongestCacheNote(cache_rhythm_list, cache_melody_list)
            cache_rhythm_list = self._smoothRhythm(cache_rhythm_list)
        return cache_rhythm_list

    def __splitLongestNote(self, rhythm_list):
        longest_index = self.__getLongestNoteIndex(rhythm_list)
        longest_note = rhythm_list[longest_index]
        split_list = self._structDispatcher(2, longest_note.start_64note, longest_note.len_64note)
        rhythm_list[longest_index] = split_list[0]
        rhythm_list.insert(longest_index + 1, split_list[1])

    def __splitLongestCacheNote(self, rhythm_list, melody_list):
        longest_index = self.__getLongestNoteIndex(rhythm_list[:-1])
        longest_note = rhythm_list[longest_index]
        split_list = self._structDispatcher(2, longest_note.start_64note, longest_note.len_64note)
        rhythm_list[longest_index] = split_list[0]
        rhythm_list.insert(longest_index + 1, split_list[1])
        melody_list.insert(longest_index + 1, melody_list[longest_index])

    def __joinShortestCacheNote(self, rhythm_list, melody_list):
        (length_list, index_list) = self.__sortNoteIndex(rhythm_list)
        num_note = len(rhythm_list)
        cand_len_list, cand_i1_list, cand_i2_list = [], [], []
        for i in range(num_note - 1):
            for j in range(i + 1, num_note):
                cond1 = index_list[i] == index_list[j] + 1 and not self.__isStrong(rhythm_list[index_list[i]].start_64note)
                cond2 = index_list[i] == index_list[j] - 1 and not self.__isStrong(rhythm_list[index_list[j]].start_64note)
                if cond1 or cond2:
                    cand_len_list.append(length_list[i] + length_list[j])
                    cand_i1_list.append(index_list[i])
                    cand_i2_list.append(index_list[j])
            if len(cand_len_list) >= 5:
                break
        min_index = cand_len_list.index(min(cand_len_list))
        i1 = cand_i1_list[min_index]
        i2 = cand_i2_list[min_index]
        if i1 > i2:
            i1, i2 = i2, i1
        rhythm_list[i1].setLen64note(rhythm_list[i1].len_64note + rhythm_list[i2].len_64note)
        del rhythm_list[i2]
        del melody_list[i2]

    def __rhythmTemplate1(self, start_64note, len_64note, has_weak=False):
        """单音符句: 随机起始位置与长度。"""
        if has_weak:
            probability_list = (100, 0, 0)
        else:
            probability_list = (60, 20, 20)
        (i, note_start) = RandPercent(probability_list, (0, 16, 32))
        (i, note_len) = RandPercent((60, 20, 20), (48, 64, 80))
        if self.weak_beat_count > 0 and note_start + note_len > len_64note - self.weak_beat_count * LEN_4NOTE:
            note_len = len_64note - self.weak_beat_count * LEN_4NOTE - note_start
        return [RhythmNote(note_start + start_64note, note_len)]

    def __rhythmTemplate2(self, start_64note, len_64note):
        c1 = self.__splitHalf(start_64note, len_64note)
        c2 = self.__splitHalf(start_64note, len_64note)
        c2[1].setLen64note(LEN_2NOTE)
        c3 = self.__splitHalf13(start_64note, len_64note)
        c3[1].setLen64note(LEN_1NOTE)
        c4 = self.__splitHalf13(start_64note, len_64note)
        c4[1].setLen64note(LEN_2NOTE)
        choice_list = (c1, c2, c3, c4)
        probability_list = (25, 25, 25, 25)
        (i, rhythm_list) = RandPercent(probability_list, choice_list)
        last_note = rhythm_list[-1]
        if self.weak_beat_count > 0 and last_note.start_64note + last_note.len_64note > start_64note + len_64note - self.weak_beat_count * LEN_4NOTE:
            last_note.setLen64note(start_64note + len_64note - self.weak_beat_count * LEN_4NOTE - last_note.start_64note)
        return rhythm_list

    def __rhythmWeakTemplate(self, num_note):
        """弱起模板: 起始位置为负值, 表示在小节线之前。"""
        if num_note == 1:
            choice_list = ([RhythmNote(-16, 16)], [RhythmNote(-8, 8)])
            probability_list = (25, 25)
        elif num_note == 2:
            choice_list = ([RhythmNote(-16, 8), RhythmNote(-8, 8)],)
            probability_list = (25,)
        elif num_note == 3:
            choice_list = ([RhythmNote(-24, 8), RhythmNote(-16, 8), RhythmNote(-8, 8)],)
            probability_list = (25,)
        elif num_note == 4:
            choice_list = ([RhythmNote(-32, 8), RhythmNote(-24, 8), RhythmNote(-16, 8), RhythmNote(-8, 8)],)
            probability_list = (25,)
        else:
            print('Error: num_note =', num_note)
            raise RuntimeError('bad weak num_note')
        (i, rhythm_list) = RandPercent(probability_list, choice_list)
        return rhythm_list

    def __splitHalf(self, start, length):
        half = length // 2
        return [RhythmNote(start, half), RhythmNote(start + half, length - half)]

    def __splitHalf13(self, start, length):
        half = length // 2
        half2 = half // 2
        return [RhythmNote(start, half2), RhythmNote(start + half2, length - half2)]

    def __splitHalf31(self, start, length):
        half = length // 2
        half2 = half // 2
        return [RhythmNote(start, half + half2), RhythmNote(start + half + half2, length - half - half2)]

    def __getLongestNoteIndex(self, rhythm_list):
        longest_len = 0
        longest_index = 0
        for (i, rhythm) in enumerate(rhythm_list):
            if rhythm.len_64note > longest_len:
                longest_len = rhythm.len_64note
                longest_index = i
        return longest_index

    def __isStrong(self, start_64note):
        return start_64note % self.STRONG_64NOTE == 0

    def __sortNoteIndex(self, rhythm_list):
        """音符按长度从短到长排序, 返回 (长度列表, 原始索引列表)。
        原版此处误用对象下标, 已按字节码意图修正为按 len_64note 排序。
        """
        num_note = len(rhythm_list)
        length_list = [x.len_64note for x in rhythm_list]
        index_list = list(range(num_note))
        for i in range(num_note):
            for j in range(num_note - 1):
                k = j + 1
                if length_list[j] > length_list[k]:
                    length_list[j], length_list[k] = length_list[k], length_list[j]
                    index_list[j], index_list[k] = index_list[k], index_list[j]
        return (length_list, index_list)


if __name__ == '__main__':
    rhythm_maker = RhythmMaker()
    rhythm_maker.initRhythm(12, weak_beat_count=1, weak_note_num=2)
    rhythm_list = rhythm_maker.do()
    print('Standard 2 bars:')
    printRhythm([RhythmNote(0, 64), RhythmNote(64, 64)])
    print('Rhythm 2 bars:')
    printRhythm(rhythm_list)
    print(rhythm_list)
