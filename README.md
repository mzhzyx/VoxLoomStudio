# VoxLoom Studio 韵织

Open-source singing voice synthesis workstation / 开源歌声合成工作室 / オープンソース歌唱音声合成ワークステーション

**Version 0.1.7** · MIT License · https://github.com/mzhzyx/VoxLoomStudio

## Language / 语言 / 言語

- [中文](中文/README_中文.md) — 完全教程、源码包
- [English](English/README.md) — Complete tutorial, introduction, source
- [日本語](日本語/README.md) — 完全チュートリアル、ソース

## Downloads / 下载

Download installers and binaries from the
[Releases](https://github.com/mzhzyx/VoxLoomStudio/releases) page:

- `VoxLoomSETUP_SUPERPACK_Ver0.1.7.exe` — full installer (software + voicebanks + VST3)
- `VoxLoom_v0.1.7.exe` — standalone application
- `Install_Voicebank.exe` — voicebank installer
- `VoxLoom VST Bridge.vst3` — VST3 bridge plugin
- `VoxLoom_0.1.7_OpenSource.zip` — source code

## What it is

VoxLoom is an open-source singing voice synthesis workstation aiming at the
full feature set of Synthesizer V / VOCALOID: multi-track editing, piano roll
with pitch curves, mixer, `.vlp` projects, Voxell voicebank building, MIDI/audio
I/O, an AI engine interface, local MCP control, and a VST3 bridge.

> **Boundary:** VoxLoom does not download, decrypt, convert, or distribute
> proprietary voicebank samples. `.svp` / `.vpr` support is a community-style
> approximation, not official compatibility. Use only samples you have the
> right to use.

## Quick start

```bat
python -m pip install -r requirements.txt
python main.py
```

See the [Chinese README](中文/README_中文.md), [English README](English/README.md),
or [Japanese README](日本語/README.md) for the full guide.

## License

MIT. See [LICENSE](LICENSE).
