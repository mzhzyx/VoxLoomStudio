# VoxLoom Studio 韵织 0.2.2

开源歌声合成工作室。目标是对齐 Synthesizer V / VOCALOID 的完整功能集；0.2.2 提供 SV 风格深色棱角界面、多轨编辑器、`.vlp` 工程、Voxell 声元制库、MIDI / 音频导入导出、`.svp` / `.vpr` 近似识别与参考导出、带勾选的 SUPERPACK 安装器、**多段可调录制 MIDI 工具链**、**跨平台支持（Windows / macOS）**、**角色背景图（可调透明度）**、**AI 引擎**与 **StudioBridge VST3 桥接插件**。详见 `docs/VoxLoom_0.2.2_完全教程.docx`。

> 边界说清楚：SV / VOCALOID 专有引擎、AI 声库编译、`.svp` / `.vpr` 二进制级兼容不是开源项目能交付的东西。这里实现同类工作流和可扩展接口，不冒充兼容。任何付费/角色声库的采样不能在未经授权时下载、转换或随安装包分发。

---

## 快速开始

### 安装器

双击 `VoxLoomSETUP_SUPERPACK_Ver0.2.2.exe`（Windows）。安装器**全程纯图形界面**（无 cmd 黑框），勾选：

- **安装 VoxLoom Studio 韵织合成软件**（必需）
- **同时安装随包声库**（可选，默认勾选）

勾选声库后安装器会把载荷内所有 `.vlsound` **解压安装**（不是只复制文件），写入 Windows 声库注册表与 `registry.json`，装完软件里直接可用。载荷默认含 VoxLoom Demo（程序合成）以及由你自己的渲染音频切分出的声库。想加自己的声库：`python tools/pack_installer.py --from-dir voicebanks`，再运行 `python build.py` 重新打包。

安装目录可自定义，**默认 `C:\Program Files\VoxLoom`**。需要管理员权限时会提示。安装器会创建桌面 / 开始菜单快捷方式（名为 `VoxLoom`），并写入 Windows 注册表（HKCU\Software\VoxLoom + 卸载项）。

### 源码运行

```bat
python -m pip install -r requirements.txt
python main.py
```

自检：

```bat
python main.py --selftest
```

---

## 从零做一套声库（0.1.6 工具链）

这是给你自己拿 SV / VOCALOID 渲染基础音用的完整流程。本轮**不打包 exe 主程序**，工具链先把音频准备好。

### 1. 生成多段录制 MIDI

```bat
python tools/make_recording.py --name "洛天依"
```

产出三个文件到 `recordings/`（可 `--out` 改）：

- `<声名>_recording.mid` —— 带音素的 MIDI，多段、段间留静音
- `<声名>_recording_sidecar.json` —— Voxell 切分时间轴
- `<声名>_config.json` —— **可编辑的多段配置**

配置用 JSON 描述每一段，每段独立调：音素表、音高范围、张力档、单音时长、音间隔、段间隔、`cross_product`（音素×音高×张力全网格）。内置 `jp_cv46`（日语 46 音素）、`vowels`（a/e/i/o/u/n）、`zh_pinyin`（汉语拼音）三套音素表。改完配置重新生成：

```bat
python tools/make_recording.py --config "recordings\洛天依_config.json"
```

仓库里已附一套生成好的示例：`recordings/VoxLoom Voice_recording.mid`（3 段 / 268 音素 / 音高 48-77 / 3.6 分钟）。

### 2. 用合成软件渲染

把 MIDI 导入 Synthesizer V / VOCALOID / UTAU，用你合法持有的源声库渲染成**一条长 WAV**。音素写在 MIDI 歌词里，音符间留了静音便于精确切分。

### 3. 切分成 .vlsound

```bat
python tools/build_bank.py --audio "渲染.wav" --sidecar "recordings\洛天依_recording_sidecar.json" --name "洛天依" --offset 0.12
```

`--offset` 是前置静音修正秒数（波形对不齐时微调）。产出 `<声名>.vlsound`。

### 4. 打包成单文件 exe 声库安装器

