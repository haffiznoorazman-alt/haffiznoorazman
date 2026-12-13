"""usage:
  python3 build.py stills <VIDEO|all> <t1,t2,...>   -> contact sheet for checking pointer placement
  python3 build.py full <VIDEO|all>                 -> final mp4 (VO master + per-video SFX)
"""
import sys, os, subprocess, wave
import numpy as np
from PIL import Image
import engine
from videos import VIDEOS

ROOT = os.path.dirname(os.path.abspath(__file__))
SCR = os.environ.get("SCRATCH", "/tmp/claude-0/s/224999275748/scratchpad")
engine.register_clips(os.path.join(SCR, "clips"))
VO = os.path.join(ROOT, "audio", "VO_MASTER.wav")
OUT = os.path.join(ROOT, "output")
SR = 48000


# ------------------------------------------------------------ synthesized SFX (no external assets)
def _env(n, a=0.005, r=0.2):
    t = np.arange(n) / SR
    e = np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / max(r, 1e-4))
    return e


def whoosh(d=0.35, up=True, bright=1.0):
    n = int(d * SR)
    x = np.random.default_rng(3).standard_normal(n)
    t = np.linspace(0, 1, n)
    out = np.zeros(n)
    # sweep a simple one-pole low-pass cutoff
    fc = (300 + 4500 * bright * (t if up else 1 - t))
    a = np.exp(-2 * np.pi * fc / SR)
    y = 0.0
    for i in range(n):
        y = a[i] * y + (1 - a[i]) * x[i]
        out[i] = y
    shape = np.sin(np.pi * t) ** 1.5
    return out * shape * 1.6


def tick(f=2200, d=0.06, amp=0.5):
    n = int(d * SR)
    t = np.arange(n) / SR
    return amp * np.sin(2 * np.pi * f * t) * np.exp(-t / 0.012)


def pop(amp=0.7):
    n = int(0.12 * SR)
    t = np.arange(n) / SR
    f = 900 * np.exp(-t / 0.03) + 300
    return amp * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.035)


def impact(amp=0.9):
    n = int(0.6 * SR)
    t = np.arange(n) / SR
    f = 120 * np.exp(-t / 0.08) + 42
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.18)
    noise = np.random.default_rng(1).standard_normal(n) * np.exp(-t / 0.02) * 0.35
    return amp * (body + noise)


def riser(d=0.9):
    n = int(d * SR)
    t = np.linspace(0, 1, n)
    f = 200 + 900 * t ** 2
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.25
    nz = whoosh(d, True, 0.8) * 0.6
    return (s + nz) * t ** 2


def chime(amp=0.35):
    n = int(0.7 * SR)
    t = np.arange(n) / SR
    s = sum(np.sin(2 * np.pi * f * t) * w for f, w in ((1318.5, 1), (1975.5, 0.5), (2637, 0.25)))
    return amp * s * np.exp(-t / 0.22) * np.minimum(1, t / 0.004)


SFX = {
    "V01_clean_studio": [(0.0, chime(0.25)), (2.82, whoosh(0.3, True, 0.6) * 0.35), (4.3, whoosh(0.3, False, 0.7) * 0.35),
                         (4.45, tick()), (5.54, tick()), (6.9, tick()), (7.89, tick()), (8.6, whoosh(0.3, True, 0.7) * 0.35),
                         (8.72, tick()), (9.1, riser(0.85) * 0.5), (9.98, chime(0.3)), (14.62, pop(0.5))],
    "V02_futsal_power": [(0.0, impact(0.95)), (1.42, whoosh(0.22, True, 1.0) * 0.5), (2.88, impact(0.6)),
                         (4.3, whoosh(0.3, True, 1.0) * 0.5), (4.45, tick(1800)), (5.54, tick(1800)),
                         (6.68, whoosh(0.35, False, 1.0) * 0.5), (6.9, pop(0.45)), (7.89, pop(0.45)),
                         (8.6, whoosh(0.3, True, 1.0) * 0.5), (9.1, riser(0.85) * 0.6), (9.95, impact(0.7)),
                         (14.62, pop(0.6))],
    "V03_editorial_detail": [(0.0, whoosh(0.6, False, 0.35) * 0.3), (2.75, whoosh(0.5, True, 0.35) * 0.25),
                             (4.3, whoosh(0.5, True, 0.35) * 0.25), (4.45, tick(1500, amp=0.3)), (6.9, tick(1500, amp=0.3)),
                             (7.89, tick(1500, amp=0.3)), (8.72, tick(1500, amp=0.3)), (9.6, whoosh(0.7, True, 0.4) * 0.3),
                             (9.98, chime(0.22)), (14.62, chime(0.25))],
    "V04_collection_rack": [(0.55, pop(0.5)), (0.66, pop(0.45)), (0.92, pop(0.5)), (1.22, pop(0.55)), (1.82, pop(0.5)),
                            (2.82, whoosh(0.28, True, 0.9) * 0.45), (4.35, whoosh(0.3, True, 0.8) * 0.4),
                            (4.45, pop(0.4)), (5.54, pop(0.4)), (6.7, whoosh(0.3, False, 0.9) * 0.4), (6.9, tick()),
                            (7.89, tick()), (8.62, whoosh(0.28, True, 0.9) * 0.45), (8.72, tick()),
                            (9.1, riser(0.85) * 0.5), (9.98, impact(0.5)), (14.62, pop(0.6))],
}


