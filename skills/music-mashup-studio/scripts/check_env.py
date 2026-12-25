#!/usr/bin/env python3
"""
check_env.py — Cross-platform environment diagnostic for music-mashup-studio.

Checks Python packages, GPU acceleration (CUDA / Apple MPS / CPU), CLI binaries
(ffmpeg, rubberband-r3, yt-dlp), and cached separation models.
"""
import argparse
import importlib
import importlib.metadata
import json
import os
import platform
import shutil
import subprocess
import sys


RECOMMENDED_MODELS = [
    "model_bs_roformer_ep_317_sdr_12.9755.ckpt",
    "htdemucs_ft.yaml",
    "deverb_bs_roformer_8_384dim_10depth.ckpt",
]


def resolve_bin(env_var: str, candidates: list[str]) -> str | None:
    override = os.environ.get(env_var)
    if override and os.path.exists(override):
        return override
    for name in candidates:
        found = shutil.which(name)
        if found:
            return found
    return None


def probe_version(binary: str | None, args: list[str]) -> str | None:
    if not binary:
        return None
    try:
        res = subprocess.run([binary, *args], capture_output=True, text=True, timeout=10)
        text = (res.stdout or res.stderr or "").strip()
        return text.splitlines()[0] if text else "available"
    except Exception:
        return "available (version probe failed)"


def main() -> int:
    parser = argparse.ArgumentParser(description="Check local environment for music-mashup-studio.")
    parser.add_argument(
        "--models-dir",
        default=os.environ.get("MASHUP_MODELS_DIR", os.path.expanduser("~/.audio-separator-models")),
        help="Path to audio-separator model cache directory.",
    )
    parser.add_argument("--json", action="store_true", help="Output raw JSON only.")
    args = parser.parse_args()

    pkgs = {}
    dist_names = {"audio_separator": "audio-separator"}
    for mod in ("numpy", "scipy", "soundfile", "torch", "audio_separator"):
        try:
            m = importlib.import_module(mod)
            ver = getattr(m, "__version__", None)
            if not ver:
                try:
                    ver = importlib.metadata.version(dist_names.get(mod, mod))
                except Exception:
                    ver = "installed"
            pkgs[mod] = ver
        except ImportError:
            pkgs[mod] = None

    accel = "cpu"
    gpu_name = None
    if pkgs["torch"]:
        import torch
        if torch.cuda.is_available():
            accel = "cuda"
            gpu_name = torch.cuda.get_device_name(0)
        elif hasattr(torch.backends, "mps") and torch.backends.mps.is_available():
            accel = "mps"
            gpu_name = "Apple Silicon MPS"

    ffmpeg_bin = resolve_bin("FFMPEG_BIN", ["ffmpeg"])
    rb_bin = resolve_bin("RUBBERBAND_BIN", ["rubberband-r3", "rubberband"])
    ytdlp_bin = resolve_bin("YTDLP_BIN", ["yt-dlp"])

    models_dir = os.path.abspath(os.path.expanduser(args.models_dir))
    models_status = {}
    if os.path.isdir(models_dir):
        existing = set(os.listdir(models_dir))
        for m in RECOMMENDED_MODELS:
            models_status[m] = m in existing
    else:
        for m in RECOMMENDED_MODELS:
            models_status[m] = False

    report = {
        "os": f"{platform.system()} {platform.release()}",
        "python": sys.version.split()[0],
        "accelerator": accel,
        "gpu": gpu_name,
        "packages": pkgs,
        "binaries": {
            "ffmpeg": {"path": ffmpeg_bin, "version": probe_version(ffmpeg_bin, ["-version"])},
            "rubberband": {"path": rb_bin, "version": probe_version(rb_bin, ["-V"])},
            "yt_dlp": {"path": ytdlp_bin, "version": probe_version(ytdlp_bin, ["--version"])},
        },
        "models_dir": models_dir,
        "models_cached": models_status,
        "ready_core_dsp": bool(pkgs["numpy"] and pkgs["scipy"] and pkgs["soundfile"] and ffmpeg_bin),
        "ready_full_mashup": bool(
            pkgs["numpy"] and pkgs["scipy"] and pkgs["soundfile"]
            and pkgs["torch"] and pkgs["audio_separator"]
            and ffmpeg_bin and rb_bin
        ),
    }

    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print("=== Music Mashup Studio - Environment Check ===")
        print(f"  OS / Python : {report['os']} | Python {report['python']}")
        print(f"  Accelerator : {accel.upper()}" + (f" ({gpu_name})" if gpu_name else " (CPU fallback - slower separation)"))
        print("  Packages    :")
        for k, v in pkgs.items():
            print(f"    - {k:16s}: {v or 'MISSING'}")
        print("  Binaries    :")
        for k, info in report["binaries"].items():
            print(f"    - {k:16s}: {info['path'] or 'MISSING'}")
        print(f"  Models Dir  : {models_dir}")
        for m, ok in models_status.items():
            print(f"    - {m:44s}: {'cached' if ok else 'not cached (auto-downloads on first run)'}")
        print(f"\n  Core DSP Ready   : {'YES' if report['ready_core_dsp'] else 'NO'}")
        print(f"  Full Mashup Ready: {'YES' if report['ready_full_mashup'] else 'NO'}")

    return 0 if report["ready_core_dsp"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