```bat
python tools/make_vb_installer.py "洛天依.vlsound"
```

生成一个独立的 `<声名>_声库安装器.exe`：内嵌 `.vlsound`，双击后纯 UI 选安装目录（默认 `C:\Program Files\VoxLoom\Voicebanks\<声名>`）→ 解压 → 写 Windows 注册表（HKCU\Software\VoxLoom\Voicebanks）。类似 VOCALOID 声库安装器，全程无 cmd 黑框。

> 商业角色声库（洛天依 / 言和 / 乐正绫 / Hatsune Miku / Teto 等）受版权与授权条款约束，本仓库不包含其采样。上面只是用法示例，请确认你对源音频拥有使用权。

---

## 0.2.2 改动
- **新增 macOS 版本**：主程序、声库安装器、SUPERPACK 安装器与 VST3 插件全部支持 macOS。当前 CI 产物为 **x86_64** 版本：在 Intel Mac 上原生运行，在 Apple Silicon（M 系列）上经 Rosetta 2 原生运行。安装位置遵循 macOS 规范（`~/Library/Application Support/VoxLoom`、`~/Library/Audio/Plug-Ins/VST3`）。
- **跨平台适配层** `core/platform_compat.py`：统一路径、字体族、打开文件/目录、音频后端标签，Windows 与 macOS 行为各自最优。
  - Windows 界面字体：Microsoft YaHei；macOS：PingFang SC；其他：Noto Sans CJK SC。
  - macOS 不再写 Windows 注册表，声库注册改走 `registry.json`。
  - 设置页「音频系统 / 输出设备」按平台给选项（Windows Audio / CoreAudio / PulseAudio），不再写死声卡名。
- **跨平台音频播放层** `core/audio_playback.py`：修复 mac 上播放全哑的严重问题。
  - Windows 沿用 `winsound`；macOS 走系统自带 `afplay`；Linux 依次尝试 `paplay / aplay / ffplay`。
  - 试听音、主播放、暂停、停止全部改走该层，任何平台都不再依赖 `winsound`。
- **图标链路**：macOS 只认 `.icns`，新增 `assets/app.icns`（由 `assets/make_icns.py` 从 `app.png` 生成多分辨率），`build_macos.py` 自动生成/复用。
- **StudioBridge VST3** socket 改为跨平台（Windows Winsock / macOS BSD socket），可在 macOS 上编译；`moduleinfo.json` 由构建脚本确定性重建，跨平台元数据一致。
- **mac 安装器** `installer/mac_installer.py`：图形界面，主程序复制到 `/Applications`（无权限则 `~/Applications`），声库解压到 `~/Library/Application Support/VoxLoom/Voicebanks`，VST3 安装到 `~/Library/Audio/Plug-Ins/VST3`。
- **GitHub Actions**：新增 `build-macos.yml`。注意：GitHub 托管的 arm64（Apple Silicon）macOS runner 目前经常因容量限制排队后被取消，因此构建任务跑在 `macos-15-intel` 上，产出 x86_64 版 macOS 安装包（Apple Silicon 需 Rosetta 2），构建完成后自动附加到 Release。VST3 插件本身仍构建为 arm64+x86_64 通用二进制。
- **系统语言检测**：macOS 读取 `AppleLanguages`，不再只靠 `locale` 兜底。

## 0.2.1 改动
- VST Bridge 分类改为 Instrument + Synth（IS_SYNTH TRUE），修复 FL Studio 识别成 Sampler 通道的问题。
- 侧栏设置/Voxell 移到顶部；默认打开的音轨面板默认高亮，切换面板同步更新。
- GrooveLoom Studio 正在适配 VoxLoom。

## 0.2.0 改动
- 安装器自动检测多宿主 VST 目录、显示安装进度、启动时显示开机动画。
- 修复 VST Bridge 导致宿主闪退（后台线程发送，音频线程无阻塞 I/O）。
- Voxell 制库后自动安装并写注册表；新增 standard/ai 声库类型。
- F11 全屏、默认最大化、混音列表滚轮翻页、柔和蓝配色、音轨删减号。
- 修复 Discard 后误弹恢复对话框；拼音歌词保留声母；启动页紫色重做。

