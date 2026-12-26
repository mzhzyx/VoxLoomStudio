# VoxLoom Studio 韵织 0.2.2 完全教程

> 包含 VoxLoom 编辑器与 Voxell 声元制库两部分，全部配图取自本机实际界面。

---

## 第一部分：安装与启动

### 1.1 安装

双击 `VoxLoomSETUP_SUPERPACK_Ver0.2.3.exe`。安装器全程纯图形界面，没有 cmd 黑框。

勾选内容：
- **安装 VoxLoom Studio 韵织合成软件**（必需）
- **同时安装随包声库**（可选，默认勾选）

安装器会把载荷内所有 `.vlsound` 解压安装并写注册表，装完软件里直接可用。安装目录默认 `C:\Program Files\VoxLoom`，可自定义。写注册表在 HKCU，普通权限即可。

### 1.2 主界面总览

![主界面](01_主界面.png)

界面从上到下：
1. **菜单栏**：文件 / 编辑 / 视图 / 修改 / 项目 / 脚本 / MIDI / 自动处理 / 帮助
2. **工具栏**：只有播放 ▶、暂停 ⏸、停止 ■ 三个按钮，其余功能都在菜单里
3. **混音 / 播放列表**：SV 风格轨道头 + 波形，与钢琴卷帘上下布局
4. **曲速标尺**：双击添加曲速点
5. **钢琴卷帘**：左侧钢琴键，右侧音符编辑区；右侧可挂角色背景图
6. **属性行**：音高 / 起始 / 时长；歌词改由右键菜单操作
7. **音高曲线面板**：默认关闭，在 视图 → 侧面板 里开启

左侧竖排图标栏：工程 / 音轨 / 混音 / 钢琴卷帘 / 参数曲线 / 声库 / Voxell / 自动处理 / MIDI / 设置。

---

## 第二部分：VoxLoom 编辑器使用

### 2.1 新建工程与导入

- 文件 → 新建（Ctrl+N）
- 文件 → 导入 midi…（Ctrl+I）
- 文件 → 识别导入 SVP / VPR…（只读近似导入，不保证原工程完整打开）

SVP / VPR 是社区逆向格式。导入后歌词、音符位置、音高可用；AI 声库绑定、效果器链无法还原。

### 2.2 音轨与声库

在左侧音轨面板为每条音轨选择声库。选择后状态栏会显示「已加载声库：名称（采样数）」。只有加载了声库才能播放和导出。

每条音轨可独立设置：音量、声像、混响、M/S。

### 2.3 三种工具

- **选择**（默认）：点选音符；右键出完整 SV 风格菜单
- **笔**：点按写音符；右键出基本调校旋钮面板
- **音高线**：在音符内拖动加锚点

![基本调校旋钮](05_基本调校旋钮.png)

旋钮面板可直接拨：颤音深度、颤音速度、滑音、软起音、音量、整体移调、力度。不用手绘音高线。

### 2.4 右键菜单（选择模式）

分割 / 合并音符、填入歌词、歌词左右移、默认歌词、重置音量、重置时间和音素、生成新采样、裁剪保留生效采样、重新计算音高、复制 / 剪切 / 粘贴 / 删除、建立 / 解散 / 分离音符组、设为三连音、删除音符、编辑歌词。

歌词不再放在顶部属性行，全部右键操作。默认歌词在 **修改 → 音符 → 默认歌词…** 里改。

### 2.5 角色背景图

![角色背景图](03_角色背景图.png)

入口：视图 → 钢琴卷帘 → 选择 / 导入角色背景图…

软件自动扫描 `~/Documents/Dreamtonics/Synthesizer V Studio/databases/*/background.png`，本机实测识别 49 张。勾选后图片显示在钢琴卷帘右侧，底部滑块调透明度（0–100%），面板右键可更换或隐藏。也支持导入自定义图片。

**只读取本机已有图片，不打包进软件，不写进工程。**

### 2.6 播放与暂停

工具栏只有三个按钮：播放、暂停、停止。暂停后再点播放从暂停位置继续。

### 2.7 设置

![设置](04_设置.png)

