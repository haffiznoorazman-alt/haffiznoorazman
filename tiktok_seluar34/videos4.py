"""Set D — four NEW edits built from scratch on the Nurin voice-over (its real script).

Whisper word timings on audio/VO_MASTER_NURIN.wav (pauses trimmed, +7% tempo):
  0.00 "Cuba cek beg kuning tu!" | 1.62 "Mesti tak percaya harga seluar ni berapa!" |
  3.88 "Harga murah gila!" | 5.28 "Tapi kualiti bukan macam harga dia." |
  7.28 "Kain lembut," 8.36 "sejuk dan selesa." | 9.48 "Jahitan pun kemas." |
  10.70 jogging 11.32 futsal 11.92 hiking 12.72 hari-hari 13.24 "memang ngam." |
  14.28 "Review pun ramai bagi lima bintang." | 16.08 "Cuba cek beg kuning sekarang!" | 17.52 "Risau harga berubah!" (ends 18.42)

Rules kept: footage always full frame; no circles / small boxes / magnifiers; big text on solid or
shaded backgrounds; NO price shown on screen (price lines in the VO get non-price captions);
last scene = rating + weight size chart + CTA together.
Rating/sold figures are the real ones from the listing screenshot (4.7, 4.5K ratings, 26.9K sold).
"""
import math
import skia
from engine import *
from videos import bag_icon

YEL = (255, 199, 0)
WHITE = (255, 255, 255)
INK = (14, 14, 16)
H0 = 14.2   # last scene start
CTA = 16.08
SZ = [("M", "45–55"), ("L", "55–60"), ("XL", "60–70"), ("2XL", "70–75"), ("3XL", "75–85"), ("4XL", "85–95"),
      ("5XL", "95–110")]

# (t0, t1, line1, line2, t_line2) — on-screen headlines (no price wording)
HEADS = [
    (0.00, 1.52, "CUBA CEK", "BEG KUNING", 0.70),
    (1.62, 3.74, "MESTI TAK", "PERCAYA!", 2.02),
    (3.88, 5.16, "CEK SENDIRI", "DI BEG KUNING", 4.24),
    (5.28, 7.18, "TAPI", "KUALITI DIA?", 5.46),
    (7.28, 9.40, "KAIN LEMBUT", "SEJUK & SELESA", 8.36),
    (9.48, 10.45, "JAHITAN", "KEMAS", 9.80),
    (10.70, 11.28, "JOGGING", None, 0),
    (11.32, 11.88, "FUTSAL", None, 0),
    (11.92, 12.66, "HIKING", None, 0),
    (12.72, 14.15, "HARI-HARI", "MEMANG NGAM!", 13.24),
]
KF_HEM_C6 = [(4.4, (440, 1040)), (4.8, (460, 1178))]
# overrides so other sets (videos5) can reuse these styles with different footage
OVR = {"shots": None, "hem": None, "hem_from": None}


def _ovr(shots, hem_from):
    return (OVR["shots"] or shots), (OVR["hem"] or KF_HEM_C6), (OVR["hem_from"] or hem_from)



# ---------------------------------------------------------------- helpers
class Fn:
    def __init__(self, fn):
        self.fn = fn

    def draw(self, cv, cx):
        self.fn(cv, cx)


def shade(cv, y0, y1, a0, a1):
    p = skia.Paint()
    p.setShader(skia.GradientShader.MakeLinear([skia.Point(0, y0), skia.Point(0, y1)],
                                               [skia.Color(0, 0, 0, int(255 * a0)), skia.Color(0, 0, 0, int(255 * a1))]))
    cv.drawRect(skia.Rect.MakeLTRB(0, y0, W, y1), p)


