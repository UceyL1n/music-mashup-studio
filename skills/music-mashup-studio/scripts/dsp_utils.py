#!/usr/bin/env python3
"""
dsp_utils.py — Reusable phase-pure studio DSP toolkit for music-mashup-studio.

Zero hardcoded machine paths. All functions operate on 48 kHz stereo float32
arrays (SR = 48000); resample 44.1 kHz sources to 48 kHz before calling.
All filters are zero-phase Butterworth / biquads, all envelopes are
sample-accurate (no zipper noise), and all segment splices use pre-kick
complementary raised-cosine crossfades.
"""
import os
import shutil
import subprocess

import numpy as np
import soundfile as sf
from scipy.ndimage import maximum_filter1d
from scipy.signal import butter, fftconvolve, resample_poly, sosfiltfilt

SR = 48000
NOTE_MIDI = {
    "C": 60, "C#": 61, "Db": 61, "D": 62, "D#": 63, "Eb": 63,
    "E": 64, "F": 65, "F#": 66, "Gb": 66, "G": 67, "G#": 68,
    "Ab": 68, "A": 69, "A#": 70, "Bb": 70, "B": 71,
}


# ---------------------------------------------------------------------------
# 1. Reverb & Wash-Out Bridges
# ---------------------------------------------------------------------------
def make_reverb_ir(rt60: float = 2.6, predelay_ms: float = 18.0, hp_hz: float = 300.0, lp_hz: float = 8800.0, seed: int = 2026) -> np.ndarray:
    rng = np.random.default_rng(seed)
    n = int((rt60 + 0.4) * SR)
    t = np.arange(n, dtype="float64") / SR
    dec = np.exp(-6.907755 * t / rt60)
    ir = np.stack([rng.standard_normal(n) * dec, rng.standard_normal(n) * dec], axis=1)
    ir = sosfiltfilt(butter(2, hp_hz, "highpass", fs=SR, output="sos"), ir, axis=0)
    ir = sosfiltfilt(butter(2, lp_hz, "lowpass", fs=SR, output="sos"), ir, axis=0)
    fi = int(0.020 * SR)
    ir[:fi] *= np.linspace(0.0, 1.0, fi)[:, None]
    ir = np.vstack([np.zeros((int(predelay_ms * SR / 1000.0), 2)), ir])
    ir /= np.sqrt(np.sum(ir**2) / 2.0) + 1e-12
    return ir.astype("float32")


