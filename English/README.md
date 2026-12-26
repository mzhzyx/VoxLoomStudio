# VoxLoom Studio 0.2.3 (English)

Open-source singing voice synthesis workstation. The goal is to match the full
feature set of Synthesizer V / VOCALOID. Version 0.2.3 provides an SV-style dark,
angular interface, a multi-track editor, the `.vlp` project format, Voxell
voicebank building, MIDI / audio import and export, approximate `.svp` / `.vpr`
recognition with reference export, a SUPERPACK installer with optional
components, a multi-section recording MIDI toolchain, **cross-platform support
(Windows / macOS)**, character background images with adjustable opacity, an AI
engine, and the StudioBridge VST3 bridge plugin.

See `VoxLoom_0.2.3_Complete_Tutorial.md` / `.docx` for the full tutorial.

## 0.2.3 changes

- **macOS support**: main app, voicebank installer, SUPERPACK installer and the
  VST3 plugin all build for macOS. Current CI artifacts are **x86_64** (native on
  Intel Macs, runs on Apple Silicon via Rosetta 2). Install
  locations follow Apple conventions
  (`~/Library/Application Support/VoxLoom`, `~/Library/Audio/Plug-Ins/VST3`).
- **Cross-platform layer** `core/platform_compat.py`: unified paths, font
  families, file/folder opening and audio-backend labels. Windows uses
  Microsoft YaHei, macOS uses PingFang SC. macOS no longer writes the Windows
  registry; voicebanks are registered through `registry.json`. The Settings
  audio tab now offers platform-appropriate options (Windows Audio / CoreAudio /
  PulseAudio) instead of a hard-coded device name.
- **Cross-platform audio playback** `core/audio_playback.py`: fixes the severe
  "silent playback on macOS" bug. Windows keeps `winsound`, macOS uses the
  built-in `afplay`, Linux tries `paplay / aplay / ffplay`. Preview notes,
  playback, pause and stop all go through this layer.
- **Icon pipeline**: macOS only accepts `.icns`; added `assets/app.icns`
  (generated from `app.png` by `assets/make_icns.py`).
- **StudioBridge VST3**: sockets are cross-platform (Windows Winsock / macOS BSD
  socket); `moduleinfo.json` is rebuilt deterministically by the build script.
- **macOS installer** `installer/mac_installer.py`: GUI installer that copies
  the app to `/Applications` (or `~/Applications`), voicebanks to
  `~/Library/Application Support/VoxLoom/Voicebanks` and VST3 to
  `~/Library/Audio/Plug-Ins/VST3`.
- **GitHub Actions** `build-macos.yml`: GitHub's hosted arm64 macOS runners are
  currently unstable (jobs queue and get cancelled), so the build runs on the
  `macos-15-intel` runner and produces x86_64 packages, attached to the Release
  automatically. The VST3 plugin is still built as an arm64+x86_64 universal binary.

> Scope note: proprietary SV / VOCALOID engines, AI voicebank compilation, and
> binary-level `.svp` / `.vpr` compatibility are outside what an open-source
> project can deliver. VoxLoom implements equivalent workflows and extensible
> interfaces; it does not claim compatibility. Samples from paid or character
> voicebanks must not be downloaded, converted, or distributed without
> authorization.

## Quick start

### Installer

Run `VoxLoomSETUP_SUPERPACK_Ver0.2.3.exe`. The installer is GUI-only (no cmd
window). Options:

- **Install VoxLoom Studio** (required)
- **Install bundled voicebanks** (optional, on by default)

The install directory is customizable and defaults to `C:\Program Files\VoxLoom`.
It creates a desktop / Start Menu shortcut named `VoxLoom` and writes HKCU
registry entries.

### From source

```bat
python -m pip install -r requirements.txt
python main.py
```

Self-test: `python main.py --selftest`

## Build a voicebank (Voxell)

1. Generate recording MIDI: `python tools/make_recording.py --name "VoiceName"`
2. Render it in a synthesizer you are licensed to use into one long WAV.
3. Slice it in Voxell: choose the WAV + sidecar, align the waveform, build
   `.vlsound`.
4. Install: `Install_Voicebank.exe`, or drop the `.vlsound` into
   `installer/payload/` and rebuild with `python build.py`.

Commercial character voicebanks (Hatsune Miku, Teto, Luo Tianyi, etc.) are
copyrighted. This repository contains no such samples. Confirm you have the
right to use any source audio.

## Import / export

| Format | Import | Export |
| --- | --- | --- |
| `.mid` / `.midi` | lyrics (phonemes), pitch, timing, tempo | standard MIDI with lyrics |
| `.svp` | notes, lyrics, pitch, groups (approximate) | `Save as SVProject...` (reference JSON) |
| `.vpr` / `.vprx` | notes, lyrics, pitch (approximate) | `Save as VOCALOIDProject...` (ZIP+JSON) |
| Audio | WAV / FLAC / OGG / MP3 as audio clips | WAV mix |
| `.vlp` / `.vl1` | open directly | `.vlp` |

## StudioBridge VST3

`StudioBridge/` contains JUCE VST3 source. It bridges DAW MIDI notes and knobs
to VoxLoom over `127.0.0.1:17321`. The plugin is installed optionally via
SUPERPACK into `VoxLoom/VST3/`. Plugin and docs are English-only.

## Version history

- **0.2.1** - tutorial links fixed, "Select voicebank" placeholder, taskbar name
  `VoxLoom`, system tray, auto system-language detection, English intro.
- **0.1.6** - AI voice-engine interface, local MCP control, full consonant
  primers, tool buttons moved to piano roll, source ZIP in About.
- **0.1.5** - MIDI encoding auto-detection, pitch glide, consonant-preserving
  slicing, Japanese UI, horizontal gain slider.
- **0.1.4** - tempo / time signature / key signature in top bar, sustained-note
  fix, Chinese lyrics, click-to-seek, scrollbars, save prompt.
- **0.1.3** - dark angular theme, Lucide icons, no-sound / freeze fixes,
  mixer-click switching, M/S fix, character background images, About page.
- **0.1.2** - UI overhaul, StudioBridge VST, docs, AI engine entry.
- **0.1.0** - first release: `.vlp` projects, menus, mixer, piano roll, Voxell.

## License

MIT. Use only samples you have the right to use.

Copyright (c) 2026 mzhzyx
- QQ: 2807043960
- Email: zyx7263@qq.com
- GitHub: https://github.com/mzhzyx
