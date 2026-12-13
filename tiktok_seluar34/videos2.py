"""Set B — 4 new edits (simple, clear, premium). Same VO master as set A.

Rules for this set (user feedback):
  * footage always FULL FRAME (no windows / no shrunk picture)
  * no circles, no small squares, no magnifier popups — details are shown by
    zooming the footage itself + one clean arrow
  * big, high-contrast text on solid backgrounds
VO timings identical to set A (see videos.py docstring).
"""
import math
import skia
from engine import *
from videos import (KF_SABAH, KF_PERAK, KF_FABRIC_C2, KF_BAND_C2B, KF_CORD_C2B, KF_BAND_C2A, KF_CORD_C2A,
                    KF_POCKET_C5, KF_BAND_C3, KF_CORD_C3, KF_KL_C7, bag_icon)

YEL = (255, 199, 0)
WHITE = (255, 255, 255)
INK = (14, 14, 16)
E0 = 9.95
CTA0 = 14.6


# ---------------------------------------------------------------- simple building blocks
def label(cv, s, x, y, size, style, a, align="left", fname="InterDisplay-Black", pad=(30, 18)):
    """text on a solid block. style: dark | yellow | white | none. returns box rect."""
    f = font(fname, size)
    w = text_w(f, s)
    if align == "center":
        x -= w / 2
    bx, by, bw, bh = x - pad[0], y - size * 0.80 - pad[1], w + 2 * pad[0], size * 1.0 + 2 * pad[1]
    if style == "dark":
        rrect(cv, bx, by, bw, bh, 16, (10, 10, 12), a * 0.88)
        col = WHITE
    elif style == "yellow":
        rrect(cv, bx, by, bw, bh, 16, YEL, a)
        col = INK
    elif style == "white":
        rrect(cv, bx, by, bw, bh, 16, WHITE, a * 0.96)
        col = INK
    else:
        col = WHITE
    draw_text(cv, s, x, y, f, col, a, shadow=(0, 3, 12, 200) if style == "none" else None)
    return bx, by, bw, bh


class Arrow:
    """big label + ONE clean arrow to a tracked detail. no rings, no boxes at the target."""

    def __init__(self, t0, t1, kf, text, xy, style="dark", size=64, color=WHITE, gap=26, align="left"):
        self.t0, self.t1, self.kf, self.text, self.xy = t0, t1, kf, text, xy
        self.style, self.size, self.color, self.gap, self.align = style, size, color, gap, align

    def draw(self, cv, cx):
        t = cx.t
        a = env(t, self.t0, self.t1, 0.18, 0.18)
        if a <= 0:
            return
        k = ease_out((t - self.t0) / 0.3)
        cv.save(); cv.translate(0, (1 - k) * 30)
        bx, by, bw, bh = label(cv, self.text, self.xy[0], self.xy[1], self.size, self.style, a, align=self.align)
        cv.restore()
        tx, ty, _ = cx.target(self.kf)
        ay = by if ty < by else by + bh
        ax = min(max(tx, bx + 40), bx + bw - 40)
        dx, dy = tx - ax, ty - ay
        L = math.hypot(dx, dy) or 1
        ux, uy = dx / L, dy / L
        grow = ease_out((t - self.t0 - 0.1) / 0.35)
        end = max(0, L - self.gap) * grow
        if end < 20:
            return
        ex, ey = ax + ux * end, ay + uy * end
        cv.drawLine(ax + ux * 10, ay + uy * 10, ex, ey, paint(self.color, a, stroke=6, shadow=(0, 2, 8, 170)))
        chevron(cv, (ex, ey), (ux, uy), 30, self.color, a, width=6, shadow=(0, 2, 8, 170))


class Fn:
    def __init__(self, fn):
        self.fn = fn

    def draw(self, cv, cx):
        self.fn(cv, cx.t)


