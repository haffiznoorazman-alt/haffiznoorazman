"""Four creative directions sharing ONE voice-over master.

VO word timings (seconds, after spacing edit in build_vo):
  hook "Best pakai seluar tiga suku ni!"        0.59 - 2.27
  "Design bola Liga Malaysia"                   3.03 - 4.38
  "kain cepat kering"                           4.42 - 5.50
  "senang nak cuci"                             5.54 - 6.54
  "Pinggang getah"                              6.92 - 7.61
  "ada tali serut"                              7.37 - 8.65  (tali serut 7.89)
  "siap poket tepi"                             8.70 - 9.77
  "Size M sampai 5XL"                           10.08 - 11.94
  "cutting kecil"                               11.98 - 12.82
  "so pilih ikut berat badan"                   12.90 - 14.26
  "Nak order, klik beg kuning sekarang!"        14.69 - 16.73
Scene grid: A hook 0-2.9 | B design 2.9-4.4 | C material 4.4-6.75 | D details 6.75-9.95 |
            E size chart + CTA (one combined last scene) 9.95-20.0
"""
import math
import skia
from engine import *

YEL = (255, 199, 0)
WHITE = (255, 255, 255)
INK = (18, 18, 20)

# --------------------------------------------------------------- tracked targets (source px, source sec)
KF_SABAH = [(4.0, (470, 390, 70)), (5.0, (410, 460, 90)), (5.9, (390, 510, 100))]
KF_PERAK = [(3.0, (294, 406, 30)), (4.0, (340, 406, 40)), (5.0, (390, 526, 76)), (5.9, (370, 586, 90))]
KF_FABRIC_C2 = [(0.3, (540, 720)), (1.2, (590, 690)), (2.0, (580, 610)), (2.5, (540, 530)), (3.0, (440, 510))]
KF_BAND_C2B = [(5.6, (560, 365)), (6.2, (130, 372)), (6.8, (130, 400)), (7.4, (130, 330))]
KF_CORD_C2B = [(5.6, (200, 420)), (6.2, (300, 330)), (6.8, (330, 365)), (7.4, (380, 300))]
KF_BAND_C2A = [(2.2, (500, 175)), (2.7, (440, 125)), (3.1, (420, 80)), (3.5, (400, 75))]
KF_CORD_C2A = [(2.2, (430, 380)), (2.7, (320, 260)), (3.1, (215, 230)), (3.5, (185, 230))]
KF_POCKET_C5 = [(3.5, (470, 230)), (4.2, (500, 240)), (4.9, (520, 300)), (5.6, (560, 310))]
KF_BAND_C3 = [(4.3, (330, 110)), (4.8, (320, 145)), (5.3, (300, 160)), (5.9, (300, 145))]
KF_CORD_C3 = [(4.3, (205, 270)), (4.8, (165, 300)), (5.3, (110, 330)), (5.9, (65, 330))]
KF_SEL_C7 = [(0.5, (370, 472)), (3.0, (330, 470))]
KF_KL_C7 = [(3.0, (494, 470)), (6.0, (380, 472))]

E0 = 9.95  # last scene start
CTA0 = 14.6


# --------------------------------------------------------------- shared vector bits
def bag_icon(cv, x, y, s, color, alpha):
    """simple shopping-bag glyph (matches the yellow basket meaning)."""
    p = paint(color, alpha)
    body = skia.Path()
    body.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y + s * 0.28, s, s * 0.72), s * 0.12, s * 0.12))
    cv.drawPath(body, p)
    h = skia.Path()
    h.addArc(skia.Rect.MakeXYWH(x + s * 0.25, y, s * 0.5, s * 0.6), 180, 180)
    cv.drawPath(h, paint(color, alpha, stroke=max(2, s * 0.09)))


def check_icon(cv, x, y, s, color, alpha, w=5):
    path = skia.Path()
    path.moveTo(x, y + s * 0.5); path.lineTo(x + s * 0.38, y + s * 0.85); path.lineTo(x + s, y + s * 0.1)
    cv.drawPath(path, paint(color, alpha, stroke=w, shadow=(0, 2, 5, 120)))


def down_arrow(cv, x, y0, y1, color, alpha, t, width=5):
    b = 10 * (0.5 + 0.5 * math.sin(t * 2 * math.pi * 1.25))
    cv.drawLine(x, y0 + b, x, y1 + b, paint(color, alpha, stroke=width, shadow=(0, 2, 6, 160)))
    chevron(cv, (x, y1 + b + 2), (0, 1), 22, color, alpha, width=width)