def star(cv, cx, cy, r, color, alpha, fill=1.0):
    path = skia.Path()
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.45
        x, y = cx + rr * math.cos(ang), cy + rr * math.sin(ang)
        path.moveTo(x, y) if i == 0 else path.lineTo(x, y)
    path.close()
    cv.drawPath(path, paint((255, 255, 255), alpha * 0.25))
    if fill > 0:
        cv.save(); cv.clipRect(skia.Rect.MakeLTRB(cx - r, cy - r, cx - r + 2 * r * fill, cy + r))
        cv.drawPath(path, paint(color, alpha)); cv.restore()


def rating(cv, x, y, a, dark_text=False, size=1.0):
    """real listing data: 4.7 stars, 4.5K ratings, 26.9K sold"""
    col = INK if dark_text else WHITE
    f = font("InterDisplay-Black", int(64 * size))
    w = draw_text(cv, "4.7", x, y, f, col, a, shadow=None if dark_text else (0, 3, 12, 200))
    sx = x + w + 22
    for i in range(5):
        star(cv, sx + 26 * size + i * 54 * size, y - 22 * size, 24 * size, YEL, a, fill=1.0 if i < 4 else 0.7)
    draw_text(cv, "4.5K+ ulasan  ·  26.9K terjual", x, y + 50 * size, font("InterDisplay-SemiBold", int(36 * size)),
              col, a * 0.92, shadow=None if dark_text else (0, 2, 10, 200))


def arrow_to(cv, cx, kf, ax, ay, a, t0, color=WHITE):
    tx, ty, _ = cx.target(kf)
    dx, dy = tx - ax, ty - ay
    L = math.hypot(dx, dy) or 1
    ux, uy = dx / L, dy / L
    g = ease_out((cx.t - t0 - 0.1) / 0.3)
    end = max(0, L - 28) * g
    if end < 20:
        return
    ex, ey = ax + ux * end, ay + uy * end
    cv.drawLine(ax, ay, ex, ey, paint(color, a, stroke=6, shadow=(0, 2, 8, 180)))
    chevron(cv, (ex, ey), (ux, uy), 30, color, a, width=6, shadow=(0, 2, 8, 180))


def cta_block(cv, t, y, light=False):
    a = env(t, CTA, 20.5, 0.25, 0.01)
    if a <= 0:
        return
    k = ease_back((t - CTA) / 0.35, 1.5)
    f = font("InterDisplay-Black", 70)
    col = INK if light else WHITE
    sh = None if light else (0, 3, 14, 220)
    cv.save(); cv.translate(60, y); cv.scale(max(k, 0.01), max(k, 0.01)); cv.translate(-60, -y)
    bag_icon(cv, 60, y - 62, 64, YEL, a)
    w1 = draw_text(cv, "KLIK BEG ", 150, y, f, col, a, shadow=sh)
    draw_text(cv, "KUNING", 150 + w1, y, f, YEL, a, shadow=(0, 3, 14, 220) if not light else (0, 1, 3, 90))
    draw_text(cv, "SEKARANG", 150, y + 60, font("InterDisplay-Bold", 42), col, a, shadow=sh, tracking=5)
    cv.restore()
    b = 9 * (0.5 + 0.5 * math.sin(t * 2 * math.pi * 1.2))
    cv.drawLine(92, y + 22 + b, 92, y + 70 + b, paint(YEL, a, stroke=6, shadow=(0, 2, 6, 170)))
    chevron(cv, (92, y + 74 + b), (0, 1), 22, YEL, a, width=6)


def hook_bag(cv, t, y=1520 - 120):
    """during 'Cuba cek beg kuning tu!' a bouncing arrow points down toward TikTok's yellow bag."""
    a = env(t, 0.65, 1.55, 0.15, 0.15)
    if a <= 0:
        return
    b = 10 * (0.5 + 0.5 * math.sin(t * 2 * math.pi * 1.6))
    bag_icon(cv, 64, y - 70, 58, YEL, a)
    cv.drawLine(93, y + b, 93, y + 56 + b, paint(YEL, a, stroke=7, shadow=(0, 2, 6, 170)))
    chevron(cv, (93, y + 60 + b), (0, 1), 24, YEL, a, width=7)