def bottom_shade(cv, t, t0, t1, top=1150, strength=0.75):
    a = env(t, t0, t1, 0.3, 0.2)
    if a <= 0:
        return
    p = skia.Paint()
    p.setShader(skia.GradientShader.MakeLinear([skia.Point(0, top), skia.Point(0, H)],
                                               [skia.Color(0, 0, 0, 0), skia.Color(0, 0, 0, int(255 * strength * a))]))
    cv.drawRect(skia.Rect.MakeLTRB(0, top, W, H), p)


def chart_shade(cv, t, top=620, solid=900, strength=0.8):
    a = env(t, E0, 20.5, 0.3, 0.01)
    if a <= 0:
        return
    p = skia.Paint()
    p.setShader(skia.GradientShader.MakeLinear([skia.Point(0, top), skia.Point(0, solid)],
                                               [skia.Color(0, 0, 0, 0), skia.Color(0, 0, 0, int(255 * strength * a))]))
    cv.drawRect(skia.Rect.MakeLTRB(0, top, W, solid), p)
    cv.drawRect(skia.Rect.MakeLTRB(0, solid, W, H), paint((0, 0, 0), strength * a))


def top_shade(cv, t, t0, t1, bottom=760, strength=0.7):
    a = env(t, t0, t1, 0.2, 0.2)
    if a <= 0:
        return
    p = skia.Paint()
    p.setShader(skia.GradientShader.MakeLinear([skia.Point(0, 0), skia.Point(0, bottom)],
                                               [skia.Color(0, 0, 0, int(255 * strength * a)), skia.Color(0, 0, 0, 0)]))
    cv.drawRect(skia.Rect.MakeLTRB(0, 0, W, bottom), p)


def cta(cv, t, y, style):
    """CTA under the size chart, inside safe zone; arrow points down to TikTok's yellow bag."""
    a = env(t, CTA0, 20.5, 0.25, 0.01)
    if a <= 0:
        return
    k = ease_out((t - CTA0) / 0.3)
    cv.save(); cv.translate(0, (1 - k) * 26)
    f = font("InterDisplay-Black", 66)
    s1, s2 = "KLIK BEG ", "KUNING"
    w1, w2 = text_w(f, s1), text_w(f, s2)
    x = 60
    bag_icon(cv, x, y - 58, 60, YEL, a)
    tx = x + 84
    col = INK if style == "light" else WHITE
    sh = None if style == "light" else (0, 3, 12, 210)
    draw_text(cv, s1, tx, y, f, col, a, shadow=sh)
    draw_text(cv, s2, tx + w1, y, f, YEL, a, shadow=(0, 3, 12, 210) if style != "light" else (0, 1, 3, 90))
    b = 9 * (0.5 + 0.5 * math.sin(t * 2 * math.pi * 1.2))
    ax = x + 30
    cv.drawLine(ax, y + 22 + b, ax, y + 66 + b, paint(YEL, a, stroke=6, shadow=(0, 2, 6, 170)))
    chevron(cv, (ax, y + 70 + b), (0, 1), 22, YEL, a, width=6)
    draw_text(cv, "SEKARANG", tx, y + 62, font("InterDisplay-Bold", 40), col, a, shadow=sh, tracking=4)
    cv.restore()


SZ = [("M", "45–55"), ("L", "55–60"), ("XL", "60–70"), ("2XL", "70–75"), ("3XL", "75–85"), ("4XL", "85–95"),
      ("5XL", "95–110")]


def rows_in(t, i):
    return ease_out((t - E0 - 0.3 - i * 0.06) / 0.3)


def hl(t, i):
    """highlight weight column row by row while VO says 'pilih ikut berat badan' (12.9-14.3)"""
    return 1.0 if t >= 12.9 + i * 0.12 else 0.0


NOTE = "*Cutting kecil. Berat badan panduan sahaja."