## 0.1.9 改动
- 修复 FL Studio 无法识别 VST3：插件包补齐 moduleinfo.json 与 MinGW 运行库，插件管理器状态为 ok。
- 安装器可自定义 VST 安装目录，默认探测 FL Studio 的 VST3 目录；每个随包声库可单独勾选。
- 修复内置声库没有辅音：ka/sa/shi 等辅音采样优先匹配，起音淡入 6ms→1ms。
- AI 可通过本机 API 直接操作软件；AI 改工程时卷帘右上角出现「恢复到 AI 操作之前的版本」按钮。
- 工程每 60 秒自动保存；异常退出后启动弹窗询问是否恢复。
- 设置里可导入 .ttf/.otf 字体；启动页文字改为微软雅黑 UI / UI Light。

## 0.1.8 改动
- 「关于」窗口与设置 → 关于 页加入 GitHub 仓库入口，关于正文写明仓库地址。
- 每启动 3 次软件，右下角滑入带动效的「为我们点亮 STAR」提示，点击打开 GitHub 仓库；可关闭。
- 教程文档升级到 docs/VoxLoom_0.2.1_完全教程.docx 和对应的 .md。

## 0.1.7 改动

- 修复帮助菜单两个教程点击无反应；DOCX / Markdown 先复制到 `%LOCALAPPDATA%\VoxLoom\Docs`，Markdown 直接内嵌打开。
- 未选择声库时显示「选择声库」占位文字。
- 任务栏 / 窗口标题统一为 `VoxLoom`。
- 新增系统托盘：视图菜单可隐藏到托盘，双击托盘图标恢复，右键可显示 / 隐藏 / 退出。
- 首次启动自动检测系统语言，并同步启动页文字；设置中可切换「跟随系统语言」。

## 0.1.6 改动

- 新增 AI 声库引擎接口：支持用户自有 `model.json` / `.onnx` 模型，输出写回张力 / 音高曲线，无模型时自动回退本地采样引擎；不内置专有采样。
- 新增 MCP 本机控制：设置 → AI / MCP 可开关服务、改端口、设 Token、导出客户端配置；只监听 127.0.0.1，默认关闭。
- Voxell 录制 MIDI 的全套辅音引导（pa / ta / ka / la / ... / n）与「录音计划（编辑）」面板，可切换现成音素或元音+辅音拼出。
- Windows 任务栏 / 窗口标题统一为 `VoxLoomStudio`。
- 选择 / 笔 / 音高线三个工具按钮移到钢琴卷帘左上角，默认笔模式。
- 关于窗口新增「开源源码 ZIP」按钮；源码包随主程序内嵌并随 SUPERPACK 安装到目标目录。

## 0.1.5 改动
- MIDI 歌词自动检测 UTF-8 / GB18030 / CP932 / Shift-JIS / Big5 编码，修复中文乱码。
- 合成加入按音符时值比例生成的音高过渡；相邻音符取消各自淡出，消除卡顿凹陷。
- Voxell 切分保留 60ms 起音前导、降低静音阈值，辅音不再被裁掉；录制 MIDI 增加短辅音引导音（pa/ta/ka…）和独立短辅音段。
- 曲速标尺单击定位播放进度，双击仍改曲速。
- 界面语言新增日语，设置里切换即时生效、无需重启；复选框补回可见边框；总增益改为横向滑钮。

## 0.1.4 改动
- 顶部音符属性栏右侧新增曲速 / 拍号 / 调号（如 `120 BPM 4/4 E-Major`），可直接修改并随 `.vlp` 工程保存。
- 修复长音重复起音：超过录制单音时长的音符不再反复播放整段采样，改为只循环稳态元音尾部。
- 侧栏动作项（打开文件、Voxell、声库管理等）点击后不再保持高亮；视图切换项保留选中状态。
- 修复混音列表 M/S 按钮因全局 padding 导致文字被挤掉、显示异常的问题。
- 中文歌词（啦 / 啊 / 我 / 你好）转拼音主元音后匹配采样；钢琴卷帘与混音列表点击可定位播放进度；两者都带上下 / 左右滚动；关闭未保存工程时提示保存。

