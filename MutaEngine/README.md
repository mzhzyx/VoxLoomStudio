# MutaEngine —— Muta 自动作曲引擎逆向移植 (Python 3)

从 2015–2018 年的国产软件 **Muta（木塔，ai-muta.com）** 中还原出的**自动作曲引擎**，
并把 Python 2.6 字节码移植为可在 Python 3 直接运行的纯算法库。

本目录是 [VoxLoom Studio](https://github.com/mzhzyx/VoxLoomStudio) 的**第三方参考引擎**，
用于研究"生成式自动作曲"的实现方式，为 VoxLoom 的旋律/节奏生成模块提供算法参考。

---

## 这是什么

Muta 原程序是 `C++/MFC 外壳 + 内嵌 Python 2.6 引擎`：

- `Muta.exe`（GUI 编辑器）通过 `python26.dll` 调用 `main.py`；
- 真正的**作曲算法**全部在 `python26.zip` 的 6 个自定义模块里。

本目录是那 6 个模块 + 入口的**完整还原版（Python 3）**，算法逻辑与原版逐字节码校核。

## 模块

| 文件 | 作用 |
|---|---|
| `GLOBAL.py` | 乐理基础：12 音名、6 种和弦类型、大小调音阶、和弦内音计算 |
| `CHORD.py` | 26 套主歌/副歌和弦模板（每套 32 个和弦），调号与音阶映射 |
| `TOOLRAND.py` | 加权随机工具，整个引擎"生成式"的核心 |
| `RhythmMaker.py` | 节奏生成：按字数(2~13)递归切分 2 小节，长度单位 64 分音符 |
| `MelodyMaker.py` | 旋律生成：强/弱拍分层 + 概率表选音（核心，952 行） |
| `AutoMelody.py` | 调度器：串起"主歌 N 句 + 副歌 M 句"，输出旋律事件 |
| `midi_export.py` | 附加：把旋律事件写成标准 MIDI（无第三方依赖） |

## 引擎内部约定

- **时间单位**：64 分音符，1 拍 = 16。一句 = 2 小节 = 8 拍 = 128。
- **音高**：MIDI note number。主歌音域 `(47,61)`，副歌 `(47,65)`；小调整体下移 3。
- **输出格式**：`[midi音高, 起始64分音符, 时长, 标记]`
- **强拍判定**：音符起点能被 32（半拍）整除。
- **跳进限制**：主歌 `STRONG_CHANGE_RANGE=6`，副歌 `=9`。

## 用法

无任何第三方依赖，Python 3.8+ 直接运行：

```python
import AutoMelody
notes = AutoMelody.make(seed=7)        # 生成一段旋律(可复现)
print(notes[:5])

from midi_export import notes_to_midi, pitch_name
notes_to_midi(notes, "out.mid", bpm=100)   # 导出 MIDI
```

`make()` 参数：`zhuge_sentence_count`（主歌句数）、`fuge_sentence_count`（副歌句数）、
`chord_type`（0=大和弦 / 1=小和弦 / None=随机）、`seed`（复现种子）。

查看示例：`example_notes.txt` 是 `seed=7` 的完整输出（52 音，音域 MIDI 47–62，跨度 1080 个 64 分音符）；
`demo_muta.mid` 是对应的标准 MIDI 文件，可直接拖进 DAW 试听。

## 相对原版的修正

反编译必然引入噪声。以下 4 处已按**字节码真相**修正（见各文件注释）：

1. `AutoMelody.initAM` 中 `weak_note_num_list = [_[1] for x in ...]` → 改为 `[0]*n`。
   原字节码是 `for x in range(n): append(0)`，反编译器把循环变量 `x` 误成下标对象。
2. `MelodyMaker._doStrong` 中 `(len(list)==0 or len(list)>0) and list[0]-R < midi` → 改为
   `len(list)==0 or (list[0]-R < midi < list[0]+R)`。反编译器把 `or` 短路与 `and` 的优先级搞错，
   会导致空列表时 `list[0]` 越界。
3. `RhythmMaker.__sortNoteIndex`：原版用 `_[1]`/`_[2]` 取对象下标（笔误），
   已按其意图改为按对象 `len_64note` 排序。
4. `CHORD.py` 的模块级数字常量（`KEY_LIST`/`SCALE_LIST`/`MAJOR_INDEX_LIST` 等）反编译输出有误（0 被显示为 10），
   已直接从字节码常量池重取。

## 测试状态

- 节奏生成：300/300 组用例通过（与原版字节码结构一致）。
- 旋律生成：200/200 组用例通过。
- 完整流程（主歌 4 句 + 副歌 4 句）连续 500 次无异常，输出音域与设计一致。

## 版权与声明

- 原始软件 Muta / ai-muta.com 的著作权归其原作者所有。本目录是**逆向研究与学习产物**，
  **不包含**原程序、音频资源（`bnk/voice/nsp`）或 `mcore.dll` 歌声合成引擎。
- 本移植代码由 **mzhzyx** 还原与整理：
  - Copyright © 2026 mzhzyx
  - QQ: 2807043960 · Email: zyx7263@qq.com · GitHub: https://github.com/mzhzyx
- 仅供研究学习，请勿用于商业用途；若要再分发，请保留原始软件授权信息。
