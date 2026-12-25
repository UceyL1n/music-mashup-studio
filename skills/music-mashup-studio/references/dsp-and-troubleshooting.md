# DSP & Troubleshooting Technical Reference

Companion reference for [SKILL.md](../SKILL.md). Load when configuring separation, warping, mixing, mastering, or forensic diagnostic scripts.

---

## 1. Environment Configuration (Cross-Platform)

All helper scripts in `../scripts/` auto-discover binaries on `PATH` and support environment variable overrides so no machine-specific paths are hardcoded:

| Variable | Default | Purpose |
|---|---|---|
| `MASHUP_MODELS_DIR` | `~/.audio-separator-models` | Local cache directory for `BS-Roformer-1297` & `HTDemucs-FT` weights |
| `FFMPEG_BIN` | `ffmpeg` on `PATH` | FFmpeg binary for WSOLA `atempo`, EBU R128 loudness, MP3 encoding |
| `RUBBERBAND_BIN` | `rubberband-r3` or `rubberband` on `PATH` | Rubber Band v4 R3 CLI binary |

Verify your setup first:
```bash
python scripts/check_env.py
```

### Optional Permitted Reference Acquisition (`yt-dlp`)
When working with user-permitted online references on platforms enforcing JS challenge solving (e.g., YouTube), pass `--js-runtimes node:<path_to_node>`:
```bash
yt-dlp --js-runtimes "node:/path/to/node" -f bestaudio -x --audio-format wav --audio-quality 0 -o "sources/%(title)s.%(ext)s" "<URL>"
```

---

## 2. Stem Separation Calibration (`BS-Roformer-1297` & `HTDemucs-FT`)

Always separate from **raw un-limited sources** in full FP32 (`use_autocast=False`, `overlap=8`) and calibrate least-squares inverse gain so `inst + vox` reconstructs the exact original amplitude:

```bash
python scripts/separate_stems.py input.wav --out-dir ./stems --tag trackA
# Add --four-stem to also run HTDemucs-FT (shifts=2) strictly on the vocal-stripped instrumental:
python scripts/separate_stems.py input.wav --out-dir ./stems --tag trackA --four-stem
```

Inverse gain calibration formula (after exact rational polyphase resampling to 48 kHz float32):
```python
scale = float(np.dot(ref.ravel(), sum_stems.ravel()) / (np.dot(sum_stems.ravel(), sum_stems.ravel()) + 1e-18))
# Expect residual <= -28 dB for BS-Roformer-1297 (often -45 to -55 dB), <= -19 dB for HTDemucs-FT
```

---

## 3. Hybrid 20 kHz Extended Mix Splicing Rule

When splicing a `20 kHz` Radio/Original master into a bandwidth-limited (`~15–16 kHz`) Extended Mix:
1. Find sample-exact offset via cross-correlation (`corr > 0.95` on the shared middle body).
2. Match amplitude via least-squares dot-product gain over the shared body.
3. **Mandatory Bar-by-Bar Correlation Check**: Compute waveform correlation per bar around Intro end and Outro start. Crossfade **ONLY** inside bars where `corr > +0.90` (never crossfade across divergent Extended Intro/Outro bars).

---

## 4. Time-Stretching & Pitch-Shifting Recipes

### A. Pure Time-Domain WSOLA for Large Vocal Speed-Ups (`ffmpeg atempo`)
Use for vocal-only shifts `>= ±8%` with `0` pitch shift to eliminate FFT phase-vocoder smear:
```python
tempo_factor = (t_anchor_b - t_anchor_a) / (n_bars * bar_target_sec)
subprocess.run([
    ffmpeg, "-y", "-loglevel", "error", "-i", in_wav,
    "-af", f"atempo={tempo_factor:.8f}",
    "-c:a", "pcm_f32le", "-ar", "48000", out_wav,
], check=True)
```
Stretch the sister isolated drum stem with the **exact same `tempo_factor`** and fold Beat 2 & Beat 4 snare peaks over 1 bar to micro-compensate `anchor_in_out` to `0.0 ms`.

### B. Rubber Band v4 R3 (`rubberband-r3`)
**NEVER use `-q` on final renders.** Always select the matching HQ preset:

```bash
# 1. Pitch-shifted vocals (ALWAYS keep -3 -F --pitch-hq!)
rubberband-r3 -3 -t <ratio> -p <st> -F --pitch-hq --centre-focus --ignore-clipping in.wav out.wav

# 2. Sustained orchestral strings / pads (eliminates bowing warble)
rubberband-r3 -3 -t <ratio> -p <st> --pitch-hq --window-long --centre-focus --ignore-clipping in.wav out.wav

# 3. Full instrumentals / drums / Drops (tight transients + clean harmonics)
rubberband-r3 -3 -t <ratio> -p <st> --pitch-hq --centre-focus --ignore-clipping in.wav out.wav
```