## 0.1.3 改动
- 深色棱角界面：默认深蓝主题，所有控件零圆角；工具栏只留播放 / 暂停 / 停止，其余功能收进菜单。
- 混音 / 播放列表仿 SV 轨道头 + 波形，移到钢琴卷帘上方；侧栏图标加大；歌词行删除，改右键菜单默认歌词。
- 音高曲线面板默认关闭，选择工具为默认。
- 修复：音轨面板刷新累积 stretch 导致下跑；选声库后无法播放；设置点击无反应（PySide6 6.10 itemAt 签名变更）；声库管理重复列表。
- AI 引擎：本地采样拼接 + 可选 API 辅助，失败自动回退。
- VoxLoom VST Bridge：`StudioBridge/` 下 VST3 插件（JUCE，全英文），已编译为 `VoxLoom VST Bridge.vst3`，在 SUPERPACK 中可勾选安装到 `VoxLoom/VST3/`，通过 127.0.0.1:17321 把 DAW 音符与旋钮桥接到软件。
- `tools/scan_sv_banks.py`：扫描本机 SV 声库元数据（不读取 .nofs 采样），生成 `sv_banks_index.json` 随 SUPERPACK 分发。
- 教程：`docs/VoxLoom_0.2.1_完全教程.docx`（含 5 张真实界面截图）。

## 0.1.0 功能

### 主界面

- **文件**：新建、打开（直接识别 `.vlp/.vl1/.svp/.vpr/.mid/.wav`）、最近打开、保存、保存为 SVProject / VOCALOIDProject、导入 midi、导入音频、作为音轨导入 midi、导出 WAV / MIDI。
- **编辑**：撤销、重做、全选、反向选择、复制、粘贴、剪切、删除。
- **视图**：对齐网格（1/1 到 1/16 四分音符、三连音）、钢琴卷帘、侧面板开关（歌声面板、音符属性、音高曲线、歌词、渲染、设置）、浅蓝配色。左侧竖排图标栏带Tooltip：工程、音轨、卷帘、曲线、声库、Voxell、自动处理、MIDI、设置。
- **修改**：歌词编辑与左右移动、重置音量/时间、简化参数、量化、移除无声间隔、移调和八度、音符组入口。
- **项目 / 脚本 / 自动处理**：自动音高调校、随机种子、修饰音符、打开脚本文件夹、本地规则调教或调用用户自有 AI 接口。
- **MIDI**：MIDI 录制（Windows 系统 MIDI API，无设备时明确提示）、管理设备、延迟与通道设置。

### 音轨面板

每条音轨独立设置：**声库下拉框**、音量、左右声道（声像）、混响、M/S。声库从右侧面板移到了音轨上，按轨绑定，不再有全局声库列表。双击曲速标尺可添加多个曲速点。

### 钢琴卷帘

- 工具切换：**选择**（箭头）/ **笔**（写音符）/ **音高线调教**。
- 点击左侧钢琴或写音符会有短促钢琴试听音。
- 音符吸附节奏可在视图菜单设置；三连音可在修改菜单开启。
- 音高线直接搭在音符上：选择「音高线调教」工具后在音符内拖动即可加锚点。
- 卷帘可单独窗口打开；参数曲线移到卷帘下方；整体行高和字号压缩，不再占满屏幕。
- **右键菜单按模式区分**：
  - **鼠标 / 选择模式**：SV 风格完整菜单——分割 / 合并音符、填入歌词、歌词左右移、重置（音量、时间与音素）、生成新采样、裁剪保留生效采样、重新计算音高、复制 / 剪切 / 粘贴 / 删除、选择音符对应参数、建立 / 解散 / 分离音符组。
  - **笔模式**：右键弹出「基本调校」旋钮面板——颤音深度、颤音速度、滑音、软起音、音量、整体移调、力度。拨旋钮即可完成常用调教，无需手绘音高线。
