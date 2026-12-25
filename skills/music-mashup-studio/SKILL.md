---
name: music-mashup-studio
description: >-
  End-to-end professional music mashup and DJ Extended Mix production workflow for AI agents,
  including local GPU/CPU stem-separation model selection, time-stretching and pitch-shifting
  engine rules, EDM arrangement aesthetics, DSP mixing/mastering scripts, and mandatory
  quantitative + direct ear-audit QA gates. Activate whenever the user asks to create,
  replicate, remix, arrange, diagnose, or polish a music mashup, DJ edit, acapella/instrumental
  blend, or DJ-set unreleased ID Extended Mix.
---

# Music Mashup Studio Skill (v1.2 — Portable Edition)

Codifies a deterministic, auditable, studio-grade music mashup and DJ Extended Mix production workflow refined across Progressive House, Pop, Mandopop-Rock, live-set remakes, DJ-set ID extractions, and dual-ID duet mashups.

- **Detailed DSP formulas, CLI flags & forensic pitfall checklists**: [dsp-and-troubleshooting.md](./references/dsp-and-troubleshooting.md)
- **Bundled cross-platform Python helper scripts** (`./scripts/`):
  - [check_env.py](./scripts/check_env.py) — Auto-detects Python, PyTorch (CUDA/MPS/CPU), `audio-separator`, `ffmpeg`, `rubberband-r3`, `yt-dlp`, and installed models.
  - [separate_stems.py](./scripts/separate_stems.py) — Full FP32 `BS-Roformer-1297` (`overlap=8`) vocal/instrumental separation with least-squares inverse gain calibration, plus optional `HTDemucs-FT` 4-stem extraction strictly on vocal-stripped instrumentals.
  - [analyze_mashup_pair.py](./scripts/analyze_mashup_pair.py) — Universal FFmpeg-assisted loader (`.wav/.mp3/.m4a/.aac/.webm`), `65–180 BPM` kick + spectral-flux dual-mode BPM regression with 16-bar tempo-drift detection, bass-root-weighted relative major/minor key + per-section chord mapping, and full-track 12-semitone chroma shift scan (recommends symmetric `±st` key lock).
  - [dsp_utils.py](./scripts/dsp_utils.py) — Reusable 48 kHz phase-pure studio DSP module (pre-kick complementary raised-cosine stitcher, bit-exact 4-band split, morphing zero-phase LPF sweep, stereo `wash_out_tail` reverb bridge, Mid/Side vocal pocket carving, sidechain-ducked plate reverb, beat-locked atmospheric echo fade-out, handcrafted club drums, soft-clipper + 4x True-Peak limiter).
  - [qa_audit.py](./scripts/qa_audit.py) — Hard QA gate checking EBU R128 LUFS & exact 4x True Peak (`<= -0.50 dBTP`), clipped samples, 15s section RMS dynamics, optional dual-vocal overlap hard gate (`--vox-a`/`--vox-b`), and optional Beat 2 & 4 clap dominance (`--bpm`).

**Optional Companion Skills (Enhanced Ecosystem, Graceful Fallback if Uninstalled):**
- `camelot-wheel` — Quick Camelot/Open Key harmonic mixing lookup (`analyze_mashup_pair.py` covers full bar-by-bar chroma alignment standalone).
- `sound-design` — Key-tuned procedural transition FX (`riser`, `reverse-swoosh`, `swell`, `bass-hit`; `dsp_utils.py` includes built-in stereo reverb wash and echo fallbacks).
- `audio-mixing-mastering` — ITU-R BS.1770-5 / EBU R128 loudness standards (`qa_audit.py` runs FFmpeg `ebur128` standalone).

---

## 1. Permanent Standing Rules (Always Enforce)