# ================================================================ B1 — BOLD CAPTION BAR
# dark solid caption bar mid-low, punch-in zooms on details, card chart 2 columns
def b1():
    shots = [
        Shot("c5", 0.0, 0.0, 2.9, z=(1.0, 1.12), c=(360, 700)),
        Shot("c1", 4.0, 2.9, 1.5, z=(1.35, 1.5), c=(470, 360), tin="zoom", tin_dur=0.25),
        Shot("c6", 3.0, 4.4, 2.35, z=(1.0, 1.15), c=(380, 760), tin="zoom", tin_dur=0.25),
        Shot("c3", 4.3, 6.75, 1.93, speed=0.85, z=(1.45, 1.6), c=(240, 280), c1=(200, 300), tin="zoom", tin_dur=0.25),
        Shot("c5", 4.2, 8.68, 1.27, z=(1.55, 1.7), c=(520, 330), tin="zoom", tin_dur=0.25),
        Shot("c8", 0.0, E0, 10.05, speed=0.6, z=(1.0, 1.08), c=(420, 600), c1=(420, 560), tin="zoom", tin_dur=0.3),
    ]

    def hook(cv, t):
        a = env(t, 0.25, 2.85, 0.2, 0.2)
        if a <= 0:
            return
        top_shade(cv, t, 0, 2.9, 820, 0.55)
        for i, (s, st, sz, t0) in enumerate([("BEST PAKAI", "none", 70, 0.55), ("SELUAR", "dark", 120, 0.9),
                                             ("TIGA SUKU NI!", "yellow", 104, 1.25)]):
            u = ease_out((t - t0 + 0.15) / 0.25)
            if u <= 0:
                continue
            cv.save(); cv.translate(0, (1 - u) * 40)
            label(cv, s, 540, 330 + i * 165, sz, st, a * u, align="center")
            cv.restore()

    def cap(t0, t1, s, style="dark", y=1330):
        return Fn(lambda cv, t: (lambda a: label(cv, s, 540, y + (1 - ease_out((t - t0) / 0.25)) * 30, 76, style, a,
                                                  align="center") if a > 0 else None)(env(t, t0, t1, 0.18, 0.18)))

    def chart(cv, t):
        a = env(t, E0 + 0.1, 20.5, 0.3, 0.01)
        if a <= 0:
            return
        bottom_shade(cv, t, E0, 20.5, 700, 0.85)
        x, y, w = 60, 760, 840
        label(cv, "PILIH SIZE IKUT BERAT BADAN", x + 20, y, 50, "yellow", a)
        rowh = 92
        for i, (s, kg) in enumerate(SZ):
            col, row = (0, i) if i < 4 else (1, i - 4)
            cx = x + col * 430
            cy = y + 120 + row * rowh
            ra = a * rows_in(t, i)
            rrect(cv, cx, cy - 64, 410, 82, 14, (10, 10, 12), ra * 0.88)
            draw_text(cv, s, cx + 26, cy, font("InterDisplay-Black", 54), YEL, ra, shadow=None)
            draw_text(cv, kg + " kg", cx + 390, cy, font("InterDisplay-Bold", 54),
                      YEL if hl(t, i) else WHITE, ra, shadow=None, align="right")
        na = a * env(t, 11.95, 20.5, 0.3, 0.01)
        cx, cy = x + 430, y + 120 + 3 * rowh
        rrect(cv, cx, cy - 64, 410, 82, 14, (10, 10, 12), na * 0.88)
        draw_text(cv, "*Cutting kecil", cx + 26, cy - 22, font("InterDisplay-Bold", 32), WHITE, na, shadow=None)
        draw_text(cv, "berat badan = panduan", cx + 26, cy + 8, font("InterDisplay-Medium", 28), (220, 220, 220), na, shadow=None)
        cta(cv, t, 1420, "dark")

    els = [Fn(hook),
           cap(3.03, 4.38, "DESIGN LIGA MALAYSIA"),
           cap(4.42, 5.5, "CEPAT KERING", "yellow"),
           cap(5.54, 6.65, "SENANG DICUCI", "yellow"),
           Arrow(6.9, 7.85, KF_BAND_C3, "PINGGANG GETAH", (540, 1330), align="center"),
           Arrow(7.89, 8.65, KF_CORD_C3, "TALI SERUT", (540, 1330), align="center"),
           Arrow(8.72, 9.9, KF_POCKET_C5, "POKET TEPI", (540, 1330), align="center"),
           Fn(chart)]
    return shots, els, "neutral", (0, 0, 0)