- **角色背景图**：视图 → 钢琴卷帘 → 「选择 / 导入角色背景图…」。软件自动扫描 `~/Documents/Dreamtonics/Synthesizer V Studio/databases/*/background.png`，列出本机已装角色壁纸供勾选；也可导入自定义图片。图片显示在**钢琴卷帘右侧**，底部滑块调透明度（0–100%），面板右键可更换或隐藏。**只读取本机已有图片，不打包、不写进工程。**

### 设置与关于

设置分为通用、音频、编辑器、渲染、键盘、关于。可设置浅蓝 / 深蓝 / 薄荷绿主题和强调色，采样率、缓冲、MIDI 设备、吸附、默认歌词、延迟等。

关于页固定文本：

```text
VoxLoom Studio 韵织歌声合成软件
版权所有© mzhzyx  QQ：2807043960  邮箱：zyx7263@qq.com  GitHub：mzhzyx
```

启动动画本地绘制，含 `Initializing modules (VUS) ...` 进度提示和版权信息；0.1.1 缩小为 480×270。

### AI 调教（DeepSeek）

自动处理接 **DeepSeek**（OpenAI 兼容接口）。软件不内置任何密钥：首次点「调用我的 AI 接口」会提醒用户到 `platform.deepseek.com` 注册账户、创建 API Key。在 设置 → 渲染 → 自动处理 API 点「使用 DeepSeek」自动填入接口地址和模型，粘贴 API Key 即可。也可填其它 OpenAI 兼容接口；只填 Key 不填地址时默认按 DeepSeek 处理。未配置时用本地规则调教（平滑、颤音、音阶校正、随机自然度），不联网。

---

## Voxell 声元：裁剪音频直接制库

旧名 VUS，0.1.0 起界面统称 **Voxell 声元**。作者栏、语言栏已删除，语言默认 `multi`。

1. 在 Voxell 里生成录制 MIDI（`*_recording.mid`）和清单（`*_recording_sidecar.json`）。
2. 把 MIDI 导入你有权使用的源声库渲染成一条长 WAV。
3. 打开左侧 Voxell 图标，填声元名称，选 MIDI、清单、渲染音频、输出目录。
4. 波形窗口只标前 6 个音符的红线；拖动偏移让红线对上声音起点。
5. 预览切分，生成 `.vlsound`，可选生成后直接安装。

输出：`你的声元.vlsound` + `Install_Voicebank.exe`。两个文件放一起分发。

---

## 导入 / 导出与外部工程识别

导入对话框现在有独立的「…」按钮打开资源管理器。文件类型可自动识别，并显示格式、BPM、轨道数、音符数预览。

| 格式 | 导入 | 导出 |
| --- | --- | --- |
| `.mid` / `.midi` | 歌词（音素）、音高、时值、速度变化 | 标准 MIDI（带歌词） |
| `.svp` | 音符、歌词、音高、时间、音符组偏移 | `文件 → 保存为 SVProject…`，参考 JSON |
| `.vpr` / `.vprx` | `part.pos + note.pos`、歌词、音高；音频轨只识别 | `文件 → 保存为 VOCALOIDProject…`，ZIP+JSON |
| 音频 | WAV / FLAC / OGG / MP3 作为音轨片段，随 `.vlp` 内嵌 | WAV 混音（歌声 + 音频片段） |
| `.vlp` / `.vl1` | 直接打开 | `.vlp` |

**边界**：`.svp` / `.vpr` 没有官方公开规范，社区逆向结构随版本变化。导入是**只读近似**：不写回原工程，不还原 AI 声库绑定、声线参数和效果器。导出是**参考工程**，不保证原软件完整打开。识别失败明确报错，不编数据。

---

## 文件格式

### `.vlp` 工程

0.1.0 主工程格式。ZIP 容器，内含 `project.json`；兼容读取 `.vl1`。

