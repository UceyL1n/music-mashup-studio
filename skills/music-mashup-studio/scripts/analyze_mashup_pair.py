#!/usr/bin/env python3
"""
analyze_mashup_pair.py (v1.1.0) — Studio musical, tempo-drift & harmonic analyzer.

Performs:
  1. Universal audio/video loading via soundfile with automatic FFmpeg pipe
     fallback (.m4a, .aac, .mp4, .webm, .opus, etc.) and optional time slicing.
  2. Multi-band BPM & grid detection (--bpm-min..--bpm-max, default 65-180 BPM)
     combining 45-130 Hz kick rising-edge regression with automatic full-band
     log-spectral-flux fallback for kickless/piano/vocal/acoustic tracks.
  3. 16-bar sliding-window local BPM drift detector (catches live-band tempo
     drift and DJ-set Post-Drop tempo ramps).
  4. Bass-root & phrase-anchor weighted Krumhansl-Schmuckler key detection
     (disambiguates relative major/minor pairs like Bm 10A vs D major 10B) plus
     per-section key & triad chord progression mapping.
  5. Full-track 12-semitone bar-by-bar chroma shift offset scan (d = sB - sA)
     across two tracks, recommending minimal symmetric bidirectional pitch
     shifts (e.g., -2 / +2 st instead of 0 / +4 st) and midpoint BPM.
"""
import argparse
import json
import os
import shutil
import subprocess
from math import gcd

import numpy as np
import soundfile as sf
from scipy.signal import butter, correlate, resample_poly, sosfiltfilt

SR = 48000
NOTES = ["C", "C#", "D", "Eb", "E", "F", "F#", "G", "Ab", "A", "Bb", "B"]
CAMELOT_MAJ = ["8B", "3B", "10B", "5B", "12B", "7B", "2B", "9B", "4B", "11B", "6B", "1B"]
CAMELOT_MIN = ["5A", "12A", "7A", "2A", "9A", "4A", "11A", "6A", "1A", "8A", "3A", "10A"]
# Sha'ath (KeyFinder) Pop/EDM profiles — properly weights natural-minor b7 (Aeolian)
# while preserving sharp major/minor separation across modern EDM, Pop, and Rock.
MAJ_P = np.array([6.6, 2.0, 3.5, 2.3, 4.6, 4.0, 2.5, 5.2, 2.4, 3.7, 2.3, 3.4], dtype="float64")
MIN_P = np.array([6.5, 2.7, 3.5, 5.4, 2.6, 3.5, 2.5, 5.2, 4.0, 2.7, 4.3, 2.6], dtype="float64")

# Precompute 24 normalized triad templates (12 major, 12 minor)
_MAJ_TRIAD = np.zeros(12, dtype="float64")
_MAJ_TRIAD[[0, 4, 7]] = [1.0, 0.78, 0.82]
_MAJ_TRIAD /= np.linalg.norm(_MAJ_TRIAD)

_MIN_TRIAD = np.zeros(12, dtype="float64")
_MIN_TRIAD[[0, 3, 7]] = [1.0, 0.78, 0.82]
_MIN_TRIAD /= np.linalg.norm(_MIN_TRIAD)


def resolve_ffmpeg(ffmpeg_arg: str | None) -> str | None:
    if ffmpeg_arg and os.path.exists(ffmpeg_arg):
        return ffmpeg_arg
    env_ff = os.environ.get("FFMPEG_BIN")
    if env_ff and os.path.exists(env_ff):
        return env_ff
    return shutil.which("ffmpeg")