def cta_line(cv, t, x, y, style="light"):
    """CTA: 'Klik beg kuning' + bag glyph + gentle downward arrow toward TikTok's yellow bag (bottom-left).
    Kept inside the safe zone (y <= 1490), never shaped as a fake button."""
    a = env(t, CTA0, 20.5, 0.3, 0.01)
    if a <= 0:
        return
    k = ease_out((t - CTA0) / 0.35)
    off = (1 - k) * 24
    f1 = font("InterDisplay-ExtraBold", 58)
    txt_col = INK if style == "on_light" else WHITE
    s1, s2 = "KLIK BEG ", "KUNING"
    xx = x + 74
    bag_icon(cv, x, y - 50 + off, 52, YEL, a)
    w1 = draw_text(cv, s1, xx, y + off, f1, txt_col, a, shadow=None if style == "on_light" else (0, 3, 10, 180), tracking=1)
    w2 = draw_text(cv, s2, xx + w1 + 2, y + off, f1, YEL, a, shadow=(0, 3, 10, 180) if style != "on_light" else (0, 1, 2, 60), tracking=1)
    f2 = font("Inter-SemiBold", 34)
    draw_text(cv, "sekarang · di bawah", xx, y + 46 + off, f2, txt_col, a * 0.85,
              shadow=None if style == "on_light" else (0, 2, 8, 170))
    down_arrow(cv, x + 26, y + 14 + off, y + 58 + off, YEL, a * clamp((t - CTA0 - 0.2) / 0.3), t)


def kg_hint(t):
    """0..1 highlight while VO says 'pilih ikut berat badan'"""
    return env(t, 12.9, 20.5, 0.3, 0.01)


# =============================================================== VIDEO 01 — CLEAN STUDIO (light, minimal)
def video1():
    shots = [
        Shot("c6", 0.0, 0.0, 2.9, z=(1.0, 1.12), c=(380, 700), c1=(400, 800)),
        Shot("c8", 4.0, 2.9, 1.5, z=(1.0, 1.12), c=(420, 520), tin="zoom", tin_dur=0.3),
        Shot("c2", 0.3, 4.4, 2.35, z=(1.05, 1.2), c=(420, 700), tin="whip", tin_dur=0.25),
        Shot("c2", 5.6, 6.75, 1.93, z=(1.0, 1.06), c=(360, 560), tin="fade", tin_dur=0.2),
        Shot("c5", 3.9, 8.68, 1.27, z=(1.15, 1.25), c=(470, 420), tin="whip", tin_dur=0.25),
        Shot("c5", 0.0, E0, 5.0, z=(1.0, 1.05), c=(330, 640), tin="fade", tin_dur=0.3),
        Shot("c8", 0.0, E0 + 5.0, 5.05, z=(1.0, 1.05), c=(330, 640), tin="fade", tin_dur=0.4),
    ]
    els = [
        Text(0.3, 2.85, "BEST PAKAI", (540, 300), "Inter-SemiBold", 52, tracking=10, anim="up"),
        Text(0.45, 2.85, "SELUAR", (540, 430), "InterDisplay-Black", 128, anim="up"),
        Text(0.75, 2.85, "TIGA SUKU NI!", (540, 545), "InterDisplay-Black", 104, color=YEL, anim="up",
             underline=(WHITE, 6, 0.5)),
        Brackets(3.0, 4.36, KF_SABAH, color=WHITE),
        Text(3.03, 4.38, "Design Liga Malaysia", (540, 1340), "InterDisplay-Bold", 58, color=INK,
             bg=WHITE, bg_alpha=0.92, anim="up", shadow=None),
        Pointer(4.45, 5.5, KF_FABRIC_C2, "Cepat Kering", (500, 1420), box="light", size=52),
        Pointer(5.54, 6.6, KF_FABRIC_C2, "Senang Dicuci", (500, 1420), box="light", size=52),
        Pointer(6.9, 7.85, KF_BAND_C2B, "Pinggang Getah", (520, 900), box="light", size=50),
        Pointer(7.89, 8.65, KF_CORD_C2B, "Tali Serut", (520, 900), box="light", size=50),
        Pointer(8.72, 9.9, KF_POCKET_C5, "Poket Tepi", (150, 1080), box="light", size=52),
        Custom(lambda cv, cx: panel_v1(cv, cx.t)),
    ]
    return shots, els, "clean", (245, 245, 245)