def rows_in(t, i, base=14.45):
    return ease_out((t - base - i * 0.06) / 0.3)


def kg_hl(t, i):  # sweep highlight down the weight column once the chart has settled
    return 1.0 if t >= 15.3 + i * 0.1 else 0.0


NOTE1, NOTE2 = "*Cutting kecil.", "Pilih ikut berat badan."


# ================================================================ D1 — POP WORD (centre, punch-zoom cuts)
def d1():
    Z = "zoom"
    shots = [
        Shot("c7", 0.4, 0.0, 1.55, z=(1.0, 1.12), c=(380, 560)),
        Shot("c5", 0.0, 1.55, 2.21, z=(1.0, 1.1), c=(360, 700), tin=Z, tin_dur=0.2),
        Shot("c1", 4.2, 3.76, 1.42, z=(1.35, 1.5), c=(460, 380), tin=Z, tin_dur=0.2),
        Shot("c8", 0.0, 5.18, 2.04, z=(1.0, 1.12), c=(440, 640), tin=Z, tin_dur=0.2),
        Shot("c2", 0.2, 7.22, 2.2, z=(1.2, 1.35), c=(520, 660), tin=Z, tin_dur=0.2),
        Shot("c6", 4.35, 9.42, 1.03, speed=0.5, z=(1.15, 1.2), c=(440, 980), tin=Z, tin_dur=0.2),
        Shot("c6", 0.2, 10.45, 0.83, z=(1.05, 1.1), c=(380, 760), tin=Z, tin_dur=0.15),
        Shot("c3", 0.0, 11.28, 0.58, z=(1.2, 1.25), c=(300, 900), tin=Z, tin_dur=0.12),
        Shot("c8", 1.0, 11.86, 0.74, z=(1.3, 1.35), c=(500, 900), tin=Z, tin_dur=0.12),
        Shot("c5", 1.5, 12.6, 1.6, z=(1.0, 1.06), c=(380, 640), tin=Z, tin_dur=0.15),
        Shot("c3", 0.0, H0, 5.8, speed=0.6, z=(1.08, 1.0), c=(360, 620), tin=Z, tin_dur=0.25),
    ]
    shots, hem, (hx, hy) = _ovr(shots, (860, 1330))

    def heads(cv, cx):
        t = cx.t
        for t0, t1, l1, l2, tl2 in HEADS:
            a = env(t, t0, t1, 0.12, 0.12)
            if a <= 0:
                continue
            shade(cv, 860, 1500, 0.0, 0.6 * a)
            big = l2 is None
            for j, (s, ts, y, size, col) in enumerate(
                    [(l1, t0, 1180 if l2 else 1260, 132 if big else 96, WHITE if l2 else YEL),
                     (l2, tl2, 1310, 116, YEL)]):
                if not s or t < ts - 0.05:
                    continue
                k = ease_back((t - ts + 0.05) / 0.22, 2.2)
                f = font("InterDisplay-Black", size)
                w = text_w(f, s)
                if w > 960:
                    f = font("InterDisplay-Black", int(size * 960 / w)); w = 960
                cv.save(); cv.translate(540, y - size * 0.35); cv.scale(k, k); cv.translate(-540, -(y - size * 0.35))
                draw_text(cv, s, 540, y, f, col, a, align="center", shadow=(0, 5, 18, 230))
                cv.restore()
        hook_bag(cv, t)
        if 9.48 <= t <= 10.45:
            arrow_to(cv, cx, hem, hx, hy, env(t, 9.5, 10.45, 0.15, 0.12), 9.5)

    def last(cv, cx):
        t = cx.t
        a = env(t, H0, 20.5, 0.3, 0.01)
        if a <= 0:
            return
        shade(cv, 380, 760, 0.0, 0.78 * a); shade(cv, 760, H, 0.78 * a, 0.86 * a)
        if t >= 14.28:
            ra = a * ease_out((t - 14.28) / 0.3)
            rating(cv, 70, 560, ra)
        y = 720
        rrect(cv, 60, y, 840, 4, 2, YEL, a)
        draw_text(cv, "PILIH SIZE IKUT BERAT BADAN", 60, y + 66, font("InterDisplay-Black", 46), WHITE, a)
        for i, (s, kg) in enumerate(SZ):
            col, row = (0, i) if i < 4 else (1, i - 4)
            x = 60 + col * 440
            yy = y + 150 + row * 88
            ra = a * rows_in(t, i)
            draw_text(cv, s, x, yy, font("InterDisplay-Black", 58), YEL, ra)
            draw_text(cv, kg + " kg", x + 390, yy, font("InterDisplay-Bold", 58), YEL if kg_hl(t, i) else WHITE, ra,
                      align="right")
        na = a * env(t, 14.9, 20.5, 0.3, 0.01)
        draw_text(cv, NOTE1, 500, y + 150 + 3 * 88 - 18, font("InterDisplay-Bold", 34), WHITE, na)
        draw_text(cv, NOTE2, 500, y + 150 + 3 * 88 + 20, font("InterDisplay-Medium", 30), (225, 225, 225), na)
        cta_block(cv, t, 1420)

    return shots, [Fn(heads), Fn(last)], "neutral", (0, 0, 0)


