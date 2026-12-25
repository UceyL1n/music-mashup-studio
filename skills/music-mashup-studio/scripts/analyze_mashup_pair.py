#!/usr/bin/env python3
"""
analyze_mashup_pair.py — Musical & harmonic compatibility analyzer.

Performs:
  1. True linear-regressed kick BPM detection (catches subtle DJ-set pitch drift).
  2. Krumhansl-Schmuckler key estimation with Camelot wheel notation.
  3. 12-semitone bar-by-bar chroma shift offset scan (d = shift_B - shift_A)
     across two tracks, recommending minimal symmetric bidirectional pitch shifts
     (e.g., -2 / +2 st instead of 0 / +4 st) and midpoint BPM.
"""
import argparse
import json
from math import gcd

import numpy as np
import soundfile as sf
from scipy.signal import butter, correlate, resample_poly, sosfiltfilt

SR = 48000
NOTES = ["C", "C#", "D", "Eb", "E", "F", "F#", "G", "Ab", "A", "Bb", "B"]
CAMELOT_MAJ = ["8B", "3B", "10B", "5B", "12B", "7B", "2B", "9B", "4B", "11B", "6B", "1B"]
CAMELOT_MIN = ["5A", "12A", "7A", "2A", "9A", "4A", "11A", "6A", "1A", "8A", "3A", "10A"]
MAJ_P = np.array([6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88])
MIN_P = np.array([6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17])