def panel_v1(cv, t):
    a = env(t, E0 + 0.05, 20.5, 0.35, 0.01)
    if a <= 0:
        return
    x, y, w = 56, 560, 470
    rowh, head = 74, 150
    h = head + rowh * 7 + 96
    k = ease_out((t - E0) / 0.45)
    cv.save(); cv.translate(-(1 - k) * 80, 0)
    glass(cv, x, y, w, h, 30, (255, 255, 255), 0.86 * a, blur=26)
    draw_text(cv, "PANDUAN SIZE", x + 36, y + 66, font("Inter-Bold", 34), INK, a, shadow=None, tracking=4)
    draw_text(cv, "ikut berat badan", x + 36, y + 106, font("Inter-Medium", 30), (90, 90, 95), a, shadow=None)
    fh = font("Inter-SemiBold", 26)
    draw_text(cv, "SIZE", x + 36, y + head - 6, fh, (120, 120, 125), a, shadow=None, tracking=3)
    draw_text(cv, "BERAT (KG)", x + w - 36, y + head - 6, fh, (120, 120, 125), a, shadow=None, tracking=3, align="right")
    hk = kg_hint(t)
    for i, (s, kg) in enumerate(SIZES):
        ra = a * ease_out((t - E0 - 0.25 - i * 0.07) / 0.3)
        ry = y + head + 14 + i * rowh
        cv.drawLine(x + 30, ry, x + w - 30, ry, paint((0, 0, 0), ra * 0.12, stroke=2))
        draw_text(cv, s, x + 36, ry + 50, font("InterDisplay-Bold", 42), INK, ra, shadow=None)
        draw_text(cv, kg, x + w - 36 - 52, ry + 50, font("InterDisplay-SemiBold", 42), INK, ra, shadow=None, align="right")
        draw_text(cv, "kg", x + w - 36, ry + 50, font("Inter-Medium", 28), (110, 110, 115), ra, shadow=None, align="right")
    # KG column emphasis when VO says "pilih ikut berat badan"
    if hk > 0:
        u = ease_out((t - 12.9) / 0.5)
        rrect(cv, x + w - 210, y + head + 8, 186, rowh * 7 * u + 6, 18, YEL, 0.0)
        cv.drawRoundRect(skia.Rect.MakeXYWH(x + w - 214, y + head + 6, 192, rowh * 7 * u + 10), 18, 18, paint((230, 170, 0), hk * 0.9, stroke=3))
    fn = font("Inter-Medium", 24)
    na = a * env(t, 11.95, 20.5, 0.3, 0.01)
    draw_text(cv, "*Cutting kecil. Berat badan ialah", x + 36, y + h - 54, fn, (95, 95, 100), na, shadow=None)
    draw_text(cv, "  panduan, bukan jaminan padanan.", x + 36, y + h - 24, fn, (95, 95, 100), na, shadow=None)
    cv.restore()
    cta_line(cv, t, 64, 1420)


# =============================================================== VIDEO 02 — FUTSAL POWER (dark, bold italic, yellow)
WIN = (40, 170, 1000, 690)