# ================================================================ D2 — EDGE BANNER (full-width black band, slide in)
def d2():
    W8 = "whip"
    shots = [
        Shot("c1", 0.0, 0.0, 1.55, z=(1.0, 1.15), c=(360, 520)),
        Shot("c6", 0.0, 1.55, 2.21, z=(1.0, 1.08), c=(380, 640), tin=W8, tin_dur=0.2),
        Shot("c7", 3.0, 3.76, 1.42, z=(1.3, 1.4), c=(440, 520), tin=W8, tin_dur=0.2),
        Shot("c3", 1.0, 5.18, 2.04, z=(1.35, 1.5), c=(560, 900), tin=W8, tin_dur=0.2),
        Shot("c2", 7.4, 7.22, 2.2, z=(1.1, 1.2), c=(420, 700), tin=W8, tin_dur=0.2),
        Shot("c6", 4.35, 9.42, 1.03, speed=0.5, z=(1.3, 1.35), c=(450, 1060), tin=W8, tin_dur=0.2),
        Shot("c6", 1.0, 10.45, 0.83, z=(1.1, 1.15), c=(380, 820), tin=W8, tin_dur=0.15),
        Shot("c4", 1.6, 11.28, 0.58, z=(1.0, 1.05), c=(208, 470), tin=W8, tin_dur=0.12),
        Shot("c6", 2.6, 11.86, 0.74, z=(1.25, 1.3), c=(420, 950), tin=W8, tin_dur=0.12),
        Shot("c8", 0.3, 12.6, 1.6, z=(1.0, 1.06), c=(420, 640), tin=W8, tin_dur=0.15),
        Shot("c8", 0.0, H0, 5.8, speed=0.6, z=(1.06, 1.0), c=(420, 600), tin=W8, tin_dur=0.25),
    ]
    shots, hem, (hx, hy) = _ovr(shots, (760, 1150))

    def heads(cv, cx):
        t = cx.t
        for t0, t1, l1, l2, tl2 in HEADS:
            a = env(t, t0, t1, 0.12, 0.12)
            if a <= 0:
                continue
            y = 1150
            bh = 230 if l2 else 170
            u = ease_out((t - t0) / 0.25)
            cv.save(); cv.translate((1 - u) * W, 0)
            cv.drawRect(skia.Rect.MakeXYWH(0, y, W, bh), paint((8, 8, 10), a * 0.92))
            cv.drawRect(skia.Rect.MakeXYWH(0, y, W, 8), paint(YEL, a))
            if l2:
                draw_text(cv, l1, 70, y + 92, font("InterDisplay-Black", 74), WHITE, a, shadow=None)
                if t >= tl2 - 0.05:
                    v = ease_out((t - tl2 + 0.05) / 0.2)
                    draw_text(cv, l2, 70 + (1 - v) * 80, y + 190, font("InterDisplay-Black", 86), YEL, a * v, shadow=None)
            else:
                draw_text(cv, l1, 70, y + 125, font("InterDisplay-Black", 112), YEL, a, shadow=None)
            cv.restore()
        hook_bag(cv, t, 1000)
        if 9.48 <= t <= 10.45:
            arrow_to(cv, cx, hem, hx, hy, env(t, 9.5, 10.45, 0.15, 0.12), 9.5, YEL)

    def last(cv, cx):
        t = cx.t
        a = env(t, H0, 20.5, 0.3, 0.01)
        if a <= 0:
            return
        # rating banner on top, size banner in the middle — both edge to edge
        if t >= 14.28:
            ra = a * ease_out((t - 14.28) / 0.25)
            cv.drawRect(skia.Rect.MakeXYWH(0, 470, W * ra, 160), paint((8, 8, 10), 0.9 * a))
            rating(cv, 70, 548, ra)
        y = 690
        u = ease_out((t - H0 - 0.1) / 0.3)
        cv.drawRect(skia.Rect.MakeXYWH(0, y, W * u, 640), paint((8, 8, 10), 0.92 * a))
        cv.drawRect(skia.Rect.MakeXYWH(0, y, W * u, 8), paint(YEL, a))
        draw_text(cv, "SIZE  ·  BERAT BADAN", 70, y + 82, font("InterDisplay-Black", 50), YEL, a, shadow=None)
        tw = 192
        for i, (s, kg) in enumerate(SZ):
            col, row = (i % 4, i // 4)
            x = 70 + col * (tw + 14)
            yy = y + 130 + row * 210
            ra = a * rows_in(t, i)
            cv.drawRect(skia.Rect.MakeXYWH(x, yy, tw, 190), paint(YEL if kg_hl(t, i) else (40, 40, 44), ra))
            tc = INK if kg_hl(t, i) else WHITE
            draw_text(cv, s, x + tw / 2, yy + 80, font("InterDisplay-Black", 62), tc, ra, shadow=None, align="center")
            draw_text(cv, kg, x + tw / 2, yy + 136, font("InterDisplay-Bold", 42), tc, ra, shadow=None, align="center")
            draw_text(cv, "kg", x + tw / 2, yy + 172, font("InterDisplay-SemiBold", 28), tc, ra * 0.8, shadow=None, align="center")
        na = a * env(t, 14.9, 20.5, 0.3, 0.01)
        x = 70 + 3 * (tw + 14)
        draw_text(cv, "*Cutting", x + 4, y + 130 + 210 + 60, font("InterDisplay-Bold", 34), WHITE, na, shadow=None)
        draw_text(cv, "kecil. Pilih", x + 4, y + 130 + 210 + 100, font("InterDisplay-Medium", 30), (220, 220, 220), na, shadow=None)
        draw_text(cv, "ikut berat.", x + 4, y + 130 + 210 + 136, font("InterDisplay-Medium", 30), (220, 220, 220), na, shadow=None)
        cta_block(cv, t, 1425)

    return shots, [Fn(heads), Fn(last)], "sport", (0, 0, 0)


# ================================================================ D3 — EDITORIAL INDEX (left, numbered, soft fades)
def d3():
    F = "fade"
    shots = [
        Shot("c8", 3.6, 0.0, 1.55, z=(1.15, 1.3), c=(420, 520)),
        Shot("c1", 1.0, 1.55, 2.21, z=(1.05, 1.15), c=(360, 520), tin=F, tin_dur=0.25),
        Shot("c5", 4.2, 3.76, 1.42, z=(1.3, 1.4), c=(520, 420), tin=F, tin_dur=0.25),
        Shot("c7", 0.5, 5.18, 2.04, z=(1.2, 1.3), c=(420, 540), tin=F, tin_dur=0.25),
        Shot("c2", 1.0, 7.22, 2.2, z=(1.5, 1.6), c=(540, 640), tin=F, tin_dur=0.25),
        Shot("c6", 4.35, 9.42, 1.03, speed=0.5, z=(1.05, 1.1), c=(420, 900), tin=F, tin_dur=0.25),
        Shot("c6", 0.0, 10.45, 0.83, z=(1.0, 1.05), c=(380, 700), tin="cut"),
        Shot("c3", 0.4, 11.28, 0.58, z=(1.0, 1.05), c=(360, 700), tin="cut"),
        Shot("c4", 3.0, 11.86, 0.74, z=(1.0, 1.05), c=(208, 420), tin="cut"),
        Shot("c8", 0.0, 12.6, 1.6, z=(1.0, 1.05), c=(420, 640), tin=F, tin_dur=0.2),
        Shot("c5", 0.0, H0, 5.8, speed=0.6, z=(1.06, 1.0), c=(380, 620), tin=F, tin_dur=0.35),
    ]
    shots, hem, (hx, hy) = _ovr(shots, (520, 1100))
    idx = {"KAIN LEMBUT": "01", "JAHITAN": "02", "JOGGING": "03", "FUTSAL": "03", "HIKING": "03", "HARI-HARI": "03"}

    def heads(cv, cx):
        t = cx.t
        for t0, t1, l1, l2, tl2 in HEADS:
            a = env(t, t0, t1, 0.2, 0.15)
            if a <= 0:
                continue
            shade(cv, 820, 1500, 0.0, 0.7 * a)
            y = 1200
            tag = idx.get(l1)
            u = ease_out((t - t0) / 0.35)
            cv.save(); cv.translate(0, (1 - u) * 24)
            if tag:
                draw_text(cv, tag, 70, y - 120, font("InterDisplay-Bold", 44), YEL, a, tracking=4)
                rrect(cv, 140, y - 136, 90 * u, 4, 2, YEL, a)
            if l2:
                draw_text(cv, l1, 70, y, font("InterDisplay-Medium", 72), WHITE, a, shadow=(0, 3, 14, 220))
                if t >= tl2 - 0.05:
                    v = ease_out((t - tl2 + 0.05) / 0.3)
                    draw_text(cv, l2, 70, y + 120, font("InterDisplay-Black", 104), WHITE, a * v, shadow=(0, 4, 16, 230))
                    rrect(cv, 70, y + 146, 300 * v, 6, 3, YEL, a)
            else:
                draw_text(cv, l1, 70, y + 90, font("InterDisplay-Black", 128), WHITE, a, shadow=(0, 4, 16, 230))
            cv.restore()
        hook_bag(cv, t)
        if 9.48 <= t <= 10.45:
            arrow_to(cv, cx, hem, hx, hy, env(t, 9.5, 10.45, 0.15, 0.12), 9.5)

    def last(cv, cx):
        t = cx.t
        a = env(t, H0, 20.5, 0.4, 0.01)
        if a <= 0:
            return
        x, y, w, h = 60, 520, 840, 700
        k = ease_out((t - H0) / 0.45)
        cv.save(); cv.translate(0, (1 - k) * 60)
        rrect(cv, x, y, w, h, 34, (250, 248, 244), a * 0.96, shadow=(0, 12, 34, 120))
        if t >= 14.28:
            rating(cv, x + 50, y + 104, a * ease_out((t - 14.28) / 0.3), dark_text=True)
        cv.drawLine(x + 50, y + 200, x + w - 50, y + 200, paint(INK, a * 0.15, stroke=2))
        fp = font("InterDisplay-Bold", 38)
        draw_text(cv, "PANDUAN SIZE", x + 50, y + 262, fp, (150, 110, 0), a, shadow=None, tracking=6)
        draw_text(cv, "ikut berat badan", x + 50 + text_w(fp, "PANDUAN SIZE") + 6 * 12 + 22, y + 262, font("InterDisplay-Medium", 36), (90, 90, 90), a, shadow=None)
        for i, (s, kg) in enumerate(SZ):
            col, row = (0, i) if i < 4 else (1, i - 4)
            cx0 = x + 50 + col * 400
            yy = y + 360 + row * 92
            ra = a * rows_in(t, i)
            draw_text(cv, s, cx0, yy, font("InterDisplay-Black", 56), INK, ra, shadow=None)
            draw_text(cv, kg + " kg", cx0 + 335, yy, font("InterDisplay-SemiBold", 48),
                      (190, 130, 0) if kg_hl(t, i) else INK, ra, shadow=None, align="right")
        na = a * env(t, 14.9, 20.5, 0.3, 0.01)
        draw_text(cv, NOTE1, x + 450, y + 360 + 3 * 92 - 18, font("InterDisplay-Bold", 32), INK, na, shadow=None)
        draw_text(cv, NOTE2, x + 450, y + 360 + 3 * 92 + 18, font("InterDisplay-Medium", 28), (90, 90, 90), na, shadow=None)
        cv.restore()
        if t >= CTA:
            shade(cv, 1360, H, 0.0, 0.6 * a)
        cta_block(cv, t, 1430)

    return shots, [Fn(heads), Fn(last)], "warm", (0, 0, 0)


# ================================================================ D4 — HIGHLIGHT SWEEP (top-left, yellow marker grows)
def d4():
    S = "slideup"
    shots = [
        Shot("c3", 0.0, 0.0, 1.55, z=(1.0, 1.1), c=(360, 700)),
        Shot("c7", 1.5, 1.55, 2.21, z=(1.1, 1.2), c=(400, 560), tin=S, tin_dur=0.22),
        Shot("c8", 4.0, 3.76, 1.42, z=(1.25, 1.35), c=(430, 480), tin=S, tin_dur=0.22),
        Shot("c1", 6.0, 5.18, 2.04, z=(1.2, 1.3), c=(400, 460), tin=S, tin_dur=0.22),
        Shot("c2", 0.4, 7.22, 2.2, z=(1.45, 1.55), c=(560, 680), tin=S, tin_dur=0.22),
        Shot("c6", 4.35, 9.42, 1.03, speed=0.5, z=(1.2, 1.25), c=(450, 1000), tin=S, tin_dur=0.2),
        Shot("c6", 0.6, 10.45, 0.83, z=(1.0, 1.05), c=(380, 700), tin="cut"),
        Shot("c4", 0.5, 11.28, 0.58, z=(1.0, 1.05), c=(208, 420), tin="cut"),
        Shot("c8", 0.6, 11.86, 0.74, z=(1.1, 1.15), c=(420, 760), tin="cut"),
        Shot("c5", 0.6, 12.6, 1.6, z=(1.0, 1.06), c=(380, 640), tin=S, tin_dur=0.2),
        Shot("c7", 0.0, H0, 5.8, speed=0.55, z=(1.15, 1.02), c=(380, 560), tin=S, tin_dur=0.25),
    ]
    shots, hem, (hx, hy) = _ovr(shots, (300, 560))

    def marker_line(cv, s, x, y, size, t, ts, a, hl):
        f = font("InterDisplay-Black", size)
        w = text_w(f, s)
        if w > 900:
            f = font("InterDisplay-Black", int(size * 900 / w)); w = 900
        if hl:
            u = ease_out((t - ts) / 0.3)
            rrect(cv, x - 18, y - size * 0.82, (w + 36) * u, size * 1.08, 10, YEL, a)
            # text colour flips to ink where the marker has passed
            cv.save(); cv.clipRect(skia.Rect.MakeLTRB(x - 18, y - size, x - 18 + (w + 36) * u, y + size))
            draw_text(cv, s, x, y, f, INK, a, shadow=None)
            cv.restore()
            cv.save(); cv.clipRect(skia.Rect.MakeLTRB(x - 18 + (w + 36) * u, y - size, W, y + size))
            draw_text(cv, s, x, y, f, WHITE, a, shadow=(0, 4, 14, 220))
            cv.restore()
        else:
            draw_text(cv, s, x, y, f, WHITE, a, shadow=(0, 4, 14, 220))

    def heads(cv, cx):
        t = cx.t
        for t0, t1, l1, l2, tl2 in HEADS:
            a = env(t, t0, t1, 0.12, 0.12)
            if a <= 0:
                continue
            shade(cv, 0, 760, 0.6 * a, 0.0)
            if l2:
                marker_line(cv, l1, 80, 340, 92, t, t0, a, False)
                if t >= tl2 - 0.05:
                    marker_line(cv, l2, 80, 470, 104, t, tl2, a, True)
            else:
                marker_line(cv, l1, 80, 400, 132, t, t0, a, True)
        hook_bag(cv, t)
        if 9.48 <= t <= 10.45:
            arrow_to(cv, cx, hem, hx, hy, env(t, 9.5, 10.45, 0.15, 0.12), 9.5, YEL)

    def last(cv, cx):
        t = cx.t
        a = env(t, H0, 20.5, 0.3, 0.01)
        if a <= 0:
            return
        shade(cv, 0, 260, 0.3 * a, 0.72 * a); cv.drawRect(skia.Rect.MakeLTRB(0, 260, W, 1150), paint((0, 0, 0), 0.72 * a))
        cv.drawRect(skia.Rect.MakeLTRB(0, 1150, W, H), paint((0, 0, 0), 0.8 * a))
        if t >= 14.28:
            rating(cv, 80, 330, a * ease_out((t - 14.28) / 0.3))
        y = 600
        draw_text(cv, "PILIH SIZE", 80, y, font("InterDisplay-Black", 60), WHITE, a)
        u = ease_out((t - H0 - 0.2) / 0.3)
        fb = font("InterDisplay-Black", 60)
        wb = text_w(fb, "BERAT BADAN")
        rrect(cv, 80 + text_w(fb, "PILIH SIZE ") - 14, y - 50, (wb + 28) * u, 64, 8, YEL, a)
        draw_text(cv, "BERAT BADAN", 80 + text_w(fb, "PILIH SIZE "), y, fb, INK, a * u, shadow=None)
        for i, (s, kg) in enumerate(SZ):
            yy = y + 96 + i * 92
            ra = a * rows_in(t, i)
            hl = kg_hl(t, i)
            rrect(cv, 80, yy - 66, 520, 82, 14, YEL if hl else (255, 255, 255), ra * (0.95 if hl else 0.12))
            draw_text(cv, s, 110, yy, font("InterDisplay-Black", 56), INK if hl else WHITE, ra, shadow=None)
            draw_text(cv, kg + " kg", 570, yy, font("InterDisplay-Bold", 56), INK if hl else WHITE, ra, shadow=None,
                      align="right")
        na = a * env(t, 14.9, 20.5, 0.3, 0.01)
        draw_text(cv, NOTE1, 630, y + 96 + 5 * 92, font("InterDisplay-Bold", 34), WHITE, na)
        draw_text(cv, "Pilih ikut", 630, y + 96 + 5 * 92 + 40, font("InterDisplay-Medium", 30), (225, 225, 225), na)
        draw_text(cv, "berat badan.", 630, y + 96 + 5 * 92 + 76, font("InterDisplay-Medium", 30), (225, 225, 225), na)
        cta_block(cv, t, 1430)

    return shots, [Fn(heads), Fn(last)], "rich", (0, 0, 0)


VIDEOS4 = {"D1_pop_word": d1, "D2_edge_banner": d2, "D3_editorial_index": d3, "D4_highlight_sweep": d4}