1. **Complete, Rich, DJ-Mixable Extended Intro & Outro**
   - Always deliver a clean, complete Extended Intro and Extended Outro suitable for DJ mixing, even when a live/DJ-set reference lacks them (never force runtime to match a clipped reference).
   - **Seamless Intro/Outro Without Bleed or Timbre Cliffs**:
     - Prefer official **Extended Mix** sources first. When synthesizing Intro/Outro drums, match kick fundamental (`±1 Hz`), scoop kick boxiness (`140–270 Hz`), and match top-end brightness & stereo width (`Hi ≈ -24..-30 dB`, `S/M ≈ -10..-15 dB`) to the main track. Start Intros progressively (minimal kick → crisp hats → claps + Verse-chord pad + optional beat-locked teaser), exhale the kick over Bars `12–16`, and bridge Bar `16.0` with a stereo `wash_out_tail` reverb.
     - **DJ-Set Outro Bleed Gate**: Always ear-audit DJ-set Post-Drops **solo** before reusing them. If the next track in the set already bleeds in right after Drop 2, **discard the DJ-set Post-Drop entirely**.
     - **Prefer Same-Source Real Drums Over Synthetic Drums in Outro**: Run `HTDemucs-FT` (`shifts=2`) on the **already-vocal-stripped Drop 2** itself (`0%` next-track bleed, `100%` identical kick/clap/hat/room timbre), crossfade those real drums smoothly IN across the final Drop bar, and match any warm fading Outro pad to **Drop 2's exact measured chord progression** (never guess from the Verse).
   - **Never Loop the Drop-End Crash Bar**: Bar 1 immediately after a Drop carries a massive `+4.5–8 dB` synth stab/crash tail (`1–2s`). Keep it **once** right after a Drop; use a clean chroma-matched bar (no boom/crash) for mid-track Post-Drop continuation (never strip a mid-track bridge down to bare drums, which feels like mixing out early).
   - **No Late-Outro Jump-Scare Vocals or Isolated FX**: End raw lead vocals cleanly with the final climax (`0.0 ms` raw lead vocal past Outro start) and **never place an isolated `shimmer` or transition FX near the end of the Outro** over nearly-silent fading drums. If extending the final hook into the Outro, use an **atmospheric, strictly beat-locked echo/reverb fade-out** (ping-pong, progressively darker LPF, deeper stereo hall reverb) dissolving completely before the final 8 pure-drum bars.

2. **Zero Unintentional Vocal Overlap (With Lyrical-Integrity Exception)**
   - Never allow two songs' lead vocals to overlap unintentionally (`0.0 ms` simultaneous active overlap above `-28 dB`, verified via `qa_audit.py`).
   - Strip underlying vocals cleanly before placing new lead vocals, and cut muddled/unintelligible bleed phrases.
   - **Permitted Exceptions**:
     - Intentional, non-clashing dialogue / call-and-response (e.g., male/female duet) when phrasing alternates cleanly and elevates the track.
     - **1–2 Word Lyrical-Completion Tail**: Do NOT abruptly chop a singer mid-phrase (`"Can we—"` missing `"go back!"`) solely to hit `0.0 ms`. Allowing the final 1–2 words (`~0.5–0.9s`) to finish naturally over the incoming beat-locked lead preserves lyrical integrity. If an original chorus elides directly into the next hook, borrow the **unbroken complete phrase with its natural breathing gap** from a clean Drop/Bridge take instead of jamming a cut pickup tightly onto the prior word.

3. **One-Song Aesthetic Cohesion & Expressive Vocal Richness**
   - **Unified Single-Song Identity**: A mashup must feel like *one cohesive re-imagined track*, never a "DJ medley". Do NOT play 30–50s of Song A's original Intro + Verse 1 and then stop to start Song B's original Intro from scratch. Commit to one unbroken instrumental backbone.
   - **Avoid Boring Bare Stretches**: Preserve expressive vocal pickups, exclamations, rap verses, and natural breaths whenever they lock tightly on beat.

4. **Pure Single-Foundation Drops**
   - During **Drops**, use **ONE song as the primary Instrumental foundation**. Do NOT layer a second song's competing synth lead/guitar solo over the Drop where two hooks fight in the midrange.
   - Reserve secondary-song instruments (acoustic guitars, orchestral strings, pianos, plucks) for **Intro, Breakdowns, Build-Ups, and Outro** where they build contrast and hype without colliding with the Drop.

---

## 2. Portable Local Audio Toolchain

Run [check_env.py](./scripts/check_env.py) at the start of any session to verify available binaries and GPU acceleration (CUDA on Windows/Linux, MPS on Apple Silicon, or CPU fallback):

- **Python 3.10–3.12** with `torch`, `audio-separator`, `soundfile`, `scipy`, `numpy`
- **CLI Binaries** (auto-discovered via `PATH`, or overridden via env vars):
  - `ffmpeg` (`FFMPEG_BIN`) — WSOLA `atempo`, EBU R128 loudness/True Peak, MP3 encoding, ID3v2.3
  - `rubberband-r3` (`RUBBERBAND_BIN`) — Rubber Band v4 R3 Finer engine (`-3`, `-F`, `--pitch-hq`, `--window-long`, `--centre-focus`, `--timemap`)
  - `yt-dlp` (optional, for user-supplied permitted reference URLs; pass `--js-runtimes node:<path>` if required)
- **Local AI Models** (`MASHUP_MODELS_DIR`, defaults to `~/.audio-separator-models`, auto-downloaded by `audio-separator`):
  - `model_bs_roformer_ep_317_sdr_12.9755.ckpt` — Primary vocal/instrumental separator
  - `htdemucs_ft.yaml` — 4-stem (`Drums / Bass / Other / Vocals`) separator
  - `deverb_bs_roformer_8_384dim_10depth.ckpt` — Specialty de-reverb (**use sparingly; see Section 3B**)

---

## 3. Model & DSP Engine Decision Matrix