def video2():
    shots = [
        Shot("c3", 0.0, 0.0, 1.45, z=(1.3, 1.0), c=(360, 700), ease=ease_out, shake=16),
        Shot("c4", 0.6, 1.45, 1.45, z=(1.12, 1.0), c=(208, 420)),
        Shot("c3", 3.6, 2.9, 1.5, z=(1.0, 1.08), c=(380, 520), tin="flash", tin_dur=0.22),
        Shot("c3", 1.0, 4.4, 2.35, z=(1.45, 1.6), c=(560, 900), c1=(560, 980), tin="whip", tin_dur=0.25),
        Shot("c2", 5.6, 6.75, 1.93, z=(1.12, 1.18), c=(360, 520), tin="zoom", tin_dur=0.3),
        Shot("c5", 3.9, 8.68, 1.27, z=(1.35, 1.45), c=(500, 380), tin="whip", tin_dur=0.25),
        Shot("c3", 0.0, E0, 10.05, speed=0.6, z=(1.0, 1.0), c=(400, 640), c1=(380, 560), frame=WIN,
             tin="slideup", tin_dur=0.4),
    ]
    els = [
        Custom(lambda cv, cx: v2_bg(cv, cx.t)),
        Text(0.05, 2.85, "BEST PAKAI", (70, 330), "InterDisplay-BlackItalic", 92, align="left", anim="pop", fin=0.22),
        Text(0.55, 2.85, "SELUAR", (70, 455), "InterDisplay-BlackItalic", 130, align="left", anim="left", fin=0.22),
        Text(0.95, 2.85, "TIGA SUKU NI!", (70, 575), "InterDisplay-BlackItalic", 112, color=YEL, align="left",
             anim="left", fin=0.22),
        Brackets(2.95, 4.36, KF_PERAK, color=YEL, width=5),
        Text(3.03, 4.38, "DESIGN LIGA MALAYSIA", (540, 1330), "InterDisplay-BlackItalic", 66, anim="wipe",
             underline=(YEL, 8, 0.25)),
        Custom(lambda cv, cx: v2_benefit(cv, cx.t, 4.45, 5.5, "CEPAT KERING")),
        Custom(lambda cv, cx: v2_benefit(cv, cx.t, 5.54, 6.65, "SENANG DICUCI")),
        Magnifier(6.9, 7.85, KF_BAND_C2B, (250, 1000), radius=150, mag=2.0, color=YEL, label="PINGGANG GETAH",
                  label_font="InterDisplay-BlackItalic", label_size=46),
        Magnifier(7.89, 8.66, KF_CORD_C2B, (250, 1000), radius=150, mag=2.0, color=YEL, label="TALI SERUT",
                  label_font="InterDisplay-BlackItalic", label_size=46),
        Pointer(8.72, 9.9, KF_POCKET_C5, "POKET TEPI", (90, 1200), box="dark", font_name="InterDisplay-BlackItalic",
                size=56, color=WHITE),
        Custom(lambda cv, cx: panel_v2(cv, cx.t)),
    ]
    return shots, els, "sport", (14, 16, 20)


def v2_bg(cv, t):
    if t < E0:
        return
    a = env(t, E0, 20.5, 0.3, 0.01)
    # thin yellow accent lines framing the window
    cv.drawLine(WIN[0], WIN[1] + WIN[3] + 26, WIN[0] + 180 * ease_out((t - E0) / 0.6), WIN[1] + WIN[3] + 26, paint(YEL, a, stroke=6))


def v2_benefit(cv, t, t0, t1, s):
    a = env(t, t0, t1, 0.18, 0.15)
    if a <= 0:
        return
    k = ease_out((t - t0) / 0.25)
    f = font("InterDisplay-BlackItalic", 92)
    x = 70 - (1 - k) * 90
    y = 1260
    check_icon(cv, x, y - 66, 62, YEL, a, w=9)
    draw_text(cv, s, x + 90, y, f, WHITE, a, shadow=(0, 4, 14, 200))
    rrect(cv, x + 90, y + 22, (text_w(f, s)) * ease_out((t - t0 - 0.1) / 0.35), 8, 4, YEL, a)


def panel_v2(cv, t):
    a = env(t, E0 + 0.25, 20.5, 0.3, 0.01)
    if a <= 0:
        return
    y0 = WIN[1] + WIN[3] + 78
    draw_text(cv, "PANDUAN SIZE", 60, y0, font("InterDisplay-BlackItalic", 50), WHITE, a)
    draw_text(cv, "· BERAT BADAN", 60 + text_w(font("InterDisplay-BlackItalic", 50), "PANDUAN SIZE ") , y0,
              font("InterDisplay-BlackItalic", 50), YEL, a)
    cw, chh, gx, gy = 410, 76, 20, 12
    hk = kg_hint(t)
    cells = SIZES + [None]
    for i, cell in enumerate(cells):
        col, row = i % 2, i // 2
        x = 60 + col * (cw + gx)
        y = y0 + 30 + row * (chh + gy)
        ra = a * ease_out((t - E0 - 0.45 - i * 0.06) / 0.25)
        if ra <= 0:
            continue
        if cell is None:
            fn = font("Inter-SemiBold", 25)
            na = ra * env(t, 11.95, 20.5, 0.3, 0.01)
            draw_text(cv, "*Cutting kecil. Berat badan", x + 8, y + 32, fn, (200, 200, 205), na, shadow=None)
            draw_text(cv, " panduan sahaja.", x + 8, y + 64, fn, (200, 200, 205), na, shadow=None)
            continue
        s, kg = cell
        rrect(cv, x, y, cw, chh, 14, (255, 255, 255), ra * 0.08)
        cv.drawRoundRect(skia.Rect.MakeXYWH(x, y, cw, chh), 14, 14, paint(YEL if hk > 0 else (255, 255, 255), ra * (0.25 + 0.6 * hk), stroke=2))
        rrect(cv, x, y, 112, chh, 14, YEL, ra)
        draw_text(cv, s, x + 56, y + 52, font("InterDisplay-BlackItalic", 44), INK, ra, shadow=None, align="center")
        draw_text(cv, kg, x + 136, y + 52, font("InterDisplay-Bold", 44), WHITE, ra, shadow=None)
        draw_text(cv, "KG", x + cw - 22, y + 50, font("Inter-Bold", 28), YEL, ra, shadow=None, align="right")
    cta_line(cv, t, 64, 1438)