```json
{
  "format": "vlp",
  "version": 2,
  "name": "我的工程",
  "tempo": 120,
  "time_signature": [4, 4],
  "tempo_map": [[0, 120], [2.0, 140]],
  "snap_division": 4,
  "triplet": false,
  "voicebank": {"name": "VoxLoom Demo"},
  "tracks": [
    {
      "name": "Vocal 1",
      "voicebank": "VoxLoom Demo",
      "volume": 0.8,
      "pan": -0.25,
      "reverb": 0.3,
      "mute": false,
      "solo": false,
      "notes": [{
        "lyric": "a", "pitch": 60, "start": 0.0, "duration": 0.5,
        "pitch_points": [[0.0, 0.0], [0.2, 0.4], [0.5, 0.0]]
      }],
      "curves": {"volume": [[0, 1]], "pitchbend": [[0, 0]], "tension": [[0, 0.5]]}
    }
  ],
  "audio_clips": []
}
```

时间单位为秒。`tempo_map` 支持多曲速点，`pitch_points` 是音符相对时间的音高线。

### `.vlsound` 声库

```text
manifest.json      元数据 + 采样索引
samples/*.wav      采样
cover.png          可选封面
license.txt        可选授权
```

安装位置：`%LOCALAPPDATA%\VoxLoom\Voicebanks\<声库名>`，注册表 `registry.json`。

---

## 自动处理 / AI 接口

默认走本地规则：按 prompt 关键词处理平滑、颤音、大调/小调/五声音阶校正、随机自然度。不联网。

可选调用你自己的 OpenAI 兼容 `/chat/completions`：在 `设置 → 渲染` 填写 API 地址、模型、API Key。未配置时点击 AI 按钮会明确报错，不会伪造结果。项目不内置任何第三方免费密钥。

AI 声库引擎：当前引擎仍是采样拼接 v1 + 音高线 + 曲线 + 声像混响。`render_project` 是可替换入口，后续可接共振峰 / AI 推理引擎。

---

## 关于商业 / 角色声库

用户请求接入以下声库，但它们是受版权和授权条款约束的商业角色声音，项目不能自行抓取、合成或分发：

- 洛天依 / 洛天依 AI
- 言和 / 言和 AI
- 乐正绫 / 乐正绫 AI
- Hatsune Miku / Hatsune Miku AI
- Teto / Teto AI

**需要你本人用你已有的 SV / VOCALOID 渲染基础音音频**，再交给 Voxell 声元制库。Demo 声库仅为安全合成示例。

---

## 开源构建

```bat
python assets/make_icon.py
python build.py
```

产物：

| 文件 | 用途 |
| --- | --- |
| `VoxLoom_v0.2.2.exe` | 主程序，独立运行（Windows） |
| `Install_Voicebank.exe` | 声库安装器（Windows） |
| `VoxLoomSETUP_SUPERPACK_Ver0.2.2.exe` | 带 UI 勾选的软件安装器，可一次性解压安装随包全部声库与 VoxLoom VST Bridge 插件（Windows） |
| `VoxLoom_v0.2.2_macOS_x86_64.dmg` | macOS 主程序（x86_64；Intel 原生，Apple Silicon 经 Rosetta 2，含拖拽安装） |
| `Install_Voicebank_macOS_v0.2.2_x86_64.dmg` | macOS 声库安装器（x86_64） |
| `VoxLoomSETUP_SUPERPACK_Ver0.2.2_macOS_x86_64.dmg` | macOS SUPERPACK 安装器（含随包声库与 VST3 载荷） |
| `VoxLoom_VST_Bridge_macOS.vst3.zip` | macOS VST3 桥接插件（放到 `~/Library/Audio/Plug-Ins/VST3`） |
| `installer/payload/VoxLoom_Demo.vlsound` | 程序合成示例声库 |
| `voicebanks/*.vlsound` | 由你自己的渲染音频切分出的声库，构建时内嵌进 SUPERPACK |

注意：`build.py` 不使用 PyInstaller `--clean`（该参数会触发全局缓存批量删除确认门）。

### macOS 构建

macOS 安装包必须在 macOS 上构建（PyInstaller 不支持交叉编译）。有两种方式：