设置里有：主题、强调色、采样率（41000–192000）、缓冲、MIDI 设备、吸附、默认歌词、AI 引擎、StudioBridge 服务、DeepSeek API 等。

DeepSeek：到 platform.deepseek.com 注册账户 → 创建 API Key → 设置 → 渲染 → 使用 DeepSeek → 粘贴 Key。软件不内置任何密钥。

### 2.8 AI 引擎

设置 → 渲染 → 渲染引擎：
- **本地采样拼接**：默认，真实出声引擎
- **AI 辅助（需 API）**：渲染前用 OpenAI 兼容接口优化参数，失败自动回退本地引擎

这里不是自研 AI 声库引擎，也不会把专有声库变成 AI 模型。

### 2.9 StudioBridge VST3

`StudioBridge/` 目录提供 VST3 插件源码（JUCE 框架）。编译后加载到 DAW，把 MIDI 音符和旋钮参数桥接到本机 VoxLoom（127.0.0.1:17321）。插件和文档全英文，不读取任何专有声库格式。

### 2.10 导出

文件 → 导出 WAV…。采样率取设置里的值，引擎状态会写进日志。

---

## 第三部分：Voxell 声元制库

### 3.1 工作流总览

```
生成录制 MIDI → 用合成软件渲染成长 WAV → Voxell 切分 → .vlsound 声库
```

### 3.2 打开 Voxell

![Voxell 声元](02_Voxell声元.png)

从帮助 → Voxell 声元制库，或左侧图标栏的剪刀图标打开。

### 3.3 准备录制 MIDI

用工具生成多段录制 MIDI：

```bat
python tools/make_recording.py
python tools/build_bank.py --audio 渲染好的.wav --sidecar recordings\..._sidecar.json --name 声库名
```

默认配置：3 段（基础 CV 单音高 / 元音全音高 48–77 / 元音张力梯度），268 个音素，约 3 分 34 秒，120 BPM。

MIDI 歌词里写的是音素，sidecar 记录每个音素的 start/end/pitch/tension/alias。

### 3.4 渲染

把 MIDI 导入你有权使用的合成软件（Synthesizer V / VOCALOID / UTAU），渲染成**一条长 WAV**。音素间留了静音，便于精确切分。

### 3.5 切分制库

在 Voxell 里选择渲染好的长 WAV 和对应的 sidecar，点开始切分。软件按波形对齐、去静音，切成 268 个采样，打包成 `.vlsound`。

### 3.6 安装声库

三种方式：
1. 在 Voxell 里直接安装
2. 双击 `Install_Voicebank.exe` 声库安装器
3. 把 `.vlsound` 放进 `installer/payload/`，重新运行 `python build.py`，SUPERPACK 会把它内嵌，安装软件时一次性装好

声库安装位置：`%LOCALAPPDATA%\VoxLoom\Voicebanks\<声库名>`，同时写 Windows 注册表。

### 3.7 批量扫描 SV 声库元数据

```bat
python tools/scan_sv_banks.py
```

扫描本机 SV databases 目录，生成 `voicebanks/sv_banks_index.json`，记录声库名、背景图、license 路径、采样文件数。

**注意**：`.nofs` 是专有加密格式，本工具只记录元数据，不读取、不解密、不提取采样。要在 VoxLoom 里使用这些声音，请用 SV 渲染 Voxell 录制 MIDI 后切分制库。

---

## 第四部分：常见问题

**Q：点击播放提示「没有声库」？**
A：先在左侧音轨面板为当前音轨选择已安装的声库，状态栏会显示加载成功。

**Q：音轨面板越用越往下跑？**
A：0.1.3 已修复刷新时累积 stretch 的 bug。

**Q：设置按钮点了没反应？**
A：0.1.3 已修复 PySide6 6.10 下 QFormLayout.itemAt 签名变更导致的异常。

**Q：声库管理里同一个声库重复很多次？**
A：0.1.3 已修复去重逻辑，统一用解析后的完整路径做唯一键。

**Q：SV / VOCALOID 声库能直接导入吗？**
A：不能。专有格式受授权条款约束，本软件不读取、不转换、不分发。用你自己的渲染音频走 Voxell 流程制库。

