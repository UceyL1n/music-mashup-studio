#!/usr/bin/env python3
"""
qa_audit.py — Hard engineering QA gate for finished mashups & Extended Mixes.

Verifies:
  - EBU R128 integrated loudness (LUFS), LRA, and True Peak via FFmpeg + exact
    4x-oversampled Python True Peak (guards against 1-decimal rounding; <= -0.50 dBTP)
  - Sample clipping count (must be 0)
  - Stereo correlation (corrLR), Side/Mid ratio, -55 dB spectral bandwidth,
    5-band spectral balance, and 15-second section RMS dynamics
  - Optional dual-vocal overlap hard gate (--vox-a, --vox-b, --max-overlap-ms)
  - Optional Beat 2 & 4 clap dominance check (--bpm, --beat0)
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys

import numpy as np
import soundfile as sf
from scipy.signal import butter, resample_poly, sosfiltfilt


def measure_ebur128(path: str, ffmpeg_bin: str) -> dict:
    cmd = [ffmpeg_bin, "-nostats", "-i", path, "-filter_complex", "ebur128=peak=true", "-f", "null", "-"]
    res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if res.returncode != 0:
        raise RuntimeError(f"ffmpeg ebur128 failed (exit {res.returncode}): {res.stderr.strip()[-400:]}")
    txt = res.stderr
    summary = txt.split("Summary:")[-1] if "Summary:" in txt else txt
    def grab(pat: str) -> float | None:
        m = re.search(pat, summary)
        return float(m.group(1)) if m else None
    return {
        "integrated_lufs": grab(r"I:\s*([+-]?\d+(?:\.\d+)?)\s*LUFS"),
        "loudness_range_lu": grab(r"LRA:\s*([+-]?\d+(?:\.\d+)?)\s*LU"),
        "ffmpeg_true_peak_dbtp": grab(r"Peak:\s*([+-]?\d+(?:\.\d+)?)\s*dBFS"),
    }


def audio_stats(path: str) -> dict:
    y, sr = sf.read(path, dtype="float32", always_2d=True)
    if y.shape[1] == 1:
        y = np.repeat(y, 2, axis=1)
    elif y.shape[1] > 2:
        y = y[:, :2]
    clipped = int(np.sum(np.abs(y) >= 0.9999))
    # Exact 4x oversampled True Peak (chunked for low memory on long tracks)
    chunk = sr * 15
    max_tp = 0.0
    for i in range(0, len(y), chunk):
        seg = y[i : i + chunk]
        if len(seg) > 0:
            up = resample_poly(seg, 4, 1, axis=0)
            max_tp = max(max_tp, float(np.max(np.abs(up))))
    py_tp_db = round(float(20.0 * np.log10(max_tp + 1e-12)), 2)

    m = 0.5 * (y[:, 0] + y[:, 1])
    sd = 0.5 * (y[:, 0] - y[:, 1])
    sm_db = float(20.0 * np.log10((np.sqrt(np.mean(sd**2)) + 1e-12) / (np.sqrt(np.mean(m**2)) + 1e-12)))
    corr = float(np.corrcoef(y[:, 0], y[:, 1])[0, 1]) if np.std(y[:, 0]) > 1e-9 and np.std(y[:, 1]) > 1e-9 else 1.0

    # -55 dB spectral bandwidth (safe for short clips)
    nfft = min(16384, max(256, 1 << (len(m).bit_length() - 1))) if len(m) >= 256 else max(2, len(m))
    win = np.hanning(nfft)
    sp = np.zeros(nfft // 2 + 1)
    cnt = 0
    stride = max(1, max(nfft // 2, len(m) // 80))
    for i in range(0, max(1, len(m) - nfft + 1), stride):
        seg = m[i : i + nfft]
        if len(seg) == nfft:
            sp += np.abs(np.fft.rfft(seg * win)) ** 2
            cnt += 1
    sp /= max(1, cnt)
    sp_db = 10.0 * np.log10(sp + 1e-18)
    fr = np.fft.rfftfreq(nfft, 1.0 / sr)
    above = fr[sp_db >= np.max(sp_db) - 55.0]
    bw55 = float(above[-1]) if len(above) else 0.0

    def band_db(lo=None, hi=None):
        x = m
        if len(x) < 32:
            return -120.0
        if lo and hi and hi < sr * 0.49:
            x = sosfiltfilt(butter(3, [lo, hi], "bandpass", fs=sr, output="sos"), x)
        elif lo and lo < sr * 0.49:
            x = sosfiltfilt(butter(3, lo, "highpass", fs=sr, output="sos"), x)
        elif hi and hi < sr * 0.49:
            x = sosfiltfilt(butter(3, hi, "lowpass", fs=sr, output="sos"), x)
        return round(float(20.0 * np.log10(np.sqrt(np.mean(x**2)) + 1e-12)), 2)

    # 15-second section RMS profile for Drop vs Breakdown headroom inspection
    sec_w = sr * 15
    sec_rms = [
        round(float(20.0 * np.log10(np.sqrt(np.mean(m[i : i + sec_w] ** 2)) + 1e-12)), 1)
        for i in range(0, len(m), sec_w)
        if len(m[i : i + sec_w]) >= sr * 3
    ]

    return {
        "duration_sec": round(len(y) / sr, 2),
        "sample_rate": sr,
        "clipped_samples": clipped,
        "true_peak_4x_dbtp": py_tp_db,
        "corr_lr": round(corr, 3),
        "side_mid_db": round(sm_db, 2),
        "bandwidth_55db_hz": round(bw55, 0),
        "bands_db": {
            "sub_lt110": band_db(None, 110.0),
            "bas_110_280": band_db(110.0, 280.0),
            "mid_280_2k": band_db(280.0, 2000.0),
            "hi_2k_8k": band_db(2000.0, 8000.0),
            "air_gt8k": band_db(8000.0, None),
        },
        "section_rms_15s_db": sec_rms,
    }


def beat24_clap_check(path: str, bpm: float, beat0_sec: float = 0.0) -> dict:
    """Checks 1.5-7 kHz snare/clap energy ratio on Beats 2&4 vs Beats 1&3."""
    y, sr = sf.read(path, dtype="float32", always_2d=True)
    m = y.mean(axis=1)
    hp = sosfiltfilt(butter(3, [1500.0, min(7000.0, sr * 0.45)], "bandpass", fs=sr, output="sos"), m)
    per = 60.0 / bpm
    win = int(0.035 * sr)
    e13, e24 = [], []
    k = 0
    while True:
        c = int(round((beat0_sec + k * per) * sr))
        if c + win >= len(hp):
            break
        if c - win >= 0:
            val = float(np.sqrt(np.mean(hp[c - win : c + win] ** 2)))
            (e24 if (k % 2 == 1) else e13).append(val)
        k += 1
    db13 = float(20.0 * np.log10(np.mean(e13) + 1e-12)) if e13 else -120.0
    db24 = float(20.0 * np.log10(np.mean(e24) + 1e-12)) if e24 else -120.0
    return {
        "beats_1_3_db": round(db13, 2),
        "beats_2_4_db": round(db24, 2),
        "beat24_margin_db": round(db24 - db13, 2),
        "beat24_dominant": bool(db24 > db13),
    }


def vocal_overlap_ms(path_a: str, path_b: str, thresh_db: float = -28.0) -> float:
    a, sra = sf.read(path_a, dtype="float32", always_2d=True)
    b, srb = sf.read(path_b, dtype="float32", always_2d=True)
    if sra != srb:
        raise ValueError(f"Sample rate mismatch: {sra} vs {srb}")
    n = min(len(a), len(b))
    w = int(sra * 0.020)
    nb = n // w
    ea = 20.0 * np.log10(np.sqrt(np.mean(a[: nb * w].mean(1).reshape(nb, w) ** 2, axis=1) + 1e-18))
    eb = 20.0 * np.log10(np.sqrt(np.mean(b[: nb * w].mean(1).reshape(nb, w) ** 2, axis=1) + 1e-18))
    return round(float(np.sum((ea > thresh_db) & (eb > thresh_db)) * 20.0), 1)


def main() -> int:
    parser = argparse.ArgumentParser(description="Run studio QA gates on an audio deliverable.")
    parser.add_argument("input", help="Path to final WAV or MP3 file.")
    parser.add_argument("--ffmpeg", default=os.environ.get("FFMPEG_BIN") or shutil.which("ffmpeg"), help="Path to ffmpeg.")
    parser.add_argument("--max-tp", type=float, default=-0.50, help="Maximum allowed True Peak in dBTP (default: -0.50).")
    parser.add_argument("--vox-a", default=None, help="Optional Vocal Bus A WAV to check dual-vocal overlap.")
    parser.add_argument("--vox-b", default=None, help="Optional Vocal Bus B WAV to check dual-vocal overlap.")
    parser.add_argument("--max-overlap-ms", type=float, default=0.0, help="Max allowed dual-vocal overlap in ms when --vox-a/b are given (default: 0.0).")
    parser.add_argument("--bpm", type=float, default=None, help="Optional BPM for Beat 2 & 4 clap dominance verification.")
    parser.add_argument("--beat0", type=float, default=0.0, help="Beat 1 anchor time in seconds for --bpm check (default: 0.0).")
    parser.add_argument("--json", action="store_true", help="Output raw JSON.")
    args = parser.parse_args()

    if not args.ffmpeg:
        print("ERROR: ffmpeg not found on PATH or --ffmpeg.", file=sys.stderr)
        return 2

    ebur = measure_ebur128(args.input, args.ffmpeg)
    stats = audio_stats(args.input)
    ff_tp = ebur["ffmpeg_true_peak_dbtp"]
    py_tp = stats["true_peak_4x_dbtp"]
    tp = round(max(py_tp, ff_tp), 2) if ff_tp is not None else py_tp
    ebur["true_peak_dbtp"] = tp
    tp_ok = tp <= args.max_tp
    clip_ok = stats["clipped_samples"] == 0

    ov = None
    ov_ok = True
    if args.vox_a and args.vox_b:
        ov = vocal_overlap_ms(args.vox_a, args.vox_b)
        ov_ok = ov <= args.max_overlap_ms

    clap = beat24_clap_check(args.input, args.bpm, args.beat0) if args.bpm else None

    passed = bool(tp_ok and clip_ok and ov_ok)
    report = {
        "file": args.input,
        "ebur128": ebur,
        "audio": stats,
        "dual_vocal_overlap_ms": ov,
        "beat24_clap": clap,
        "gates": {
            "true_peak_pass": tp_ok,
            "zero_clip_pass": clip_ok,
            "overlap_pass": ov_ok,
            "overall_pass": passed,
        },
    }

    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(f"=== QA Audit: {os.path.basename(args.input)} ===")
        print(f"  Duration : {stats['duration_sec']:.2f}s | {stats['sample_rate']} Hz | BW(-55dB): {stats['bandwidth_55db_hz']:.0f} Hz")
        print(f"  Loudness : {ebur['integrated_lufs']} LUFS | LRA: {ebur['loudness_range_lu']} LU | True Peak: {tp:.2f} dBTP (4x={py_tp:.2f}, ff={ff_tp}, limit <= {args.max_tp})")
        print(f"  Stereo   : corrLR={stats['corr_lr']:+.3f} | S/M={stats['side_mid_db']:.2f} dB | Clipped={stats['clipped_samples']}")
        b = stats["bands_db"]
        print(f"  Bands dB : Sub={b['sub_lt110']} | Bas={b['bas_110_280']} | Mid={b['mid_280_2k']} | Hi={b['hi_2k_8k']} | Air={b['air_gt8k']}")
        if stats["section_rms_15s_db"]:
            print(f"  15s RMS  : {stats['section_rms_15s_db']} dBFS")
        if ov is not None:
            print(f"  Overlap  : {ov:.1f} ms (>-28 dB, limit <= {args.max_overlap_ms:.1f} ms)")
        if clap is not None:
            print(f"  Beat 2&4 : B24={clap['beats_2_4_db']} dB vs B13={clap['beats_1_3_db']} dB (margin {clap['beat24_margin_db']:+.2f} dB)")
        print(f"  RESULT   : {'PASS' if passed else 'FAIL'}")

    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