### A. Source Acquisition & Hybrid Mastering
- Always inspect true spectral bandwidth (`-55 dB` cutoff), RMS, and stereo width (`S/M`) before separating. Prefer `20 kHz` studio masters.
- **Hybrid 20 kHz Splicing**: If an Extended Mix source is bandwidth-limited (`~15–16 kHz`) while an official Radio/Original master is `20 kHz`, verify **bar-by-bar waveform correlation** first and crossfade ONLY inside bars where `corr > +0.90`.

### B. Stem Separation Protocol
- **Never Double-Limit**: Always separate stems from the **raw un-limited source**, NEVER from a previously mastered/soft-clipped/limited Extended Mix WAV.
- **Vocals & Backing**: Run [separate_stems.py](./scripts/separate_stems.py) (`BS-Roformer-1297`, full **FP32**, `overlap=8`) to resample cleanly to `48 kHz` float32 and apply exact least-squares inverse gain calibration (`residual <= -28 dB`).
- **4-Stem Drums/Bass/Other (`HTDemucs-FT`, `shifts=2`)**: Run ONLY on the already-vocal-stripped `*_inst48.wav` (never the raw mix) so extracted drum/guitar stems have zero vocal bleed.
- **Warning on `deverb_bs_roformer`**: Do **NOT** default to heavy `deverb` (`70–100%` dry) on reverberant rock/pop vocals—it collapses stereo vocal body into a narrow mono tube (`corrLR -> 0.997`, `S/M -> -28 dB`) and causes hollow/watery artifacts in sparse Breakdowns. Default to raw `BS-Roformer-1297` vocals; always A/B listen solo before blending any de-reverb (`<= 25–35%`).

### C. Time-Stretching & Pitch-Shifting Engine Selection
| Use Case | Preferred Engine & Flags | Why |
|---|---|---|
| **Vocal-only large tempo shift** (`>= ±8%` tempo, `0 st` pitch shift) | **FFmpeg Pure Time-Domain WSOLA** (`-af "atempo=<exact_ratio>"`) | Zero FFT phase-vocoder metallic/double-image blur; keeps sustained vowels solid in sparse Piano Breakdowns. |
| **Live-band vocal with human tempo drift** | **Per-section WSOLA `atempo`** (one unbroken take per section, verified against sister drum snares) | Locks every section `< 5 ms` without timemap phase warble or internal splices. |
| **Pitch-shifted vocals (`!= 0 st`)** | **Rubber Band v4 R3 Finer HQ + Formant** (`-3 -F --pitch-hq --centre-focus --ignore-clipping`) | **CRITICAL**: Never pass `-q` (causes hollow/watery smear) and **never drop `-F` on `±2 st` vocals** (dropping `-F` makes `+2 st` female vocals shrill/chipmunk and `-2 st` male vocals heavy/deep). |
| **Sustained orchestral strings / pads** | **Rubber Band v4 R3 Long Window HQ** (`-3 --pitch-hq --window-long --centre-focus --ignore-clipping`) | Eliminates bowing warble and metallic phase fizz on sustained harmonics. |
| **Polyphonic Drops / drums / small tempo shifts (`<= ±6%`)** | **Rubber Band v4 R3 Finer HQ** (`-3 --pitch-hq --centre-focus --ignore-clipping`) | Tightest kick/clap transients and stereo center focus. For DJ-set Post-Drop tempo ramps, fit a quadratic curve to kick edges and un-ramp with `--timemap` (never put `0 0` or `n_src` in `--timemap`). |

---

## 4. Standard 7-Phase Production Workflow

1. **Environment & Source Audit**: Run `scripts/check_env.py`, inspect source bandwidth/stereo width, and listen directly to both tracks to capture mood, lyrics, and iconic hooks.
2. **Musical & Micro-Timing Analysis**:
   - Run `scripts/analyze_mashup_pair.py` for linear-regressed true BPM (catches DJ-set drift like `131.964` vs `132.0`), dynamic tempo ramps, and a **12-semitone bar-by-bar chroma shift offset scan (`d = sB - sA`)** across Verses, Breakdowns, AND Drops—never trust a Verse key label alone. Prefer **symmetric bidirectional pitch shifts** (e.g., `-2 / +2 st` instead of `0 / +4 st`).
   - Measure `0.05–0.25`-bar `Sub_q` & `Vox_q` grids to catch **`.50` half-bar Drop/Breakdown phrase offsets** and vocal pickup anacruses.