**Q：工具栏怎么只剩三个按钮？**
A：0.1.3 按要求把其余功能全部收进菜单栏。新建 / 打开 / 保存 / 导入 / 导出在文件菜单；设置在编辑菜单；Voxell 在帮助菜单；自动处理在自动处理菜单。

---

## 附录：文件格式

- `.vlp`：工程文件，ZIP 容器，内含 `project.json`
- `.vlsound`：声库文件，ZIP 容器，内含 `manifest.json` + `samples/*.wav`
- `.mid`：录制 MIDI，音素写在歌词里
- `*_sidecar.json`：音素时间 / 音高 / 张力 / 别名清单
- `sv_banks_index.json`：本机 SV 声库元数据索引（不含采样）

许可证：MIT。只使用你有权使用的采样制作声库。


---

## 0.1.3 新特性

### 界面与图标
- 整套软件默认使用深色主题；侧栏图标统一为 Lucide 线性图标并放大。
- 播放 / 暂停 / 停止换成同一套图标；钢琴卷帘网格改为黑灰搭配，减少刺眼感。
- 音轨面板的「音量 / 声像 / 混响」改为竖向排列，音轨编号以「音轨 N」大字显示。
- 混音 / 播放列表现在可以点击，点击后下方钢琴卷帘自动切换到对应音轨。

### 合成与稳定性
- 修复「选了声库却没有声音」的问题：歌词现在支持 la→a 这类辅音+元音回退匹配。
- 播放改为后台线程渲染，长工程不再卡死界面；合成结果为空时会明确提示。
- 修复关闭窗口时 StudioBridge 服务没有停止的问题。

### 关于与帮助
- 关于窗口加入 BILIBILI 主页按钮与免责声明标签页。
- 教程文档已移入「帮助」菜单，可直接打开 DOCX 或 Markdown 版。

### StudioBridge VST3
- StudioBridge 源码位于 `StudioBridge/`，按其中 README 的 cmake 命令编译后得到
  `StudioBridge.vst3`。插件通过 `127.0.0.1:17321` 与 VoxLoom 桥接 MIDI 与旋钮参数。


### 安装 VoxLoom VST Bridge（VST3 插件）
运行 `VoxLoomSETUP_SUPERPACK_Ver0.2.3.exe`，在安装内容里保持
「安装 VoxLoom VST Bridge（VST3 插件，供 DAW 桥接）」勾选。安装器会把插件放到：

```
C://Program Files\VoxLoom\VST3\VoxLoom VST Bridge.vst3
```

如果你的 DAW 没有自动扫描该目录，手动把这个 `VST3` 文件夹加入 VST3 扫描路径。
插件本身不发声，只把 DAW 里的 MIDI 音符和 Pitch Shift / Tension / Volume 三个旋钮
通过 `127.0.0.1:17321` 推给 VoxLoom。使用前确认 VoxLoom「设置 → 常规」里
StudioBridge 服务已开启（默认开启）。


---

## 0.1.4 新特性

### 顶部栏：曲速 / 拍号 / 调号
音符属性栏（音高 / 起始 / 时长）右侧新增三个可直接修改的字段：
`120 BPM`、`4/4`、`E-Major`。修改后随 `.vlp` 工程一起保存；曲速为 0 位置的
工程曲速，拍号支持 2/4、3/4、4/4、6/8、12/8，调号含 12 个大调与 12 个小调。

### 长音不再重复起音
旧版本在音符长于录制采样时会把整段采样从头重播，出现 `la--la--la--la` 的
连续起音。0.1.4 改为：采样只从 `offset` 正常播放一次，播完后只循环其后半段
稳态元音，避开辅音起音部分。长音保持单个 `la` 的听感。

### 侧栏动作项不再常亮
打开文件、Voxell、自动处理、声库管理、MIDI 录制、设置这些动作类按钮点击后
不再保持高亮；只有音轨面板 / 混音列表 / 钢琴卷帘 / 音高曲线这类视图切换项
保留选中状态。