**CRITICAL `--timemap` Gotcha (DJ-Set Tempo Ramp Un-Ramping)**:
- Rubber Band v4 implicitly prepends `(0, 0)` and appends EOF. Putting `0 0` on line 1 or `n_src total_dst` on the last line triggers `0/0 = -nan(ind)` warnings and disables time-stretching.
- Always start `--timemap` at the first non-zero anchor (`s_in > 0, s_out > 0`), end strictly before `n_src`, and pass `-t <total_dst / n_src>`.
- For DJ-set Post-Drops that smoothly ramp tempo (e.g., `112.2 → 118.2 BPM`), fit a smooth quadratic curve `t(k) = a*k^2 + b*k + c` to kick rising edges and feed beat anchors into `--timemap` to restore constant BPM (`resid std < 2 ms`).

---

## 5. Studio Mixing, Dynamic Headroom & Mastering Checklist

- **Tailored Vocal Bus EQ (Gender / Pitch-Shift Direction)**:
  - *Pitched-up female (`+2 st`, `-3 -F --pitch-hq`)*: HPF `130 Hz`, `-1.2 dB @ 320 Hz`, gentle `+0.4 dB @ 3.6 kHz`, tame upper-mid edge `-0.8 dB @ 5.2 kHz`, `+0.5 dB` air shelf `@ 10 kHz`.
  - *Pitched-down male (`-2 st`, `-3 -F --pitch-hq`)*: HPF `125 Hz`, `-1.6 dB @ 320 Hz`, `+1.0 dB @ 3.4 kHz`, `+0.9 dB` air shelf `@ 9.5 kHz`.
  - Follow with one transparent sample-accurate optical compressor (`thresh ~ -19 dB`, `ratio 2.1:1`, `atk 14 ms`, `rel 145 ms`).
- **Breakdown Dynamic Headroom**:
  - Target Breakdown `Tot` `-4` to `-6 dB` below Drop (and `Mid 280–2k` at least `-3 dB` below Drop `Mid`).
  - On wide orchestral strings, apply `-2.2 dB @ 420 Hz`, `-1.8 dB @ 2.1 kHz`, `+1.8 dB` air shelf `@ 9.5 kHz`, and restrain Drop-end `wash_out_tail` (`rt60 ~ 2.3s`, `wet ~ 0.52`).
- **Adaptive Mid/Side Pocket Carving**:
  - Smooth vocal envelope (`atk=12ms, rel=155ms`) -> activity `0..1` over `[-32 dB, -15 dB]`.
  - Band-pass `inst_mid` (`1.2–4.8 kHz`) and subtract `(1 - 10**(-3.8..-4.2/20)) * v_act` (plus `-1.0..-1.2 dB` on `inst_side` `1.8–4.2 kHz` against wide strings). Preserves `< 180 Hz` kick/sub punch 100%.
- **Sidechain-Ducked Plate/Hall Reverb**:
  - IR: `1.45–1.65s` decay, `36–38 ms` pre-delay, HPF `420–480 Hz`, LPF `7200 Hz`, normalized to unity RMS energy.
  - Send `0.055–0.08x` (use `0.055x` over wet orchestral Breakdowns), ducked `-10` to `-12 dB` whenever lead vocal is active.
- **Mastering Chain**:
  1. Sub-bass mono `< 110 Hz` (4th-order zero-phase Butterworth).
  2. Transparent mastering soft-clipper (`tanh` excursion strictly above `0.72` / `-2.85 dBFS`).
  3. 4x oversampled lookahead True-Peak limiter (`ceiling = -0.58` to `-0.62 dBTP`, `lookahead = 4–5 ms`, `release = 70 ms`, target `Max GR <= 4 dB`).
  4. **Final Export Specs**:
     - WAV (`PCM_24`, 48 kHz): `-8.6` to `-9.0 LUFS`, `True Peak <= -0.50 dBTP`, `0` clipped samples.
     - MP3 (`libmp3lame`, `320k` CBR, 48 kHz, `-id3v2_version 3`): pass `-af "volume=-0.80dB"` up to `-1.10dB` (pure linear headroom, NO filters) and verify via `scripts/qa_audit.py` (`assert tp <= -0.50`).

---

## 6. Forensic Pitfalls & Battle-Tested DSP Patterns