# =============================================================== VIDEO 03 — EDITORIAL DETAIL (warm, macro, thin type)
def video3():
    shots = [
        Shot("c5", 4.3, 0.0, 1.4, z=(1.45, 1.3), c=(560, 470)),
        Shot("c5", 0.0, 1.4, 1.5, z=(1.0, 1.06), c=(360, 640), tin="fade", tin_dur=0.25),
        Shot("c7", 0.3, 2.9, 1.5, z=(1.3, 1.4), c=(420, 520), tin="fade", tin_dur=0.25),
        Shot("c2", 1.0, 4.4, 2.35, z=(1.4, 1.55), c=(480, 680), tin="fade", tin_dur=0.25),
        Shot("c2", 2.2, 6.75, 1.93, speed=0.68, z=(1.3, 1.42), c=(400, 300), c1=(330, 250), tin="fade", tin_dur=0.25),
        Shot("c5", 3.9, 8.68, 1.27, z=(1.05, 1.15), c=(440, 600), tin="fade", tin_dur=0.25),
        Shot("c6", 2.5, E0, 5.0, speed=0.7, z=(1.0, 1.08), c=(420, 640), tin="fade", tin_dur=0.35),
        Shot("c2", 8.0, E0 + 5.0, 5.05, speed=0.4, z=(1.05, 1.12), c=(400, 640), tin="fade", tin_dur=0.5),
    ]
    els = [
        Text(0.35, 2.85, "BEST PAKAI", (540, 1170), "InterDisplay-Light", 50, tracking=16, anim="up"),
        Text(0.55, 2.85, "Seluar Tiga Suku Ni.", (540, 1275), "InterDisplay-SemiBold", 92, anim="up",
             underline=(YEL, 4, 0.55)),
        Pointer(3.0, 4.36, KF_SEL_C7, "Design Liga Malaysia", (90, 1240), font_name="InterDisplay-Medium", size=50,
                line=3),
        Magnifier(4.45, 6.6, KF_FABRIC_C2, (300, 560), radius=170, mag=1.9, shape="rrect", color=WHITE),
        Custom(lambda cv, cx: v3_caption(cv, cx.t)),
        Pointer(6.9, 7.85, KF_BAND_C2A, "Pinggang getah", (100, 1150), font_name="InterDisplay-Medium", size=50, line=3),
        Pointer(7.89, 8.65, KF_CORD_C2A, "Tali serut", (100, 1150), font_name="InterDisplay-Medium", size=50, line=3),
        Pointer(8.72, 9.9, KF_POCKET_C5, "Poket tepi", (110, 1180), font_name="InterDisplay-Medium", size=52, line=3),
        Custom(lambda cv, cx: panel_v3(cv, cx.t)),
    ]
    return shots, els, "warm", (0, 0, 0)


def v3_caption(cv, t):
    for t0, t1, s in ((4.45, 5.5, "Cepat kering"), (5.54, 6.6, "Senang dicuci")):
        a = env(t, t0, t1, 0.25, 0.2)
        if a <= 0:
            continue
        draw_text(cv, "KAIN", 540, 1150, font("InterDisplay-Light", 40), WHITE, a, align="center", tracking=14)
        f = font("InterDisplay-SemiBold", 96)
        k = ease_out((t - t0) / 0.35)
        cv.save(); cv.translate(0, (1 - k) * 26)
        draw_text(cv, s, 540, 1260, f, WHITE, a, align="center", shadow=(0, 4, 16, 190))
        w = text_w(f, s)
        rrect(cv, 540 - w / 2, 1286, w * ease_out((t - t0 - 0.15) / 0.4), 4, 2, YEL, a)
        cv.restore()


