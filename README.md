<div align="center">

<img src="./docs/assets/cover.jpg" alt="Antigravity Music Mashup Studio Cover" width="340" />

# Music Mashup Studio — AI Agent Skill

**Deterministic, studio-grade music mashup & DJ Extended Mix production workflow for AI coding agents.**

[![License: MIT](https://img.shields.io/badge/License-MIT-22d3ee.svg)](./LICENSE)
[![Release](https://img.shields.io/badge/Release-v1.1.0-38bdf8.svg)](./CHANGELOG.md)
[![Skill Version](https://img.shields.io/badge/Skill-v1.2%20Portable-818cf8.svg)](./skills/music-mashup-studio/SKILL.md)
[![NetEase Cloud Music Podcast](https://img.shields.io/badge/NetEase%20Podcast-Full%207%2F7%20Live-e60026.svg)](https://music.163.com/djradio?id=1606729994)
[![SoundCloud Showcase](https://img.shields.io/badge/SoundCloud-Evolution%20EP%20(4%2F7%20Live)-ff5500.svg)](https://soundcloud.com/uceyl1n/sets/antigravity-mashup-evolution)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%20--%203.12-34d399.svg)](#2-local-audio-toolchain-setup)

**English** | [简体中文](./README.zh-CN.md)

</div>

---

## Why This Skill Exists

Most AI music tools either generate opaque black-box audio (where you cannot fix a single off-beat vocal syllable) or leave general-purpose coding agents guessing blindly with raw `ffmpeg` scripts—producing vocal bleed, chipmunk formants, abrupt DJ-medley cuts, clipped True Peaks, and jarring Intro/Outro seams.

**`music-mashup-studio`** turns an AI agent (Antigravity, Claude Code, Cursor, Codex, etc.) into a disciplined, ear-audited **EDM / Pop Mashup & DJ Extended Mix Producer** running **100% locally** on your own GPU or CPU:

- **Zero black-box generative audio** — Every stem, bar anchor, formant-preserved pitch shift, Mid/Side vocal pocket, and True Peak ceiling is written as deterministic, inspectable Python + DSP code.
- **Forged through 6 progressive real-world levels** — Every rule in [`SKILL.md`](./skills/music-mashup-studio/SKILL.md) was earned from real human-ear critiques across progressive house remakes, cross-genre Mandopop-rock blends, live club bootlegs, DJ-set unreleased ID extractions, and dual-ID male/female duet mashups.
- **Ready-to-run cross-platform toolkit** — Ships with 5 standalone Python scripts (`scripts/`) for environment checks, FP32 stem separation with least-squares gain calibration, 12-semitone harmonic shift scanning, phase-pure studio DSP utilities, and EBU R128 hard QA gates.

---

## Best Use Cases

`music-mashup-studio` shines whenever you want **surgical, repeatable, DJ-grade control** over real recorded tracks rather than unpredictable generative audio:

- **Club-Ready Original Mashups & Cross-Genre Blends** — Fuse vocals and instrumentals across EDM, Pop, Rock, or cross-language anthems (e.g., festival Progressive House × Mandopop Rock) into one cohesive song complete with progressive 16-bar DJ Extended Intros & Outros.
- **High-Fidelity Remakes of Live-Set & Year-End Mix Mashups** — Reconstruct iconic unreleased mashups heard in festival sets or noisy club recordings using clean `20 kHz` studio masters while preserving authentic vocal pickups and transitions.
- **Extracting Unreleased DJ-Set IDs Into Mixable Extended Mixes** — Pull unreleased IDs out of continuous DJ mixes, un-ramp live tempo slopes (`--timemap`), discard next-track Outro bleed using same-source Drop 2 real drums, and render seamless mix-ready Extended versions.
- **Dual-Vocal Duets & Orchestral-Bridge Arrangements** — Pair two vocal tracks via 12-semitone symmetric pitch-shift scanning (`-2 / +2 st`), formant-preserved warping (`-3 -F --pitch-hq`), Breakdown midrange headroom carving, and natural 1–2 word lyrical completions.
- **Forensic Mix Diagnosis & Surgical Audio Polishing** — Audit an existing mashup or DJ edit to pinpoint subtle vocal bleed, half-bar phrasing drift, looped Drop-end crash booms, formant harshness, or LAME MP3 True-Peak overshoots—and fix each defect deterministically in code.
- **Harmonic Discovery & Automated Creative Pipelines** — Batch-analyze tracks across formats (`.wav/.mp3/.m4a/.aac/.webm`, `65–180 BPM`, bass-weighted relative major/minor keys, per-section chords, tempo-drift detection) to discover high-chemistry pairings or power scheduled daily mashup workflows.

---

## Listen: 6-Stage Evolution Showcase

Hear how the agent evolved from basic local splicing (Level 1) to extracting two unreleased DJ-set IDs and orchestrating a full harmonic male/female duet mashup (Level 6):

> - **NetEase Cloud Music Podcast (Complete 7/7 Tracks Live)**: [**Antigravity Music Mashup Studio — Levels 1–6 Full Podcast**](https://music.163.com/djradio?id=1606729994) — *All 7 tracks (`Level 1` through `Level 6`) are uploaded and playable in full.*
> - **SoundCloud EP (4/7 Tracks Live)**: [**Antigravity Music Mashup Studio — Evolution (Levels 1–6)**](https://soundcloud.com/uceyl1n/sets/antigravity-mashup-evolution) — *`Level 2B`, `Level 4`, `Level 5`, and `Level 6` are publicly streamable. Three early exact remakes (`Level 1`, `Level 2A`, `Level 3`) were restricted by major-label Content ID on SoundCloud (Atlantic, Spinnin' Records, RBMG/Def Jam) and can be heard in full on the NetEase Cloud Music podcast above.*

<div align="center">
  <img src="./docs/assets/evolution_metrics.png" alt="Verified Acoustic Engineering Metrics" width="100%" />
</div>

### Evolution at a Glance

| Stage | Challenge Type | Key Engineering & Aesthetic Breakthrough | Listen |
|---|---|---|---|
| **Level 1** | Local Stem Remake | Built local FP32 `BS-Roformer-1297` GPU pipeline & exact inverse-gain calibration | [NetEase](https://music.163.com/djradio?id=1606729994) |
| **Level 2A** | Self-Sourced Remake (Low Shift) | Established **Zero Unintentional Vocal Overlap** & **DJ Extended Intro/Outro** rules | [NetEase](https://music.163.com/djradio?id=1606729994) |
| **Level 2B** | Large Tempo & Pitch Shift Remake | Eliminated Rubber Band `-q` hollow blur via **`-3 -F --pitch-hq --centre-focus`** | [NetEase](https://music.163.com/djradio?id=1606729994) · [SoundCloud](https://soundcloud.com/uceyl1n/sets/antigravity-mashup-evolution) |
| **Level 3** | Noisy Live-Set Bootleg Remake | Rescued live club recording, preserved expressive vocal pickups, banned late-Outro jump-scares | [NetEase](https://music.163.com/djradio?id=1606729994) |
| **Level 4** | Zero-Reference Cross-Genre Mashup | Solved **One-Song Cohesion**, **Pure Single-Foundation Drops**, and per-section **FFmpeg WSOLA `atempo`** for drifting live-band vocals (no over-`deverb` collapse!) | [NetEase](https://music.163.com/djradio?id=1606729994) · [SoundCloud](https://soundcloud.com/uceyl1n/sets/antigravity-mashup-evolution) |
| **Level 5** | Open-Ended Unreleased DJ-Set ID Mashup | Uncovered **Drop-end crash-boom looping bug**, enforced `< 5 ms` True Beat 1 lock & progressive DJ Extended Intros | [NetEase](https://music.163.com/djradio?id=1606729994) · [SoundCloud](https://soundcloud.com/uceyl1n/sets/antigravity-mashup-evolution) |
| **Level 6** | Dual-ID Male/Female Duet Mashup | Extracted two unreleased DJ-set IDs with **12-semitone chroma scan (`d=+4 → -2/+2 st`)**, Breakdown Midrange headroom carving, bit-exact 4-band stitching, same-source Drop 2 real-drum Outro & beat-locked atmospheric echo fade-out | [NetEase](https://music.163.com/djradio?id=1606729994) · [SoundCloud](https://soundcloud.com/uceyl1n/sets/antigravity-mashup-evolution) |

Read the complete story, human-ear critique logs, and before/after forensic metrics in **[docs/evolution-showcase.md](./docs/evolution-showcase.md)**.

---

## Core Design Principles

### The 4 Permanent Standing Rules
1. **Complete, Rich, DJ-Mixable Extended Intro & Outro** — Never leave clipped radio/set edges. Build progressive 16-bar Intros, verify zero DJ-set next-track bleed in Outros, extract same-source real drums from vocal-stripped Drop 2 when needed, never loop Drop-end crash bars, and never put isolated jump-scare vocals/FX over fading Outro drums.
2. **Zero Unintentional Vocal Overlap (With Lyrical-Integrity Exception)** — Enforce `0.0 ms` accidental dual-vocal clash (`>-28 dB`), while allowing intentional male/female call-and-response duets and natural 1–2 word phrase completions (`~0.5–0.9s`) rather than awkwardly chopping a singer mid-sentence.
3. **One-Song Aesthetic Cohesion & Expressive Vocal Richness** — A mashup must breathe as *one unified track*, never a stitched DJ medley. Keep natural breaths, pickups, and vocal attitude intact whenever they lock tightly on the beat.
4. **Pure Single-Foundation Drops** — Give Drops **one** clean Instrumental foundation so competing synth leads/guitars never fight in the midrange; reserve secondary-song instruments (strings, acoustic guitars, pianos) for Intros, Breakdowns, Build-Ups, and Outros.

### The 7-Phase Production Pipeline
```text
Phase 1: Source & Bandwidth Audit (-55 dB cutoff, stereo S/M, raw ear listen)
   │
Phase 2: Forensic Timing & 12-Semitone Chroma Scan (linear BPM regression + symmetric ±st lock)
   │
Phase 3: Micro-Placement A/B Audition (15–20s vocal-over-inst key/BPM/offset shootouts)
   │
Phase 4: GPU Separation & Engine-Matched Warping (FP32 BS-Roformer + WSOLA / R3 -F / --window-long)
   │
Phase 5: Restrained Mixing, Breakdown Headroom & Mid/Side Vocal Pocket Carving
   │
Phase 6: Sub-Mono + Soft-Clip + 4x True-Peak Mastering (WAV & MP3 <= -0.50 dBTP)
   │
Phase 7: Hard Quantitative QA Gate + Full-Track Overlapping Slice Ear Audit
```

---

## Quick Start

### 1. Install the Skill for Your AI Agent

Clone this repository and copy `skills/music-mashup-studio/` into your agent's skill directory:

```bash
git clone https://github.com/UceyL1n/music-mashup-studio.git
```

| Agent / IDE | Global Install Path | Project-Local Path |
|---|---|---|
| **Antigravity** | `~/.gemini/config/skills/music-mashup-studio/` | `.agents/skills/music-mashup-studio/` |
| **Claude Code** | `~/.claude/skills/music-mashup-studio/` | `.claude/skills/music-mashup-studio/` |
| **Cursor / Codex / Open Skills** | `~/.agents/skills/music-mashup-studio/` | `.agents/skills/music-mashup-studio/` |

*(On Windows PowerShell, copy `skills\music-mashup-studio` into `%USERPROFILE%\.gemini\config\skills\music-mashup-studio` for Antigravity.)*

### 2. Local Audio Toolchain Setup

Create an isolated Python 3.10–3.12 virtual environment and install dependencies:

```bash
python -m venv .venv-audio
# Activate on Windows PowerShell: .\.venv-audio\Scripts\Activate.ps1
# Activate on macOS / Linux:      source .venv-audio/bin/activate

# 1) Install PyTorch matching your hardware (CUDA / Apple MPS / CPU)
#    See https://pytorch.org/get-started/locally/ for your exact CUDA wheel
pip install torch torchaudio

# 2) Install core DSP & stem-separation packages
pip install -r requirements.txt
# (NVIDIA CUDA GPU users: optionally run `pip install "audio-separator[gpu]"` for ONNX GPU acceleration)
```

Install the required CLI binaries (`ffmpeg` for WSOLA `atempo` / EBU R128 / MP3 export, `rubberband-r3` for v4 R3 Finer HQ time/pitch warping, and optional `yt-dlp`):

| OS | Install Command / Official Download |
|---|---|
| **macOS (Homebrew)** | `brew install ffmpeg rubberband` *(optional: `brew install yt-dlp`)* |
| **Ubuntu / Debian** | `sudo apt update && sudo apt install -y ffmpeg rubberband-cli` *(optional: `pip install yt-dlp`)* |
| **Windows** | `winget install Gyan.FFmpeg` *(optional: `winget install yt-dlp.yt-dlp`)* <br> **`rubberband-r3`**: Download the official Windows pre-built zip from [Breakfast Quay Rubber Band](https://breakfastquay.com/rubberband/), extract `rubberband-r3.exe` (and bundled DLLs) into `.venv-audio\Scripts\` or your `PATH` (or set `$env:RUBBERBAND_BIN`). *(If you already use UVR5, you can also reuse its bundled `rubberband` binary.)* |

> **AI Stem-Separation Models Auto-Download**: No model weights are stored in Git. On the first run of `separate_stems.py` (with internet access to GitHub Releases / Hugging Face), `audio-separator` automatically downloads and caches `model_bs_roformer_ep_317_sdr_12.9755.ckpt` and `htdemucs_ft.yaml` (~2–4 GB) into `~/.audio-separator-models` (or `MASHUP_MODELS_DIR`) for permanent offline reuse.

Optional environment variable overrides:
```bash
# macOS / Linux (bash / zsh)
export MASHUP_MODELS_DIR="/path/to/audio-models"   # Defaults to ~/.audio-separator-models
export FFMPEG_BIN="/path/to/ffmpeg"                # Auto-detected from PATH if unset
export RUBBERBAND_BIN="/path/to/rubberband-r3"     # Auto-detected from PATH if unset
```
```powershell
# Windows PowerShell
$env:MASHUP_MODELS_DIR = "D:\audio-models"
$env:FFMPEG_BIN        = "C:\path\to\ffmpeg.exe"
$env:RUBBERBAND_BIN    = "C:\path\to\rubberband-r3.exe"
```

Verify everything is ready:
```bash
python skills/music-mashup-studio/scripts/check_env.py
```

---

## Bundled Scripts Reference

All scripts live in [`skills/music-mashup-studio/scripts/`](./skills/music-mashup-studio/scripts/) and can be invoked directly by your AI agent or manually from the terminal:

| Script | Purpose | Example Usage (from repo root) |
|---|---|---|
| [`check_env.py`](./skills/music-mashup-studio/scripts/check_env.py) | Verifies Python, PyTorch device (CUDA/MPS/CPU), packages, `ffmpeg`, `rubberband-r3`, and cached AI models (`--json` supported) | `python skills/music-mashup-studio/scripts/check_env.py --models-dir ./models` |
| [`separate_stems.py`](./skills/music-mashup-studio/scripts/separate_stems.py) | Runs full FP32 `BS-Roformer-1297` (`overlap=8`) with exact least-squares gain calibration (`residual <= -28 dB`), plus optional `--four-stem` (`HTDemucs-FT`, `shifts=2`) strictly on vocal-stripped instrumentals | `python skills/music-mashup-studio/scripts/separate_stems.py raw.wav --out-dir ./stems --tag track_a --four-stem` |
| [`analyze_mashup_pair.py`](./skills/music-mashup-studio/scripts/analyze_mashup_pair.py) | **v1.1.0**: Universal `.wav/.mp3/.m4a/.aac/.webm` loader (FFmpeg pipe fallback), `65–180 BPM` dual-mode kick/spectral-flux BPM + 16-bar tempo-drift detector, bass-weighted relative major/minor key + per-section chord mapping, and 12-semitone symmetric `±st` shift scan | `python skills/music-mashup-studio/scripts/analyze_mashup_pair.py track_a.wav track_b.wav` |
| [`dsp_utils.py`](./skills/music-mashup-studio/scripts/dsp_utils.py) | Importable 48 kHz studio DSP library: `place_seg`, `split_4band`, `morph_lpf_sweep`, `wash_out_tail`, `synth_dj_drums`, `carve_mid_side_pocket`, `apply_ducked_plate_reverb`, `add_atmospheric_echo_loop`, `mono_sub`, `soft_clip`, `true_peak_limiter`, `export_mp3_with_headroom` | `PYTHONPATH=skills/music-mashup-studio/scripts python -c "import dsp_utils"` *(or `sys.path.insert(0, "skills/music-mashup-studio/scripts")`)* |
| [`qa_audit.py`](./skills/music-mashup-studio/scripts/qa_audit.py) | Hard delivery QA gate: EBU R128 LUFS / LRA / exact 4x True Peak (`<= -0.50 dBTP`), `0` clipped samples, `corrLR`, `S/M`, `-55 dB` bandwidth, 5-band balance, 15s section RMS, optional `--vox-a`/`--vox-b` overlap gate, and optional `--bpm` Beat 2 & 4 clap check | `python skills/music-mashup-studio/scripts/qa_audit.py final_master.wav --max-tp -0.50 --vox-a voxA.wav --vox-b voxB.wav --bpm 128` |

### Optional Companion Skills
`music-mashup-studio` works **100% standalone**, and automatically unlocks enhanced ecosystem helpers if installed alongside:
- `camelot-wheel` — Instant Camelot / Open Key lookup & harmonic set ordering
- `sound-design` — Key-tuned procedural risers, reverse swooshes, and transition FX
- `audio-mixing-mastering` — Deep broadcast/streaming loudness & platform QA specifications

---

## Repository Structure

```text
music-mashup-studio/
├── README.md                                        # English documentation (this file)
├── README.zh-CN.md                                  # 简体中文完整文档
├── CHANGELOG.md                                     # Release history (v1.0.0 → v1.1.0)
├── LICENSE                                          # MIT License
├── requirements.txt                                 # Core Python DSP & stem-separation dependencies
├── .gitignore                                       # Blocks all audio & model weight binaries
├── docs/
│   ├── evolution-showcase.md                        # Deep-dive chronicle of Levels 1 → 6 (EN)
│   ├── evolution-showcase.zh-CN.md                  # Deep-dive chronicle of Levels 1 → 6 (ZH)
│   └── assets/
│       ├── cover.jpg                                # Showcase EP cover art
│       └── evolution_metrics.png                    # Verified Level 6 acoustic engineering proof
└── skills/
    └── music-mashup-studio/
        ├── SKILL.md                                 # Core Agent Skill specification (v1.2 Portable)
        ├── references/
        │   └── dsp-and-troubleshooting.md           # Deep DSP math, CLI flags & forensic pitfall guide
        └── scripts/
            ├── check_env.py
            ├── separate_stems.py
            ├── analyze_mashup_pair.py
            ├── dsp_utils.py
            └── qa_audit.py
```

---

## Limitations & Known Trade-offs

While `music-mashup-studio` eliminates most mechanical failure modes of AI-assisted audio editing, it has clear artistic, technical, and operational boundaries:

- **Limited Spontaneous Resonance with Lyrical Imagery & Emotional Arcs**: Frontier multimodal models can increasingly parse beats, harmonic compatibility, vocal timbre, and mix balance—yet their spontaneous emotional resonance with the poetic imagery of Chinese/English lyrics, cultural nostalgia, and subtle narrative arcs remains fundamentally limited. Deciding *why* two songs' lyrics speak to each other across genres, or when a moment of restraint hits harder than a full synth swell, still originates primarily from human musical intuition.
- **Human-in-the-Loop Taste Remains Essential**: Quantitative QA gates (`qa_audit.py`, chroma shift scans, `< 5 ms` beat-grid checks) catch engineering errors, not artistic nuance. High-level calls—whether a mashup feels like *one unified track* rather than a jarring medley, whether a Breakdown crowds the Drop, or whether a 1-word vocal overlap enhances a duet—still rely on human listening and iterative feedback. In addition, Phase 7's direct ear-audit requires an AI runtime with native audio input; text-only agent runtimes must hand off the ~55s review slices to human ears.
- **4/4 Electronic & Pop Arrangement Bias**: While `analyze_mashup_pair.py` v1.1.0 detects `65–180 BPM` across kickless/rock/Trap/DnB tracks and flags local tempo drift, the 16-bar DJ Intro/Outro templates, Beat 2 & 4 clap checks, and handcrafted club drum synthesizer are still tailored to **4/4 EDM / Pop / House** arrangements. Odd time signatures (`3/4`, `5/4`, `7/8`), heavily rubato acoustic/classical recordings, swing-heavy jazz, or mid-song meter shifts require manual sectioning rather than one-click alignment.
- **Physical Ceilings of Neural Separation & Warping**: Even FP32 `BS-Roformer-1297` and `HTDemucs-FT` cannot cleanly isolate heavily brickwalled mixes, dense distorted guitars colliding with lead vocals, or noisy live room recordings without leaving residual bleed or phase artifacts. Likewise, extreme pitch shifts beyond **`±3–4 semitones`** or tempo stretches beyond **`±12–15%`** inevitably soften transients and alter vocal timbre, even with Rubber Band R3 Finer (`-F --pitch-hq`) or FFmpeg WSOLA.
- **Offline Script Pipeline (Not a Real-Time DAW / DJ Deck)**: `dsp_utils.py` operates strictly as an offline **`48 kHz` stereo `float32`** Python rendering pipeline. It does not host VST/AU plugins, provide an interactive DAW timeline GUI, or support real-time live DJ performance.
- **Local Compute & Source-Quality Dependency**: Full FP32 GPU stem separation runs in seconds to a minute on CUDA GPUs or Apple Silicon MPS, but can take 10–30+ minutes per track on CPU-only machines and requires ~2–4 GB of disk space for model weights plus external CLI tools (`ffmpeg`, `rubberband-r3`). Final fidelity is also bounded by source quality—bandwidth-capped (`~15–16 kHz`) rips or heavily blended DJ-set transitions cannot be magically restored to lossless studio stems.

---

## Legal Notice & Non-Goals

- **No Copyrighted Media or Model Weights**: This repository contains **only** skill specifications, documentation, royalty-free visualization assets, and open-source DSP helper scripts. No commercial recordings, stems, or pre-trained neural network checkpoints are distributed here.
- **Intended Use**: Personal DJ practice edits, academic audio-engineering research, and remix workflows using audio files you own or have permission to process. Users are solely responsible for respecting copyright and platform policies when sharing derivative mixes.

## License

Released under the [MIT License](./LICENSE) — Copyright (c) 2026 UceyL1n.

---

## Acknowledgements

- Special thanks to **Yanzhe Wang** (**SJTU-SAI**) for offering pivotal, deeply insightful **Aesthetic Appreciation** throughout the iterative refinement of this project, directly sharpening the model's musical sensibility and arrangement standards.
- Special thanks to music producer **Falling_Starr**, whose *2026 End of The Year Mix (EOYM)* sparked the inspiration to explore how frontier multimodal models can process—and genuinely *appreciate*—music, and whose taste-driven, benchmark-grade mashups provided invaluable creative references ([NetEase Cloud Music Artist Profile](https://music.163.com/#/user/home?id=3390550483)).
