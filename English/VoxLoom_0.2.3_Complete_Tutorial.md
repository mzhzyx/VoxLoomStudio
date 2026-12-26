# VoxLoom Studio 0.2.3 Complete Tutorial

> Covers both the VoxLoom editor and the Voxell voicebank builder. All screenshots
> are taken from the actual application UI.

---

## Part 1: Installation and Launch

### 1.1 Installation

**Windows**: double-click `VoxLoomSETUP_SUPERPACK_Ver0.2.3.exe`. The installer is
GUI-only — no black cmd window appears.

Components to tick:

- **Install VoxLoom Studio** (required)
- **Install bundled voicebanks** (optional, ticked by default)

The installer unpacks every bundled `.vlsound` and registers it, so the banks are
ready immediately after install. The default install directory is
`C:\Program Files\VoxLoom` and is configurable. Registry writes go to HKCU, so
normal user permissions are enough.

**macOS**: open `VoxLoom_v0.2.3_macOS_x86_64.dmg` and drag `VoxLoom.app` into
Applications. The current macOS build is x86_64 — native on Intel Macs, and runs
on Apple Silicon through Rosetta 2. If the first launch reports the app as untrusted, right-click
`VoxLoom.app` → Open.

### 1.2 Main window overview

![Main window](01_主界面.png)

From top to bottom:

1. **Menu bar**: File / Edit / View / Modify / Project / Script / MIDI / Auto / Help
2. **Toolbar**: only Play ▶, Pause ⏸, Stop ■; everything else lives in the menus
3. **Mixer / playlist**: SV-style track headers plus waveforms, stacked above the piano roll
4. **Tempo ruler**: double-click to add tempo points
5. **Piano roll**: piano keys on the left, note editing area on the right; a character background image can be attached on the right
6. **Property row**: pitch / start / duration; lyrics are handled through the right-click menu
7. **Pitch curve panel**: closed by default; enable it via View → Side panels

The vertical icon strip on the left: Project / Tracks / Mixer / Piano roll /
Curves / Voicebanks / Voxell / Auto / MIDI / Settings.

---

## Part 2: Using the VoxLoom Editor

### 2.1 New project and import

- File → New (Ctrl+N)
- File → Import MIDI… (Ctrl+I)
- File → Detect import SVP / VPR… (read-only approximate import; the original
  project is not guaranteed to open fully)

SVP / VPR are community-reverse-engineered formats. After import, lyrics, note
positions and pitch are usable; AI voicebank bindings and effect chains cannot be
reconstructed.

### 2.2 Tracks and voicebanks

Pick a voicebank for each track in the track panel on the left. Once selected, the
status bar shows `Loaded voicebank: name (sample count)`. Only tracks with a
loaded voicebank can play and export.

Each track has independent volume, pan, reverb and M / S settings.

### 2.3 The three tools

- **Select** (default): click notes; right-click brings up the full SV-style menu
- **Pen**: click to write notes; right-click brings up the basic tuning knob panel
- **Pitch line**: drag inside a note to add anchors

![Basic tuning knobs](05_基本调校旋钮.png)

The knob panel directly edits vibrato depth, vibrato speed, portamento, soft
attack, volume, global transpose and dynamics — no need to draw pitch curves by
hand.

### 2.4 Right-click menu (Select mode)

Split / merge notes, fill lyrics, shift lyrics left or right, default lyric, reset
volume, reset timing and phoneme, generate new samples, crop to effective
samples, recalculate pitch, copy / cut / paste / delete, create / dissolve /
detach note groups, set as triplet, delete note, edit lyrics.

Lyrics no longer live in the top property row; everything is done through the
right-click menu. The default lyric is changed in **Modify → Notes → Default
lyric…**.

### 2.5 Character background images

![Character background](03_角色背景图.png)

Entry point: View → Piano roll → Select / import character background image…

The app scans
`~/Documents/Dreamtonics/Synthesizer V Studio/databases/*/background.png`; 49
images were detected on the test machine. Once ticked, the image appears on the
right side of the piano roll, with a slider at the bottom controlling opacity
(0–100%). Right-click the panel to swap or hide it. Custom images can also be
imported.

**Only reads images already on your machine; nothing is bundled into the app and
nothing is written into the project.**

### 2.6 Play and pause

The toolbar has exactly three buttons: play, pause, stop. Pressing play again
after a pause resumes from the paused position.

### 2.7 Settings

![Settings](04_设置.png)

The Settings dialog contains theme, accent colour, sample rate (41000–192000),
buffer, MIDI device, snap, default lyric, AI engine, StudioBridge service, DeepSeek
API and more.

DeepSeek: register at platform.deepseek.com → create an API key → Settings →
Render → use DeepSeek → paste the key. The app never ships any key.

### 2.8 AI engine

Settings → Render → rendering engine:

- **Local sample stitching**: default, the real sound-producing engine
- **AI assist (needs API)**: optimises parameters through an OpenAI-compatible
  endpoint before rendering, and falls back to the local engine on failure

This is not a proprietary AI voicebank engine, and it will not turn proprietary
voicebanks into AI models.

### 2.9 StudioBridge VST3

The `StudioBridge/` directory contains the VST3 plugin source (JUCE framework).
Once compiled and loaded into a DAW, it bridges MIDI notes and knob parameters to
the local VoxLoom instance (127.0.0.1:17321). Plugin and docs are English-only,
and it never reads any proprietary voicebank format.

### 2.10 Export

File → Export WAV…. The sample rate comes from Settings, and the engine state is
written to the log.

---

## Part 3: Voxell Voicebank Building

### 3.1 Workflow overview

```
Generate recording MIDI -> render to a long WAV with a synthesizer -> slice in Voxell -> .vlsound voicebank
```

### 3.2 Opening Voxell

![Voxell](02_Voxell声元.png)

Open it from Help → Voxell voicebank builder, or from the scissors icon in the
left icon strip.

### 3.3 Preparing the recording MIDI

Generate the multi-section recording MIDI:

```bat
python tools/make_recording.py
python tools/build_bank.py --audio rendered.wav --sidecar recordings\..._sidecar.json --name BankName
```

Default configuration: 3 sections (basic CV single pitch / vowel full pitch range
48–77 / vowel tension gradient), 268 phonemes, roughly 3 min 34 s, 120 BPM.

The MIDI lyrics contain phonemes; the sidecar records start / end / pitch /
tension / alias for each phoneme.

### 3.4 Rendering

Import the MIDI into a synthesizer you are licensed to use (Synthesizer V /
VOCALOID / UTAU) and render it into **one long WAV**. Silence is left between
phonemes to make slicing precise.

### 3.5 Slicing into a voicebank

In Voxell, choose the rendered long WAV and its sidecar, then start slicing. The
app aligns by waveform, strips silence, cuts 268 samples and packages them into a
`.vlsound`.

### 3.6 Installing a voicebank

Three ways:

1. Install directly from Voxell
2. Double-click the `Install_Voicebank` installer
3. Drop the `.vlsound` into `installer/payload/` and re-run `python build.py`;
   SUPERPACK embeds it and installs it in one go

Install location: `%LOCALAPPDATA%\VoxLoom\Voicebanks\<bank name>` on Windows,
`~/Library/Application Support/VoxLoom/Voicebanks/<bank name>` on macOS.

### 3.7 Batch-scanning SV voicebank metadata

```bat
python tools/scan_sv_banks.py
```

Scans the local SV databases directory and writes
`voicebanks/sv_banks_index.json`, recording bank name, background image, license
path and sample file count.

**Note**: `.nofs` is a proprietary encrypted format. This tool only records
metadata — it never reads, decrypts or extracts samples. To use these voices in
VoxLoom, render the Voxell recording MIDI with SV and slice it into a voicebank.

---

## Part 4: FAQ

**Q: Clicking play says "no voicebank"?**
A: First pick an installed voicebank for the current track in the left track panel;
the status bar will confirm it loaded.

**Q: The track panel drifts downward the more I use it?**
A: Fixed in 0.1.3 — the accumulated stretch bug during refresh.

**Q: The settings button does nothing?**
A: Fixed in 0.1.3 — a `QFormLayout.itemAt` signature change under PySide6 6.10
raised an exception.

**Q: The same voicebank appears many times in voicebank management?**
A: Fixed in 0.1.3 — deduplication now uses the resolved absolute path as the
unique key.

**Q: Can SV / VOCALOID voicebanks be imported directly?**
A: No. Proprietary formats are bound by licence terms; this app does not read,
convert or distribute them. Build a voicebank from audio you rendered yourself,
through the Voxell workflow.

**Q: Why are there only three toolbar buttons?**
A: In 0.1.3 the remaining functions were moved into the menu bar as requested.
New / open / save / import / export live in the File menu, Settings in Edit,
Voxell in Help, Auto processing in the Auto menu.

---

## Appendix: File formats

- `.vlp`: project file, a ZIP container holding `project.json`
- `.vlsound`: voicebank file, a ZIP container holding `manifest.json` + `samples/*.wav`
- `.mid`: recording MIDI, phonemes written in the lyrics
- `*_sidecar.json`: phoneme timing / pitch / tension / alias listing
- `sv_banks_index.json`: local SV voicebank metadata index (no samples)

Licence: MIT. Only build voicebanks from samples you have the right to use.

---

## Changelog

### 0.2.3

**macOS support**

- New macOS build (currently x86_64: native on Intel, Rosetta 2 on Apple Silicon):
  main app, voicebank installer, SUPERPACK installer and VST3 plugin all work.