### 中文歌词与播放定位
- 中文歌词（啦、啊、我、你好 等）会先转拼音再取主元音匹配采样，不再因为中文输入匹配不到采样。
- 在钢琴卷帘或混音列表内点击，可把播放进度定位到点击位置；播放中点击会从该位置继续播放。
- 钢琴卷帘上下 / 左右滚动条常驻显示；混音列表同样带上下 / 左右滚动。
- 工程有未保存修改时，关闭程序会弹出「保存 / 不保存 / 取消」提示。


---

## 0.1.6 新特性

### MIDI 编码与音高
- 导入 MIDI 时自动检测 UTF-8 / GB18030 / CP932 / Shift-JIS / Big5，中文歌词不再显示成方框。
- 合成按音符时值比例自动生成音高过渡；相邻音符取消各自淡出，消除每音之间的卡顿凹陷。

### Voxell 制库
- 切片保留 60ms 起音前导并降低静音阈值，p/t/k 等辅音不再被裁掉。
- 录制 MIDI 增加短辅音引导音（pa/ta/ka/ha/ba/ma 段），并在每个辅音音前插入短 pa，让歌手先做出爆破起音。

### 界面
- 曲速标尺单击定位播放进度，双击仍可修改曲速。
- 「设置 → 通用 → 界面语言」新增日本語，切换后立即生效，无需重启。
- 复选框补回可见边框；「设置 → 音频 → 总增益」改为横向滑钮。

---

## 0.1.6 新特性

### AI 声库引擎
- 设置 → AI / MCP → 渲染引擎新增「AI 声库引擎（模型）」。
- 用户可指定自己的 `model.json` 或 `.onnx` 模型；模型输出会写回张力 / 音高曲线，再由本地采样引擎出声。
- 未找到模型时自动回退本地采样引擎，不影响播放和导出。软件不内置、不复制任何专有声库采样。
- API 辅助现在会解析返回的张力数组并真正写回工程，失败仍回退本地渲染。

### MCP 本机控制
- 设置 → AI / MCP 可开启 MCP 服务，默认关闭，只监听 `127.0.0.1:17322`。
- 支持 `get_status`、`get_project`、`add_note`、`update_note`、`delete_note`、`set_tempo`、`set_curve`、`play`、`stop`、`save_project`。
- 可设置访问 Token，并可一键导出 / 复制 MCP 客户端配置。所有调用都排队回 GUI 线程执行。

### Voxell 全套辅音与编辑栏
- 录制 MIDI 的「00_短辅音引导」段不再只有 pa，而是覆盖 pa / ba / ma / fa / ta / da / na / la / ka / ga / ha / ja / qa / xa / zha / cha / sha / ra / za / ca / sa / ya / wa / n。
- Voxell 窗口新增「录音计划（编辑）」：可调整辅音列表、选择「现成音素」或「元音+辅音拼出」，并一键生成录制 MIDI、sidecar 和配置文件。

### 界面与任务栏
- 任务栏 / 窗口标题统一为 `VoxLoomStudio`。
- 选择 / 笔 / 音高线三个工具按钮移到钢琴卷帘左上角，默认笔模式。
- 关于窗口新增「开源源码 ZIP」按钮，可直接打开随包源码包。

---

## 0.1.7 新特性

### 教程与界面细节
- 修复「帮助 → 教程文档（DOCX）…」和「教程文档（Markdown）…」点击无反应：教程会先复制到 `%LOCALAPPDATA%\VoxLoom\Docs`，Markdown 直接在软件内打开。
- 未选择声库时，音轨面板和混音列表显示「选择声库」占位文字，不再空白。
- 任务栏 / 窗口标题统一为 `VoxLoom`。
- 新增系统托盘：视图菜单可「隐藏到托盘」，托盘图标双击恢复，右键可显示、隐藏或退出。

### 系统语言
- 首次启动自动检测 Windows 系统语言，并同步界面语言与启动页文字。
- 设置 → 通用 新增「跟随系统语言」；关闭后用户手动选择的语言会被保留。

### English Introduction
VoxLoom Studio is an open-source singing voice synthesis workstation.
It provides a multi-track editor, a piano roll with pitch curves, a mixer,
MIDI and audio import/export, and the .vlp project format. Voicebanks use the
open .vlsound container, which can be built from audio you are licensed to use.