def wash_out_tail(src_seg: np.ndarray, rt60: float = 2.8, hp_hz: float = 280.0, lp_hz: float = 8800.0, wet_gain: float = 0.70, out_len_s: float = 4.0, seed: int = 99) -> np.ndarray:
    """Lush, zero-click stereo reverb bridge capturing the ending of a Drop or Intro."""
    x = src_seg.copy().astype("float32")
    fi = min(len(x) // 3, int(0.18 * SR))
    fo = min(len(x) // 3, int(0.025 * SR))
    if fi > 1:
        x[:fi] *= (0.5 * (1.0 - np.cos(np.pi * np.linspace(0, 1, fi, dtype="float32"))))[:, None]
    if fo > 1:
        x[-fo:] *= (0.5 * (1.0 + np.cos(np.pi * np.linspace(0, 1, fo, dtype="float32"))))[:, None]
    x_filt = sosfiltfilt(butter(2, [hp_hz, lp_hz], "bandpass", fs=SR, output="sos"), x, axis=0)
    ir = make_reverb_ir(rt60=rt60, predelay_ms=10.0, hp_hz=hp_hz, lp_hz=lp_hz, seed=seed)
    n_out = int(round(out_len_s * SR))
    wl = fftconvolve(x_filt[:, 0], ir[:, 0], mode="full")
    wr = fftconvolve(x_filt[:, 1], ir[:, 1], mode="full")
    s0 = max(0, len(x) - int(0.08 * SR))
    tail = np.stack([wl[s0 : s0 + n_out], wr[s0 : s0 + n_out]], axis=1).astype("float32")
    if len(tail) < n_out:
        tail = np.pad(tail, ((0, n_out - len(tail)), (0, 0)))
    f_in = int(0.025 * SR)
    f_ou = int(0.35 * SR)
    tail[:f_in] *= (0.5 * (1.0 - np.cos(np.pi * np.linspace(0, 1, f_in, dtype="float32"))))[:, None]
    tail[-f_ou:] *= (0.5 * (1.0 + np.cos(np.pi * np.linspace(0, 1, f_ou, dtype="float32"))))[:, None]
    rms_src = float(np.sqrt(np.mean(x_filt**2)) + 1e-12)
    rms_pk = float(np.sqrt(np.mean(tail[: int(0.8 * SR)] ** 2)) + 1e-12)
    return tail * ((rms_src / rms_pk) * wet_gain)


# ---------------------------------------------------------------------------
# 2. Handcrafted Club Drums & Harmonic Pads (For Bleed-Free Intro / Outro)
# ---------------------------------------------------------------------------
def synth_kick(kick_hz: float, dur_s: float = 0.40, click_amt: float = 0.32, sat: float = 1.40) -> np.ndarray:
    n = int(round(dur_s * SR))
    t = np.arange(n, dtype="float64") / SR
    f_inst = kick_hz + 175.0 * np.exp(-t / 0.012) + 28.0 * np.exp(-t / 0.036)
    ph = 2.0 * np.pi * np.cumsum(f_inst) / SR
    amp = (1.0 - np.exp(-t / 0.0014)) * np.exp(-t / 0.125)
    body = np.sin(ph) * amp
    body -= 0.38 * sosfiltfilt(butter(2, [140.0, 270.0], "bandpass", fs=SR, output="sos"), body)
    rng = np.random.default_rng(101)
    clk = sosfiltfilt(butter(2, [1800.0, 6800.0], "bandpass", fs=SR, output="sos"), rng.standard_normal(n) * np.exp(-t / 0.0028))
    clk = clk / (np.max(np.abs(clk)) + 1e-9) * click_amt
    k = np.tanh((body + clk) * sat) / np.tanh(sat)
    k[-int(0.015 * SR) :] *= np.linspace(1.0, 0.0, int(0.015 * SR))
    return k.astype("float32")


def synth_clap(seed: int = 202) -> np.ndarray:
    rng = np.random.default_rng(seed)
    n = int(0.30 * SR)
    t = np.arange(n, dtype="float64") / SR
    env_l = np.zeros(n)
    env_r = np.zeros(n)
    for off_ms, g in [(0.0, 0.85), (10.5, 0.72), (21.0, 1.0)]:
        dl = t - off_ms / 1000.0
        dr = t - (off_ms + 2.2) / 1000.0
        env_l += np.where(dl >= 0, np.exp(-dl / 0.009) * g, 0.0)
        env_r += np.where(dr >= 0, np.exp(-dr / 0.009) * g, 0.0)
    env_l += np.where(t >= 0.021, np.exp(-(t - 0.021) / 0.075) * 0.46, 0.0)
    env_r += np.where(t >= 0.023, np.exp(-(t - 0.023) / 0.075) * 0.46, 0.0)
    cl_l = sosfiltfilt(butter(2, [850.0, 9500.0], "bandpass", fs=SR, output="sos"), rng.standard_normal(n) * env_l)
    cl_r = sosfiltfilt(butter(2, [850.0, 9500.0], "bandpass", fs=SR, output="sos"), rng.standard_normal(n) * env_r)
    al = sosfiltfilt(butter(2, [4500.0, 14500.0], "bandpass", fs=SR, output="sos"), rng.standard_normal(n) * env_l) * 0.38
    ar = sosfiltfilt(butter(2, [4500.0, 14500.0], "bandpass", fs=SR, output="sos"), rng.standard_normal(n) * env_r) * 0.38
    st = np.stack([cl_l + al, cl_r + ar], axis=1)
    return (st / (np.max(np.abs(st)) + 1e-9)).astype("float32")


def synth_hat(is_open: bool = False, seed: int = 303) -> np.ndarray:
    rng = np.random.default_rng(seed)
    n = int((0.28 if is_open else 0.080) * SR)
    t = np.arange(n, dtype="float64") / SR
    env = (1.0 - np.exp(-t / 0.0010)) * np.exp(-t / (0.088 if is_open else 0.022))
    met = sum(np.sin(2.0 * np.pi * f * t) for f in (6210, 7430, 8890, 10340, 12180)) * 0.09
    bp_lo = 4800.0 if is_open else 6000.0
    bp_hi = 16500.0 if is_open else 17500.0
    hl = sosfiltfilt(butter(3, [bp_lo, bp_hi], "bandpass", fs=SR, output="sos"), (rng.standard_normal(n) + met) * env)
    hr = sosfiltfilt(butter(3, [bp_lo, bp_hi], "bandpass", fs=SR, output="sos"), (rng.standard_normal(n) - met) * env)
    d = int(0.0007 * SR)
    hr = np.roll(hr, d)
    hr[:d] *= 0.2
    st = np.tanh(np.stack([hl, hr], axis=1) * 1.45)
    return (st / (np.max(np.abs(st)) + 1e-9)).astype("float32")


def synth_dj_drums(
    n_bars: int, bpm: float, kick_hz: float,
    kick_gain: float = 0.52, clap_gain: float = 0.36, ohat_gain: float = 0.32, chat_gain: float = 0.18,
    kick_on: tuple[int, int] | None = None, chat_on: tuple[int, int] | None = None,
    ohat_on: tuple[int, int] | None = None, clap_on: tuple[int, int] | None = None,
    seed: int = 1,
) -> np.ndarray:
    per = 60.0 / bpm
    bar_s = 4.0 * per
    tot_n = int(round(n_bars * bar_s * SR)) + int(0.6 * SR)
    out = np.zeros((tot_n, 2), dtype="float32")
    kick = synth_kick(kick_hz, dur_s=min(0.40, per * 0.85)) * kick_gain
    clap = synth_clap(seed=seed + 10) * clap_gain
    ohat = synth_hat(True, seed=seed + 20) * ohat_gain
    chat = synth_hat(False, seed=seed + 30) * chat_gain
    kick_on = kick_on or (0, n_bars)
    chat_on = chat_on or (0, n_bars)
    ohat_on = ohat_on or (0, n_bars)
    clap_on = clap_on or (0, n_bars)

    def add_st(pos: float, sig: np.ndarray, g: float = 1.0) -> None:
        p = int(round(pos * SR))
        e = min(tot_n, p + len(sig))
        if p < 0 or p >= tot_n:
            return
        if sig.ndim == 1:
            out[p:e, 0] += sig[: e - p] * g
            out[p:e, 1] += sig[: e - p] * g
        else:
            out[p:e] += sig[: e - p] * g

    for b in range(n_bars):
        tb = b * bar_s
        for q in range(4):
            t_b = tb + q * per
            if kick_on[0] <= b < kick_on[1]:
                add_st(t_b, kick, 1.0)
            if clap_on[0] <= b < clap_on[1] and q in (1, 3):
                add_st(t_b, clap, 1.18 if (b % 4 == 3 and q == 3) else 1.0)
            if ohat_on[0] <= b < ohat_on[1]:
                add_st(t_b + 0.5 * per, ohat, 1.0 if q % 2 == 1 else 0.86)
            if chat_on[0] <= b < chat_on[1]:
                cs = 0.65 if (b < 2 and chat_on[0] == 0 and ohat_on[0] > 0) else 1.0
                for s16, vel in [(0.0, 0.44), (0.25, 0.62), (0.50, 0.30), (0.75, 0.80)]:
                    add_st(t_b + s16 * per, chat, vel * cs)

    ir = make_reverb_ir(rt60=0.85, predelay_ms=13.0, hp_hz=550.0, lp_hz=13500.0, seed=seed + 77)
    perc = sosfiltfilt(butter(2, 550.0, "highpass", fs=SR, output="sos"), out, axis=0)
    wl = fftconvolve(perc[:, 0], ir[:, 0], mode="full")[:tot_n]
    wr = fftconvolve(perc[:, 1], ir[:, 1], mode="full")[:tot_n]
    wm = 0.5 * (wl + wr)
    ws = 0.5 * (wl - wr) * 1.25
    out += np.stack([wm + ws, wm - ws], axis=1).astype("float32") * 0.28
    return out[: int(round(n_bars * bar_s * SR))]


def synth_warm_pad(chords: list[tuple[str, bool]], bpm: float, n_bars: int, sidechain_depth: float = 0.45, gain: float = 0.14, seed: int = 404) -> np.ndarray:
    """Synthesizes a sidechain-pumped 5-voice detuned stereo pad at SR=48000.

    chords: list of (root_note, is_minor) tuples cycling 1 chord per bar,
            e.g. [("A", True), ("F", False), ("C", False), ("G", False)] for Am-F-C-G.
    """
    rng = np.random.default_rng(seed)
    per = 60.0 / bpm
    bar_s = 4.0 * per
    bar_n = int(round(bar_s * SR))
    tot_n = int(round(n_bars * bar_s * SR))
    out = np.zeros((tot_n, 2), dtype="float32")
    xf = int(0.18 * SR)
    detunes = [(-10.0, 0.85, 0.15), (-4.0, 0.65, 0.35), (0.0, 0.50, 0.50), (+4.0, 0.35, 0.65), (+10.0, 0.15, 0.85)]
    for b in range(n_bars):
        root, is_m = chords[b % len(chords)]
        m = NOTE_MIDI[root]
        freqs = [440.0 * 2.0 ** (((m + i) - 69) / 12.0) for i in [-12, -5, 0, 3 if is_m else 4, 7, 10 if is_m else 11]]
        s0 = max(0, b * bar_n - xf // 2)
        s1 = min(tot_n, (b + 1) * bar_n + xf // 2)
        ln = s1 - s0
        t = np.arange(ln, dtype="float64") / SR
        buf = np.zeros((ln, 2), dtype="float64")
        for f0 in freqs:
            fw = 0.55 if f0 < 180 else (0.48 if f0 > 420 else 1.0)
            for cents, gl, gr in detunes:
                f = f0 * 2.0 ** (cents / 1200.0)
                ph = rng.uniform(0, 2.0 * np.pi)
                sig = sum((1.0 / (h**1.35)) * np.sin(2.0 * np.pi * f * h * t + ph * h) for h in range(1, 8))
                buf[:, 0] += sig * (gl * fw)
                buf[:, 1] += sig * (gr * fw)
        env = np.ones(ln)
        fi, fo = min(ln // 2, xf), min(ln // 2, xf)
        env[:fi] = 0.5 * (1.0 - np.cos(np.pi * np.linspace(0, 1, fi)))
        env[-fo:] = 0.5 * (1.0 + np.cos(np.pi * np.linspace(0, 1, fo)))
        out[s0:s1] += (buf * env[:, None]).astype("float32")
    out = sosfiltfilt(butter(2, [170.0, 5200.0], "bandpass", fs=SR, output="sos"), out, axis=0)
    out = out / (np.sqrt(np.mean(out**2)) + 1e-12) * gain
    t_all = np.arange(tot_n, dtype="float64") / SR
    sc = (1.0 - sidechain_depth * np.exp(-((t_all % per) / per) / 0.22)).astype("float32")
    return out * sc[:, None]


# ---------------------------------------------------------------------------
# 3. Stitching, Filter Sweeps, EQ, Dynamics, Pocket Carving & Echo Fade-Out
# ---------------------------------------------------------------------------
def split_4band(sig: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Bit-exact complementary 4-band split (b0 + b1 + b2 + b3 == sig)."""
    lp115 = sosfiltfilt(butter(3, 115.0, "lowpass", fs=SR, output="sos"), sig, axis=0)
    lp280 = sosfiltfilt(butter(3, 280.0, "lowpass", fs=SR, output="sos"), sig, axis=0)
    lp1800 = sosfiltfilt(butter(3, 1800.0, "lowpass", fs=SR, output="sos"), sig, axis=0)
    return lp115, lp280 - lp115, lp1800 - lp280, sig - lp1800


def morph_lpf_sweep(sig: np.ndarray, cutoffs_hz: list[float], pos_curve: np.ndarray) -> np.ndarray:
    """Zero-phase multi-stage lowpass filter sweep without zipper artifacts.

    pos_curve: per-sample float array spanning [0.0, float(len(cutoffs_hz))],
               where 0.0 = cutoffs_hz[0], k = cutoffs_hz[k], and len(cutoffs_hz) = full-band bypass.
    """
    stages = [sosfiltfilt(butter(3, fc, "lowpass", fs=SR, output="sos"), sig, axis=0).astype("float32") for fc in cutoffs_hz]
    stages.append(sig.astype("float32"))
    n_st = len(stages) - 1
    p = np.clip(pos_curve, 0.0, float(n_st))
    out = np.zeros_like(sig, dtype="float32")
    for i in range(n_st):
        m = (p >= i) & (p < i + 1)
        if np.any(m):
            w = 0.5 * (1.0 - np.cos(np.pi * (p[m] - i)[:, None]))
            out[m] = stages[i][m] * (1.0 - w) + stages[i + 1][m] * w
    me = p >= n_st
    if np.any(me):
        out[me] = stages[n_st][me]
    return out


def smooth_curve(n_samples: int, knots_bar_val: list[tuple[float, float]], bar_s: float) -> np.ndarray:
    out = np.ones(n_samples, dtype="float32") * knots_bar_val[0][1]
    for (b0, v0), (b1, v1) in zip(knots_bar_val[:-1], knots_bar_val[1:]):
        s0 = max(0, min(n_samples, int(round(b0 * bar_s * SR))))
        s1 = max(0, min(n_samples, int(round(b1 * bar_s * SR))))
        if s1 > s0:
            out[s0:s1] = v0 + (v1 - v0) * 0.5 * (1.0 - np.cos(np.pi * np.linspace(0, 1, s1 - s0, dtype="float32")))
    ls = max(0, min(n_samples, int(round(knots_bar_val[-1][0] * bar_s * SR))))
    if ls < n_samples:
        out[ls:] = knots_bar_val[-1][1]
    return out


def place_seg(
    buf: np.ndarray, src: np.ndarray, src_t0: float, dst_bar: float, n_bars: float, bar_s: float,
    gain: float = 1.0, fade_in_ms: float = 24.0, fade_out_ms: float = 24.0, pre_kick_ms: float = 22.0,
) -> None:
    """Places a slice using complementary raised-cosine crossfades centered BEFORE Beat 1 (zero V-dip).

    Note: for seamless mid-track joins, warp `src` with >= 1 bar continuous margin so
    `src_t0 >= (pre_kick_ms + fade_in_ms / 2) / 1000.0` (~0.034s) and avoid zero-padding.
    """
    sh = int(round(pre_kick_ms * SR / 1000.0))
    fi_n = int(round(fade_in_ms * SR / 1000.0))
    fo_n = int(round(fade_out_ms * SR / 1000.0))
    d0 = int(round(dst_bar * bar_s * SR)) - sh - fi_n // 2
    d1 = int(round((dst_bar + n_bars) * bar_s * SR)) - sh + fo_n // 2
    ss0 = int(round(src_t0 * SR)) - sh - fi_n // 2
    sl = d1 - d0
    ch = np.pad(src[: max(0, sl + ss0)], ((-ss0, 0), (0, 0))) if ss0 < 0 else src[ss0 : ss0 + sl].copy()
    if len(ch) < sl:
        ch = np.pad(ch, ((0, sl - len(ch)), (0, 0)))
    ch *= gain
    if fi_n > 1:
        ch[:fi_n] *= (0.5 * (1.0 - np.cos(np.pi * np.linspace(0, 1, fi_n, dtype="float32"))))[:, None]
    if fo_n > 1:
        ch[-fo_n:] *= (0.5 * (1.0 + np.cos(np.pi * np.linspace(0, 1, fo_n, dtype="float32"))))[:, None]
    if d0 < 0:
        ch = ch[-d0:]
        d0 = 0
    end = min(len(buf), d0 + len(ch))
    if end > d0:
        buf[d0:end] += ch[: end - d0]


def eq_peaking(sig: np.ndarray, f0: float, gain_db: float, Q: float = 1.0) -> np.ndarray:
    """Zero-phase peaking EQ via sosfiltfilt (uses gain_db/80 so dual-pass yields exact gain_db)."""
    A = 10.0 ** (gain_db / 80.0)
    w0 = 2.0 * np.pi * f0 / SR
    alpha = np.sin(w0) / (2.0 * Q)
    b0, b1, b2 = 1.0 + alpha * A, -2.0 * np.cos(w0), 1.0 - alpha * A
    a0, a1, a2 = 1.0 + alpha / A, -2.0 * np.cos(w0), 1.0 - alpha / A
    return sosfiltfilt(np.array([[b0 / a0, b1 / a0, b2 / a0, 1.0, a1 / a0, a2 / a0]]), sig, axis=0).astype("float32")


def eq_highshelf(sig: np.ndarray, f0: float, gain_db: float, Q: float = 0.707) -> np.ndarray:
    """Zero-phase high-shelf EQ via sosfiltfilt (uses gain_db/80 so dual-pass yields exact gain_db)."""
    A = 10.0 ** (gain_db / 80.0)
    w0 = 2.0 * np.pi * f0 / SR
    alpha = np.sin(w0) / (2.0 * Q)
    sqA = np.sqrt(A)
    b0 = A * ((A + 1) + (A - 1) * np.cos(w0) + 2 * sqA * alpha)
    b1 = -2 * A * ((A - 1) + (A + 1) * np.cos(w0))
    b2 = A * ((A + 1) + (A - 1) * np.cos(w0) - 2 * sqA * alpha)
    a0 = (A + 1) - (A - 1) * np.cos(w0) + 2 * sqA * alpha
    a1 = 2 * ((A - 1) - (A + 1) * np.cos(w0))
    a2 = (A + 1) - (A - 1) * np.cos(w0) - 2 * sqA * alpha
    return sosfiltfilt(np.array([[b0 / a0, b1 / a0, b2 / a0, 1.0, a1 / a0, a2 / a0]]), sig, axis=0).astype("float32")


def optical_comp(sig: np.ndarray, thresh_db: float = -19.0, ratio: float = 2.1, atk_ms: float = 14.0, rel_ms: float = 145.0) -> np.ndarray:
    mono = np.max(np.abs(sig), axis=1).astype("float64")
    step = 16
    n = len(mono)
    nb = n // step
    pk_b = mono[: nb * step].reshape(nb, step).max(axis=1)
    aa = np.exp(-step / (SR * atk_ms / 1000.0))
    ar = np.exp(-step / (SR * rel_ms / 1000.0))
    env = np.zeros(nb)
    c = 0.0
    for i in range(nb):
        x = pk_b[i]
        c = aa * c + (1.0 - aa) * x if x > c else ar * c + (1.0 - ar) * x
        env[i] = c
    gr_db = np.maximum(0.0, 20.0 * np.log10(env + 1e-12) - thresh_db) * (1.0 - 1.0 / ratio)
    g = np.interp(np.arange(n), np.arange(nb) * step + step / 2.0, 10.0 ** (-gr_db / 20.0)).astype("float32")
    return sig * g[:, None]


def vocal_activity_envelope(vox: np.ndarray, lo_db: float = -32.0, hi_db: float = -15.0) -> np.ndarray:
    n = len(vox)
    step = 32
    nb = n // step
    v_pk = np.max(np.abs(vox[: nb * step]), axis=1).reshape(nb, step).max(axis=1).astype("float64")
    aa = np.exp(-step / (SR * 0.012))
    ar = np.exp(-step / (SR * 0.155))
    v_env = np.zeros(nb)
    c = 0.0
    for i in range(nb):
        x = v_pk[i]
        c = aa * c + (1.0 - aa) * x if x > c else ar * c + (1.0 - ar) * x
        v_env[i] = c
    v_act_b = np.clip((20.0 * np.log10(v_env + 1e-12) - lo_db) / (hi_db - lo_db), 0.0, 1.0)
    return np.interp(np.arange(n), np.arange(nb) * step + step / 2.0, v_act_b).astype("float32")


def carve_mid_side_pocket(inst: np.ndarray, v_act: np.ndarray, mid_cut_db: float = 4.0, side_cut_db: float = 1.0) -> np.ndarray:
    i_mid = 0.5 * (inst[:, 0] + inst[:, 1])
    i_sid = 0.5 * (inst[:, 0] - inst[:, 1])
    i_mid_c = i_mid - sosfiltfilt(butter(2, [1200.0, 4800.0], "bandpass", fs=SR, output="sos"), i_mid).astype("float32") * ((1.0 - 10.0 ** (-mid_cut_db / 20.0)) * v_act)
    i_sid_c = i_sid - sosfiltfilt(butter(2, [1800.0, 4200.0], "bandpass", fs=SR, output="sos"), i_sid).astype("float32") * ((1.0 - 10.0 ** (-side_cut_db / 20.0)) * v_act)
    return np.stack([i_mid_c + i_sid_c, i_mid_c - i_sid_c], axis=1)


def apply_ducked_plate_reverb(
    vox: np.ndarray, v_act: np.ndarray, rt60: float = 2.3, send: float = 0.075,
    duck_db: float = 11.0, hp_hz: float = 360.0, lp_hz: float = 8200.0, seed: int = 505,
) -> np.ndarray:
    """Returns a sidechain-ducked stereo plate reverb wet bus (ducks under active vocals, blooms in gaps)."""
    n = len(vox)
    ir = make_reverb_ir(rt60=rt60, predelay_ms=22.0, hp_hz=hp_hz, lp_hz=lp_hz, seed=seed)
    v_send = sosfiltfilt(butter(2, [hp_hz, lp_hz], "bandpass", fs=SR, output="sos"), vox, axis=0).astype("float32")
    wl = fftconvolve(v_send[:, 0], ir[:, 0], mode="full")[:n]
    wr = fftconvolve(v_send[:, 1], ir[:, 1], mode="full")[:n]
    wet = np.stack([wl, wr], axis=1).astype("float32")
    duck_gain = (10.0 ** (-duck_db / 20.0 * v_act)).astype("float32")
    return wet * (send * duck_gain[:, None])


def add_atmospheric_echo_loop(dst_buf: np.ndarray, phrase_seg: np.ndarray, start_bar: float, bar_s: float, step_bars: float = 2.0) -> None:
    """5-tap beat-locked ping-pong progressively filtered hall-reverb vocal fade-out."""
    ir_echo = make_reverb_ir(rt60=3.2, predelay_ms=24.0, hp_hz=360.0, lp_hz=6800.0, seed=909)
    taps = [
        (0.58, 240.0, 6200.0, 0.56, 0.72, -0.26, 1.15),
        (0.38, 300.0, 4200.0, 0.34, 0.88, +0.34, 1.28),
        (0.24, 360.0, 2900.0, 0.18, 0.96, -0.42, 1.40),
        (0.13, 420.0, 2000.0, 0.08, 1.02, +0.46, 1.50),
        (0.06, 480.0, 1400.0, 0.02, 1.05,  0.00, 1.60),
    ]
    n_p = len(phrase_seg)
    base = phrase_seg.copy().astype("float32")
    fi, fo = min(n_p // 4, int(0.045 * SR)), min(n_p // 4, int(0.140 * SR))
    if fi > 1:
        base[:fi] *= (0.5 * (1.0 - np.cos(np.pi * np.linspace(0, 1, fi, dtype="float32"))))[:, None]
    if fo > 1:
        base[-fo:] *= (0.5 * (1.0 + np.cos(np.pi * np.linspace(0, 1, fo, dtype="float32"))))[:, None]

    for idx, (g, hp, lp, dm, wm, pan, width) in enumerate(taps):
        flt = sosfiltfilt(butter(2, [hp, lp], "bandpass", fs=SR, output="sos"), base, axis=0).astype("float32")
        wl = fftconvolve(flt[:, 0], ir_echo[:, 0], mode="full")
        wr = fftconvolve(flt[:, 1], ir_echo[:, 1], mode="full")
        tail_n = min(len(wl), n_p + int(4.5 * SR))
        dry_pad = np.pad(flt, ((0, tail_n - n_p), (0, 0)))
        wet_seg = np.stack([wl[:tail_n], wr[:tail_n]], axis=1).astype("float32")
        r_d = float(np.sqrt(np.mean(flt**2)) + 1e-12)
        r_w = float(np.sqrt(np.mean(wet_seg[: n_p + int(1.0 * SR)] ** 2)) + 1e-12)
        wet_seg *= (r_d / r_w) * 0.82
        tap = (dry_pad * dm + wet_seg * wm) * g
        m = 0.5 * (tap[:, 0] + tap[:, 1])
        s = 0.5 * (tap[:, 0] - tap[:, 1]) * width
        tap = np.stack([m + s, m - s], axis=1).astype("float32")
        ang = (pan + 1.0) * (np.pi / 4.0)
        tap[:, 0] *= float(np.cos(ang) * np.sqrt(2.0))
        tap[:, 1] *= float(np.sin(ang) * np.sqrt(2.0))
        ef = min(len(tap) // 3, int(0.6 * SR))
        if ef > 1:
            tap[-ef:] *= (0.5 * (1.0 + np.cos(np.pi * np.linspace(0, 1, ef, dtype="float32"))))[:, None]
        s0 = int(round((start_bar + idx * step_bars) * bar_s * SR))
        e0 = min(len(dst_buf), s0 + len(tap))
        if e0 > s0:
            dst_buf[s0:e0] += tap[: e0 - s0]


# ---------------------------------------------------------------------------
# 4. Mastering Chain & Safe MP3 Export
# ---------------------------------------------------------------------------
def mono_sub(sig: np.ndarray, cutoff_hz: float = 110.0) -> np.ndarray:
    out = sig.copy()
    sos = butter(4, cutoff_hz, "lowpass", fs=SR, output="sos")
    sl = sosfiltfilt(sos, out[:, 0])
    sr_ = sosfiltfilt(sos, out[:, 1])
    sm = 0.5 * (sl + sr_)
    out[:, 0] = (out[:, 0] - sl) + sm
    out[:, 1] = (out[:, 1] - sr_) + sm
    return out


def soft_clip(x: np.ndarray, knee: float = 0.74, ceiling: float = 0.97) -> np.ndarray:
    ax = np.abs(x)
    s = np.sign(x)
    over = np.maximum(0.0, ax - knee)
    span = ceiling - knee
    return np.where(ax <= knee, x, s * (knee + span * np.tanh(over / span))).astype("float32")


def true_peak_limiter(x: np.ndarray, ceiling_db: float = -0.62, lookahead_ms: float = 4.0, release_ms: float = 70.0) -> tuple[np.ndarray, float]:
    ceil = 10.0 ** (ceiling_db / 20.0)
    up = resample_poly(x, 4, 1, axis=0)
    n = len(x)
    pk1 = np.max(np.abs(up), axis=1)[: n * 4].reshape(n, 4).max(axis=1)
    pk_la = maximum_filter1d(pk1, size=2 * int(SR * lookahead_ms / 1000.0) + 1, mode="nearest")
    req_gain = np.minimum(1.0, ceil / (pk_la + 1e-12))
    a_r = np.exp(-1.0 / (SR * release_ms / 1000.0))
    g = np.ones(n, dtype="float32")
    cur = 1.0
    for i in range(n):
        t = req_gain[i]
        cur = t if t < cur else a_r * cur + (1.0 - a_r) * t
        g[i] = cur
    out = x * g[:, None]
    mt = float(np.max(np.abs(resample_poly(out, 4, 1, axis=0))))
    if mt > ceil:
        out *= ceil / mt
    return out.astype("float32"), float(20.0 * np.log10(np.min(g) + 1e-12))


def export_mp3_with_headroom(
    wav_path: str, mp3_path: str, headroom_db: float = -0.80,
    metadata: dict[str, str] | None = None, ffmpeg_bin: str | None = None,
) -> None:
    ff = ffmpeg_bin or os.environ.get("FFMPEG_BIN") or shutil.which("ffmpeg")
    if not ff:
        raise FileNotFoundError("ffmpeg not found on PATH or FFMPEG_BIN")
    cmd = [
        ff, "-y", "-loglevel", "error", "-i", wav_path,
        "-af", f"volume={headroom_db:.2f}dB",
        "-c:a", "libmp3lame", "-b:a", "320k", "-ar", str(SR),
        "-id3v2_version", "3",
    ]
    for k, v in (metadata or {}).items():
        cmd += ["-metadata", f"{k}={v}"]
    cmd.append(mp3_path)
    subprocess.run(cmd, check=True)