# ================================================================ B2 — YELLOW MARKER
# black text on yellow marker blocks at the TOP, clean white chart card at the bottom
def b2():
    shots = [
        Shot("c7", 0.5, 0.0, 2.9, z=(1.05, 1.2), c=(360, 560)),
        Shot("c8", 4.0, 2.9, 1.5, z=(1.25, 1.4), c=(430, 470), tin="whip", tin_dur=0.22),
        Shot("c2", 0.3, 4.4, 2.35, z=(1.3, 1.45), c=(520, 680), c1=(520, 600), tin="whip", tin_dur=0.22),
        Shot("c2", 5.6, 6.75, 1.93, z=(1.25, 1.3), c=(330, 420), tin="whip", tin_dur=0.22),
        Shot("c5", 3.9, 8.68, 1.27, z=(1.3, 1.4), c=(500, 380), tin="whip", tin_dur=0.22),
        Shot("c6", 0.0, E0, 10.05, speed=0.6, z=(1.0, 1.06), c=(380, 560), tin="whip", tin_dur=0.25),
    ]

    def marker(t0, t1, lines, y0=330, size=92):
        def f(cv, t):
            a = env(t, t0, t1, 0.15, 0.18)
            if a <= 0:
                return
            for i, s in enumerate(lines):
                u = ease_out((t - t0 - i * 0.12) / 0.25)
                if u <= 0:
                    continue
                fnt = font("InterDisplay-Black", size)
                w = text_w(fnt, s)
                x = 70
                y = y0 + i * (size + 44)
                cv.save(); cv.clipRect(skia.Rect.MakeXYWH(x - 30, y - size, (w + 60) * u, size * 1.4))
                label(cv, s, x, y, size, "yellow", a)
                cv.restore()
        return Fn(f)

    def chart(cv, t):
        a = env(t, E0 + 0.1, 20.5, 0.3, 0.01)
        if a <= 0:
            return
        x, y, w, h = 60, 780, 840, 560
        k = ease_out((t - E0) / 0.4)
        cv.save(); cv.translate(0, (1 - k) * 50)
        rrect(cv, x, y, w, h, 26, WHITE, a * 0.96, shadow=(0, 10, 30, 120))
        rrect(cv, x, y, w, 96, 26, YEL, a)
        cv.drawRect(skia.Rect.MakeXYWH(x, y + 60, w, 36), paint(YEL, a))
        draw_text(cv, "SIZE  ·  BERAT BADAN (KG)", x + w / 2, y + 66, font("InterDisplay-Black", 46), INK, a,
                  shadow=None, align="center")
        for i, (s, kg) in enumerate(SZ):
            col, row = (0, i) if i < 4 else (1, i - 4)
            cx = x + 40 + col * 410
            cy = y + 170 + row * 86
            ra = a * rows_in(t, i)
            draw_text(cv, s, cx, cy, font("InterDisplay-Black", 54), INK, ra, shadow=None)
            draw_text(cv, kg, cx + 350, cy, font("InterDisplay-Bold", 54), (200, 140, 0) if hl(t, i) else INK, ra,
                      shadow=None, align="right")
            if row < 3:
                cv.drawLine(cx, cy + 28, cx + 360, cy + 28, paint(INK, ra * 0.12, stroke=2))
        na = a * env(t, 11.95, 20.5, 0.3, 0.01)
        draw_text(cv, "*Cutting kecil", x + 450, y + 170 + 3 * 86 - 14, font("InterDisplay-Bold", 32), INK, na, shadow=None)
        draw_text(cv, "berat = panduan sahaja", x + 450, y + 170 + 3 * 86 + 22, font("InterDisplay-Medium", 28),
                  (90, 90, 90), na, shadow=None)
        cv.restore()
        bottom_shade(cv, t, CTA0, 20.5, 1340, 0.6)
        cta(cv, t, 1430, "dark")

    els = [Fn(lambda cv, t: top_shade(cv, t, 0, 9.95, 700, 0.35)),
           marker(0.3, 2.85, ["BEST PAKAI", "SELUAR", "TIGA SUKU NI!"], 330, 100),
           marker(3.03, 4.38, ["DESIGN", "LIGA MALAYSIA"]),
           marker(4.42, 5.5, ["CEPAT KERING"]),
           marker(5.54, 6.65, ["SENANG DICUCI"]),
           Arrow(6.9, 7.85, KF_BAND_C2B, "PINGGANG GETAH", (70, 1300), style="yellow"),
           Arrow(7.89, 8.65, KF_CORD_C2B, "TALI SERUT", (70, 1300), style="yellow"),
           Arrow(8.72, 9.9, KF_POCKET_C5, "POKET TEPI", (70, 1300), style="yellow"),
           Fn(chart)]
    return shots, els, "clean", (0, 0, 0)