The Voxell workflow generates a recording MIDI, renders it with a synthesizer
you are authorized to use, aligns the long WAV, and slices it into samples.
VoxLoom does not download, decrypt, convert, or distribute proprietary voicebank
samples. SVP and VPR support is a community-style approximation, not official
compatibility.

Version 0.1.7 adds a pluggable AI voice-engine interface, a local MCP control
bridge, full consonant primer recording, system-tray hiding, and automatic
system-language detection on first launch. The AI engine accepts user-provided
models and falls back to the local sample engine when no model is present.

VoxLoom is licensed under MIT. Use only samples you have the right to use.

_Word count: 155 words (under 300)._

---

## 0.1.8 新特性

### GitHub 入口
- 「关于」窗口新增 **GitHub 仓库** 按钮，点击直接打开 https://github.com/mzhzyx/VoxLoomStudio
- 设置 → 关于 页同样加入 GitHub 入口，关于正文也写明仓库地址。

### 点亮 STAR 动效
- 每启动 3 次软件，右下角滑入一条带动效的「为我们点亮 STAR」提示，
  点击即可打开 GitHub 仓库为项目点 Star；鼠标悬停暂停消失，也可手动关闭。
- 可在配置中关闭：把 settings.json 里的 star_promo_enabled 改为 false。

---

## 0.1.9 新特性

### VST 插件
- 修复 FL Studio 无法识别：VST3 包补齐 moduleinfo.json 与 MinGW 运行库，插件管理器状态显示 ok。
- 安装器可自定义 VST 安装目录，默认自动探测 FL Studio 的 VST3 插件目录（如 D://FLS26//Plugins//VST3）。

### 声库
- 修复内置声库没有辅音：ka/sa/shi 等带辅音采样优先匹配，辅音起音淡入从 6ms 降到 1ms。
- 安装器里每个随包声库都可单独勾选，不再只能全装或全不装。

### AI 操作
- AI 通过本机 API 直接操作 VoxLoom。
- AI 首次修改工程时，钢琴卷帘右上角出现「恢复到 AI 操作之前的版本」按钮，点击可一键回滚。

### 工程安全
- 工程每 60 秒自动保存一次。
- 启动时若检测到上次异常退出，弹窗询问是否恢复自动保存的版本。

### 字体与启动页
- 设置 → 通用 可导入 .ttf/.otf 字体作为界面字体。
- 启动页文字改为微软雅黑 UI 与微软雅黑 UI Light。

---

## 0.2.0 新特性

### 安装器
- VST 安装目录自动检测 FL Studio / Cubase / Nuendo / Studio One / REAPER / Ableton / Bitwig 等宿主。
- 安装过程显示步骤与进度，完成后才可关闭，不再瞬间消失。
- 启动安装器时显示开机动画。

### VST Bridge
- 修复宿主闪退：网络发送改为后台线程 + 队列，音频线程不再做阻塞 socket 操作。

### Voxell
- 制库完成后自动安装到软件并写 Windows 注册表。
- 新增声库类型 standard / ai，ai 类型导出训练配置，模型由用户自行训练。

### 界面与工程
- F11 全屏切换；启动后窗口默认最大化。
- 混音列表支持鼠标滚轮翻页 / 滑动。
- 蓝框换成与黑色更搭的柔和蓝。
- 音轨标题栏删掉减号，只保留加号。
- 用户选 Discard 后不再误弹文件恢复对话框。

### 启动页
- 紫色背景，删掉装饰线；Vox 用 YaHei UI、Loom 用 YaHei UI Light。
- 底部操作文字来回闪动，启动停留至少 5 秒。

### 歌词与声库
- 拼音 / 中文歌词保留声母，不再一律回退默认 la。
- Voxell 切分保留 120ms 起音前导，辅音不再被裁掉。

---

## 0.2.1 新特性

### VST Bridge
- 修复 FL Studio 识别：插件分类由 Instrument + MIDI Processor（IS_SYNTH FALSE）改为 Instrument + Synth（IS_SYNTH TRUE），
  不再被宿主归成 Sampler 通道。

### 界面
- 左侧工具栏把「设置」和「Voxell」移到最上方。
- 默认打开的音轨面板在侧栏默认高亮；切换面板时高亮同步更新。

