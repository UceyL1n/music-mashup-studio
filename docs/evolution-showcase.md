# Evolution Showcase — From Basic Splicing to Dual-ID Duet Mashups (Levels 1 → 6)

**English** | [简体中文](./evolution-showcase.zh-CN.md)

This document chronicles the six progressive real-world production challenges used to stress-test, critique, and refine **`music-mashup-studio` (v1.2)**. Every rule in [`SKILL.md`](../skills/music-mashup-studio/SKILL.md) and [`dsp-and-troubleshooting.md`](../skills/music-mashup-studio/references/dsp-and-troubleshooting.md) traces directly back to a real musical or acoustic failure caught by human ears in one of these stages.

- **NetEase Cloud Music Podcast (Complete 7/7 Tracks Live)**: [Antigravity Music Mashup Studio — Levels 1–6 Full Podcast](https://music.163.com/djradio?id=1606729994)
- **SoundCloud EP (4/7 Tracks Live)**: [Antigravity Music Mashup Studio — Evolution (Levels 1–6)](https://soundcloud.com/uceyl1n/sets/antigravity-mashup-evolution)
- **Acoustic Verification Summary**:

<div align="center">
  <img src="./assets/evolution_metrics.png" alt="Level 6 Verified Acoustic Engineering Metrics" width="100%" />
</div>

---

## Stage 1 — Level 1: Local Stem Separation & Faithful Remake

- **Track**: *Martin Garrix & Ed Sheeran - Repeat It w/ Repeat It (2015 Version) (Antigravity Mashup)*
- **Challenge**: Reconstruct a subtle stacked-version mashup from a year-end DJ mix using supplied studio masters.
- **Engineering Breakthrough**:
  - Replaced crude EQ filtering with a local GPU pipeline powered by **FP32 `BS-Roformer-1297` (`overlap=8`)**.
  - Introduced **exact least-squares inverse gain calibration** (`scale = dot(ref, vox+inst) / dot(vox+inst, vox+inst)`), pushing reconstruction residual below `-50 dB` (`-54.07 dB` verified on Level 6) so recombined stems stay faithful to the studio master.
- **Listen**: [NetEase Cloud Music Podcast (Full)](https://music.163.com/djradio?id=1606729994) *(Auto-restricted by Atlantic Records Content ID on SoundCloud)*

---

## Stage 2 — Levels 2A & 2B: Self-Sourcing, Time/Pitch Warping & Permanent Rules

### Level 2A (Low-Shift Remake)
- **Track**: *Martin Garrix & Saksham vs. AFROJACK, Martin Garrix, David Guetta & Amél - Ain't Letting Our Time Down (Falling Starr Mashup) [Antigravity Remake]*
- **Human-Ear Critique**: A brief `2:00–2:02` muddled vocal overlap stood out immediately, and clipped DJ-set edges lacked mixable tails.
- **Rules Forged**:
  1. **Zero Unintentional Vocal Overlap** — Hard-enforce `0.0 ms` simultaneous active lead vocals (`>-28 dB`) unless explicitly arranged as a duet.
  2. **Complete DJ-Mixable Extended Intro & Outro** — Always hunt for official Extended Mixes or craft clean progressive Intro/Outro extensions rather than copying clipped DJ-set durations.
- **Listen**: [NetEase Cloud Music Podcast (Full)](https://music.163.com/djradio?id=1606729994) *(Auto-restricted by Spinnin' Records Content ID on SoundCloud)*

### Level 2B (Large Tempo & Pitch Shift Remake)
- **Track**: *Owl City vs. Avicii - The Saltwater Days (Falling Starr Mashup) [Antigravity Remake]* — **[NetEase Podcast](https://music.163.com/djradio?id=1606729994)** · **[SoundCloud](https://soundcloud.com/uceyl1n/sets/antigravity-mashup-evolution)**
- **Human-Ear Critique**: After `01:33`, the stretched lead vocal sounded noticeably blurrier than Level 2A.
- **Forensic DSP Root Cause**:
  - Passing Rubber Band's `-q` (quick/low-latency) flag plus aggressive spectral processing degraded sustained vowels during large pitch/tempo shifts.
- **Engineering Breakthrough**:
  - Standardized **Rubber Band v4 R3 Finer HQ + Formant (`-3 -F --pitch-hq --centre-focus --ignore-clipping`)** and permanently banned `-q` on vocals.

---

## Stage 3 — Level 3: Live-Set Noise Rescue & Expressive Artistry

- **Track**: *Justin Bieber vs. The Knocks & Vicetone - Beauty and a Beat vs. Ride or Die (Vicetone Mashup) [Antigravity Remake]*
- **Challenge**: Replicate an unreleased live club mashup from a noisy live room recording (`480p` crowd/PA capture).
- **Human-Ear Critiques**:
  1. First render was technically clean ("by the book") but too sterile—stripping playful pickups (`"Owww!"`, `"Cause a-"`, Nicki Minaj's `"Uh!"`) and leaving long bare instrumental stretches felt dull.
  2. In v2, an isolated vocal shout `"Beauty and a Beat"` at `4:11` over the fading Outro felt like a sudden jump-scare.
- **Rules Forged**:
  - **Expressive Vocal Richness**: Keep lively pickups, ad-libs, and rap hooks whenever they lock cleanly on beat; build richer multi-layered Intro/Outro textures instead of bare loops.
  - **No Late-Outro Jump-Scares**: Raw lead vocals must end cleanly with the final climax (`0.0 ms` raw lead vocal inside the fading Outro).
- **Listen**: [NetEase Cloud Music Podcast (Full)](https://music.163.com/djradio?id=1606729994) *(Auto-restricted by RBMG/Def Jam Content ID on SoundCloud)*

---

## Stage 4 — Level 4: Zero-Reference Cross-Genre Creation (Progressive House × Mandopop Rock)

- **Track**: *Martin Garrix feat. Bonn vs. Escape Plan - No Sleep vs. 夜空中最亮的星 (DubVision Extended Mix) [Antigravity Mashup]* — **[NetEase Podcast](https://music.163.com/djradio?id=1606729994)** · **[SoundCloud](https://soundcloud.com/uceyl1n/sets/antigravity-mashup-evolution)**
- **Challenge**: Zero reference mashup—invent an original musical arrangement fusing a `128 BPM` festival Progressive House Extended Mix with an acoustic/rock Mandopop anthem recorded by a live band.
- **Human-Ear Critiques (3 Critical Rounds)**:
  1. **Medley Syndrome (`0:46–0:47`)**: Playing Song A's familiar Intro/Verse and then suddenly dropping into Song B's iconic Intro sounded like a jarring playlist switch—an aesthetic/identity flaw rather than a beat-grid bug.
  2. **Drop Clutter (`1:56+`)**: Layering Song B's competing instrumental over Song A's Drop muddied the midrange.
  3. **Macro Vocal Blur (`1:25–1:55`, `3:05–3:37`)**: The Mandopop vocal sounded conspicuously hollow and blurry during sparse Build-Ups/Verses compared to the crystal-clear *No Sleep* vocal.
- **Forensic DSP Root Cause**:
  - Over-applying `deverb_bs_roformer` (`70–100%` dry) collapsed the stereo vocal body into a narrow mono tube (`corrLR -> 0.997`, `S/M -> -28 dB`), and applying phase-vocoder stretching to a live band with natural human tempo drift created phasy double-imaging in sparse sections.
- **Engineering Breakthrough**:
  - Kept raw `BS-Roformer-1297` vocals (no destructive heavy `deverb`).
  - Switched `0 st` large-tempo-shift vocals to **per-section pure time-domain FFmpeg WSOLA (`atempo`)** calibrated against sister drum snares (`< 5 ms` alignment, zero FFT phase blur).
  - Enforced **Pure Single-Foundation Drops** and wove Song B's acoustic guitar motif gently into the Extended Intro (`Bars 1–16`) so the track felt like *one cohesive re-imagined song*.

---

## Stage 5 — Level 5: Open-Ended Mashup From an Unreleased DJ-Set ID

- **Track**: *Vicetone vs. Avicii - ID 2 vs. Waiting For Love (Antigravity Mashup)* — **[NetEase Podcast](https://music.163.com/djradio?id=1606729994)** · **[SoundCloud](https://soundcloud.com/uceyl1n/sets/antigravity-mashup-evolution)**
- **Challenge**: Zero prompt constraints—extract an unreleased ID directly from Vicetone's *2026 End of The Year Mix*, pick a compatible EDM counterpart from scratch, and produce a full Extended Mashup.
- **Human-Ear Critiques**:
  1. Early global vocal timing rushed the beat; repeating `~2s` heavy booms appeared every 8 bars (`~15s`) throughout the Intro, Breakdown, and Outro.
  2. Stripping Post-Drop 1 (`1:37–1:45`) down to bare drums tricked the ear into thinking the track was already ending early.
- **Forensic DSP Root Cause**:
  - Re-looping Bar 1 immediately after a Drop carried a massive `+4.5–8 dB` synth stab + crash tail baked into the first `2s` of that bar—turning every 8-bar loop boundary into a rhythmic "explosion".
- **Rules Forged**:
  - **Never Loop the Drop-End Crash Bar** — Use it once right after a Drop, then switch to a clean chroma-matched continuation bar (never strip a mid-track bridge down to bare drums).
  - **True Progressive DJ Extended Intro** — Start sparse (kick → hats → claps + Verse-chord pad) instead of full instrumentation at `0:00`.

---

## Stage 6 — Level 6: Dual-ID Orchestral Male/Female Duet Mashup (Flagship Validation)

- **Track**: *Vicetone - Kids Again vs. Last Of Us (ID3 vs. ID4) [Antigravity Mashup]* — **[NetEase Podcast](https://music.163.com/djradio?id=1606729994)** · **[SoundCloud](https://soundcloud.com/uceyl1n/sets/antigravity-mashup-evolution)**
- **Challenge**: Extract two unreleased IDs directly from a live year-end DJ mix (`ID3` at `125.000 BPM / Bm` male vocal + `ID4` at `131.9642 BPM / Gm` female vocal + orchestral strings, complete with DJ-set tempo drift and next-track Outro bleed) and fuse them into one seamless `128.000 BPM` festival Extended Mashup with an orchestral string bridge between Drop 1 and Drop 2.

### Quantitative Engineering Highlights (All Verified Real Measurements)

1. **DJ-Set Forensics & Seamless Stem-Boundary DSP**:
   - Linear kick-edge regression caught `ID4` running at non-integer `131.9642 BPM` (not `132.0`) plus a live DJ tempo ramp, solved via quadratic `--timemap` un-ramping.
   - Replacing hard stem switches with **bit-exact 4-band decomposition (`split_4band`) + morphing zero-phase LPF sweeps (`morph_lpf_sweep`) + stereo `wash_out_tail` reverb bridges** eliminated Intro/Outro timbre cliffs (healing an `-8.9 dB` boundary cliff down to `-1.4 dB`).
2. **12-Semitone Bar-by-Bar Chroma Shift Scan (`d = s4 − s3`)**:
   - Scanning all 13 pitch-shift offsets (`-6` to `+6 st`) proved `d = +4` (`cos = 0.910`, vs `0.808` unshifted) as the clear global harmonic peak—achieved via **minimal symmetric shift** (`ID3 -2 st`, `ID4 +2 st` → unified **`C major / A minor`**).
3. **Breakdown Midrange Dynamic Headroom**:
   - In v1, the `2:00–2:15` orchestral string bridge measured `Tot = -12.5 dB / Mid = -14.5 dB` (`+1.8 dB` *louder* in the midrange than v1's Drop 1 Mid at `-16.3 dB`!), flattening Drop 2's impact.
   - Re-warping strings with `--window-long`, carving midrange clutter, lightening reverb wash, and swelling smoothly into Drop 2 brought the v5 master bridge down to `Tot = -16.9 dB / Mid = -19.1 dB` (`-3.3 dB` below v5 Drop 1 Mid `-15.8 dB` and `-2.8 dB` below v5 Drop 2 Mid `-16.3 dB`).
4. **Vocal Formant Preservation (`1.8–5.5 kHz − 150–500 Hz` Spectral Tilt)**:
   - Dropping `-F` on `±2 st` vocals caused the `+2 st` female vocal to turn shrill (`RAW -8.0 dB` → `No -F -7.4 dB`) and the `-2 st` male vocal to sound heavy/muddy (`RAW -0.7 dB` → `No -F -2.8 dB`).
   - Restoring **`-3 -F --pitch-hq`** with voice-tailored EQ delivered warm female clarity (`-9.5 dB`) and crisp natural male presence (`+0.3 dB`).
5. **Lyrical Integrity, Micro-Beat Lock & Clean Real-Drum Outro**:
   - Preserved the natural breathing gap before the male phrase completion `"baby, can we go back!"` instead of chopping `"Can we—"` mid-word.
   - Discarded the DJ-set Post-Drop entirely after solo ear-audit detected next-track bleed at `3:00–3:12`; ran `HTDemucs-FT` (`shifts=2`) directly on **already-vocal-stripped Drop 2** to obtain `100%` timbre-matched real Outro drums with `0%` bleed.
   - Locked the `2:15–2:25` female string-bridge phrasing and the ping-pong `"the last of us"` atmospheric echo fade-out strictly to the bar grid (`dst_bar_anchor - src_bar_anchor ≡ 0 mod 1.0`, `0 ± 3 ms`).

### Final Master QA Scorecard (Level 6)

| Metric | WAV (`48 kHz / 24-bit`) | MP3 (`320 kbps CBR`) | Hard Gate |
|---|---|---|---|
| **Duration** | `3:31.80` (`128.000 BPM`) | `3:31.80` (`128.000 BPM`) | Extended DJ Mixable |
| **Integrated Loudness** | `-8.89 LUFS` | `-9.99 LUFS` | Club EDM Target |
| **Loudness Range (LRA)** | `8.50 LU` | `8.50 LU` | Dynamic Contrast |
| **True Peak** | **`-0.59 dBTP`** | **`-0.87 dBTP`** | **`<= -0.50 dBTP` PASS** |
| **Clipped Samples** | **`0`** | **`0`** | **`= 0` PASS** |
| **BS-Roformer Calibration Residual** | `-54.07 dB` | — | `<= -28 dB` PASS |
| **Raw Outro Lead Vocal / Late Echo Tail** | `0.0 ms` / `0.0 ms` (`>3:22.5`) | `0.0 ms` / `0.0 ms` | **`= 0.0 ms` PASS** |