# ================================================================ B3 — CINEMATIC CENTER
# big centred white type on soft shade, slow fades, no card: chart sits on a dark gradient
def b3():
    shots = [
        Shot("c3", 0.0, 0.0, 2.9, z=(1.0, 1.1), c=(360, 700)),
        Shot("c3", 3.6, 2.9, 1.5, z=(1.15, 1.3), c=(380, 520), tin="fade", tin_dur=0.3),
        Shot("c8", 0.5, 4.4, 2.35, z=(1.25, 1.35), c=(460, 760), tin="fade", tin_dur=0.3),
        Shot("c2", 2.2, 6.75, 1.93, speed=0.68, z=(1.5, 1.6), c=(400, 260), c1=(320, 230), tin="fade", tin_dur=0.3),
        Shot("c5", 3.6, 8.68, 1.27, z=(1.3, 1.4), c=(480, 400), tin="fade", tin_dur=0.3),
        Shot("c5", 0.0, E0, 10.05, speed=0.6, z=(1.08, 1.0), c=(380, 640), tin="fade", tin_dur=0.4),
    ]

    def centre(t0, t1, small, big, y=1180, bigcol=WHITE):
        def f(cv, t):
            a = env(t, t0, t1, 0.3, 0.25)
            if a <= 0:
                return
            bottom_shade(cv, t, t0, t1, y - 380, 0.8)
            u = ease_out((t - t0) / 0.4)
            cv.save(); cv.translate(0, (1 - u) * 24)
            if small:
                draw_text(cv, small, 540, y - 120, font("InterDisplay-Bold", 52), YEL, a, align="center", tracking=10,
                          shadow=(0, 3, 12, 220))
            fb = font("InterDisplay-Black", 108)
            yy = y
            for line in big:
                draw_text(cv, line, 540, yy, fb, bigcol, a, align="center", shadow=(0, 4, 18, 230))
                yy += 118
            cv.restore()
        return Fn(f)

    def chart(cv, t):
        a = env(t, E0 + 0.1, 20.5, 0.4, 0.01)
        if a <= 0:
            return
        chart_shade(cv, t, 560, 860, 0.78)
        y = 800
        draw_text(cv, "PANDUAN SIZE", 540, y, font("InterDisplay-Bold", 46), YEL, a, align="center", tracking=10)
        draw_text(cv, "ikut berat badan (kg)", 540, y + 58, font("InterDisplay-SemiBold", 42), WHITE, a, align="center")
        for i, (s, kg) in enumerate(SZ):
            col, row = (0, i) if i < 4 else (1, i - 4)
            cx = 90 + col * 440
            cy = y + 150 + row * 84
            ra = a * rows_in(t, i)
            draw_text(cv, s, cx, cy, font("InterDisplay-Black", 56), WHITE, ra)
            draw_text(cv, kg, cx + 360, cy, font("InterDisplay-Bold", 56), YEL if hl(t, i) else WHITE, ra, align="right")
            cv.drawLine(cx, cy + 26, cx + 360, cy + 26, paint(WHITE, ra * 0.25, stroke=2))
        na = a * env(t, 11.95, 20.5, 0.3, 0.01)
        draw_text(cv, "*Cutting kecil", 530, y + 150 + 3 * 84 - 16, font("InterDisplay-Bold", 32), WHITE, na)
        draw_text(cv, "berat = panduan sahaja", 530, y + 150 + 3 * 84 + 20, font("InterDisplay-Medium", 28), (215, 215, 215), na)
        cta(cv, t, 1420, "dark")

    els = [centre(0.3, 2.85, "BEST PAKAI", ["SELUAR", "TIGA SUKU NI!"], 1200),
           centre(3.03, 4.38, "DESIGN", ["LIGA MALAYSIA"], 1320),
           centre(4.42, 5.5, "KAIN", ["CEPAT KERING"], 1320),
           centre(5.54, 6.65, "KAIN", ["SENANG DICUCI"], 1320),
           Fn(lambda cv, t: bottom_shade(cv, t, 6.75, 9.95, 1000, 0.7)),
           Arrow(6.9, 7.85, KF_BAND_C2A, "PINGGANG GETAH", (540, 1330), style="none", size=80, align="center"),
           Arrow(7.89, 8.65, KF_CORD_C2A, "TALI SERUT", (540, 1330), style="none", size=80, align="center"),
           Arrow(8.72, 9.9, KF_POCKET_C5, "POKET TEPI", (540, 1330), style="none", size=80, align="center"),
           Fn(chart)]
    return shots, els, "warm", (0, 0, 0)