def panel_v3(cv, t):
    a = env(t, E0 + 0.1, 20.5, 0.4, 0.01)
    if a <= 0:
        return
    x, y, w = 56, 600, 430
    rowh = 70
    h = 150 + rowh * 7 + 92
    k = ease_out((t - E0) / 0.5)
    cv.save(); cv.translate(0, (1 - k) * 40)
    glass(cv, x, y, w, h, 26, (20, 16, 12), 0.5 * a, blur=28, border=(255, 255, 255), border_alpha=0.3 * a)
    draw_text(cv, "PANDUAN SIZE", x + 34, y + 62, font("InterDisplay-Light", 34), WHITE, a, tracking=10)
    draw_text(cv, "Berat badan (kg)", x + 34, y + 112, font("InterDisplay-SemiBold", 40), WHITE, a)
    hk = kg_hint(t)
    for i, (s, kg) in enumerate(SIZES):
        ra = a * ease_out((t - E0 - 0.3 - i * 0.07) / 0.35)
        ry = y + 140 + i * rowh
        cv.drawLine(x + 30, ry, x + w - 30, ry, paint(WHITE, ra * 0.22, stroke=1.5))
        draw_text(cv, s, x + 34, ry + 48, font("InterDisplay-Light", 42), WHITE, ra)
        col = YEL if hk > 0 and (t - 12.9) * 9 > i else WHITE
        draw_text(cv, kg + " kg", x + w - 34, ry + 48, font("InterDisplay-SemiBold", 42), col, ra, align="right")
    fn = font("InterDisplay-Regular", 25)
    na = a * env(t, 11.95, 20.5, 0.3, 0.01)
    draw_text(cv, "Cutting kecil — guna berat badan", x + 34, y + h - 50, fn, (225, 225, 225), na)
    draw_text(cv, "sebagai panduan sahaja.", x + 34, y + h - 20, fn, (225, 225, 225), na)
    cv.restore()
    cta_line(cv, t, 64, 1428)


# =============================================================== VIDEO 04 — COLLECTION RACK (sticker pops, strip chart)
def video4():
    shots = [
        Shot("c1", 0.0, 0.0, 2.9, z=(1.0, 1.15), c=(360, 520), c1=(380, 480)),
        Shot("c7", 3.0, 2.9, 1.5, z=(1.2, 1.3), c=(430, 520), tin="whip", tin_dur=0.25),
        Shot("c6", 0.2, 4.4, 2.35, z=(1.0, 1.1), c=(380, 700), tin="slideup", tin_dur=0.3),
        Shot("c3", 4.3, 6.75, 1.93, speed=0.85, z=(1.15, 1.22), c=(260, 330), tin="zoom", tin_dur=0.3),
        Shot("c5", 3.6, 8.68, 1.27, z=(1.0, 1.08), c=(420, 640), tin="whip", tin_dur=0.25),
        Shot("c7", 0.0, E0, 10.05, speed=0.62, z=(1.15, 1.0), c=(360, 560), tin="zoom", tin_dur=0.3),
    ]
    words = [(0.59, "BEST", WHITE, INK), (0.69, "PAKAI", WHITE, INK), (0.95, "SELUAR", WHITE, INK),
             (1.25, "TIGA SUKU", YEL, INK), (1.85, "NI!", WHITE, INK)]
    els = [Custom(lambda cv, cx: v4_hook(cv, cx.t, words)),
           Pointer(3.0, 4.36, KF_KL_C7, "Design Liga Malaysia", (80, 1250), box="light", size=50),
           Custom(lambda cv, cx: v4_check(cv, cx.t, 4.45, 6.65, "Cepat kering", 0)),
           Custom(lambda cv, cx: v4_check(cv, cx.t, 5.54, 6.65, "Senang dicuci", 1)),
           Pointer(6.9, 7.85, KF_BAND_C3, "Pinggang getah", (90, 1150), box="light", size=50),
           Pointer(7.89, 8.65, KF_CORD_C3, "Tali serut", (90, 1150), box="light", size=50),
           Pointer(8.72, 9.9, KF_POCKET_C5, "Poket tepi", (130, 1120), box="light", size=52),
           Custom(lambda cv, cx: panel_v4(cv, cx.t)),
           ]
    return shots, els, "rich", (0, 0, 0)