def load_48k_mono(path: str) -> np.ndarray:
    y, sr = sf.read(path, dtype="float32", always_2d=True)
    m = y.mean(axis=1)
    if sr != SR:
        g = gcd(SR, sr)
        m = resample_poly(m, SR // g, sr // g).astype("float32")
    return m


def estimate_bpm_and_grid(mono: np.ndarray, nominal_bpm: float | None = None) -> tuple[float, float, float]:
    """Returns (true_bpm, beat0_sec, residual_std_ms)."""
    yk = sosfiltfilt(butter(4, [45.0, 130.0], "bandpass", fs=SR, output="sos"), mono)
    step = 48  # 1 ms resolution
    n_fr = len(yk) // step
    rms = np.sqrt(np.mean(yk[: n_fr * step].reshape(n_fr, step) ** 2, axis=1) + 1e-18)
    onset = np.maximum(0.0, np.diff(rms, prepend=rms[0]))

    if nominal_bpm is None:
        # O(N log N) FFT autocorrelation over 90..150 BPM range
        centered = onset - onset.mean()
        ac = correlate(centered, centered, mode="full", method="fft")[len(onset) - 1 :]
        lag_lo = int(round(60.0 / 150.0 * 1000))
        lag_hi = int(round(60.0 / 90.0 * 1000))
        if len(ac) <= lag_lo + 1:
            return 128.0, 0.0, 99.9
        best_lag = lag_lo + int(np.argmax(ac[lag_lo : min(lag_hi, len(ac))]))
        nominal_bpm = 60000.0 / best_lag

    per = 60.0 / nominal_bpm
    nb = int(round(per * 1000.0))
    fold = np.zeros(nb)
    np.add.at(fold, np.arange(len(onset)) % nb, onset)
    t_init = (int(np.argmax(fold)) % nb) / 1000.0

    ks, ts = [], []
    thr = float(np.percentile(rms, 70))
    n_beats = int((len(onset) / 1000.0 - t_init) / per)
    for k in range(max(0, n_beats)):
        t_exp = t_init + k * per
        ei = int(round(t_exp * 1000.0))
        lo, hi = max(0, ei - 40), min(len(rms), ei + 40)
        if hi > lo and rms[lo:hi].max() > thr:
            pk = lo + int(np.argmax(rms[lo:hi]))
            s0 = max(lo, pk - 18)
            ed = s0 + int(np.argmax(onset[s0 : pk + 1]))
            if abs(ed / 1000.0 - t_exp) < 0.040:
                ks.append(k)
                ts.append(ed / 1000.0)

    if len(ks) < 8:
        return float(nominal_bpm), float(t_init), 99.9

    ks_arr, ts_arr = np.array(ks, dtype="float64"), np.array(ts, dtype="float64")
    m, c = np.polyfit(ks_arr, ts_arr, 1)
    resid = (ts_arr - (m * ks_arr + c)) * 1000.0
    inl = np.abs(resid) < 10.0
    if np.sum(inl) >= 8:
        m, c = np.polyfit(ks_arr[inl], ts_arr[inl], 1)
        resid = (ts_arr[inl] - (m * ks_arr[inl] + c)) * 1000.0
    return float(60.0 / m), float(c % m), float(np.std(resid))


def chroma_of_segment(seg: np.ndarray) -> np.ndarray:
    n = len(seg)
    if n < 2048:
        return np.zeros(12, dtype="float64")
    spec = np.abs(np.fft.rfft(seg.astype("float64") * np.hanning(n)))
    fr = np.fft.rfftfreq(n, 1.0 / SR)
    mk = (fr >= 75.0) & (fr <= 2400.0)
    midi = 69.0 + 12.0 * np.log2(np.maximum(fr[mk], 1.0) / 440.0)
    pc = np.round(midi).astype(int) % 12
    wt = (np.abs(midi - np.round(midi)) < 0.30).astype("float64")
    c = np.zeros(12, dtype="float64")
    np.add.at(c, pc, spec[mk] * wt)
    return c / (np.linalg.norm(c) + 1e-12)


def bar_chromas(mono: np.ndarray, bpm: float, t0: float, max_bars: int = 256) -> np.ndarray:
    bar_s = 4.0 * 60.0 / bpm
    n_bars = min(max_bars, int((len(mono) / SR - t0) / bar_s))
    arr = [
        chroma_of_segment(mono[int((t0 + b * bar_s) * SR) : int((t0 + (b + 1) * bar_s) * SR)])
        for b in range(max(1, n_bars))
    ]
    return np.array(arr)


def detect_key(ch_mean: np.ndarray) -> list[dict]:
    if float(np.std(ch_mean)) < 1e-12:
        return [{"key": "Unknown (no harmonic content)", "camelot": "--", "corr": 0.0}]
    cands = []
    for k in range(12):
        r_maj = float(np.corrcoef(ch_mean, np.roll(MAJ_P, k))[0, 1])
        r_min = float(np.corrcoef(ch_mean, np.roll(MIN_P, k))[0, 1])
        cands.append({"key": f"{NOTES[k]} major", "camelot": CAMELOT_MAJ[k], "corr": round(r_maj, 3)})
        cands.append({"key": f"{NOTES[k]} minor", "camelot": CAMELOT_MIN[k], "corr": round(r_min, 3)})
    return sorted(cands, key=lambda x: -x["corr"])[:3]


def symmetric_split(d: int) -> tuple[int, int]:
    """Splits net pitch difference d = shift_B - shift_A symmetrically (minimal shift per track)."""
    shift_b = int(np.ceil(d / 2.0)) if d >= 0 else int(np.floor(d / 2.0))
    shift_a = shift_b - d
    return shift_a, shift_b


def main() -> int:
    parser = argparse.ArgumentParser(description="Analyze BPM, key, and 12-semitone mashup compatibility.")
    parser.add_argument("track_a", help="Path to Track A audio file.")
    parser.add_argument("track_b", nargs="?", default=None, help="Optional Path to Track B audio file.")
    parser.add_argument("--bpm-a", type=float, default=None, help="Optional nominal BPM hint for Track A.")
    parser.add_argument("--bpm-b", type=float, default=None, help="Optional nominal BPM hint for Track B.")
    parser.add_argument("--max-bars", type=int, default=256, help="Maximum bars to scan per track (default: 256).")
    parser.add_argument("--json", action="store_true", help="Output JSON report.")
    args = parser.parse_args()

    ma = load_48k_mono(args.track_a)
    bpm_a, t0_a, std_a = estimate_bpm_and_grid(ma, args.bpm_a)
    ca = bar_chromas(ma, bpm_a, t0_a, max_bars=args.max_bars)
    keys_a = detect_key(ca.mean(axis=0))

    result = {
        "track_a": {
            "path": args.track_a,
            "true_bpm": round(bpm_a, 4),
            "beat0_sec": round(t0_a, 4),
            "grid_std_ms": round(std_a, 2),
            "bars_analyzed": len(ca),
            "top_keys": keys_a,
        }
    }

    if args.track_b:
        mb = load_48k_mono(args.track_b)
        bpm_b, t0_b, std_b = estimate_bpm_and_grid(mb, args.bpm_b)
        cb = bar_chromas(mb, bpm_b, t0_b, max_bars=args.max_bars)
        keys_b = detect_key(cb.mean(axis=0))
        result["track_b"] = {
            "path": args.track_b,
            "true_bpm": round(bpm_b, 4),
            "beat0_sec": round(t0_b, 4),
            "grid_std_ms": round(std_b, 2),
            "bars_analyzed": len(cb),
            "top_keys": keys_b,
        }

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
        ta = result["track_a"]
        print(f"Track A: {ta['true_bpm']:.4f} BPM (std={ta['grid_std_ms']:.2f} ms) | Top Key: {ta['top_keys'][0]['key']} ({ta['top_keys'][0]['camelot']}, r={ta['top_keys'][0]['corr']})")
        if "track_b" in result:
            tb = result["track_b"]
            mc = result["mashup_compatibility"]
            print(f"Track B: {tb['true_bpm']:.4f} BPM (std={tb['grid_std_ms']:.2f} ms) | Top Key: {tb['top_keys'][0]['key']} ({tb['top_keys'][0]['camelot']}, r={tb['top_keys'][0]['corr']})")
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