# ================================================================ B4 — STACKED LEFT + ACCENT BAR
# left-aligned headline with vertical yellow bar, white label chips, tile chart 4+3
def b4():
    shots = [
        Shot("c6", 0.0, 0.0, 2.9, z=(1.0, 1.1), c=(380, 640), c1=(380, 720)),
        Shot("c7", 3.0, 2.9, 1.5, z=(1.3, 1.45), c=(450, 480), tin="slideup", tin_dur=0.25),
        Shot("c2", 1.0, 4.4, 2.35, z=(1.5, 1.65), c=(540, 640), tin="slideup", tin_dur=0.25),
        Shot("c3", 0.3, 6.75, 1.93, speed=0.6, z=(1.6, 1.7), c=(250, 380), tin="slideup", tin_dur=0.25),
        Shot("c5", 3.6, 8.68, 1.27, z=(1.15, 1.25), c=(460, 500), tin="slideup", tin_dur=0.25),
        Shot("c3", 0.0, E0, 10.05, speed=0.6, z=(1.1, 1.0), c=(360, 640), tin="slideup", tin_dur=0.3),
    ]

    def stack(t0, t1, lines, y0=360, size=110, small=None):
        def f(cv, t):
            a = env(t, t0, t1, 0.15, 0.18)
            if a <= 0:
                return
            top_shade(cv, t, t0, t1, y0 + len(lines) * size + 260, 0.6)
            n = len(lines)
            hbar = (n * (size + 16) + (60 if small else 0)) * ease_out((t - t0) / 0.3)
            rrect(cv, 60, y0 - size - (60 if small else 0) + 10, 14, hbar, 7, YEL, a)
            yy = y0
            if small:
                draw_text(cv, small, 104, y0 - size - 8, font("InterDisplay-Bold", 48), YEL, a, tracking=6,
                          shadow=(0, 3, 12, 220))
            for i, s in enumerate(lines):
                u = ease_out((t - t0 - 0.08 * i) / 0.28)
                draw_text(cv, s, 104 - (1 - u) * 50, yy, font("InterDisplay-Black", size), WHITE, a * u,
                          shadow=(0, 4, 16, 230))
                yy += size + 16
        return Fn(f)

    def chart(cv, t):
        a = env(t, E0 + 0.1, 20.5, 0.3, 0.01)
        if a <= 0:
            return
        chart_shade(cv, t, 560, 820, 0.78)
        y = 800
        rrect(cv, 60, y - 62, 14, 74, 7, YEL, a)
        draw_text(cv, "PILIH SIZE IKUT BERAT", 100, y, font("InterDisplay-Black", 56), WHITE, a, shadow=(0, 3, 12, 220))
        tw, th, gx, gy = 195, 168, 20, 22
        for i, (s, kg) in enumerate(SZ):
            col, row = (i % 4, i // 4)
            x = 60 + col * (tw + gx)
            yy = y + 50 + row * (th + gy)
            ra = a * rows_in(t, i)
            k = ease_back((t - E0 - 0.3 - i * 0.06) / 0.35, 1.4)
            cv.save(); cv.translate(x + tw / 2, yy + th / 2); cv.scale(max(0.01, k), max(0.01, k)); cv.translate(-(x + tw / 2), -(yy + th / 2))
            rrect(cv, x, yy, tw, th, 20, YEL if hl(t, i) else WHITE, ra * 0.96)
            draw_text(cv, s, x + tw / 2, yy + 70, font("InterDisplay-Black", 60), INK, ra, shadow=None, align="center")
            draw_text(cv, kg, x + tw / 2, yy + 122, font("InterDisplay-Bold", 38), INK, ra, shadow=None, align="center")
            draw_text(cv, "kg", x + tw / 2, yy + 154, font("InterDisplay-SemiBold", 26), (70, 70, 70), ra, shadow=None, align="center")
            cv.restore()
        na = a * env(t, 11.95, 20.5, 0.3, 0.01)
        x = 60 + 3 * (tw + gx)
        yy = y + 50 + th + gy
        draw_text(cv, "*Cutting", x + 6, yy + 60, font("InterDisplay-Bold", 34), WHITE, na)
        draw_text(cv, "kecil. Berat", x + 6, yy + 100, font("InterDisplay-Medium", 30), (225, 225, 225), na)
        draw_text(cv, "= panduan", x + 6, yy + 136, font("InterDisplay-Medium", 30), (225, 225, 225), na)
        cta(cv, t, 1420, "dark")

    els = [stack(0.3, 2.85, ["SELUAR", "TIGA SUKU NI!"], 420, 120, small="BEST PAKAI"),
           stack(3.03, 4.38, ["LIGA", "MALAYSIA"], 400, 110, small="DESIGN"),
           stack(4.42, 5.5, ["CEPAT", "KERING"], 400, 110, small="KAIN"),
           stack(5.54, 6.65, ["SENANG", "DICUCI"], 400, 110, small="KAIN"),
           Arrow(6.9, 7.85, [(0.3, (150, 228)), (1.5, (150, 228))], "PINGGANG GETAH", (70, 1300), style="white"),
           Arrow(7.89, 8.65, [(0.3, (200, 300)), (1.5, (200, 300))], "TALI SERUT", (70, 1300), style="white"),
           Arrow(8.72, 9.9, KF_POCKET_C5, "POKET TEPI", (70, 1300), style="white"),
           Fn(chart)]
    return shots, els, "rich", (0, 0, 0)


VIDEOS2 = {"B1_caption_bar": b1, "B2_yellow_marker": b2, "B3_cinematic_center": b3, "B4_stacked_accent": b4}
