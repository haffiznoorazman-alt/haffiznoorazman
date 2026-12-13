"""Render vertical 1080x1920 explainer frames synced to voice-over segment times.

Usage: python3 render.py segments.json out_dir
segments.json: list of [start, end] seconds for the 9 script lines.
"""
import json, math, os, sys
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
BG1, BG2 = (10, 18, 38), (18, 40, 78)
ACC, ACC2, WHITE, MUTED = (255, 196, 0), (0, 210, 170), (245, 247, 250), (160, 175, 200)
RED = (255, 90, 90)
F = "/usr/share/fonts/opentype/inter/"
def font(size, w="Bold"):
    return ImageFont.truetype(F + f"Inter-{w}.otf", size)

# Safe zone for critical info: keep away from right 150px buttons and bottom 380px caption area.
SAFE_L, SAFE_R, SAFE_T, SAFE_B = 48, W - 150, 200, H - 400
CX = (SAFE_L + SAFE_R) // 2

def ease(t):
    t = max(0.0, min(1.0, t)); return 1 - (1 - t) ** 3

def bg():
    im = Image.new("RGB", (W, H), BG1)
    d = ImageDraw.Draw(im)
    for y in range(0, H, 4):
        k = y / H
        c = tuple(int(BG1[i] + (BG2[i] - BG1[i]) * k) for i in range(3))
        d.rectangle([0, y, W, y + 4], fill=c)
    # subtle full-bleed grid
    for x in range(0, W, 60):
        d.line([x, 0, x, H], fill=(255, 255, 255, 0) if False else (24, 44, 80), width=1)
    for y in range(0, H, 60):
        d.line([0, y, W, y], fill=(24, 44, 80), width=1)
    return im

BASE = bg()

def text_c(d, y, s, f, fill, cx=CX):
    w = d.textlength(s, font=f)
    d.text((cx - w / 2, y), s, font=f, fill=fill)

def wrap(d, s, f, maxw):
    words, lines, cur = s.split(), [], ""
    for w_ in words:
        t = (cur + " " + w_).strip()
        if d.textlength(t, font=f) <= maxw: cur = t
        else: lines.append(cur); cur = w_
    lines.append(cur); return lines

def caption(d, s, p):
    """Keyword caption block in the safe zone above bottom UI."""
    f = font(44, "SemiBold")
    lines = wrap(d, s, f, SAFE_R - SAFE_L - 40)
    h = len(lines) * 58 + 32
    y0 = SAFE_B - h
    a = ease(p * 4)
    d.rounded_rectangle([SAFE_L, y0, SAFE_R, y0 + h], 24, fill=(0, 0, 0))
    for i, l in enumerate(lines):
        text_c(d, y0 + 16 + i * 58, l, f, WHITE)

def counter(v, dec=0):
    return f"{v:,.{dec}f}"

def person(d, x, y, s, col):
    d.ellipse([x - s * .22, y, x + s * .22, y + s * .44], fill=col)
    d.rounded_rectangle([x - s * .36, y + s * .5, x + s * .36, y + s], int(s * .2), fill=col)

def building(d, x, y, floors, units, cw, ch, p, lit_col=ACC):
    gap = 4
    bw, bh = units * (cw + gap) + gap, floors * (ch + gap) + gap
    d.rectangle([x, y, x + bw, y + bh], fill=(40, 58, 95))
    n = int(ease(p) * floors * units)
    k = 0
    for f_ in range(floors - 1, -1, -1):
        for u in range(units):
            col = lit_col if k < n else (60, 80, 120)
            xx, yy = x + gap + u * (cw + gap), y + gap + f_ * (ch + gap)
            d.rectangle([xx, yy, xx + cw, yy + ch], fill=col); k += 1
    return bw, bh