def load_48k_mono(
    path: str,
    ffmpeg_bin: str | None = None,
    start_sec: float | None = None,
    end_sec: float | None = None,
) -> tuple[np.ndarray, str]:
    """Loads any audio/video file to 48 kHz float32 mono. Returns (mono, loader_used)."""
    try:
        info = sf.info(path)
        sr = info.samplerate
        f0 = int(round(start_sec * sr)) if start_sec is not None else 0
        f1 = int(round(end_sec * sr)) if end_sec is not None else None
        y, sr = sf.read(path, start=max(0, f0), stop=f1, dtype="float32", always_2d=True)
        m = y.mean(axis=1)
        if sr != SR:
            g = gcd(SR, sr)
            m = resample_poly(m, SR // g, sr // g).astype("float32")
        return m, "soundfile"
    except Exception as sf_err:
        ff = resolve_ffmpeg(ffmpeg_bin)
        if not ff:
            raise RuntimeError(
                f"soundfile could not read '{path}' ({sf_err}) and ffmpeg was not found on PATH or --ffmpeg."
            ) from sf_err
        cmd = [ff, "-v", "error"]
        if start_sec is not None:
            cmd += ["-ss", f"{start_sec:.4f}"]
        cmd += ["-i", path]
        if end_sec is not None:
            dur = max(0.0, end_sec - (start_sec or 0.0))
            cmd += ["-t", f"{dur:.4f}"]
        cmd += ["-vn", "-ac", "1", "-ar", str(SR), "-f", "f32le", "pipe:1"]
        res = subprocess.run(cmd, capture_output=True)
        if res.returncode != 0 or not res.stdout:
            err = res.stderr.decode("utf-8", errors="replace").strip()
            raise RuntimeError(f"ffmpeg decode failed for '{path}': {err}") from sf_err
        m = np.frombuffer(res.stdout, dtype=np.float32).copy()
        return m, "ffmpeg_pipe"


def _compute_kick_onset_1ms(mono: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Returns (rms_1ms, onset_1ms) for 45-130 Hz kick band."""
    if len(mono) < 256:
        z = np.zeros(max(1, len(mono) // 48), dtype="float64")
        return z, z
    yk = sosfiltfilt(butter(4, [45.0, 130.0], "bandpass", fs=SR, output="sos"), mono)
    step = 48  # 1 ms
    n_fr = len(yk) // step
    rms = np.sqrt(np.mean(yk[: n_fr * step].reshape(n_fr, step) ** 2, axis=1) + 1e-18).astype("float64")
    onset = np.maximum(0.0, np.diff(rms, prepend=rms[0]))
    return rms, onset


def _compute_spectral_flux_10ms(mono: np.ndarray) -> np.ndarray:
    """Computes log-compressed positive spectral flux (60-8000 Hz) at 10 ms resolution."""
    hop = 480  # 10 ms at 48 kHz
    nfft = 2048
    if len(mono) < nfft + hop:
        return np.zeros(max(1, len(mono) // hop), dtype="float64")
    n_frames = (len(mono) - nfft) // hop + 1
    idx = np.arange(nfft)[None, :] + np.arange(n_frames)[:, None] * hop
    win = np.hanning(nfft).astype("float32")
    frames = mono[idx] * win[None, :]
    spec = np.abs(np.fft.rfft(frames, axis=1))
    freqs = np.fft.rfftfreq(nfft, 1.0 / SR)
    mk = (freqs >= 60.0) & (freqs <= 8000.0)
    log_mag = np.log1p(10.0 * spec[:, mk].astype("float64"))
    diff = np.maximum(0.0, np.diff(log_mag, axis=0, prepend=log_mag[:1]))
    flux = diff.mean(axis=1)
    # Remove slow DC baseline so autocorrelation focuses on rhythmic transients
    k_w = min(len(flux), 51)
    if k_w >= 5:
        kernel = np.ones(k_w, dtype="float64") / k_w
        ma = np.convolve(flux, kernel, mode="same")
        flux = np.maximum(0.0, flux - 0.85 * ma)
    return flux


def _pick_bpm_from_onset(
    onset: np.ndarray,
    frame_ms: float,
    bpm_min: float,
    bpm_max: float,
) -> tuple[float, float]:
    """O(N log N) comb-scored autocorrelation with half/double octave disambiguation.

    Returns (estimated_bpm, periodicity_strength_0_to_1).
    """
    n = len(onset)
    lag_lo = max(2, int(round(60000.0 / bpm_max / frame_ms)))
    lag_hi = int(round(60000.0 / bpm_min / frame_ms))
    if n <= lag_lo + 4 or float(np.std(onset)) < 1e-12:
        return 128.0, 0.0

    centered = onset - onset.mean()
    ac_full = correlate(centered, centered, mode="full", method="fft")[n - 1 :]
    ac0 = float(ac_full[0]) + 1e-18
    ac = ac_full / ac0
    lag_hi = min(lag_hi, len(ac) - 1)
    if lag_hi <= lag_lo:
        return 128.0, 0.0

    lags = np.arange(lag_lo, lag_hi + 1)
    bpms = 60000.0 / (lags * frame_ms)

    # Multi-harmonic comb score (1x + 2x + 4x period) with gentle tempo prior around 120 BPM
    s1 = ac[lags]
    s2 = np.array([ac[2 * L] if 2 * L < len(ac) else 0.0 for L in lags])
    s4 = np.array([ac[4 * L] if 4 * L < len(ac) else 0.0 for L in lags])
    comb = 0.55 * s1 + 0.30 * s2 + 0.15 * s4
    prior = np.exp(-0.5 * (np.log2(bpms / 118.0) / 0.55) ** 2)
    scored = comb * (0.82 + 0.18 * prior)

    best_idx = int(np.argmax(scored))
    best_lag = int(lags[best_idx])
    best_strength = float(max(0.0, ac[best_lag]))

    # Octave disambiguation:
    # - In the half-time danger zone (<= 95 BPM, e.g. DnB 174 mislocked at 87),
    #   a genuine pulse at half-lag (ac >= 0.32 * peak and >= 0.15) signals 2x BPM.
    # - Above 95 BPM, require a very strong half-lag (>= 0.78 * peak) to double.
    half_lag = int(round(best_lag / 2.0))
    cand_bpm = 60000.0 / (best_lag * frame_ms)
    if half_lag >= lag_lo and half_lag < len(ac):
        ratio_thr = 0.32 if cand_bpm <= 95.0 else 0.78
        abs_thr = 0.15 if cand_bpm <= 95.0 else 0.18
        if ac[half_lag] >= ratio_thr * max(ac[best_lag], 1e-9) and ac[half_lag] >= abs_thr:
            best_lag = half_lag
            best_strength = float(max(0.0, ac[best_lag]))

    # Quadratic peak refinement around best_lag for sub-frame BPM estimate
    if 1 <= best_lag < len(ac) - 1:
        y0, y1, y2 = float(ac[best_lag - 1]), float(ac[best_lag]), float(ac[best_lag + 1])
        denom = y0 - 2.0 * y1 + y2
        if abs(denom) > 1e-12:
            delta = np.clip(0.5 * (y0 - y2) / denom, -0.5, 0.5)
            best_lag_f = best_lag + float(delta)
        else:
            best_lag_f = float(best_lag)
    else:
        best_lag_f = float(best_lag)

    return float(60000.0 / (best_lag_f * frame_ms)), best_strength


def _regress_grid(
    rms: np.ndarray,
    onset: np.ndarray,
    frame_ms: float,
    nominal_bpm: float,
    win_ms: float = 40.0,
    inlier_ms: float = 12.0,
    min_rms_thr: float | None = None,
    passes: int = 2,
) -> tuple[float, float, float, int]:
    """Iterative beat-edge linear grid lock. Returns (bpm, beat0_sec, std_ms, n_inliers)."""
    cur_bpm = float(nominal_bpm)
    thr = float(min_rms_thr) if min_rms_thr is not None else float(np.percentile(rms, 65))
    win_fr = max(2, int(round(win_ms / frame_ms)))
    back_fr = max(1, int(round(18.0 / frame_ms)))
    dur_s = len(onset) * (frame_ms / 1000.0)

    best_out = (cur_bpm, 0.0, 99.9, 0)
    for _ in range(max(1, passes)):
        per = 60.0 / cur_bpm
        nb = max(2, int(round(per * 1000.0 / frame_ms)))
        if len(onset) < nb * 2:
            return best_out

        fold = np.zeros(nb, dtype="float64")
        np.add.at(fold, np.arange(len(onset)) % nb, onset)
        t_init = (int(np.argmax(fold)) % nb) * (frame_ms / 1000.0)

        ks, ts = [], []
        n_beats = int((dur_s - t_init) / per)
        for k in range(max(0, n_beats)):
            t_exp = t_init + k * per
            ei = int(round(t_exp * 1000.0 / frame_ms))
            lo, hi = max(0, ei - win_fr), min(len(rms), ei + win_fr)
            if hi > lo and rms[lo:hi].max() > thr:
                pk = lo + int(np.argmax(rms[lo:hi]))
                s0 = max(lo, pk - back_fr)
                ed = s0 + int(np.argmax(onset[s0 : pk + 1]))
                t_ed = ed * (frame_ms / 1000.0)
                if abs(t_ed - t_exp) < (win_ms / 1000.0):
                    ks.append(k)
                    ts.append(t_ed)

        if len(ks) < 8:
            return (cur_bpm, float(t_init), 99.9, len(ks)) if best_out[3] == 0 else best_out

        ks_arr, ts_arr = np.array(ks, dtype="float64"), np.array(ts, dtype="float64")
        m, c = np.polyfit(ks_arr, ts_arr, 1)
        resid = (ts_arr - (m * ks_arr + c)) * 1000.0
        inl = np.abs(resid) < inlier_ms
        n_inl = int(np.sum(inl))
        if n_inl >= 8:
            m, c = np.polyfit(ks_arr[inl], ts_arr[inl], 1)
            resid = (ts_arr[inl] - (m * ks_arr[inl] + c)) * 1000.0
        cur_bpm = float(60.0 / m)
        best_out = (cur_bpm, float(c % m), float(np.std(resid)), max(n_inl, len(ks)))
    return best_out


def estimate_bpm_and_grid(
    mono: np.ndarray,
    nominal_bpm: float | None = None,
    bpm_min: float = 65.0,
    bpm_max: float = 180.0,
) -> dict:
    """Estimates true BPM, Beat 1 offset, jitter std, method, and local BPM drift windows."""
    kick_rms, kick_onset = _compute_kick_onset_1ms(mono)
    flux_10ms = _compute_spectral_flux_10ms(mono)

    # Check whether the 45-130 Hz band actually carries real kick/bass energy (filters kickless piano/acoustics)
    kick_ratio = float(np.sqrt(np.mean(kick_rms**2)) / (np.sqrt(np.mean(mono.astype("float64") ** 2)) + 1e-12))
    has_real_kick = kick_ratio >= 0.12

    if nominal_bpm is None:
        bpm_f, str_f = _pick_bpm_from_onset(flux_10ms, 10.0, bpm_min, bpm_max)
        if has_real_kick:
            # Full 1 ms FFT autocorrelation preserves exact sub-0.1 BPM precision on EDM kicks
            bpm_k, str_k = _pick_bpm_from_onset(kick_onset, 1.0, bpm_min, bpm_max)
        else:
            bpm_k, str_k = bpm_f, 0.0

        # Use kick_edge only when low-end has real energy AND strong steady periodicity
        if has_real_kick and str_k >= 0.22 and str_k >= 0.72 * str_f:
            use_kick = True
            nom = bpm_k
        else:
            use_kick = False
            nom = bpm_f
    else:
        nom = float(nominal_bpm)
        if has_real_kick:
            _, str_k = _pick_bpm_from_onset(kick_onset, 1.0, max(40.0, nom * 0.75), nom * 1.25)
            use_kick = str_k >= 0.15
        else:
            use_kick = False

    if use_kick:
        bpm, beat0, std_ms, n_inl = _regress_grid(kick_rms, kick_onset, 1.0, nom, win_ms=40.0, inlier_ms=10.0, passes=2)
        method = "kick_edge"
        if n_inl < 10 or std_ms > 15.0:
            fbpm, fbeat0, fstd, finl = _regress_grid(flux_10ms, flux_10ms, 10.0, nom, win_ms=55.0, inlier_ms=18.0, passes=2)
            if finl >= 8 and fstd < std_ms:
                bpm, beat0, std_ms, n_inl = fbpm, fbeat0, fstd, finl
                method = "spectral_flux"
    else:
        bpm, beat0, std_ms, n_inl = _regress_grid(flux_10ms, flux_10ms, 10.0, nom, win_ms=55.0, inlier_ms=18.0, passes=2)
        method = "spectral_flux"

    # 16-bar sliding-window local BPM drift analysis (step 8 bars)
    # Uses GLOBAL energy floor so kickless Breakdowns are skipped instead of producing false drift.
    bar_s = 4.0 * 60.0 / max(bpm, 1.0)
    total_bars = int((len(mono) / SR - beat0) / bar_s)
    local_windows = []
    if total_bars >= 20:
        win_bars = 16
        step_bars = 8
        use_rms = kick_rms if method == "kick_edge" else flux_10ms
        use_on = kick_onset if method == "kick_edge" else flux_10ms
        f_ms = 1.0 if method == "kick_edge" else 10.0
        global_rms_thr = float(np.percentile(use_rms, 60))
        lo_hint = max(bpm_min, bpm * 0.88)
        hi_hint = min(bpm_max, bpm * 1.12)

        starts = list(range(0, max(1, total_bars - win_bars + 1), step_bars))
        if starts[-1] + win_bars < total_bars - 2:
            starts.append(total_bars - win_bars)

        for b0 in starts:
            b1 = b0 + win_bars
            t0_w = beat0 + b0 * bar_s
            t1_w = beat0 + b1 * bar_s
            i0 = max(0, int(round(t0_w * 1000.0 / f_ms)))
            i1 = min(len(use_on), int(round(t1_w * 1000.0 / f_ms)))
            if i1 - i0 < int(round(8.0 * bar_s * 1000.0 / f_ms)):
                continue
            seg_on = use_on[i0:i1]
            seg_rms = use_rms[i0:i1]
            # Skip quiet/kickless Breakdown windows that sit below the global rhythmic floor
            if float(np.percentile(seg_rms, 90)) < global_rms_thr:
                continue
            loc_nom, loc_str = _pick_bpm_from_onset(seg_on, f_ms, lo_hint, hi_hint)
            if loc_str < 0.20:
                continue
            lbpm, _, lstd, linl = _regress_grid(
                seg_rms, seg_on, f_ms, loc_nom,
                win_ms=36.0 if f_ms == 1.0 else 50.0,
                inlier_ms=9.0 if f_ms == 1.0 else 15.0,
                min_rms_thr=global_rms_thr,
                passes=2,
            )
            max_lstd = 5.5 if f_ms == 1.0 else 11.0
            if linl >= 24 and lstd < max_lstd and lo_hint <= lbpm <= hi_hint:
                local_windows.append({
                    "bar_start": b0,
                    "bar_end": b1,
                    "start_sec": round(t0_w, 2),
                    "end_sec": round(t1_w, 2),
                    "bpm": round(lbpm, 3),
                    "std_ms": round(lstd, 2),
                })

    if len(local_windows) >= 2:
        bpms_w = [w["bpm"] for w in local_windows]
        drift_range = round(float(max(bpms_w) - min(bpms_w)), 3)
    else:
        drift_range = 0.0

    if drift_range <= 0.35:
        stability = "steady"
    elif drift_range <= 1.20:
        stability = "slight_drift"
    else:
        stability = "tempo_ramp_or_change"

    return {
        "true_bpm": float(bpm),
        "beat0_sec": float(beat0),
        "grid_std_ms": float(std_ms),
        "bpm_method": method,
        "tempo_stability": stability,
        "bpm_drift_range": drift_range,
        "local_bpm_windows": local_windows,
    }


def _chroma_band(seg: np.ndarray, f_lo: float, f_hi: float) -> np.ndarray:
    n = len(seg)
    if n < 2048:
        return np.zeros(12, dtype="float64")
    spec = np.abs(np.fft.rfft(seg.astype("float64") * np.hanning(n)))
    fr = np.fft.rfftfreq(n, 1.0 / SR)
    mk = (fr >= f_lo) & (fr <= f_hi)
    if not np.any(mk):
        return np.zeros(12, dtype="float64")
    midi = 69.0 + 12.0 * np.log2(np.maximum(fr[mk], 1.0) / 440.0)
    pc = np.round(midi).astype(int) % 12
    wt = (np.abs(midi - np.round(midi)) < 0.30).astype("float64")
    c = np.zeros(12, dtype="float64")
    np.add.at(c, pc, spec[mk] * wt)
    norm = float(np.linalg.norm(c))
    return c / (norm + 1e-12) if norm > 1e-12 else c


def chroma_of_segment(seg: np.ndarray) -> np.ndarray:
    """Full harmonic chroma (75-2400 Hz), L2-normalized."""
    return _chroma_band(seg, 75.0, 2400.0)


def bar_chromas(mono: np.ndarray, bpm: float, t0: float, max_bars: int = 256) -> np.ndarray:
    bar_s = 4.0 * 60.0 / bpm
    n_bars = min(max_bars, int((len(mono) / SR - t0) / bar_s))
    arr = [
        chroma_of_segment(mono[int((t0 + b * bar_s) * SR) : int((t0 + (b + 1) * bar_s) * SR)])
        for b in range(max(1, n_bars))
    ]
    return np.array(arr)


def bar_chromas_with_bass(mono: np.ndarray, bpm: float, t0: float, max_bars: int = 256) -> tuple[np.ndarray, np.ndarray]:
    """Returns (full_chromas [B,12], bass_chromas [B,12]) across bars."""
    bar_s = 4.0 * 60.0 / bpm
    n_bars = max(1, min(max_bars, int((len(mono) / SR - t0) / bar_s)))
    c_full, c_bass = [], []
    for b in range(n_bars):
        seg = mono[int((t0 + b * bar_s) * SR) : int((t0 + (b + 1) * bar_s) * SR)]
        c_full.append(_chroma_band(seg, 75.0, 2400.0))
        # Bass-root chroma (48-210 Hz) favors fundamental root notes over upper harmonics
        c_bass.append(_chroma_band(seg, 48.0, 210.0))
    return np.array(c_full), np.array(c_bass)


def detect_key(
    ch_mean: np.ndarray,
    bass_mean: np.ndarray | None = None,
    phrase_bass_mean: np.ndarray | None = None,
) -> list[dict]:
    """Bass-root & phrase-anchor weighted Krumhansl-Schmuckler key detector.

    Preserves standard KS scale accuracy while disambiguating relative major/minor
    keys (e.g., Bm 10A vs D major 10B) using low-end tonic and 4-bar downbeat roots.
    """
    if float(np.std(ch_mean)) < 1e-12:
        return [{"key": "Unknown (no harmonic content)", "camelot": "--", "corr": 0.0, "score": 0.0}]

    b_norm = None
    if bass_mean is not None and float(np.sum(bass_mean)) > 1e-9:
        b_norm = bass_mean / (float(np.sum(bass_mean)) + 1e-12)

    p_norm = None
    if phrase_bass_mean is not None and float(np.sum(phrase_bass_mean)) > 1e-9:
        p_norm = phrase_bass_mean / (float(np.sum(phrase_bass_mean)) + 1e-12)

    cands = []
    for k in range(12):
        r_maj = float(np.corrcoef(ch_mean, np.roll(MAJ_P, k))[0, 1])
        r_min = float(np.corrcoef(ch_mean, np.roll(MIN_P, k))[0, 1])

        bass_bonus = 0.0
        if b_norm is not None:
            tonic_share = float(b_norm[k]) + 0.30 * float(b_norm[(k + 7) % 12])
            bass_bonus += 0.36 * (tonic_share - (1.30 / 12.0))
        if p_norm is not None:
            phrase_share = float(p_norm[k])
            bass_bonus += 0.42 * (phrase_share - (1.0 / 12.0))

        cands.append({
            "key": f"{NOTES[k]} major",
            "camelot": CAMELOT_MAJ[k],
            "corr": round(r_maj, 3),
            "score": round(r_maj + bass_bonus, 3),
        })
        cands.append({
            "key": f"{NOTES[k]} minor",
            "camelot": CAMELOT_MIN[k],
            "corr": round(r_min, 3),
            "score": round(r_min + bass_bonus, 3),
        })
    return sorted(cands, key=lambda x: (-x["score"], -x["corr"]))[:3]


def estimate_bar_chord(c_full: np.ndarray, c_bass: np.ndarray) -> str:
    """Estimates the best-matching major/minor triad for a single bar."""
    if float(np.linalg.norm(c_full)) < 1e-9:
        return "N.C."
    best_name, best_sc = "N.C.", -1e9
    b_sum = float(np.sum(c_bass)) + 1e-12
    for k in range(12):
        b_root = float(c_bass[k]) / b_sum
        sc_maj = float(np.dot(c_full, np.roll(_MAJ_TRIAD, k))) + 0.38 * b_root
        sc_min = float(np.dot(c_full, np.roll(_MIN_TRIAD, k))) + 0.38 * b_root
        if sc_maj > best_sc:
            best_sc = sc_maj
            best_name = NOTES[k]
        if sc_min > best_sc:
            best_sc = sc_min
            best_name = f"{NOTES[k]}m"
    return best_name


def analyze_sections(
    c_full: np.ndarray,
    c_bass: np.ndarray,
    bpm: float,
    beat0: float,
    section_bars: int = 8,
) -> list[dict]:
    """Computes per-section key and bar-by-bar chord sequence across the track."""
    n_bars = len(c_full)
    bar_s = 4.0 * 60.0 / max(bpm, 1.0)
    sections = []
    for b0 in range(0, n_bars, section_bars):
        b1 = min(n_bars, b0 + section_bars)
        if b1 - b0 < min(4, n_bars):
            continue
        cf_s = c_full[b0:b1]
        cb_s = c_bass[b0:b1]
        pb_s = cb_s[0::4] if len(cb_s) >= 4 else cb_s[:1]
        k_top = detect_key(cf_s.mean(axis=0), cb_s.mean(axis=0), pb_s.mean(axis=0))[0]
        chords = [estimate_bar_chord(cf_s[i], cb_s[i]) for i in range(len(cf_s))]
        sections.append({
            "bar_start": b0,
            "bar_end": b1,
            "start_sec": round(beat0 + b0 * bar_s, 2),
            "end_sec": round(beat0 + b1 * bar_s, 2),
            "key": k_top["key"],
            "camelot": k_top["camelot"],
            "chords": " - ".join(chords),
        })
    return sections


def symmetric_split(d: int) -> tuple[int, int]:
    """Splits net pitch difference d = shift_B - shift_A symmetrically (minimal shift per track)."""
    shift_b = int(np.ceil(d / 2.0)) if d >= 0 else int(np.floor(d / 2.0))
    shift_a = shift_b - d
    return shift_a, shift_b


def analyze_single_track(
    path: str,
    nominal_bpm: float | None,
    bpm_min: float,
    bpm_max: float,
    max_bars: int,
    section_bars: int,
    ffmpeg_bin: str | None,
    start_sec: float | None = None,
    end_sec: float | None = None,
) -> tuple[dict, np.ndarray]:
    mono, loader = load_48k_mono(path, ffmpeg_bin=ffmpeg_bin, start_sec=start_sec, end_sec=end_sec)
    grid = estimate_bpm_and_grid(mono, nominal_bpm=nominal_bpm, bpm_min=bpm_min, bpm_max=bpm_max)
    c_full, c_bass = bar_chromas_with_bass(mono, grid["true_bpm"], grid["beat0_sec"], max_bars=max_bars)

    # Weight global key toward energetic bars (skip silent/pure-drum intro/outro bars)
    bar_e = np.linalg.norm(c_full, axis=1)
    active = bar_e > 0.25 * float(np.max(bar_e)) if len(bar_e) else np.array([], dtype=bool)
    cf_use = c_full[active] if np.any(active) else c_full
    cb_use = c_bass[active] if np.any(active) else c_bass
    pb_use = c_bass[0::4]
    pb_active = pb_use[np.linalg.norm(pb_use, axis=1) > 0.25 * float(np.max(np.linalg.norm(pb_use, axis=1)) + 1e-12)]
    phrase_mean = pb_active.mean(axis=0) if len(pb_active) else cb_use.mean(axis=0)

    keys = detect_key(cf_use.mean(axis=0), cb_use.mean(axis=0), phrase_mean)
    sections = analyze_sections(c_full, c_bass, grid["true_bpm"], grid["beat0_sec"], section_bars=section_bars)

    info = {
        "path": path,
        "loader": loader,
        "duration_sec": round(len(mono) / SR, 2),
        "true_bpm": round(grid["true_bpm"], 4),
        "beat0_sec": round(grid["beat0_sec"], 4),
        "grid_std_ms": round(grid["grid_std_ms"], 2),
        "bpm_method": grid["bpm_method"],
        "tempo_stability": grid["tempo_stability"],
        "bpm_drift_range": grid["bpm_drift_range"],
        "local_bpm_windows": grid["local_bpm_windows"],
        "bars_analyzed": len(c_full),
        "top_keys": keys,
        "sections": sections,
    }
    return info, c_full


def main() -> int:
    parser = argparse.ArgumentParser(description="Analyze BPM, tempo drift, bass-weighted key/chords, and 12-semitone mashup compatibility.")
    parser.add_argument("track_a", help="Path to Track A audio/video file.")
    parser.add_argument("track_b", nargs="?", default=None, help="Optional Path to Track B audio/video file.")
    parser.add_argument("--bpm-a", type=float, default=None, help="Optional nominal BPM hint for Track A.")
    parser.add_argument("--bpm-b", type=float, default=None, help="Optional nominal BPM hint for Track B.")
    parser.add_argument("--bpm-min", type=float, default=65.0, help="Minimum BPM search bound (default: 65.0).")
    parser.add_argument("--bpm-max", type=float, default=180.0, help="Maximum BPM search bound (default: 180.0).")
    parser.add_argument("--max-bars", type=int, default=256, help="Maximum bars to scan per track (default: 256).")
    parser.add_argument("--section-bars", type=int, default=8, help="Bars per section for key/chord mapping (default: 8).")
    parser.add_argument("--start-sec", type=float, default=None, help="Optional slice start time in seconds (applies to Track A).")
    parser.add_argument("--end-sec", type=float, default=None, help="Optional slice end time in seconds (applies to Track A).")
    parser.add_argument("--ffmpeg", default=None, help="Optional path to ffmpeg for .m4a/.mp4/.webm decoding.")
    parser.add_argument("--json", action="store_true", help="Output JSON report.")
    args = parser.parse_args()

    ta, ca = analyze_single_track(
        args.track_a, args.bpm_a, args.bpm_min, args.bpm_max, args.max_bars,
        args.section_bars, args.ffmpeg, start_sec=args.start_sec, end_sec=args.end_sec,
    )
    result: dict = {"track_a": ta}

    if args.track_b:
        tb, cb = analyze_single_track(
            args.track_b, args.bpm_b, args.bpm_min, args.bpm_max, args.max_bars,
            args.section_bars, args.ffmpeg,
        )
        result["track_b"] = tb

        win = min(8, len(ca), len(cb))
        offsets = []
        for d in range(-6, 7):
            cb_s = np.roll(cb, d, axis=1)
            best = max(
                (float(np.mean(np.sum(ca[i : i + win] * cb_s[j : j + win], axis=1))), i, j)
                for i in range(0, max(1, len(ca) - win + 1), max(1, win // 4))
                for j in range(0, max(1, len(cb) - win + 1), max(1, win // 4))
            )
            sa, sb = symmetric_split(d)
            offsets.append({
                "net_diff_d": d,
                "symmetric_shift_a_st": sa,
                "symmetric_shift_b_st": sb,
                "best_window_cosine": round(best[0], 4),
                "best_bar_a": best[1],
                "best_bar_b": best[2],
            })
        offsets.sort(key=lambda x: -x["best_window_cosine"])
        bpm_a, bpm_b = ta["true_bpm"], tb["true_bpm"]
        mid_bpm = round((bpm_a + bpm_b) / 2.0, 2)
        result["mashup_compatibility"] = {
            "tempo_gap_pct": round(abs(bpm_b - bpm_a) / max(bpm_a, 1e-6) * 100.0, 2),
            "suggested_midpoint_bpm": mid_bpm,
            "stretch_a_pct": round((mid_bpm / bpm_a - 1.0) * 100.0, 2),
            "stretch_b_pct": round((mid_bpm / bpm_b - 1.0) * 100.0, 2),
            "top_harmonic_locks": offsets[:4],
        }

    if args.json:
        print(json.dumps(result, indent=2))
    else:
        def print_track(label: str, t: dict) -> None:
            k0 = t["top_keys"][0]
            k1 = t["top_keys"][1] if len(t["top_keys"]) > 1 else None
            alt = f" | Alt: {k1['key']} ({k1['camelot']})" if k1 else ""
            print(
                f"{label}: {t['true_bpm']:.4f} BPM (std={t['grid_std_ms']:.2f} ms, {t['bpm_method']}, {t['loader']})\n"
                f"  Stability : {t['tempo_stability']} (local BPM range: {t['bpm_drift_range']:.3f} BPM across {len(t['local_bpm_windows'])} windows)\n"
                f"  Top Key   : {k0['key']} ({k0['camelot']}, score={k0['score']}, ks_r={k0['corr']}){alt}"
            )
            if t["tempo_stability"] != "steady" and t["local_bpm_windows"]:
                win_str = ", ".join(f"B{w['bar_start']}-{w['bar_end']}:{w['bpm']:.2f}" for w in t["local_bpm_windows"][:8])
                print(f"  Drift Map : {win_str}")
            if t["sections"]:
                print(f"  Sections  ({len(t['sections'])} x {args.section_bars}-bar blocks, showing up to 6):")
                for sec in t["sections"][:6]:
                    print(f"    B{sec['bar_start']:03d}-B{sec['bar_end']:03d} ({sec['start_sec']:6.1f}s) | {sec['key']:10s} ({sec['camelot']}) | {sec['chords']}")

        print_track("Track A", ta)
        if "track_b" in result:
            print()
            print_track("Track B", result["track_b"])
            mc = result["mashup_compatibility"]
            print(f"\nTempo Gap: {mc['tempo_gap_pct']:.2f}% | Midpoint: {mc['suggested_midpoint_bpm']} BPM (A {mc['stretch_a_pct']:+.2f}%, B {mc['stretch_b_pct']:+.2f}%)")
            print("Top Bar-by-Bar Chroma Shift Locks (d = shift_B - shift_A):")
            for item in mc["top_harmonic_locks"]:
                print(
                    f"  d={item['net_diff_d']:+2d} -> Symmetric (A {item['symmetric_shift_a_st']:+d} st, B {item['symmetric_shift_b_st']:+d} st) "
                    f"| cos={item['best_window_cosine']:.4f} (A B{item['best_bar_a']} vs B B{item['best_bar_b']})"
                )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
