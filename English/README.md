# VoxLoom Studio 0.2.1 (English)

Open-source singing voice synthesis workstation. The goal is to match the full
feature set of Synthesizer V / VOCALOID. Version 0.2.1 provides an SV-style dark,
angular interface, a multi-track editor, the `.vlp` project format, Voxell
voicebank building, MIDI / audio import and export, approximate `.svp` / `.vpr`
recognition with reference export, a SUPERPACK installer with optional
components, a multi-section recording MIDI toolchain, Windows registry writes,
a single-file voicebank installer, character background images with adjustable
opacity, an AI engine, and the StudioBridge VST3 bridge plugin.

See `VoxLoom_0.2.1_Complete_Tutorial.md` / `.docx` for the full tutorial.

> Scope note: proprietary SV / VOCALOID engines, AI voicebank compilation, and
> binary-level `.svp` / `.vpr` compatibility are outside what an open-source
> project can deliver. VoxLoom implements equivalent workflows and extensible
> interfaces; it does not claim compatibility. Samples from paid or character
> voicebanks must not be downloaded, converted, or distributed without
> authorization.

## Quick start

### Installer

Run `VoxLoomSETUP_SUPERPACK_Ver0.2.1.exe`. The installer is GUI-only (no cmd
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
