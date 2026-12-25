#!/usr/bin/env python3
"""
separate_stems.py — Full FP32 BS-Roformer-1297 (overlap=8) stem separation with
exact least-squares inverse gain calibration, plus optional HTDemucs-FT 4-stem
extraction strictly on the vocal-stripped instrumental.
"""
import argparse
import os
from math import gcd

import numpy as np
import soundfile as sf
from scipy.signal import resample_poly

SR_TARGET = 48000


def to_48k_stereo(path: str, n_target: int) -> np.ndarray:
    y, sr = sf.read(path, dtype="float32", always_2d=True)
    if y.shape[1] == 1:
        y = np.repeat(y, 2, axis=1)
    elif y.shape[1] > 2:
        y = y[:, :2]
    if sr != SR_TARGET:
        g = gcd(SR_TARGET, sr)
        y = resample_poly(y, SR_TARGET // g, sr // g, axis=0).astype("float32")
    if len(y) > n_target:
        y = y[:n_target]
    elif len(y) < n_target:
        y = np.pad(y, ((0, n_target - len(y)), (0, 0)))
    return y


def calibrate_pair(ref: np.ndarray, a: np.ndarray, b: np.ndarray) -> tuple[np.ndarray, np.ndarray, float, float]:
    s = a + b
    scale = float(np.dot(ref.ravel(), s.ravel()) / (np.dot(s.ravel(), s.ravel()) + 1e-18))
    a_cal = a * scale
    b_cal = b * scale
    res = ref - (a_cal + b_cal)
    res_db = float(20.0 * np.log10((np.sqrt(np.mean(res**2)) + 1e-12) / (np.sqrt(np.mean(ref**2)) + 1e-12)))
    return a_cal, b_cal, scale, res_db


def main() -> int:
    parser = argparse.ArgumentParser(description="FP32 BS-Roformer-1297 + optional HTDemucs-FT separation.")
    parser.add_argument("input", help="Path to raw un-limited input audio (.wav/.flac/.ogg/.mp3; convert .m4a/.webm via ffmpeg first).")
    parser.add_argument("--out-dir", required=True, help="Output directory for calibrated 48 kHz float32 stems.")
    parser.add_argument("--tag", default="track", help="Filename prefix for saved stems.")
    parser.add_argument(
        "--models-dir",
        default=os.environ.get("MASHUP_MODELS_DIR", os.path.expanduser("~/.audio-separator-models")),
        help="Model cache directory.",
    )
    parser.add_argument("--overlap", type=int, default=8, help="BS-Roformer MDXC overlap (default: 8).")
    parser.add_argument("--four-stem", action="store_true", help="Also run HTDemucs-FT (shifts=2) on vocal-stripped inst.")
    parser.add_argument("--start-sec", type=float, default=None, help="Optional slice start time in seconds.")
    parser.add_argument("--end-sec", type=float, default=None, help="Optional slice end time in seconds.")
    args = parser.parse_args()

    from audio_separator.separator import Separator

    os.makedirs(args.out_dir, exist_ok=True)
    models_dir = os.path.abspath(os.path.expanduser(args.models_dir))
    os.makedirs(models_dir, exist_ok=True)

    # Load and standardize reference to 48 kHz stereo float32
    y_raw, sr_in = sf.read(args.input, dtype="float32", always_2d=True)
    if y_raw.shape[1] == 1:
        y_raw = np.repeat(y_raw, 2, axis=1)
    elif y_raw.shape[1] > 2:
        y_raw = y_raw[:, :2]
    if sr_in != SR_TARGET:
        g = gcd(SR_TARGET, sr_in)
        y_raw = resample_poly(y_raw, SR_TARGET // g, sr_in // g, axis=0).astype("float32")
    s0 = int(round((args.start_sec or 0.0) * SR_TARGET))
    s1 = int(round(args.end_sec * SR_TARGET)) if args.end_sec is not None else len(y_raw)
    ref = y_raw[max(0, s0):min(len(y_raw), s1)].copy()
    n_ref = len(ref)

    tmp_in = os.path.join(args.out_dir, f"_{args.tag}_in48.wav")
    sf.write(tmp_in, ref, SR_TARGET, subtype="FLOAT")

    print(f"[BS-Roformer-1297 FP32 overlap={args.overlap}] Separating {args.tag} ({n_ref/SR_TARGET:.2f}s)...")
    sep = Separator(
        output_dir=args.out_dir,
        output_format="WAV",
        model_file_dir=models_dir,
        use_autocast=False,  # Mandatory FP32 for artifact-free stems
        mdxc_params={"segment_size": 256, "overlap": args.overlap, "batch_size": 1, "pitch_shift": 0},
    )
    sep.load_model("model_bs_roformer_ep_317_sdr_12.9755.ckpt")
    out_files = sep.separate(tmp_in)

    inst_raw = vox_raw = None
    for f in out_files:
        fp = f if os.path.isabs(f) else os.path.join(args.out_dir, f)
        fl = os.path.basename(fp).lower()
        if "(instrumental)" in fl:
            inst_raw = fp
        elif "(vocals)" in fl:
            vox_raw = fp
    if not (inst_raw and vox_raw):
        raise RuntimeError(f"Unexpected BS-Roformer outputs: {out_files}")

    inst = to_48k_stereo(inst_raw, n_ref)
    vox = to_48k_stereo(vox_raw, n_ref)
    inst, vox, scale, res_db = calibrate_pair(ref, inst, vox)
    print(f"  Calibrated: scale={scale:.6f} | reconstruction residual={res_db:.2f} dB")

    inst_path = os.path.join(args.out_dir, f"{args.tag}_inst48.wav")
    vox_path = os.path.join(args.out_dir, f"{args.tag}_vox48.wav")
    sf.write(inst_path, inst, SR_TARGET, subtype="FLOAT")
    sf.write(vox_path, vox, SR_TARGET, subtype="FLOAT")
    for p in (inst_raw, vox_raw, tmp_in):
        if os.path.exists(p):
            os.remove(p)

    if args.four_stem:
        print(f"[HTDemucs-FT shifts=2] Extracting Drums/Bass/Other from vocal-stripped {args.tag}_inst48.wav...")
        sep_ht = Separator(
            output_dir=args.out_dir,
            output_format="WAV",
            model_file_dir=models_dir,
            use_autocast=False,
            demucs_params={"segment_size": "Default", "shifts": 2, "overlap": 0.25, "segments_enabled": True},
        )
        sep_ht.load_model("htdemucs_ft.yaml")
        ht_files = sep_ht.separate(inst_path)
        stems = {}
        for f in ht_files:
            fp = f if os.path.isabs(f) else os.path.join(args.out_dir, f)
            fl = os.path.basename(fp).lower()
            for stem_name in ("drums", "bass", "other", "vocals"):
                if f"({stem_name})" in fl:
                    stems[stem_name] = to_48k_stereo(fp, n_ref)
            if os.path.exists(fp):
                os.remove(fp)
        dbo = stems.get("drums", 0) + stems.get("bass", 0) + stems.get("other", 0)
        sc_ht = float(np.dot(inst.ravel(), dbo.ravel()) / (np.dot(dbo.ravel(), dbo.ravel()) + 1e-18))
        res_ht = inst - dbo * sc_ht
        res_ht_db = float(20.0 * np.log10((np.sqrt(np.mean(res_ht**2)) + 1e-12) / (np.sqrt(np.mean(inst**2)) + 1e-12)))
        print(f"  HTDemucs-FT calibrated: scale={sc_ht:.6f} | residual={res_ht_db:.2f} dB")
        for stem_name in ("drums", "bass", "other"):
            if stem_name in stems:
                sf.write(os.path.join(args.out_dir, f"{args.tag}_{stem_name}48.wav"), stems[stem_name] * sc_ht, SR_TARGET, subtype="FLOAT")

    print("Done.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