**A. 本地构建（需要一台 Mac）**

```bash
python -m pip install -r requirements.txt
python build_macos.py --app          # 主程序 VoxLoom.app
python build_macos.py --voicebank    # 声库安装器 .app
python build_macos.py --superpack    # SUPERPACK .dmg（含声库与 VST3）
python build_macos.py --dmg          # 主程序 .app -> .dmg
python build_macos.py --all          # 一次性产出 app + 声库安装器 + 三个 dmg + vst3 zip
```

> 图标：macOS 只认 `.icns`。仓库内已有 `assets/app.icns`；若缺失，
> `build_macos.py` 会用 Pillow 从 `assets/app.png` 现场生成（多分辨率）。
> 架构：GitHub 托管的 arm64 macOS runner 目前不稳定（排队后被取消），故使用 `macos-15-intel`，
> 产物为 x86_64。Apple Silicon 上用 Rosetta 2 运行即可；如需原生 arm64 包，可在具备 arm64 容量时改回 `macos-15`。
> 声库：`build_macos.py` 从 `voicebanks/*.vlsound` 读声库。CI 环境里声库体积大（约 87 MB）
> 不放进仓库，工作流会从 Release 下载声库包并解压；取不到时 SUPERPACK 不含声库，主程序仍可用。

**B. GitHub Actions 云构建（推荐，无需 Mac）**

推送 `v0.2.*` 标签后，`.github/workflows/build-macos.yml` 自动在 `macos-15-intel` 云机：
构建 VST3 通用二进制 → 主程序 `.app` → 声库安装器 → SUPERPACK `.dmg`，并上传到 Release。

> 未配置 Apple Developer ID 时使用 ad-hoc 签名，用户首次打开需右键 `VoxLoom.app` → 打开。
> 如需去除该提示，在仓库 Secrets 配置签名证书与公证凭据（工作流已预留位置）。

---

## 项目结构

```text
core/
  project.py       .vlp 工程模型、曲速、音轨参数、音高线
  voicebank.py     .vlsound 格式、安装、检索
  synthesis.py     采样合成、声像、混响、WAV 导出
  midi_io.py       MIDI 读写
  midi_record.py   Windows MIDI 实时录制
  foreign.py       .svp / .vpr 识别、导入、参考导出
  voxell.py        Voxell 声元接口（兼容 core.vus）
  autotune.py      本地规则 + 可选 AI 接口
  config.py        主题与设置
  sound.py         钢琴试听音
gui/
  mainwindow.py    主窗口、完整菜单
  panels.py        左侧栏、音轨面板、曲速标尺
  pianoroll.py     卷帘、音高线、曲线
  settings_dialog.py / auto_dialog.py / splash.py / import_dialog.py / vus_dialog.py
installer/          软件安装器、声库安装器
tests/              自检、界面预览
```

许可证：MIT。只使用你有权使用的采样制作声库。

## English Introduction

VoxLoom Studio is an open-source singing voice synthesis workstation.
It provides a multi-track editor, a piano roll with pitch curves, a mixer,
MIDI and audio import/export, and the .vlp project format. Voicebanks use the
open .vlsound container, which can be built from audio you are licensed to use.

The Voxell workflow generates a recording MIDI, renders it with a synthesizer
you are authorized to use, aligns the long WAV, and slices it into samples.
VoxLoom does not download, decrypt, convert, or distribute proprietary voicebank
samples. SVP and VPR support is a community-style approximation, not official
compatibility.

Version 0.2.2 adds macOS support (main app, voicebank installer, SUPERPACK
installer and VST3 plugin; current build is x86_64 — native on Intel, Rosetta 2
on Apple Silicon) together with a cross-platform layer for paths, fonts, audio
playback and the VST3 socket. Earlier releases added a pluggable AI voice-engine
interface, a local MCP control bridge, consonant primer recording, system-tray
hiding, and automatic system-language detection on first launch. The AI engine
accepts user-provided models and falls back to the local sample engine when no
model is present.

VoxLoom is licensed under MIT. Use only samples you have the right to use.