### 生态
- GrooveLoom Studio 正在对 VoxLoom 做适配。

---

## 0.2.2 新特性（历史）

### macOS 支持
- 新增 macOS 版本（Apple Silicon），主程序、声库安装器、SUPERPACK 安装器、VST3 插件全部可用。
- 路径遵循 macOS 规范：配置与声库放 `~/Library/Application Support/VoxLoom`，
  VST3 放 `~/Library/Audio/Plug-Ins/VST3`，不再写 Windows 注册表。

### 跨平台适配
- 新增跨平台适配层 `core/platform_compat.py`，统一管理路径、字体、打开文件/目录。
- 界面字体按平台自动选择：Windows 用 Microsoft YaHei UI，macOS 用 PingFang SC。
- StudioBridge VST3 的网络底层改为跨平台 socket（Windows Winsock / macOS BSD socket）。

### 构建
- 新增 `build_macos.py`（macOS 本地构建）与 `.github/workflows/build-macos.yml`（GitHub Actions 云构建）。

---

## 0.2.3 新特性

### 1. Standard 引擎升级为 muta / HTS 同款参数化引擎

默认无 AI 声库引擎从「本地采样拼接」改为 **HTS / STRAIGHT 同源参数化合成**：

- 四流参数：MCP(24 维梅尔倒谱) + LF0(对数基频) + BAP(非周期) + LPF(低通谱)
- 5 ms 帧周期、48 kHz、决策树 + PDF 统计范式，与 muta `mcore.dll` 同构
- 音高搬移精确（MIDI 45–84 全部 ±2 音分）、长音任意延展（0.5–20 s 稳定）、
  支持 pitchbend / 张力 → 气声调制
- 旧配置自动迁移，三层回退（标准参数化 → 采样拼接）保证永不哑掉
- 详见 `docs/mcore_逆向报告.md`

### 2. Voxell 去掉辅音勾选项，MIDI 全面覆盖辅音

- 删除「辅音引导（primer）」选择 UI 与相关字段，辅音直接作为正式音符写进录制 MIDI。
- 新增 5 段默认模板：`00_辅音全表`（声母×韵母 121 音节）、`01_基础CV_单音高`、
  `02_元音_全音高`、`03_辅音_多音高`（23 声母覆盖 × 13 音高）、`04_元音_张力梯度`。
- 23 个声母全部覆盖、共 1191 个音符，其中约 991 个发辅音；
  清单记录 `onset` 字段，切片入库时保留起音前导。
- 保留「包含辅音段」总开关，可一键只生成 3 段纯元音计划。

### 3. Voxell 渲染训练 AI 声库（.vlai）

在 Voxell 里勾选「生成后立即训练 AI 声库（.vlai）」，直接用刚渲染的长 WAV +
录制清单训练**自有参数声库**：

- 分块 STRAIGHT 分析 + 多线程并行（12 分钟音频约 2 分钟，7 倍实时）
- 每个音素类别保存 MCP 原型谱帧（K-means 8 中心）+ BAP/LF0 统计
- 产出 `.vlai`（约 0.3 MB），在「设置 → AI/MCP」里指定即可用 AI 声库引擎直接出声
- 模型全程来自用户自己的录音，不复制任何第三方模型权重
- 音高最大偏差 4.4 音分、时长误差 0 ms、无哑音

### 4. AI 引擎性能提升

- `AIVoiceEngine` 会话按模型路径缓存（`_SESSIONS`）、特征一次性向量化、会话线程数/图优化可调
- `.vlai` 模型缓存（`_VLAI`）
- 标准引擎按音符多线程并行渲染（pyworld C 层释放 GIL，实测约 1.8x）
- 分析缓存按路径加锁 + 未压缩 `.npz` 写入 + `warm_cache` 并行预热

### 5. 附加逆向成果：SV Standard `.nofs` 容器

`core/sv_nofs.py` 只读解析 Synthesizer V 声库容器（首尾双长度标记的记录流），
实测 65 个声库 100% 精确解析、0.37 秒扫完。可识别名称/语言/音素集/版本/厂商/数据块布局。
**严格不解密或提取商业模型的专有权重**。详见 `docs/sv_nofs_逆向报告.md`。