3. **BPM, Key & Micro-Placement Audition**: Render 15–20s vocal-over-instrumental A/B shootouts across top candidate keys/BPMs (and `±0.10 / ±0.25`-bar micro-offsets when layering vocals onto another song's Breakdown) and listen directly before committing.
4. **GPU Separation & Precision Warping**: Separate raw un-limited sources via `scripts/separate_stems.py`. Warp stems using Section 3C flags. Verify exact sister-stem frame lengths, kick rising-edge alignment (`< 5 ms`), and **`dst_bar_anchor - src_bar_anchor ≡ 0 (mod 1.0)`** for every vocal section and echo tap (eliminates `±0.10 bar / ~187 ms` drift).
5. **Restrained Audiophile Mixing, Dynamic Headroom & Pocket Carving**:
   - **Tailored Vocal EQ**: Never apply one-size-fits-all presence/air boosts across pitched-up female and pitched-down male vocals. Preserve female chest warmth & tame `~5.2 kHz` edge; clean male `~320 Hz` low-mid & add natural `3.4 kHz` presence; use one transparent optical compressor (`~2.1:1`).
   - **Breakdown Dynamic Headroom**: Keep orchestral/synth Breakdowns **`-4` to `-6 dB` below Drop RMS** (and `Mid 280–2k` at least `-3 dB` below Drop `Mid`), lighten Drop-end `wash_out_tail` (`~0.50`) and vocal reverb send (`~0.055`, HPF `480 Hz`) over wet strings, and swell into Drop 2.
   - **Pre-Kick Complementary Stitching & Phase-Pure Automation**: Warp stems with `±1.0` bar continuous margins; join segments via `24 ms` overlapping complementary raised-cosine crossfades (`w_A + w_B ≡ 1.0`) centered `22 ms` BEFORE Beat 1. Never hard-switch `HTDemucs-FT` (`D+B+O`) into `BS-Roformer` instrumentals; use bit-exact 4-band splitting, morphing zero-phase LPF sweeps, and per-sample `np.interp` envelopes (`scripts/dsp_utils.py`).
   - **Adaptive Mid/Side Pocket Carving & Ducked Reverb**: Carve `-3.5` to `-4.2 dB` in **Mid (`1.2–4.8 kHz`)** (plus optional `-1.0..-1.2 dB` on Side `1.8–4.2 kHz` against wide strings) driven by smooth vocal activity—keeping `< 180 Hz` kick/sub 100% intact. Duck plate reverb `-10` to `-12 dB` under active vocals.
6. **Mastering & Dual-Format Export**:
   - Sub-bass mono `< 110 Hz`, mastering soft-clipper (`knee ~ -2.8 dBFS`), 4x oversampled lookahead True-Peak limiter (`ceiling = -0.58` to `-0.62 dBTP`).
   - **WAV (`48 kHz / 24-bit`)**: `-8.6` to `-9.0 LUFS`, `True Peak <= -0.50 dBTP`, `0` clipped samples.
   - **MP3 (`320 kbps CBR / 48 kHz`, ID3v2.3)**: Linear `-0.55` to `-1.10 dB` pre-encode MDCT headroom (no extra filters) enforcing `True Peak <= -0.50 dBTP`.
7. **Mandatory Full-Track Ear Audit & Hard QA Gates (Before Every Delivery)**:
   - Run `scripts/qa_audit.py` on BOTH final WAV and MP3, export overlapping ~55s audit MP3 slices covering `00:00` to end, and **listen directly to every slice** (if your agent runtime supports audio inspection; otherwise surface the slices for human listening review).
   - **All Hard Gates Must Pass**:
     - True Beat 1 kick `< 5 ms`, Claps/Snares on Beats `2 & 4`, every vocal phrase & echo tap locked `0 ± 3 ms` (`mod 1.0`).
     - Zero splice V-dips (`> -14 dB`), zero repeated Drop-end crash booms, Breakdown `Mid` below Drop `Mid`, zero DJ-set next-track bleed in Outro, zero isolated late-Outro FX.
     - Unintentional dual-vocal overlap `= 0.0 ms`, raw lead Outro vocal `= 0.0 ms`, zero vocal blur/shrillness/mud.
     - Verified `True Peak <= -0.50 dBTP` and `0` clipped samples on **BOTH** final WAV and MP3.

---

## 5. Vocal Clarity Troubleshooting (Macro Comparison Rule)

If a vocal sounds blurry, hollow, shrill, or buried—especially in sparse Breakdowns or Build-Ups—**never patch blindly with EQ**:
1. Measure `corrLR`, `Side/Mid` ratio, `-55 dB` bandwidth, spectral tilt (`1.8–5.5 kHz` vs `150–500 Hz`), and section `Mid` loudness side-by-side against the raw stem.
2. Export and listen **solo** to every stage in order: `Original Mix -> Raw BSR -> Deverb -> Stretched (R3 -3 -F --pitch-hq vs no-F vs WSOLA) -> Processed Bus`.
3. Fix the exact stage introducing the defect at the source (typically `-q` fast mode, dropped `-F` formant shift, `deverb` mono collapse, overly loud Breakdown midrange, or stacked reverb wash).
