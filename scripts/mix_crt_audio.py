import wave
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent.parent


def build_crt_bgm(in_wav: Path, out_wav: Path, duration: float = 6.95, crt_start: float = 6.46) -> None:
    with wave.open(str(in_wav), "rb") as wf:
        sr = wf.getframerate()
        ch = wf.getnchannels()
        raw = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float64).reshape(-1, ch)
    audio = raw / 32768.0
    if ch == 1:
        audio = np.repeat(audio, 2, axis=1)

    n = int(round(sr * duration))
    out = np.zeros((n, 2), dtype=np.float64)
    copy_n = min(n, audio.shape[0])
    out[:copy_n] = audio[:copy_n]

    t = np.linspace(0.0, duration, n, endpoint=False)

    # 1. Cleanly cut the original music right as the heavy drum punch ends (6.60s -> 6.72s)
    #    so ZERO trailing orchestral melody plays after the TV switches off!
    bgm_env = np.where(t < 6.60, 1.0, np.where(t < 6.72, 1.0 - (t - 6.60) / 0.12, 0.0))
    out[:, 0] *= bgm_env
    out[:, 1] *= bgm_env

    # 2. Authentic CRT TV Power-Off Sound Effect starting at crt_start (6.46s -> 6.84s)
    rng = np.random.default_rng(1998)
    m = (t >= crt_start) & (t < crt_start + 0.42)
    tc = t[m] - crt_start

    # (a) Crisp mechanical power-switch click + high-voltage relay snap at t=0..18ms
    click = (
        np.sin(2 * np.pi * 1650.0 * tc) * np.exp(-tc * 220.0) * 0.42
        + rng.uniform(-1.0, 1.0, size=tc.shape) * np.exp(-tc * 180.0) * 0.36
    )

    # (b) Iconic CRT flyback transformer high-voltage pitch-drop whine (9200 Hz -> 1450 Hz)
    #     plus subtle 2nd harmonic shimmer as the horizontal scanline collapses to a dot!
    f_whine = 1450.0 + 7800.0 * np.exp(-tc * 12.5)
    ph_whine = np.cumsum(2 * np.pi * f_whine / sr)
    whine_env = np.clip(tc / 0.008, 0.0, 1.0) * np.exp(-tc * 10.5)
    whine = (0.28 * np.sin(ph_whine) + 0.11 * np.sin(ph_whine * 0.5)) * whine_env

    # (c) Brief electrostatic static-discharge crackle during vertical/horizontal collapse (0..180ms)
    static_env = np.clip(tc / 0.01, 0, 1) * np.exp(-tc * 16.0)
    crackle_l = rng.uniform(-1.0, 1.0, size=tc.shape) * static_env * 0.24
    crackle_r = rng.uniform(-1.0, 1.0, size=tc.shape) * static_env * 0.24

    # (d) Deep analog CRT power-off cabinet thump / degauss sub-drop (115Hz -> 36Hz)
    f_thump = 36.0 + 82.0 * np.exp(-tc * 18.0)
    ph_thump = np.cumsum(2 * np.pi * f_thump / sr)
    thump = np.sin(ph_thump) * np.exp(-tc * 11.0) * 0.46

    sfx_l = click + whine + crackle_l + thump
    sfx_r = click * 0.96 + whine * 0.98 + crackle_r + thump

    out[m, 0] += sfx_l * 0.92
    out[m, 1] += sfx_r * 0.92

    # Soft limiting to prevent any clipping
    out = np.tanh(out * 1.05) * 0.94
    pcm = (np.clip(out, -1.0, 1.0) * 32767.0).astype(np.int16)

    out_wav.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(out_wav), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())
    print(f"Mixed CRT power-off audio: {out_wav} ({duration}s)")


if __name__ == "__main__":
    build_crt_bgm(
        ROOT / "assets" / "bgm_original.wav",
        ROOT / "assets" / "bgm_crt_end.wav",
        duration=6.95,
        crt_start=6.46,
    )