- Paths follow macOS conventions: config and voicebanks in
  `~/Library/Application Support/VoxLoom`, VST3 in
  `~/Library/Audio/Plug-Ins/VST3`; no Windows registry is written.
- Installation: open `VoxLoom_v0.2.3_macOS_x86_64.dmg` and drag `VoxLoom.app` into
  Applications. If macOS reports the app as untrusted on first launch,
  right-click `VoxLoom.app` → Open.
- SUPERPACK: `VoxLoomSETUP_SUPERPACK_Ver0.2.3.dmg` bundles voicebanks and the VST3
  payload; the installer places the app into `/Applications` (or `~/Applications`
  when there is no permission) and voicebanks into
  `~/Library/Application Support/VoxLoom/Voicebanks`.
- macOS system-language detection reads `AppleLanguages`, so the splash and UI
  language line up automatically.

**Cross-platform layer**

- New `core/platform_compat.py` unifies paths, font families, file/folder
  opening and audio-backend labels.
- UI font is chosen per platform: Microsoft YaHei on Windows, PingFang SC on
  macOS, Noto Sans CJK SC elsewhere.
- The Settings audio tab offers platform-appropriate options (Windows Audio /
  CoreAudio / PulseAudio) instead of a hard-coded device name.
- New cross-platform playback layer `core/audio_playback.py`: fixes silent
  playback on macOS. Windows keeps `winsound`, macOS uses the built-in `afplay`,
  and Linux tries `paplay / aplay / ffplay` in order. Keyboard preview notes,
  playback, pause and stop all route through this layer.
- macOS only accepts `.icns` icons, so `assets/app.icns` was added (generated
  from `app.png` by `assets/make_icns.py`).
- StudioBridge VST3 networking is now cross-platform (Windows Winsock / macOS BSD
  socket); `moduleinfo.json` is rebuilt deterministically by the build script so
  both platforms ship identical metadata.

**Build**

- New `build_macos.py` (local macOS build; `--all` produces the app, the voicebank
  installer, three dmgs and the VST3 zip in one run) and
  `.github/workflows/build-macos.yml` (GitHub Actions cloud build that attaches
  the results to the Release automatically).

### 0.2.1

- VST Bridge category changed to Instrument + Synth (`IS_SYNTH TRUE`); FL Studio
  no longer misclassifies it as a Sampler channel.
- Sidebar: Settings and Voxell moved to the top; the default-open track panel is
  highlighted and the highlight follows panel switches.
- GrooveLoom Studio is adapting to VoxLoom.

### 0.2.0

- Installer auto-detects multiple host VST directories, shows install progress and
  plays a splash animation on start.
- Fixed the host crash caused by the VST Bridge: sends moved to a background
  thread, so the audio thread never blocks on I/O.

### 0.1.9

- VST3 package gained `moduleinfo.json` and MinGW runtime libraries, fixing FL
  Studio recognition.
- Every bundled voicebank in the installer is individually tickable.
- AI can drive VoxLoom through the local API; a one-click rollback button appears
  after the first AI edit.
- Projects autosave every 60 seconds, with crash recovery on launch.
- User fonts (`.ttf` / `.otf`) can be imported as the UI font.

### 0.1.7 and earlier

See the Chinese tutorial for the full historical changelog.

---

## Copyright

Copyright (c) 2026 mzhzyx
- QQ: 2807043960
- Email: zyx7263@qq.com
- GitHub: https://github.com/mzhzyx
- Licence: MIT

---

## What's New in 0.2.3

- **Standard engine upgraded to the muta / HTS paradigm**: the default engine without an AI
  voicebank is now HTS/STRAIGHT-equivalent parametric synthesis (MCP24 + LF0 + BAP + 5 ms
  frames). Pitch accuracy within ±2 cents, arbitrary sustained notes, legacy config migration
  and safe fallback. See `docs/mcore_逆向报告.md`.
- **Voxell removes the consonant-primer option**: consonants are written directly as MIDI
  notes. The 5-section template covers all 23 onsets across 121 CV syllables and a 13-pitch
  grid (1191 notes total, ~991 with consonant onsets), with an `onset` field in the sidecar.
- **Voxell AI voicebank training (.vlai)**: train your own parametric voicebank directly from
  the rendered long WAV plus sidecar, using multi-threaded block analysis (~2 min for a
  12-minute take). Output is a <0.3 MB `.vlai` model; select it in Settings → AI/MCP.
  Maximum pitch deviation 4.4 cents, no silent notes.
- **AI engine performance**: cached inference sessions, vectorised features, configurable
  thread count/graph optimisation, multi-threaded note rendering and fast cached analysis.
- **Additional reverse-engineering result**: `core/sv_nofs.py` is a read-only parser for the
  Synthesizer V `.nofs` container (65 databases parsed exactly in 0.37 s). Proprietary model
  weights are never decrypted or extracted. See `docs/sv_nofs_逆向报告.md`.
