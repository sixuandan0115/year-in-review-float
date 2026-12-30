"""
100% original procedural beat-synced cinema soundtrack + CRT TV power-off SFX (6.95s).
Zero third-party copyrighted audio samples — safe for public Skill distribution.
"""

import wave
from pathlib import Path
import numpy as np


def generate_royalty_free_crt_audio(out_wav: Path, duration: float = 6.95) -> None:
    sr = 48000
    n = int(round(sr * duration))
    t = np.linspace(0.0, duration, n, endpoint=False)
    rng = np.random.default_rng(2026)

    left = np.zeros(n, dtype=np.float64)
    right = np.zeros(n, dtype=np.float64)

    # 1. Moody nostalgic cyber-cinematic chord bed (stops cleanly at 6.62s before CRT off)
    chords = [
        (0.00, 1.20, [65.41, 130.81, 196.00, 246.94], 0.14),
        (1.20, 3.65, [110.00, 164.81, 220.00, 261.63, 329.63], 0.24),
        (3.65, 5.25, [87.31, 130.81, 174.61, 220.00, 261.63], 0.22),
        (5.25, 6.60, [98.00, 146.83, 196.00, 246.94, 293.66], 0.26),
    ]
    for start, end, freqs, gain in chords:
        env = np.clip((t - start) / 0.12, 0.0, 1.0) * np.clip((end + 0.12 - t) / 0.12, 0.0, 1.0)
        m = env > 1e-4
        tm, em = t[m], env[m]
        sl = np.zeros_like(tm)
        sr_ch = np.zeros_like(tm)
        for i, f in enumerate(freqs):
            det = 1.0 + (i - 2.0) * 0.002
            sl += (0.65 * np.sin(2 * np.pi * f * tm) + 0.22 * np.sin(2 * np.pi * f * 2 * tm)) / len(freqs)
            sr_ch += (0.65 * np.sin(2 * np.pi * f * det * tm + 0.25) + 0.22 * np.sin(2 * np.pi * f * 2 * det * tm)) / len(freqs)
        left[m] += sl * em * gain
        right[m] += sr_ch * em * gain

    # 2. Opening silhouette cutout pulses (0.40s, 0.64s, 0.85s) + reverse riser into 1.20s drop
    for pt in (0.40, 0.64, 0.85):
        m = (t >= pt) & (t < pt + 0.16)
        tp = t[m] - pt
        p = np.sin(2 * np.pi * 150.0 * tp) * np.exp(-tp * 22.0) * 0.18
        left[m] += p
        right[m] += p * 0.96

    mr = (t >= 0.72) & (t < 1.20)
    tr = (t[mr] - 0.72) / 0.48
    riser = (rng.uniform(-1.0, 1.0, size=tr.shape) * 0.35 + np.sin(2 * np.pi * (150 + 480 * tr**2) * (t[mr] - 0.72)) * 0.45) * (tr**2.4) * 0.26
    left[mr] += riser
    right[mr] += riser

    # 3. 1.20s Color Reveal Sub-Drop & Warm Shimmer
    mb = (t >= 1.20) & (t < 2.20)
    tb = t[mb] - 1.20
    sub_b = np.sin(np.cumsum(2 * np.pi * (42.0 + 68.0 * np.exp(-tb * 5.0)) / sr)) * np.exp(-tb * 3.2) * 0.36
    shim = (0.10 * np.sin(2 * np.pi * 523.25 * tb) + 0.08 * np.sin(2 * np.pi * 783.99 * tb)) * np.exp(-tb * 2.4)
    left[mb] += sub_b + shim
    right[mb] += sub_b + shim * 0.94

    # 4. Crisp Camera-Shutter Clicks synced to 3.65s / 3.85s / 4.05s / 5.05s
    for st in (3.65, 3.85, 4.05, 5.05):
        ms = (t >= st) & (t < st + 0.045)
        ts = t[ms] - st
        clk = (rng.uniform(-1.0, 1.0, size=ts.shape) * 0.22 + np.sin(2 * np.pi * 1950.0 * ts) * 0.18) * np.exp(-ts * 120.0)
        left[ms] += clk
        right[ms] += clk * 0.92

    # 5. Subtle escalating static snow texture (5.75s -> 6.48s)
    mg = (t >= 5.75) & (t < 6.48)
    tg = t[mg] - 5.75
    u = tg / 0.73
    stut = (np.sin(2 * np.pi * (16.0 + 20.0 * u) * tg) > -0.25).astype(np.float64)
    left[mg] += rng.uniform(-1.0, 1.0, size=tg.shape) * (0.04 + 0.16 * u**1.4) * stut
    right[mg] += rng.uniform(-1.0, 1.0, size=tg.shape) * (0.04 + 0.16 * u**1.4) * stut

    # Clean mute of music bed right as CRT switches off (6.52s -> 6.62s)
    bed_cut = np.where(t < 6.52, 1.0, np.where(t < 6.62, 1.0 - (t - 6.52) / 0.10, 0.0))
    left *= bed_cut
    right *= bed_cut

    # 6. Authentic CRT TV Power-Off Collapse SFX (6.46s -> 6.84s)
    crt_start = 6.46
    mc = (t >= crt_start) & (t < crt_start + 0.42)
    tc = t[mc] - crt_start
    click = np.sin(2 * np.pi * 1650.0 * tc) * np.exp(-tc * 220.0) * 0.42 + rng.uniform(-1.0, 1.0, size=tc.shape) * np.exp(-tc * 180.0) * 0.36
    f_whine = 1450.0 + 7800.0 * np.exp(-tc * 12.5)
    ph_whine = np.cumsum(2 * np.pi * f_whine / sr)
    whine = (0.28 * np.sin(ph_whine) + 0.11 * np.sin(ph_whine * 0.5)) * np.clip(tc / 0.008, 0.0, 1.0) * np.exp(-tc * 10.5)
    crackle = rng.uniform(-1.0, 1.0, size=tc.shape) * np.clip(tc / 0.01, 0, 1) * np.exp(-tc * 16.0) * 0.24
    thump = np.sin(np.cumsum(2 * np.pi * (36.0 + 82.0 * np.exp(-tc * 18.0)) / sr)) * np.exp(-tc * 11.0) * 0.48
    left[mc] += (click + whine + crackle + thump) * 0.92
    right[mc] += (click * 0.96 + whine * 0.98 + crackle + thump) * 0.92

    # Master fade-in & soft limiting
    fade_in = np.clip(t / 0.18, 0.0, 1.0)
    l_out = np.tanh(left * fade_in * 1.08) * 0.92
    r_out = np.tanh(right * fade_in * 1.08) * 0.92
    pcm = (np.clip(np.stack([l_out, r_out], axis=-1), -1.0, 1.0) * 32767.0).astype(np.int16)

    out_wav.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(out_wav), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())
    print(f"Generated royalty-free CRT audio: {out_wav} ({duration}s)")