def scene(i, p, t):
    im = BASE.copy(); d = ImageDraw.Draw(im)
    pop = ease(p * 3)
    if i == 0:  # hook
        text_c(d, 260, "SEMUA RAKYAT MALAYSIA", font(66), WHITE)
        text_c(d, 350, "duduk dalam", font(54, "Medium"), MUTED)
        text_c(d, 430, "SELANGOR?", font(118), ACC)
        # crowd of people flowing in
        for r in range(7):
            for c in range(9):
                k = (r * 9 + c) / 63
                if k <= ease(p * 1.6):
                    person(d, SAFE_L + 60 + c * 100, 700 + r * 120, 80, ACC2 if (r + c) % 3 else WHITE)
        text_c(d, 1580 - 150, "Berapa flat perlu dibina?", font(58), ACC, )
    elif i == 1:
        text_c(d, 300, "Penduduk Malaysia 2026", font(56, "SemiBold"), MUTED)
        v = 34.4 * ease(p * 1.8)
        text_c(d, 420, f"{v:.1f} JUTA", font(160), ACC)
        text_c(d, 620, "orang", font(60, "Medium"), WHITE)
        for r in range(6):
            for c in range(10):
                person(d, SAFE_L + 40 + c * 88, 790 + r * 115, 74, WHITE if (r * 10 + c) / 60 < ease(p * 2) else (50, 70, 110))
        text_c(d, 1500, "Sumber: DOSM, Anggaran Penduduk Semasa 2026", font(30, "Medium"), MUTED)
    elif i == 2:
        text_c(d, 260, "34.4 juta  ÷  5 orang", font(70), WHITE)
        # family of 5
        for k in range(5):
            person(d, CX - 280 + k * 140, 400, 110 if k < 2 else 80, ACC2)
        text_c(d, 620, "=", font(90), MUTED)
        v = 6.88 * ease((p - .15) * 2.2)
        text_c(d, 740, f"{v:.2f} JUTA", font(150), ACC)
        text_c(d, 930, "keluarga  =  unit rumah", font(56, "SemiBold"), WHITE)
        # house icon
        hx, hy = CX, 1100
        d.polygon([(hx - 170, hy + 120), (hx, hy), (hx + 170, hy + 120)], fill=ACC)
        d.rectangle([hx - 130, hy + 120, hx + 130, hy + 330], fill=WHITE)
        d.rectangle([hx - 35, hy + 220, hx + 35, hy + 330], fill=BG1)
    elif i == 3:
        text_c(d, 230, "1 BLOK FLAT", font(84), ACC)
        bw, bh = 10 * 46 + 44, 20 * 40 + 84
        building(d, CX - bw // 2 - 60, 380, 20, 10, 42, 36, p * 1.4)
        f = font(44)
        d.text((CX + bw // 2 - 40, 400), "20", font=font(72), fill=WHITE)
        d.text((CX + bw // 2 - 40, 480), "tingkat", font=font(36, "Medium"), fill=MUTED)
        text_c(d, 1250, "10 unit × 20 tingkat", font(56, "SemiBold"), WHITE)
        text_c(d, 1330, "= 200 UNIT", font(96), ACC2)
    elif i == 4:
        text_c(d, 240, "6.88 juta ÷ 200 unit", font(62, "SemiBold"), MUTED)
        v = 34400 * ease(p * 1.6)
        text_c(d, 340, counter(v), font(190), ACC)
        text_c(d, 570, "BLOK FLAT!", font(96), WHITE)
        # skyline of many mini buildings
        n = int(ease(p * 1.5) * 96)
        for k in range(n):
            r, c = divmod(k, 12)
            x = SAFE_L + 10 + c * 70; y = 780 + r * 95
            hgt = 60 + ((k * 37) % 25)
            d.rectangle([x, y + 85 - hgt, x + 52, y + 85], fill=ACC2 if k % 4 else ACC)
    elif i in (5, 6, 7):
        # Selangor area square (schematic, to scale) 7951 km2
        side = 700
        x0, y0 = CX - side // 2, 520
        d.rectangle([x0, y0, x0 + side, y0 + side], fill=(30, 70, 120), outline=WHITE, width=4)
        d.text((x0 + 20, y0 + 16), "SELANGOR ≈ 8,000 km²", font=font(40), fill=WHITE)
        if i == 5:
            text_c(d, 250, "Muat ke?", font(110), ACC)
            text_c(d, 1300, "Keluasan Selangor", font(56, "SemiBold"), WHITE)
            text_c(d, 1380, "hampir 8,000 km persegi", font(50, "Medium"), MUTED)
        else:
            frac = 344 / 7951
            s = side * math.sqrt(frac)
            grow = ease(p * 2) if i == 6 else 1
            ss = s * grow
            bx, by = x0 + side - 40 - s, y0 + side - 40 - s
            d.rectangle([bx, by, bx + ss, by + ss], fill=ACC)
            if i == 6:
                text_c(d, 220, "344 km²", font(130), ACC)
                text_c(d, 380, "untuk 34,400 blok (1 hektar/blok)", font(42, "SemiBold"), WHITE)
                pct = 4.3 * ease(p * 2)
                text_c(d, 1270, f"≈ {pct:.1f}%", font(140), ACC2)
                text_c(d, 1440, "sahaja tanah Selangor", font(52, "SemiBold"), WHITE)
            else:
                # KL comparison 243 km2
                k = side * math.sqrt(243 / 7951)
                kx = x0 + 60
                d.rectangle([kx, by + s - k, kx + k, by + s], fill=RED)
                d.text((kx, by + s + 12), "KL 243 km²", font=font(34), fill=WHITE)
                d.text((bx - 10, by + s + 12), "344 km²", font=font(34), fill=ACC)
                text_c(d, 220, "YA, MUAT!", font(130), ACC2)
                text_c(d, 1270, "≈ 1.4× keluasan", font(84), WHITE)
                text_c(d, 1380, "Kuala Lumpur", font(84), ACC)
    elif i == 8:
        text_c(d, 240, "Tanah BUKAN masalahnya", font(64), WHITE)
        text_c(d, 340, "Cabaran sebenar:", font(56, "SemiBold"), MUTED)
        items = [("AIR", (0, 170, 255)), ("MAKANAN", ACC), ("KERJA", ACC2), ("JALAN RAYA", RED)]
        for k, (s, col) in enumerate(items):
            a = ease((p * 4) - k * .5)
            if a <= 0: continue
            y = 470 + k * 230
            x = SAFE_L + int((1 - a) * -300)
            d.rounded_rectangle([x, y, SAFE_R, y + 190], 28, fill=col)
            d.text((x + 50, y + 45), s, font=font(92), fill=BG1)
        text_c(d, 1430, "untuk 34 juta orang!", font(64), ACC)
    return im

WORDS = json.load(open("words.json"))

def live_caption(d, t):
    """Word-synced caption: current phrase (up to 4 words), current word highlighted."""
    ws = [w for w in WORDS if not w["text"].startswith("[") and not w["text"].endswith("]") and w["text"] not in ("strong",)]
    idx = max([k for k, w in enumerate(ws) if w["start"] - 0.08 <= t] or [0])
    if t > ws[idx]["end"] + 0.6: return
    g0 = (idx // 3) * 3
    grp = ws[g0:g0 + 3]
    parts = [w["text"].upper() for w in grp]
    size = 52
    while True:
        f = font(size)
        total = sum(d.textlength(p + " ", font=f) for p in parts)
        if total <= (SAFE_R - SAFE_L) - 60 or size <= 36: break
        size -= 2
    x = CX - total / 2; y = 1560
    d.rounded_rectangle([x - 28, y - 18, x + total + 14, y + 80], 22, fill=(0, 0, 0))
    for k, p in enumerate(parts):
        col = ACC if g0 + k == idx else WHITE
        d.text((x, y), p, font=f, fill=col)
        x += d.textlength(p + " ", font=f)

def main():
    segs = json.load(open(sys.argv[1])); out = sys.argv[2]; total = float(sys.argv[3])
    os.makedirs(out, exist_ok=True)
    # scene boundaries: each scene runs from its line start to next line start
    starts = [0.0] + [s for s, e in segs[1:]]
    n = int(math.ceil(total * FPS))
    for fi in range(n):
        t = fi / FPS
        i = max(k for k in range(len(starts)) if starts[k] <= t)
        end = starts[i + 1] if i + 1 < len(starts) else total
        p = (t - starts[i]) / max(.1, end - starts[i])
        im = scene(i, p, t); live_caption(ImageDraw.Draw(im), t + 0.08); im.save(f"{out}/f{fi:05d}.png")

if __name__ == "__main__":
    main()
