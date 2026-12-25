# Changelog

All notable changes to **`music-mashup-studio`** are documented in this file.

## [v1.1.0] — 2026-12-25

### Added (`analyze_mashup_pair.py` P0 + P1 Upgrade)
- **Universal Audio/Video Format Decoding (FFmpeg Pipe Fallback)**: Automatically falls back to `ffmpeg` PCM piping when `soundfile` cannot read a container (`.m4a`, `.aac`, `.mp4`, `.webm`, `.opus`, etc.), plus `--start-sec` / `--end-sec` slicing to inspect regions of long DJ mixes directly without temporary files.
- **Wide-Range Dual-Mode BPM Engine (`65–180 BPM`)**: Combines full 1 ms kick rising-edge linear regression (2-pass iterative lock) with automatic full-band log-spectral-flux fallback (`--bpm-min`, `--bpm-max`) for kickless piano, acoustic, vocal, live-band rock, Trap (`~75 BPM`), and Drum & Bass (`~174 BPM`) tracks, including octave/half-time disambiguation.
- **16-Bar Sliding-Window Tempo-Drift Detector**: Scans local rhythmic windows (gated against the global energy floor to avoid false alarms on kickless Breakdowns) and classifies each track as `steady`, `slight_drift`, or `tempo_ramp_or_change` with exact local BPM maps.
- **Bass-Root & Phrase-Anchor Weighted Key + Per-Section Chord Mapping**: Switches to Pop/EDM natural-minor-friendly Sha'ath profiles weighted by low-end bass roots (`48–210 Hz`) and 4-bar phrase downbeats—accurately disambiguating relative major/minor pairs (e.g., `B minor 10A` vs `D major 10B`)—and outputs per-section keys and bar-by-bar major/minor triad progressions (`--section-bars`).

### Documentation
- Added dedicated bilingual **`Best Use Cases` / `适用场景`** sections to `README.md` and `README.zh-CN.md`.

### Verified
- Passed 7/7 synthetic edge-case tests (`Bm` vs `D major`, `75 BPM` Trap, `174 BPM` DnB, `110 BPM` kickless piano, `124→130 BPM` mid-track tempo shift, `.m4a` FFmpeg pipe) and 9 multi-genre real-world audio benchmarks (Progressive House, Pop Dance, Synthpop, Mandopop Live Rock, Midtempo, DJ-set `.webm` / `.aac` slices).

---

## [v1.0.0] — 2026-12-25

### Initial Open-Source Release
- Portable `music-mashup-studio` Agent Skill (`SKILL.md` v1.2 + `references/dsp-and-troubleshooting.md`).
- 5 cross-platform Python helper scripts (`check_env.py`, `separate_stems.py`, `analyze_mashup_pair.py`, `dsp_utils.py`, `qa_audit.py`), `requirements.txt`, and MIT License.
- Bilingual `README.md` / `README.zh-CN.md`, `docs/evolution-showcase.md` / `docs/evolution-showcase.zh-CN.md` (Levels 1 → 6), cover art, and verified acoustic metrics showcase chart.
