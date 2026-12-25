"""MelodyMaker.py - 旋律生成 (从 Muta 逆向重建, Python 3 版)

核心思路(强/弱拍分层):
  1. 找出所有强拍位置(音符起点能被 32 整除), 取该位置的和弦内音作为候选;
  2. _doStrong: 在相邻候选间用 STRONG_CHANGE_RANGE 限制跳进, 随机选主旋律线;
  3. _doWeak:   根据首个强拍音生成弱起音(级进/和弦音, 加权随机的动机);
  4. _doNonStrong: 在前后两个强拍音之间, 用概率表填充过渡音(级进为主)。
一句 = 2 小节 = 8 拍, 长度单位 64 分音符(1 拍 = 16)。
"""

# ---------------------------------------------------------------------------
# Copyright (C) 2026 mzhzyx
# QQ: 2807043960 | Email: zyx7263@qq.com | GitHub: github.com/mzhzyx
# Muta 作曲引擎逆向移植 (Python 3) - 仅供研究学习
# ---------------------------------------------------------------------------

import GLOBAL
from RhythmMaker import *
from TOOLRAND import *

LEN_CHORD = LEN_4NOTE
STRONG_CHANGE_RANGE_A = 6
STRONG_CHANGE_RANGE_B = 9
MELODY_RANGE_A = (47, 61)
MELODY_RANGE_B = (47, 65)


class MelodyNote():

    def __init__(self, midi_no, rhythm_note):
        self.midi_no = midi_no
        self.start_64note = rhythm_note.start_64note
        self.len_64note = rhythm_note.len_64note
        self.is_strong = False
        self.is_weak = False
        self.end_64note = self.start_64note + self.len_64note

    def __repr__(self):
        return '[%d, %d, %d, %d]' % (self.midi_no, self.start_64note, self.len_64note, self.is_strong)