def v4_hook(cv, t, words):
    if t > 2.95:
        return
    a_all = env(t, 0, 2.85, 0.01, 0.2)
    lines = [["BEST", "PAKAI"], ["SELUAR"], ["TIGA SUKU", "NI!"]]
    f = font("InterDisplay-Black", 96)
    ys = [330, 470, 610]
    start = {w: (t0, bg, fg) for t0, w, bg, fg in words}
    for li, line in enumerate(lines):
        widths = [text_w(f, w) + 52 for w in line]
        x = 540 - (sum(widths) + 18 * (len(line) - 1)) / 2
        for w, ww in zip(line, widths):
            t0, bg, fg = start[w]
            if t >= t0 - 0.08:
                k = ease_back((t - t0 + 0.08) / 0.25, 2.0)
                cx, cy = x + ww / 2, ys[li] - 34
                cv.save(); cv.translate(cx, cy); cv.rotate(-2 if li % 2 == 0 else 2); cv.scale(k, k); cv.translate(-cx, -cy)
                rrect(cv, x, ys[li] - 104, ww, 126, 22, bg, a_all, shadow=(0, 8, 20, 110))
                draw_text(cv, w, x + 26, ys[li], f, fg, a_all, shadow=None)
                cv.restore()
            x += ww + 18


def v4_check(cv, t, t0, t1, s, i):
    a = env(t, t0, t1, 0.2, 0.2)
    if a <= 0:
        return
    k = ease_back((t - t0) / 0.3, 1.6)
    f = font("InterDisplay-Bold", 64)
    y = 1180 + i * 120
    w = text_w(f, s) + 130
    cv.save(); cv.translate(80, y); cv.scale(k, k); cv.translate(-80, -y)
    glass(cv, 70, y - 70, w, 100, 50, (255, 255, 255), 0.9 * a, blur=16)
    check_icon(cv, 100, y - 48, 50, (40, 170, 80), a, w=8)
    draw_text(cv, s, 170, y, f, INK, a, shadow=None)
    cv.restore()


def panel_v4(cv, t):
    a = env(t, E0 + 0.2, 20.5, 0.35, 0.01)
    if a <= 0:
        return
    x, y, w, h = 48, 1010, 870, 330
    k = ease_out((t - E0 - 0.2) / 0.45)
    cv.save(); cv.translate(0, (1 - k) * 60)
    glass(cv, x, y, w, h, 28, (10, 10, 12), 0.62 * a, blur=24, border=(255, 255, 255), border_alpha=0.18 * a)
    draw_text(cv, "PANDUAN SIZE", x + 32, y + 60, font("InterDisplay-Black", 40), WHITE, a, tracking=3)
    draw_text(cv, "ikut berat badan (kg)", x + 32 + text_w(font("InterDisplay-Black", 40), "PANDUAN SIZE") + 3 * 11 + 26, y + 60,
              font("Inter-Medium", 32), (215, 215, 220), a)
    cwid = (w - 40) / 7
    hk = kg_hint(t)
    for i, (s, kg) in enumerate(SIZES):
        ra = a * ease_out((t - E0 - 0.5 - i * 0.07) / 0.3)
        cx = x + 20 + cwid * i + cwid / 2
        rrect(cv, cx - cwid / 2 + 5, y + 90, cwid - 10, 74, 16, YEL, ra)
        draw_text(cv, s, cx, y + 142, font("InterDisplay-Black", 38), INK, ra, shadow=None, align="center")
        kcol = YEL if hk > 0 and (t - 12.9) * 9 > i else WHITE
        draw_text(cv, kg, cx, y + 222, font("InterDisplay-Bold", 33), kcol, ra, align="center")
        draw_text(cv, "kg", cx, y + 258, font("Inter-Medium", 26), (200, 200, 205), ra, align="center")
        if i:
            cv.drawLine(cx - cwid / 2, y + 186, cx - cwid / 2, y + 270, paint(WHITE, ra * 0.2, stroke=1.5))
    fn = font("Inter-Medium", 25)
    na = a * env(t, 11.95, 20.5, 0.3, 0.01)
    draw_text(cv, "*Cutting kecil · berat badan ialah panduan, bukan jaminan padanan", x + 32, y + h - 22, fn,
              (210, 210, 215), na)
    cv.restore()
    cta_line(cv, t, 64, 1424)


VIDEOS = {
    "V01_clean_studio": video1,
    "V02_futsal_power": video2,
    "V03_editorial_detail": video3,
    "V04_collection_rack": video4,
}