1. **Pre-Kick Complementary Raised-Cosine Crossfade (Zero V-Dip Holes)**
   - Never fade Segment A to `0` and Segment B from `0` at the same sample `b2s(bar)`—it carves a `-18` to `-31 dB` silence notch through Beat 1's kick attack.
   - Warp stems with `±1.0` bar continuous margins and center a `24 ms` complementary raised-cosine crossfade (`w_in + w_out ≡ 1.0`) **`22 ms` BEFORE Beat 1** (`dsp_utils.place_seg`).
2. **True Beat 1, Half-Bar (`.50`) Offsets & `±0.10 Bar (~187 ms)` Drift Gate**
   - Confirm Claps/Snares (`1.2–4.2 kHz`, `0–45 ms` window) peak on **Beats `2 & 4`** (`10–20 dB` above Beats `1 & 3`) and harmonies change strictly on Beat 1.
   - EDM Drops & Breakdowns often sit on a `.50` half-bar offset relative to raw kick-grid `B0`. Measure `0.05–0.25`-bar `Sub_q` & `Vox_q` grids before placing sections.
   - Enforce exact beat-modulo math (`dst_bar_anchor - src_bar_anchor ≡ 0 mod 1.0`) for **both** vocals and Outro echo loops. A careless `0.10`-bar (`~187 ms`) mismatch sounds immediately off-groove to human ears.
3. **Bit-Exact 4-Band Split & Morphing Zero-Phase LPF Sweep (Zero Timbre Cliffs / Zipper Noise)**
   - Never hard-switch `HTDemucs-FT` (`D+B+O`) into `BS-Roformer` `inst` (`~2.1 dB` drop, `corr ~ 0.31`).
   - Split one phase-pure instrumental as `lp115`, `lp280 - lp115`, `lp1800 - lp280`, `sig - lp1800` (sums bit-identically) and cosine-morph between 3–4 zero-phase low-pass copies for filter sweeps (`dsp_utils.morph_lpf_sweep`).
   - Always interpolate control-rate envelopes per sample with `np.interp()` (never `np.repeat()`).
4. **Drop-End Crash Bar Substitution**
   - Beat 1 of the first bar after a Drop carries a `+4.5–8 dB` crash/stab tail. Inspect `Mid / Hi / Air` beat-by-beat; for mid-track Post-Drop continuation, swap only that crash bar with a later clean bar of the **same chord** (`chroma cosine >= 0.95`, zero next-track bleed).
5. **Bar-by-Bar 12-Semitone Chroma Shift Scan & Symmetric Key Lock**
   - Run `scripts/analyze_mashup_pair.py` across all 12 semitone offsets (`d = sB - sA`) over Verses, Breakdowns, AND Drops—never lock keys from a Verse tag alone. Split winning offsets symmetrically (`-2 / +2 st` instead of `0 / +4 st`) and A/B ear-audition top 2 candidates.
6. **Same-Source Real-Drum Outro & Atmospheric Climax Echo Fade-Out**
   - Always ear-audit DJ-set Post-Drops **solo**; discard immediately if the next track bleeds in.
   - Extract the main track's **own clean Drop drums** via `HTDemucs-FT` on the vocal-stripped Drop (`0%` bleed, 100% matched kick/clap/hat/room timbre), crossfade them in across the Drop's final bar (respecting early half-bar drop-outs), and verify the Drop's **exact measured chord cycle** for any fading Outro pad.
   - Remove any isolated late-Outro `shimmer` over near-silent drums.
   - For atmospheric climax echo fade-outs (`dsp_utils.add_atmospheric_echo_loop`), slice strictly the speech-free climax hook, lock Tap 1 to `+2.000` bars (`0.0 ms` kick/clap sync), and cascade 5 progressively darker/wider ping-pong taps (`LPF 6.2k → 1.4k Hz`, `HPF 240 → 480 Hz`, `3.2s` stereo hall IR) dissolving cleanly before the final 8 pure-drum bars.
7. **Lyrical Completeness & Natural Breath Spacing**
   - Do not chop a singer mid-phrase to chase `0.0 ms` overlap. When an original chorus elides into the next hook, borrow the **unbroken complete phrase with its natural breathing gap** from a clean Drop/Bridge take and allow a tasteful 1–2 word (`~0.5–0.9s`) handoff overlap over the incoming beat-locked lead.
8. **Handcrafted Club Drum Polish (Fallback When Real Drums Aren't Available)**
   - Match target `Hi ≈ -24..-30 dB`, `S/M ≈ -10..-15 dB`: scoop kick `140–270 Hz` boxiness (`-38%` bandpass subtraction), layer clap `850–9500 Hz` body + `4.5–14.5 kHz` air snap with `2.2 ms` L/R Haas stagger, widen metallic hi-hats (`4.8–17.5 kHz`) with stereo percussion room (`hp=550, lp=13500, width=1.25`), and fade Outro envelopes strictly monotonically to `0.0`.
