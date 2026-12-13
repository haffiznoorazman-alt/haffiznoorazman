"""Builds a per-video SFX bed (synthesised, no third-party audio) timed to each video's
transitions, then muxes the ONE shared VO master + SFX onto the silent video track."""
import sys, importlib, subprocess, wave
import numpy as np

SR = 48000
DUR = 20.0
rng = np.random.default_rng(7)


def env(n, att, dec):
    a = np.minimum(1, np.arange(n) / max(1, att * SR))
    d = np.exp(-np.arange(n) / (dec * SR))
    return a * d


def lowpass(x, cutoff):
    # one-pole low-pass with time-varying cutoff array (Hz)
    y = np.zeros_like(x)
    acc = 0.0
    k = 1 - np.exp(-2 * np.pi * np.asarray(cutoff) / SR)
    k = np.broadcast_to(k, x.shape)
    for i in range(len(x)):
        acc += k[i] * (x[i] - acc)
        y[i] = acc
    return y


def whoosh(dur=0.35, up=True):
    n = int(dur * SR)
    noise = rng.standard_normal(n)
    cut = np.linspace(300, 5000, n) if up else np.linspace(5000, 300, n)
    x = lowpass(noise, cut) - lowpass(noise, 120)
    shape = np.sin(np.linspace(0, np.pi, n)) ** 2
    return x * shape / (np.abs(x).max() + 1e-9)


def tick(dur=0.12):
    n = int(dur * SR)
    noise = rng.standard_normal(n)
    x = noise - lowpass(noise, 3500)
    return x * env(n, 0.002, 0.025) / 3


def pop(f0=700, f1=1300, dur=0.12):
    n = int(dur * SR)
    f = np.linspace(f0, f1, n)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * env(n, 0.003, 0.035)


def thump(dur=0.35):
    n = int(dur * SR)
    f = np.linspace(110, 45, n)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * env(n, 0.002, 0.09)


def swell(dur=0.6):
    n = int(dur * SR)
    noise = rng.standard_normal(n)
    x = lowpass(noise, 1800) - lowpass(noise, 200)
    shape = np.sin(np.linspace(0, np.pi, n)) ** 3
    return x * shape / (np.abs(x).max() + 1e-9)


def place(buf, snd, t, gain_db):
    i = int(t * SR)
    if i < 0:
        snd, i = snd[-i:], 0
    j = min(len(buf), i + len(snd))
    buf[i:j] += snd[:j - i] * 10 ** (gain_db / 20)


def build_sfx(vid):
    mod = importlib.import_module(f"video{vid}")
    L, F, O = mod.build()
    from engine import Text
    buf = np.zeros(int(DUR * SR))
    for lay in L:
        if not lay.tin:
            continue
        kind, d = lay.tin
        t = lay.t0
        if kind == "flash":
            place(buf, tick(), t, -20)
        elif kind in ("push", "pushup"):
            place(buf, whoosh(0.32), t - 0.12, -21)
        elif kind == "fade":
            place(buf, swell(0.55), t - 0.25, -28)
        elif kind == "zoom":
            place(buf, whoosh(0.25), t - 0.15, -21)
            place(buf, thump(), t, -18)
    for ov in O:
        if isinstance(ov, Text) and ov.anim == "pop":
            place(buf, pop(), ov.t0, -24 if vid != 2 else -21)
    return buf


def main(vid):
    buf = build_sfx(vid)
    buf = np.clip(buf, -0.9, 0.9)
    pcm = (np.stack([buf, buf], 1) * 32767).astype(np.int16)
    path = f"out/sfx_v{vid}.wav"
    w = wave.open(path, "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes()); w.close()
    titles = {1: "VIDEO 01 Clean Editorial", 2: "VIDEO 02 Pink Pop", 3: "VIDEO 03 Magazine", 4: "VIDEO 04 Dark Dynamic"}
    subprocess.run([
        "ffmpeg", "-v", "error", "-y", "-i", f"out/v{vid}_silent.mp4", "-i", "audio/vo_master_final.wav", "-i", path,
        "-filter_complex",
        "[1:a]adelay=150|150,apad[vo];[2:a]apad[sf];[vo][sf]amix=inputs=2:normalize=0:duration=first,"
        "alimiter=limit=0.89:level=false,atrim=0:20,asetpts=N/SR/TB[a]",
        "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
        "-t", "20", "-movflags", "+faststart", "-metadata", f"title={titles[vid]}",
        f"out/VIDEO_0{vid}_baju_tidur_20s.mp4"], check=True)


if __name__ == "__main__":
    for v in sys.argv[1:]:
        main(int(v))