class MelodyMaker():

    def __init__(self):
        self.chord_str_list = []
        self.rhythm_list = []
        self.num_note = 0
        self.key_index = 0
        self.scale_index = 0
        self.range_up_no = MELODY_RANGE_A[1]
        self.range_down_no = MELODY_RANGE_A[0]
        self.range_mid_no = int((self.range_up_no + self.range_down_no) / 2)
        self.is_last_sentence = False
        self.is_first_sentence = False
        self.last_midino = 0
        self.is_zhuge = True
        self.weak_start_64note = 0
        self.STRONG_64NOTE = LEN_2NOTE
        self.SHORTEST_64NOTE = LEN_8NOTE
        self.STRONG_CHANGE_RANGE = STRONG_CHANGE_RANGE_A
        self.weak_note_num = 0
        self.is_debug = False

    def initMelody(self, chord_str_list, rhythm_list, key_index, scale_index, weak_note_num=0,
                   is_last_sentence=False, is_first_sentence=False, last_midino=0, is_zhuge=True):
        """初始化 melody maker"""
        self.chord_str_list = chord_str_list[:]
        self.rhythm_list = rhythm_list[:] if rhythm_list else []
        self.num_note = len(self.rhythm_list)
        self.key_index = key_index
        self.scale_index = scale_index
        self.weak_note_num = weak_note_num
        self.is_last_sentence = is_last_sentence
        self.is_first_sentence = is_first_sentence
        self.last_midino = last_midino
        self.is_zhuge = is_zhuge
        self.__initSectionType(is_zhuge)

    def __initSectionType(self, is_zhuge):
        """按主歌/副歌切换音域与跳进范围"""
        if is_zhuge:
            self.STRONG_CHANGE_RANGE = STRONG_CHANGE_RANGE_A
            self.range_up_no = MELODY_RANGE_A[1]
            self.range_down_no = MELODY_RANGE_A[0]
            self.range_mid_no = int((self.range_up_no + self.range_down_no) / 2)
        else:
            self.STRONG_CHANGE_RANGE = STRONG_CHANGE_RANGE_B
            self.range_up_no = MELODY_RANGE_B[1]
            self.range_down_no = MELODY_RANGE_B[0]
            self.range_mid_no = int((self.range_up_no + self.range_down_no) / 2)
        if self.scale_index == 1:
            self.range_up_no -= 3
            self.range_down_no -= 3
            self.range_mid_no -= 3

    def do(self):
        """生成一句旋律, 返回 midi 音高列表(与 rhythm_list 一一对应)。"""
        melody_list = []
        strong_index_list = []
        strong_chord_str_list = []
        strong_chord_in_pitch_list = []
        if len(self.rhythm_list) == 0:
            return melody_list

        # 1) 收集强拍位置及其和弦内音
        for i in range(self.weak_note_num, self.num_note):
            rhythm = self.rhythm_list[i]
            if (rhythm.start_64note >= 0 and self.__isStrong(rhythm.start_64note)) or i == self.num_note - 1:
                strong_index_list.append(i)
                chord_str = self.__getChordStrBy64Note(self.chord_str_list, rhythm.start_64note)
                strong_chord_str_list.append(chord_str)
                if i == self.num_note - 1:
                    chord_str = self.chord_str_list[-2]
                    if self.is_last_sentence:
                        pitch_list = GLOBAL.inChordPitchByChordStr(chord_str, count=1)
                    else:
                        pitch_list = GLOBAL.inChordPitchByChordStr(chord_str)
                    if len(pitch_list) > 1 and 11 in pitch_list:
                        pitch_list.remove(11)
                    if len(pitch_list) > 1 and self.key_index == 0 and 9 in pitch_list:
                        pitch_list.remove(9)
                else:
                    pitch_list = GLOBAL.inChordPitchByChordStr(chord_str)
                strong_chord_in_pitch_list.append(pitch_list)

        # 2) 强拍主旋律
        strong_melody_list = self._doStrong(strong_chord_in_pitch_list)

        # 3) 弱起音
        if self.weak_note_num > 0:
            first_midi_no = strong_melody_list[0]
            chord_pitch_list = strong_chord_in_pitch_list[0]
            weak_melody_list = self._doWeak(self.weak_note_num, first_midi_no, chord_pitch_list)
            melody_list.extend(weak_melody_list)

        # 4) 强拍之间填充非强拍音
        num_strong_note = len(strong_index_list)
        for i in range(num_strong_note):
            if i < num_strong_note - 1:
                cur_strong_index = strong_index_list[i]
                next_strong_index = strong_index_list[i + 1]
                num_nonstrong_note = next_strong_index - cur_strong_index - 1
                cur_midi_no = strong_melody_list[i]
                next_midi_no = strong_melody_list[i + 1]
                if num_nonstrong_note > 0:
                    pre_chord_pitch_list = strong_chord_in_pitch_list[i]
                    nonstrong_melody_list = self._doNonStrong(num_nonstrong_note, cur_midi_no,
                                                              next_midi_no, pre_chord_pitch_list)
                else:
                    nonstrong_melody_list = []
                melody_list.append(cur_midi_no)
                melody_list.extend(nonstrong_melody_list)
            else:
                melody_list.append(strong_melody_list[i])

        return melody_list

    def _doStrong(self, in_chord_12_list_list, specified_midino_list=None):
        """根据强拍和弦计算主旋律线。
        @in_chord_12_list_list: 每个强拍的和弦内音列表(<12)
        @specified_midino_list: 指定音列表(>12)
        """
        if specified_midino_list is None:
            specified_midino_list = []
        strong_melody_list = []
        tmp_last_midi_no = self.last_midino
        if tmp_last_midi_no == 0:
            tmp_last_midi_no = self.range_down_no
        count_note = len(in_chord_12_list_list)

        candidate_list_list = []
        for (i, chord_12_list) in enumerate(in_chord_12_list_list):
            chord_12_list = chord_12_list[:3]
            in_chord_list = []
            if i < len(specified_midino_list) and specified_midino_list[i] > 0 and specified_midino_list[i] % 12 in chord_12_list:
                in_chord_list.append(specified_midino_list[i])
            else:
                is_next_specified = i + 1 < len(specified_midino_list) and specified_midino_list[i + 1] > 0
                if is_next_specified:
                    next_up = specified_midino_list[i + 1] + self.STRONG_CHANGE_RANGE
                    next_down = specified_midino_list[i + 1] - self.STRONG_CHANGE_RANGE
                is_pre_specified = i == 0 and self.last_midino > 12
                if is_pre_specified:
                    pre_up = self.last_midino + self.STRONG_CHANGE_RANGE
                    pre_down = self.last_midino - self.STRONG_CHANGE_RANGE
                for midi_no in range(128):
                    if (midi_no % 12 in chord_12_list
                            and self.range_down_no < midi_no < self.range_up_no
                            and (not is_next_specified or next_down < midi_no < next_up)
                            and (not is_pre_specified or pre_down < midi_no < pre_up)):
                        in_chord_list.append(midi_no)
                candidate_list_list.append(in_chord_list[:])

        # 若某个候选唯一, 则用它去过滤相邻候选
        for t in range(len(candidate_list_list)):
            for (i, candidate_list) in enumerate(candidate_list_list):
                if len(candidate_list) == 1:
                    midino = candidate_list[0]
                    if i > 0 and len(candidate_list_list[i - 1]) > 1:
                        for j in range(len(candidate_list_list[i - 1]) - 1, -1, -1):
                            if not midino - self.STRONG_CHANGE_RANGE < candidate_list_list[i - 1][j] < midino + self.STRONG_CHANGE_RANGE:
                                del candidate_list_list[i - 1][j]
                    if i + 1 < len(candidate_list_list) and len(candidate_list_list[i + 1]) > 1:
                        for j in range(len(candidate_list_list[i + 1]) - 1, -1, -1):
                            if not midino - self.STRONG_CHANGE_RANGE < candidate_list_list[i + 1][j] < midino + self.STRONG_CHANGE_RANGE:
                                del candidate_list_list[i + 1][j]

        for (i, candidate_list) in enumerate(candidate_list_list):
            if len(candidate_list) == 1:
                melody_midi_no = candidate_list[0]
            else:
                in_chord_range_list = []
                upper_range = tmp_last_midi_no + self.STRONG_CHANGE_RANGE
                lower_range = tmp_last_midi_no - self.STRONG_CHANGE_RANGE
                if i == count_note - 1:
                    if tmp_last_midi_no >= self.range_mid_no + 3:
                        upper_range = tmp_last_midi_no
                    elif tmp_last_midi_no <= self.range_mid_no - 3:
                        lower_range = tmp_last_midi_no
                for midi_no in candidate_list:
                    # 字节码原逻辑: 主旋律为空则直接通过; 否则要求在首个音的跳进范围内
                    if (lower_range <= midi_no <= upper_range
                            and (len(strong_melody_list) == 0
                                 or (strong_melody_list[0] - self.STRONG_CHANGE_RANGE
                                     < midi_no
                                     < strong_melody_list[0] + self.STRONG_CHANGE_RANGE))):
                        in_chord_range_list.append(midi_no)

                if len(in_chord_range_list) == 0:
                    for midi_no in candidate_list:
                        if lower_range <= midi_no <= upper_range:
                            in_chord_range_list.append(midi_no)
                if len(in_chord_range_list) == 0:
                    for midi_no in candidate_list:
                        if tmp_last_midi_no - self.STRONG_CHANGE_RANGE <= midi_no <= tmp_last_midi_no + self.STRONG_CHANGE_RANGE:
                            in_chord_range_list.append(midi_no)
                if len(in_chord_range_list) == 0 and len(candidate_list) > 0:
                    off = 1
                    while True:
                        for midi_no in candidate_list:
                            if tmp_last_midi_no - self.STRONG_CHANGE_RANGE - off <= midi_no <= tmp_last_midi_no + self.STRONG_CHANGE_RANGE + off:
                                in_chord_range_list.append(midi_no)
                        off += 1
                        if len(in_chord_range_list) > 0:
                            break

                if len(in_chord_range_list) > 0:
                    melody_midi_no = RandChoice(in_chord_range_list)
                else:
                    melody_midi_no = RandChoice(candidate_list)
            tmp_last_midi_no = melody_midi_no
            strong_melody_list.append(melody_midi_no)

        return strong_melody_list

    def _doWeak(self, num_weak_note, midi_no, chord_pitch_list):
        """根据首个强拍音生成弱起音(采用加权概率动机)。"""
        weak_melody_list = []
        low3 = self.__getDiffPitchInScale(midi_no, -3)
        low2 = self.__getDiffPitchInScale(midi_no, -2)
        low1 = self.__getDiffPitchInScale(midi_no, -1)
        high1 = self.__getDiffPitchInScale(midi_no, +1)
        high2 = self.__getDiffPitchInScale(midi_no, +2)
        low1c = self.__getDiffPitchInChord(midi_no, chord_pitch_list, -1)
        low1c_1 = self.__getDiffPitchInScale(low1c, +1)

        if num_weak_note == 1:
            (p1, p2, p3) = (10, 10, 10)
            c1 = lambda: [midi_no]
            c2 = lambda: [low1]
            c3 = lambda: [low1c]
            if low1 < self.range_down_no:
                p2 = 0
            if low1c < self.range_down_no:
                p3 = 0
            probability_list = (p1, p2, p3)
            choice_list = (c1, c2, c3)
        elif num_weak_note == 2:
            (p1, p2, p3, p4, p5) = (10, 10, 10, 10, 10)
            c1 = lambda: [midi_no, midi_no]
            c2 = lambda: [low2, low1]
            c3 = lambda: [midi_no, low1]
            c4 = lambda: [low1c, low1]
            c5 = lambda: [low1c, low2]
            if low1 < self.range_down_no:
                p2 = p3 = p4 = 0
            if low2 < self.range_down_no:
                p2 = p5 = 0
            if low1c < self.range_down_no:
                p4 = p5 = 0
            probability_list = (p1, p2, p3, p4, p5)
            choice_list = (c1, c2, c3, c4, c5)
        elif num_weak_note == 3:
            (p1, p2, p3, p4, p5) = (10, 10, 10, 10, 1)
            c1 = lambda: RandNewList([low1, midi_no], 3)
            c2 = lambda: [low3, low2, low1]
            c3 = lambda: [low2, low1, midi_no]
            c4 = lambda: [low1c, low1c_1, low1c]
            c5 = lambda: [midi_no, midi_no, midi_no]
            if low1 < self.range_down_no:
                p1 = p2 = p3 = 0
            if low2 < self.range_down_no:
                p2 = p3 = 0
            if low3 < self.range_down_no:
                p2 = 0
            if low1c < self.range_down_no:
                p4 = 0
            if low1c_1 < self.range_down_no:
                p4 = 0
            probability_list = (p1, p2, p3, p4, p5)
            choice_list = (c1, c2, c3, c4, c5)
        elif num_weak_note == 4:
            (p1, p2, p3, p4, p5, p6) = (10, 10, 10, 10, 5, 5)
            c1 = lambda: RandNewList([low1, midi_no], 4)
            c2 = lambda: [midi_no, low3, low2, low1]
            c3 = lambda: [low2, low3, low2, low1]
            c4 = lambda: [low3, low2, low1, midi_no]
            c5 = lambda: [midi_no, high1, high2, high1]
            c6 = lambda: [midi_no, high2, high1, midi_no]
            if low1 < self.range_down_no:
                p1 = p2 = p3 = p4 = 0
            if low2 < self.range_down_no:
                p2 = p3 = p4 = 0
            if low3 < self.range_down_no:
                p2 = p3 = p4 = 0
            if high1 > self.range_up_no:
                p5 = p6 = 0
            if high2 > self.range_up_no:
                p5 = p6 = 0
            probability_list = (p1, p2, p3, p4, p5, p6)
            choice_list = (c1, c2, c3, c4, c5, c6)
        else:
            if self.is_debug:
                print('Error : cannot deal with num_weak_note =', num_weak_note)
            raise RuntimeError('111')

        (i, chosen_func) = RandPercent(probability_list, choice_list)
        weak_melody_list = chosen_func()
        return weak_melody_list

    def _doNonStrong(self, num_nonstrong_note, pre_midi_no, next_midi_no, pre_chord_pitch_list):
        """根据前后两个强拍音, 填充中间的非强拍音(级进为主)。"""
        nonstrong_melody_list = []
        diff_pitch_list = self.__diffPitchInScale(pre_midi_no, next_midi_no)
        num_middle_pitch = len(diff_pitch_list)
        if pre_midi_no <= next_midi_no:
            lower_midi_no, higher_midi_no = pre_midi_no, next_midi_no
            is_up_trend = True
        else:
            lower_midi_no, higher_midi_no = next_midi_no, pre_midi_no
            is_up_trend = False

        low5 = self.__getDiffPitchInScale(pre_midi_no, -5)
        low4 = self.__getDiffPitchInScale(pre_midi_no, -4)
        low3 = self.__getDiffPitchInScale(pre_midi_no, -3)
        low2 = self.__getDiffPitchInScale(pre_midi_no, -2)
        low1 = self.__getDiffPitchInScale(pre_midi_no, -1)
        high1 = self.__getDiffPitchInScale(pre_midi_no, +1)
        high2 = self.__getDiffPitchInScale(pre_midi_no, +2)
        high3 = self.__getDiffPitchInScale(pre_midi_no, +3)
        high4 = self.__getDiffPitchInScale(pre_midi_no, +4)
        high5 = self.__getDiffPitchInScale(pre_midi_no, +5)
        low2c = self.__getDiffPitchInChord(pre_midi_no, pre_chord_pitch_list, -2)
        low1c = self.__getDiffPitchInChord(pre_midi_no, pre_chord_pitch_list, -1)
        high1c = self.__getDiffPitchInChord(pre_midi_no, pre_chord_pitch_list, +1)
        high2c = self.__getDiffPitchInChord(pre_midi_no, pre_chord_pitch_list, +2)
        lowc12 = self.__getDiffPitchInScale(low1c, -1)
        highc12 = self.__getDiffPitchInScale(high1c, +1)
        high1_1 = self.__getDiffPitchInScale(pre_midi_no + 1, +1)
        low1_1 = self.__getDiffPitchInScale(pre_midi_no - 1, -1)

        if num_nonstrong_note == 1:
            if pre_midi_no == next_midi_no:
                (p1, p2, p3, p4, p5) = (0, 33, 33, 33, 0)
                (c1, c2, c3, c4, c5) = (low2, low1, pre_midi_no, high1, high2)
                if c1 < self.range_down_no:
                    p1 = 0
                if c2 < self.range_down_no:
                    p2 = 0
                if c4 > self.range_up_no:
                    p4 = 0
                if c5 > self.range_up_no:
                    p5 = 0
                probability_list = (p1, p2, p3, p4, p5)
                choice_list = (c1, c2, c3, c4, c5)
            elif num_middle_pitch == 0:
                (p1, p2, p3, p4) = (0, 50, 50, 0)
                c1 = self.__getDiffPitchInScale(lower_midi_no, -1)
                c2 = lower_midi_no
                c3 = higher_midi_no
                c4 = self.__getDiffPitchInScale(higher_midi_no, +1)
                if c1 < self.range_down_no:
                    p1 = 0
                if c4 > self.range_up_no:
                    p4 = 0
                probability_list = (p1, p2, p3, p4)
                choice_list = (c1, c2, c3, c4)
            elif num_middle_pitch == 1:
                (p1, p2, p3, p4, p5) = (0, 15, 70, 15, 0)
                c1 = self.__getDiffPitchInScale(lower_midi_no, -1)
                c2 = lower_midi_no
                c3 = diff_pitch_list[0]
                c4 = higher_midi_no
                c5 = self.__getDiffPitchInScale(higher_midi_no, +1)
                if c1 < self.range_down_no:
                    p1 = 0
                if c5 > self.range_up_no:
                    p5 = 0
                probability_list = (p1, p2, p3, p4, p5)
                choice_list = (c1, c2, c3, c4, c5)
            elif num_middle_pitch == 2:
                (p1, p2, p3, p4) = (0, 0, 100, 0)
                c1 = lower_midi_no
                c2 = diff_pitch_list[0]
                c3 = high1_1 if is_up_trend else low1_1
                c4 = diff_pitch_list[1]
                probability_list = (p1, p2, p3, p4)
                choice_list = (c1, c2, c3, c4)
            elif num_middle_pitch == 3:
                (p1, p2, p3, p4, p5, p6) = (0, 0, 10, 90, 0, 0)
                c1 = lower_midi_no
                c2 = diff_pitch_list[0]
                c3 = high1_1 if is_up_trend else low1_1
                c4 = diff_pitch_list[1]
                c5 = diff_pitch_list[2]
                c6 = higher_midi_no
                probability_list = (p1, p2, p3, p4, p5, p6)
                choice_list = (c1, c2, c3, c4, c5, c6)
            elif num_middle_pitch == 4:
                (p1, p2, p3, p4) = (0, 50, 50, 0)
                c1 = diff_pitch_list[0]
                c2 = diff_pitch_list[1]
                c3 = diff_pitch_list[2]
                c4 = diff_pitch_list[3]
                probability_list = (p1, p2, p3, p4)
                choice_list = (c1, c2, c3, c4)
            elif num_middle_pitch == 5:
                (p1, p2, p3, p4, p5) = (0, 5, 90, 5, 0)
                c1 = diff_pitch_list[0]
                c2 = diff_pitch_list[1]
                c3 = diff_pitch_list[2]
                c4 = diff_pitch_list[3]
                c5 = diff_pitch_list[4]
                probability_list = (p1, p2, p3, p4, p5)
                choice_list = (c1, c2, c3, c4, c5)
            else:
                (p1, p2, p3, p4, p5) = (0, 5, 90, 5, 0)
                m = num_middle_pitch // 2
                c1 = diff_pitch_list[m - 2]
                c2 = diff_pitch_list[m - 1]
                c3 = diff_pitch_list[m]
                c4 = diff_pitch_list[m + 1]
                c5 = diff_pitch_list[m + 2]
                probability_list = (p1, p2, p3, p4, p5)
                choice_list = (c1, c2, c3, c4, c5)
            (i, midi_no) = RandPercent(probability_list, choice_list)
            nonstrong_melody_list = [midi_no]

        elif num_nonstrong_note == 2:
            if pre_midi_no == next_midi_no:
                (p1, p2, p3, p4, p5, p6, p7, p8, p9, p10) = (10, 10, 10, 10, 10, 0, 0, 10, 10, 10)
                c1 = lambda: RandShuffle([low1, high1])
                c2 = lambda: RandShuffle([low1, pre_midi_no])
                c3 = lambda: RandShuffle([pre_midi_no, high1])
                c4 = lambda: RandShuffle([high1, high2])
                c5 = lambda: RandShuffle([low1, low2])
                c6 = lambda: RandShuffle([low1c, low2c])
                c7 = lambda: RandShuffle([high1c, high2c])
                c8 = lambda: RandShuffle([low1, low1])
                c9 = lambda: RandShuffle([high1, high1])
                c10 = lambda: RandShuffle([pre_midi_no, pre_midi_no])
                if low2 < self.range_down_no:
                    p5 = 0
                elif low1 < self.range_down_no:
                    p1 = p2 = p5 = p8 = 0
                if high2 > self.range_up_no:
                    p4 = 0
                elif high1 > self.range_up_no:
                    p1 = p3 = p4 = p9 = 0
                if low2c < self.range_down_no or low1c < self.range_down_no:
                    p6 = 0
                if high2c > self.range_up_no or high1c > self.range_up_no:
                    p7 = 0
                probability_list = (p1, p2, p3, p4, p5, p6, p7, p8, p9, p10)
                choice_list = (c1, c2, c3, c4, c5, c6, c7, c8, c9, c10)
            elif num_middle_pitch == 0:
                (p1, p2, p3, p4, p5, p6, p7) = (0, 10, 10, 0, 10, 0, 0)
                c1 = lambda: RandShuffle([low1, high1])
                c2 = lambda: RandShuffle([low1, pre_midi_no])
                c3 = lambda: RandShuffle([pre_midi_no, high1])
                c4 = lambda: [pre_midi_no, pre_midi_no]
                if is_up_trend:
                    c5 = lambda: RandShuffle([high1, high2])
                    c6 = lambda: RandShuffle([high1c, high2c])
                    c7 = lambda: [high1, high1]
                    if low1 < self.range_down_no:
                        p1 = p2 = 0
                    if high2 > self.range_up_no:
                        p5 = 0
                    if high1 > self.range_up_no:
                        p1 = p3 = p5 = p7 = 0
                    if high2c > self.range_up_no or high1c > self.range_up_no:
                        p6 = 0
                else:
                    c5 = lambda: RandShuffle([low1, low2])
                    c6 = lambda: RandShuffle([low1c, low2c])
                    c7 = lambda: [low1, low1]
                    if low2 < self.range_down_no:
                        p5 = 0
                    if low1 < self.range_down_no:
                        p1 = p2 = p5 = p7 = 0
                    if high1 > self.range_up_no:
                        p1 = p3 = 0
                    if low2c < self.range_down_no or low1c < self.range_down_no:
                        p6 = 0
                probability_list = (p1, p2, p3, p4, p5, p6, p7)
                choice_list = (c1, c2, c3, c4, c5, c6, c7)
            elif num_middle_pitch == 1:
                (p1, p2, p3, p4, p5, p6, p7) = (0, 0, 0, 10, 10, 20, 0)
                c1 = lambda: [pre_midi_no, pre_midi_no]
                if is_up_trend:
                    c2 = lambda: [low1, pre_midi_no]
                    c3 = lambda: [low1, high1]
                    c4 = lambda: [high1, high1]
                    c5 = lambda: RandShuffle([pre_midi_no, high1])
                    c6 = lambda: RandShuffle([high1, high2])
                    c7 = lambda: RandShuffle([high1c, high2c])
                    if low1 < self.range_down_no:
                        p2 = p3 = 0
                    if high2 > self.range_up_no:
                        p6 = 0
                    if high1 > self.range_up_no:
                        p3 = p4 = p5 = p6 = 0
                    if high1c > self.range_up_no or high2c > self.range_up_no:
                        p7 = 0
                else:
                    c2 = lambda: [high1, pre_midi_no]
                    c3 = lambda: [high1, low1]
                    c4 = lambda: [low1, low1]
                    c5 = lambda: RandShuffle([pre_midi_no, low1])
                    c6 = lambda: RandShuffle([low1, low2])
                    c7 = lambda: RandShuffle([low1c, low2c])
                    if high1 > self.range_up_no:
                        p2 = p3 = 0
                    if low2 < self.range_down_no:
                        p6 = 0
                    if low1 < self.range_down_no:
                        p3 = p4 = p5 = p6 = 0
                    if low2c < self.range_down_no or low1c < self.range_down_no:
                        p7 = 0
                probability_list = (p1, p2, p3, p4, p5, p6, p7)
                choice_list = (c1, c2, c3, c4, c5, c6, c7)
            elif num_middle_pitch == 2:
                (p1, p2, p3, p4, p5) = (50, 10, 10, 10, 10)
                if is_up_trend:
                    c1 = lambda: [high1, high2]
                    c2 = lambda: [high2, high1]
                    c3 = lambda: [high1, high1c]
                    c4 = lambda: [pre_midi_no, high1c]
                    c5 = lambda: [high1c, high2c]
                    if high2 > self.range_up_no:
                        p1 = p2 = 0
                    if high1 > self.range_up_no:
                        p1 = p2 = p3 = 0
                    if high2c > self.range_up_no:
                        p5 = 0
                    if high1c > self.range_up_no:
                        p3 = p4 = p5 = 0
                else:
                    c1 = lambda: [low1, low2]
                    c2 = lambda: [low2, low1]
                    c3 = lambda: [low1, low1c]
                    c4 = lambda: [pre_midi_no, low1c]
                    c5 = lambda: [low1c, low2c]
                    if low2 < self.range_down_no:
                        p1 = p2 = 0
                    if low1 < self.range_down_no:
                        p1 = p2 = p3 = 0
                    if low2c < self.range_down_no:
                        p5 = 0
                    if low1c < self.range_down_no:
                        p3 = p4 = p5 = 0
                probability_list = (p1, p2, p3, p4, p5)
                choice_list = (c1, c2, c3, c4, c5)
            else:
                (p1, p2) = (50, 50)
                if is_up_trend:
                    c1 = lambda: [high1, high1c]
                    c2 = lambda: [high1c, high2c]
                    if high1 > self.range_up_no:
                        p1 = 0
                    if high2c > self.range_up_no:
                        p2 = 0
                    if high1c > self.range_up_no:
                        p1 = p2 = 0
                else:
                    c1 = lambda: [low1, low1c]
                    c2 = lambda: [low1c, low2c]
                    if low1 < self.range_down_no:
                        p1 = 0
                    if low2c < self.range_down_no:
                        p2 = 0
                    if low1c < self.range_down_no:
                        p1 = p2 = 0
                probability_list = (p1, p2)
                choice_list = (c1, c2)
            (i, chosen_func) = RandPercent(probability_list, choice_list)
            nonstrong_melody_list = chosen_func()

        elif num_nonstrong_note == 3:
            if pre_midi_no == next_midi_no:
                (p1, p2, p3, p4, p5, p6, p7) = (10, 10, 10, 10, 10, 10, 10)
                c1 = lambda: RandNewList([pre_midi_no, high1], 3)
                c2 = lambda: RandNewList([low1, pre_midi_no], 3)
                c3 = lambda: RandShuffle([pre_midi_no, high1, low1])
                c4 = lambda: RandShuffle([pre_midi_no, high1, high2])
                c5 = lambda: RandShuffle([pre_midi_no, low1, low2])
                c6 = lambda: [high1, high2, high3]
                c7 = lambda: [low1, low2, low3]
                if low3 < self.range_down_no:
                    p7 = 0
                if low2 < self.range_down_no:
                    p5 = p7 = 0
                if low1 < self.range_down_no:
                    p2 = p3 = p5 = p7 = 0
                if high3 > self.range_up_no:
                    p6 = 0
                if high2 > self.range_up_no:
                    p4 = p6 = 0
                if high1 > self.range_up_no:
                    p1 = p3 = p4 = p6 = 0
                probability_list = (p1, p2, p3, p4, p5, p6, p7)
                choice_list = (c1, c2, c3, c4, c5, c6, c7)
            elif num_middle_pitch == 0:
                (p1, p2, p3, p4, p5) = (10, 10, 10, 10, 10)
                c1 = lambda: RandNewList([pre_midi_no, high1], 3)
                c2 = lambda: RandNewList([low1, pre_midi_no], 3)
                c3 = lambda: RandShuffle([pre_midi_no, high1, low1])
                if is_up_trend:
                    c4 = lambda: RandShuffle([pre_midi_no, high1, high2])
                    c5 = lambda: [high1, high2, high3]
                    if low1 < self.range_down_no:
                        p2 = p3 = 0
                    if high3 > self.range_up_no:
                        p5 = 0
                    if high2 > self.range_up_no:
                        p4 = p5 = 0
                    if high1 > self.range_up_no:
                        p1 = p3 = p4 = p5 = 0
                else:
                    c4 = lambda: RandShuffle([pre_midi_no, low1, low2])
                    c5 = lambda: [low1, low2, low3]
                    if low3 < self.range_down_no:
                        p5 = 0
                    if low2 < self.range_down_no:
                        p4 = p5 = 0
                    if low1 < self.range_down_no:
                        p2 = p3 = p4 = p5 = 0
                    if high1 > self.range_up_no:
                        p1 = p3 = 0
                probability_list = (p1, p2, p3, p4, p5)
                choice_list = (c1, c2, c3, c4, c5)
            elif num_middle_pitch == 1:
                (p1, p2, p3, p4) = (10, 10, 10, 10)
                if is_up_trend:
                    c1 = lambda: RandNewList([pre_midi_no, high1], 3)
                    c2 = lambda: RandShuffle([low1, pre_midi_no, high1])
                    c3 = lambda: RandShuffle([pre_midi_no, high1, high2])
                    c4 = lambda: [high1, high2, high3]
                    if low1 < self.range_down_no:
                        p2 = 0
                    if high3 > self.range_up_no:
                        p4 = 0
                    if high2 > self.range_up_no:
                        p3 = p4 = 0
                    if high1 > self.range_up_no:
                        p1 = p2 = p3 = p4 = 0
                else:
                    c1 = lambda: RandNewList([pre_midi_no, low1], 3)
                    c2 = lambda: RandShuffle([low1, pre_midi_no, high1])
                    c3 = lambda: RandShuffle([pre_midi_no, low1, low2])
                    c4 = lambda: [low1, low2, low3]
                    if low3 < self.range_down_no:
                        p4 = 0
                    if low2 < self.range_down_no:
                        p3 = p4 = 0
                    if low1 < self.range_down_no:
                        p1 = p2 = p3 = p4 = 0
                    if high1 > self.range_up_no:
                        p2 = 0
                probability_list = (p1, p2, p3, p4)
                choice_list = (c1, c2, c3, c4)
            elif num_middle_pitch == 2:
                (p1, p2, p3, p4, p5) = (10, 10, 10, 10, 10)
                if is_up_trend:
                    c1 = lambda: RandShuffle([pre_midi_no, high1, high2])
                    c2 = lambda: [high1, high2, high1]
                    c3 = lambda: [high1, high2, high3]
                    c4 = lambda: [high1, high1c, high2c]
                    c5 = lambda: [high1c, highc12, high2c]
                    if high3 > self.range_up_no:
                        p3 = 0
                    if high2 > self.range_up_no:
                        p1 = p2 = p3 = 0
                    if high1 > self.range_up_no:
                        p1 = p2 = p3 = p4 = 0
                    if high2c > self.range_up_no:
                        p4 = p5 = 0
                    if highc12 > self.range_up_no:
                        p5 = 0
                    if high1c > self.range_up_no:
                        p4 = p5 = 0
                else:
                    c1 = lambda: RandShuffle([pre_midi_no, low1, low2])
                    c2 = lambda: [low1, low2, low1]
                    c3 = lambda: [low1, low2, low3]
                    c4 = lambda: [low1, low1c, low2c]
                    c5 = lambda: [low1c, lowc12, low2c]
                    if low3 < self.range_down_no:
                        p3 = 0
                    if low2 < self.range_down_no:
                        p1 = p2 = p3 = 0
                    if low1 < self.range_down_no:
                        p1 = p2 = p3 = p4 = 0
                    if low2c < self.range_down_no:
                        p4 = p5 = 0
                    if lowc12 < self.range_down_no:
                        p5 = 0
                    if low1c < self.range_down_no:
                        p4 = p5 = 0
                probability_list = (p1, p2, p3, p4, p5)
                choice_list = (c1, c2, c3, c4, c5)
            else:
                (p1, p2, p3, p4) = (10, 10, 10, 10)
                if is_up_trend:
                    c1 = lambda: [high1, high2, high3]
                    c2 = lambda: [pre_midi_no, high1c, high2c]
                    c3 = lambda: [high1, high1c, high2c]
                    c4 = lambda: [high1c, highc12, high2c]
                    if high3 > self.range_up_no or high2 > self.range_up_no:
                        p1 = 0
                    if high1 > self.range_up_no:
                        p1 = p3 = 0
                    if high2c > self.range_up_no:
                        p2 = p3 = p4 = 0
                    if highc12 > self.range_up_no:
                        p4 = 0
                    if high1c > self.range_up_no:
                        p2 = p3 = p4 = 0
                else:
                    c1 = lambda: [low1, low2, low3]
                    c2 = lambda: [pre_midi_no, low1c, low2c]
                    c3 = lambda: [low1, low1c, low2c]
                    c4 = lambda: [low1c, lowc12, low2c]
                    if low3 < self.range_down_no or low2 < self.range_down_no:
                        p1 = 0
                    if low1 < self.range_down_no:
                        p1 = p3 = 0
                    if low2c < self.range_down_no:
                        p2 = p3 = p4 = 0
                    if lowc12 < self.range_down_no:
                        p4 = 0
                    if low1c < self.range_down_no:
                        p2 = p3 = p4 = 0
                probability_list = (p1, p2, p3, p4)
                choice_list = (c1, c2, c3, c4)
            (i, chosen_func) = RandPercent(probability_list, choice_list)
            nonstrong_melody_list = chosen_func()

        elif num_nonstrong_note == 4:
            if pre_midi_no == next_midi_no:
                (p1, p2, p3) = (10, 10, 10)
                c1 = lambda: RandNewList([pre_midi_no, high1], 4)
                c2 = lambda: RandNewList([low1, pre_midi_no], 4)
                c3 = lambda: RandShuffle([pre_midi_no, pre_midi_no, high1, low1])
                if low1 < self.range_down_no:
                    p2 = p3 = 0
                if high1 > self.range_up_no:
                    p1 = p3 = 0
                probability_list = (p1, p2, p3)
                choice_list = (c1, c2, c3)
            elif num_middle_pitch == 0:
                (p1, p2) = (10, 10)
                if is_up_trend:
                    c1 = lambda: RandNewList([pre_midi_no, high1], 4)
                    c2 = lambda: RandShuffle([pre_midi_no, high1, high1, high2])
                    if high2 > self.range_up_no:
                        p2 = 0
                else:
                    c1 = lambda: RandNewList([low1, pre_midi_no], 4)
                    c2 = lambda: RandShuffle([pre_midi_no, low1, low1, low2])
                    if low2 < self.range_down_no:
                        p2 = 0
                probability_list = (p1, p2)
                choice_list = (c1, c2)
            elif num_middle_pitch == 1:
                (p1, p2) = (10, 10)
                if is_up_trend:
                    c1 = lambda: RandNewList([pre_midi_no, high1], 4)
                    c2 = lambda: RandShuffle([pre_midi_no, high1, high1, high2])
                    if high2 > self.range_up_no:
                        p2 = 0
                else:
                    c1 = lambda: RandNewList([pre_midi_no, low1], 4)
                    c2 = lambda: RandShuffle([pre_midi_no, low1, low1, low2])
                    if low2 < self.range_down_no:
                        p2 = 0
                probability_list = (p1, p2)
                choice_list = (c1, c2)
            else:
                (p1, p2) = (10, 10)
                if is_up_trend:
                    c1 = lambda: [high1, high2, high3, high4]
                    c2 = lambda: [pre_midi_no, high1, high2, high3]
                    if high4 > self.range_up_no:
                        p1 = 0
                else:
                    c1 = lambda: [low1, low2, low3, low4]
                    c2 = lambda: [pre_midi_no, low1, low2, low3]
                    if low4 < self.range_down_no:
                        p1 = 0
                probability_list = (p1, p2)
                choice_list = (c1, c2)
            (i, chosen_func) = RandPercent(probability_list, choice_list)
            nonstrong_melody_list = chosen_func()
        else:
            half = num_nonstrong_note // 2
            nonstrong_melody_list = (self._doNonStrong(half, pre_midi_no, next_midi_no, pre_chord_pitch_list)
                                     + self._doNonStrong(num_nonstrong_note - half, pre_midi_no, next_midi_no, pre_chord_pitch_list))
        return nonstrong_melody_list

    def __getChordStrBy64Note(self, chord_str_list, pos_64note):
        """按 64 分音符位置定位所属和弦。"""
        num_chord = len(chord_str_list)
        chord_index = pos_64note // LEN_CHORD
        if chord_index < num_chord:
            return chord_str_list[chord_index]
        return None

    def __isStrong(self, start_64note):
        return start_64note % self.STRONG_64NOTE == 0

    def __diffPitchInScale(self, pre_midi_no, next_midi_no):
        """求两音高之间夹着的调内音。"""
        diff_pitch_list = []
        if pre_midi_no == next_midi_no:
            return diff_pitch_list
        pitch_12_list = GLOBAL.getPitch12InScale(self.scale_index, self.key_index)
        if pre_midi_no <= next_midi_no:
            lower_midi_no = pre_midi_no
            higher_midi_no = next_midi_no
        else:
            lower_midi_no = next_midi_no
            higher_midi_no = pre_midi_no
        for midi_no in range(lower_midi_no + 1, higher_midi_no):
            if midi_no % 12 in pitch_12_list:
                diff_pitch_list.append(midi_no)
        return diff_pitch_list

    def __getDiffPitchInScale(self, midi_no, offset):
        """调内与指定音高相差 offset 的音高。"""
        pitch_12_list = GLOBAL.getPitch12InScale(self.scale_index, self.key_index)
        return self.__getDiffPitchInList(midi_no, pitch_12_list, offset)

    def __getDiffPitchInChord(self, midi_no, chord_pitch_list, offset):
        """和弦内与指定音高相差 offset 的音高。"""
        return self.__getDiffPitchInList(midi_no, chord_pitch_list, offset)

    def __getDiffPitchInList(self, midi_no, any_12_list, offset):
        """在 list(元素均<12) 中找与 midi_no 相差 offset 的音高。"""
        if offset == 0:
            return midi_no
        result_midi_no = 0
        if offset > 0:
            for no in range(midi_no + 1, 128):
                if no % 12 in any_12_list:
                    offset -= 1
                    if offset <= 0:
                        result_midi_no = no
                        break
        else:
            for no in range(midi_no - 1, 0, -1):
                if no % 12 in any_12_list:
                    offset += 1
                    if offset >= 0:
                        result_midi_no = no
                        break
        return result_midi_no


if __name__ == '__main__':
    num_lyric = 7
    weak_beat_count = 1
    weak_note_num = 2
    rhythm_maker = RhythmMaker()
    rhythm_maker.initRhythm(num_lyric, weak_beat_count=weak_beat_count, weak_note_num=weak_note_num)
    rhythm_list = rhythm_maker.do()
    print('Standard 2 bars:')
    printRhythm([RhythmNote(0, 64), RhythmNote(64, 64)])
    print('Rhythm 2 bars:')
    printRhythm(rhythm_list)