def make_audio(name, path):
    w = wave.open(VO)
    assert w.getframerate() == SR
    ch = w.getnchannels()
    vo = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    vo = vo.reshape(-1, ch).mean(1)
    n = 20 * SR
    vo = np.pad(vo, (0, max(0, n - len(vo))))[:n]
    fx = np.zeros(n)
    for t, s in SFX[name]:
        i = int(t * SR)
        j = min(n, i + len(s))
        fx[i:j] += s[:j - i]
    fx *= 10 ** (-12 / 20)  # SFX sit well under the voice
    mix = vo + fx
    peak = np.abs(mix).max()
    if peak > 0.89:  # keep true-peak headroom, never clip
        mix *= 0.89 / peak
    st = np.stack([mix, mix], 1)
    o = wave.open(path, "wb"); o.setnchannels(2); o.setsampwidth(2); o.setframerate(SR)
    o.writeframes((st * 32767).astype(np.int16).tobytes()); o.close()


def stills(name, times):
    shots, els, grade, bg = VIDEOS[name]()
    d = os.path.join(SCR, "stills"); os.makedirs(d, exist_ok=True)
    frames = sorted(int(round(t * 30)) for t in times)
    # render sequentially from 0 so readers stay valid but only save requested frames
    import engine as E
    g = E.make_grade(grade)
    buf = np.zeros((E.H, E.W, 4), np.uint8)
    import skia
    surf = skia.Surface(buf)
    E.BUF["a"] = buf
    imgs = []
    for f in range(0, max(frames) + 1):
        t = f / 30
        base, cur, src = E.compose_base(shots, t, f, bg, None)
        if f not in frames:
            continue
        base = E.apply_grade(base, g)
        buf[..., :3] = base; buf[..., 3] = 255
        cx = E.Ctx(t, cur, src, base)
        with surf as cv:
            for e in els:
                if hasattr(e, "t0") and not (e.t0 - 0.05 <= t <= e.t1 + 0.05):
                    continue
                e.draw(cv, cx)
            # safe-zone guides
            cv.drawRect(skia.Rect.MakeLTRB(60, 200, 900, 1490), E.paint((255, 0, 255), 0.6, stroke=2))
        im = Image.fromarray(buf[..., :3].copy()).resize((360, 640))
        imgs.append(im)
    for s in shots:
        if s.reader: s.reader.close(); s.reader = None
    cols = min(6, len(imgs))
    rows = (len(imgs) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * 360, rows * 640))
    for i, im in enumerate(imgs):
        sheet.paste(im, ((i % cols) * 360, (i // cols) * 640))
    p = os.path.join(d, f"{name}.jpg"); sheet.save(p, quality=85); print(p)


def full(name):
    os.makedirs(OUT, exist_ok=True)
    shots, els, grade, bg = VIDEOS[name]()
    wav = os.path.join(SCR, f"{name}_mix.wav")
    make_audio(name, wav)
    out = os.path.join(OUT, f"{name}.mp4")
    engine.render(name, shots, els, out, grade=grade, bg_color=bg, audio=wav)
    print(out)


if __name__ == "__main__":
    mode, which = sys.argv[1], sys.argv[2]
    names = list(VIDEOS) if which == "all" else [n for n in VIDEOS if n.startswith(which)]
    for n in names:
        if mode == "stills":
            stills(n, [float(x) for x in sys.argv[3].split(",")])
        else:
            full(n)
