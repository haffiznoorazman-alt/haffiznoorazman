"""Set F — four NEW text styles (none of the set-D looks) on the user's new footage, same Nurin VO.

F1 sticker   : tilted white/yellow stickers that stamp in, chart on a tilted white card
F2 outline   : right-aligned stack, outlined line over a solid yellow line, chart as a ruled list
F3 karaoke   : dark subtitle pill, words light up yellow one by one, chart on a dark panel with a yellow header
F4 typewriter: yellow side bar + typed text top-left, chart on a solid yellow card
Footage = the set-E cuts (n1–n4); on-screen text keeps the no-price captions of set D.
"""
import math
import skia
from engine import *
from videos4 import (HEADS, SZ, H0, CTA, YEL, WHITE, INK, Fn, shade, rating, arrow_to, cta_block,
                     NOTE1, NOTE2)
from videos5 import cut, PLANS, KF_HEM_N4
import videos4

# timing table — set F defaults (Nurin VO); other sets (videos7) swap in their own via use_timing()
T = dict(heads=HEADS, last=H0, rate=14.28, chart=H0, rows=14.45, hl=15.3, notes=14.9, cta=CTA, hook=True,
         arrow=(9.48, 10.45), kf=KF_HEM_N4)
_DEFAULT = dict(T)


def use_timing(**kw):
    T.clear(); T.update(_DEFAULT); T.update(kw)
    videos4.CTA = T["cta"]   # cta_block reads the module global


def rows_in(t, i):
    return videos4.rows_in(t, i, base=T["rows"])


def kg_hl(t, i):
    return 1.0 if t >= T["hl"] + i * 0.1 else 0.0


def hook_bag(cv, t, y=1400):
    if T["hook"]:
        videos4.hook_bag(cv, t, y)


def pointer(cv, cx, ax, ay, color=WHITE):
    a0, a1 = T["arrow"]
    ax, ay = T.get("origin") or (ax, ay)
    if a0 <= cx.t <= a1:
        arrow_to(cv, cx, T["kf"], ax, ay, env(cx.t, a0 + 0.02, a1, 0.15, 0.12), a0 + 0.02, color)

CX = 480  # centre of the TikTok safe zone (x 60–900)


def fit(s, size, maxw, name="InterDisplay-Black"):
    f = font(name, size)
    w = text_w(f, s)
    if w > maxw:
        f = font(name, int(size * maxw / w)); w = text_w(f, s)
    return f, w


def active(t):
    for h in T["heads"]:
        a = env(t, h[0], h[1], 0.1, 0.12)
        if a > 0:
            yield a, h


def last_alpha(t):
    return env(t, T["last"], 20.5, 0.3, 0.01)


# ================================================================ F1 — STICKER
def sticker(cv, s, cx, cy, size, bg, fg, ang, t, ts, a, maxw=740):
    k = clamp((t - ts) / 0.16)
    if k <= 0:
        return
    sc = 1.3 - 0.3 * ease_out(k)
    f, w = fit(s, size, maxw)
    pad, h = 30, size * 1.3
    cv.save(); cv.translate(cx, cy); cv.rotate(ang); cv.scale(sc, sc)
    rrect(cv, -w / 2 - pad, -h / 2, w + 2 * pad, h, 20, bg, a * k, shadow=(0, 10, 24, 130))
    draw_text(cv, s, 0, size * 0.36, f, fg, a * k, shadow=None, align="center")
    cv.restore()


def f1(shots):
    def heads(cv, cx):
        t = cx.t
        for a, (t0, t1, l1, l2, tl2) in active(t):
            if l2:
                sticker(cv, l1, CX, 1150, 70, WHITE, INK, -3, t, t0, a)
                sticker(cv, l2, CX, 1275, 92, YEL, INK, 2, t, tl2, a)
            else:
                sticker(cv, l1, CX, 1210, 126, YEL, INK, -3, t, t0, a)
        hook_bag(cv, t, 1460)
        pointer(cv, cx, 890, 1200)

    def last(cv, cx):
        t = cx.t
        a = last_alpha(t)
        if a <= 0:
            return
        cv.drawRect(skia.Rect.MakeLTRB(0, 0, W, H), paint((0, 0, 0), 0.4 * a))
        if t >= T["rate"]:
            k = ease_out((t - T["rate"]) / 0.2)
            cv.save(); cv.translate(90, 430); cv.rotate(-2)
            rrect(cv, 0, 0, 640, 150, 20, WHITE, a * k, shadow=(0, 10, 24, 130))
            rating(cv, 30, 76, a * k, dark_text=True, size=0.95)
            cv.restore()
        k = ease_out((t - T["chart"] - 0.1) / 0.3)
        cv.save(); cv.translate(70, 640); cv.rotate(1.2)
        rrect(cv, 0, 0, 820, 640, 26, WHITE, a * k, shadow=(0, 12, 30, 140))
        rrect(cv, 30, 30, 760, 76, 14, INK, a * k)
        draw_text(cv, "PILIH SIZE IKUT BERAT BADAN", 410, 84, font("InterDisplay-Black", 42), YEL, a * k,
                  shadow=None, align="center")
        for i, (s, kg) in enumerate(SZ):
            col, row = (0, i) if i < 4 else (1, i - 4)
            x, y = 40 + col * 400, 190 + row * 104
            ra = a * rows_in(t, i)
            hl = kg_hl(t, i)
            if hl:
                rrect(cv, x - 10, y - 56, 370, 74, 14, YEL, ra)
            draw_text(cv, s, x, y, font("InterDisplay-Black", 56), INK, ra, shadow=None)
            draw_text(cv, kg + " kg", x + 350, y, font("InterDisplay-Bold", 52), INK, ra, shadow=None, align="right")
        na = a * env(t, T["notes"], 20.5, 0.3, 0.01)
        draw_text(cv, NOTE1, 440, 190 + 3 * 104 - 16, font("InterDisplay-Bold", 32), INK, na, shadow=None)
        draw_text(cv, NOTE2, 440, 190 + 3 * 104 + 22, font("InterDisplay-Medium", 28), (80, 80, 80), na, shadow=None)
        cv.restore()
        cta_block(cv, t, 1430)

    return shots, [Fn(heads), Fn(last)], "clean", (0, 0, 0)


# ================================================================ F2 — OUTLINE STACK (right aligned)
RX = 880


def outline(cv, s, x, y, f, color, a, sw=4.5):
    w = text_w(f, s)
    cv.drawString(s, x - w, y, f, paint((0, 0, 0), a * 0.55))
    cv.drawString(s, x - w, y, f, paint(color, a, stroke=sw, shadow=(0, 2, 10, 160)))
    return w


def f2(shots):
    def heads(cv, cx):
        t = cx.t
        for a, (t0, t1, l1, l2, tl2) in active(t):
            shade(cv, 860, 1500, 0.0, 0.62 * a)
            u = ease_out((t - t0) / 0.25)
            if l2:
                f, _ = fit(l1, 96, 800)
                cv.save(); cv.translate((1 - u) * 140, 0)
                outline(cv, l1, RX, 1205, f, WHITE, a * u)
                cv.restore()
                if t >= tl2 - 0.04:
                    v = ease_out((t - tl2 + 0.04) / 0.22)
                    f2_, _ = fit(l2, 118, 820)
                    cv.save(); cv.translate((1 - v) * 140, 0)
                    draw_text(cv, l2, RX, 1335, f2_, YEL, a * v, shadow=(0, 4, 16, 230), align="right")
                    cv.restore()
            else:
                f, _ = fit(l1, 134, 820)
                cv.save(); cv.translate((1 - u) * 140, 0)
                outline(cv, l1, RX, 1180, f, WHITE, a * u * 0.85)
                draw_text(cv, l1, RX, 1320, f, YEL, a * u, shadow=(0, 4, 16, 230), align="right")
                cv.restore()
        hook_bag(cv, t)
        pointer(cv, cx, 220, 1240, YEL)

    def last(cv, cx):
        t = cx.t
        a = last_alpha(t)
        if a <= 0:
            return
        cv.drawRect(skia.Rect.MakeLTRB(0, 0, W, H), paint((0, 0, 0), 0.68 * a))
        if t >= T["rate"]:
            rating(cv, 360, 500, a * ease_out((t - T["rate"]) / 0.3))
        u = ease_out((t - T["chart"] - 0.1) / 0.3)
        cv.save(); cv.translate((1 - u) * 120, 0)
        outline(cv, "PILIH SIZE", RX, 690, font("InterDisplay-Black", 76), WHITE, a * u, sw=3)
        draw_text(cv, "IKUT BERAT BADAN", RX, 760, font("InterDisplay-Black", 54), YEL, a * u, align="right")
        cv.restore()
        for i, (s, kg) in enumerate(SZ):
            y = 850 + i * 72
            ra = a * rows_in(t, i)
            hl = kg_hl(t, i)
            draw_text(cv, s, 480, y, font("InterDisplay-Black", 52), YEL, ra)
            draw_text(cv, kg + " kg", RX, y, font("InterDisplay-Bold", 52), YEL if hl else WHITE, ra, align="right")
            if i < 6:
                cv.drawLine(480, y + 22, RX, y + 22, paint(WHITE, ra * 0.25, stroke=2))
        na = a * env(t, T["notes"], 20.5, 0.3, 0.01)
        draw_text(cv, "*Cutting kecil. Pilih ikut berat badan.", RX, 850 + 6 * 72 + 62,
                  font("InterDisplay-SemiBold", 32), WHITE, na, align="right")
        cta_block(cv, t, 1430)

    return shots, [Fn(heads), Fn(last)], "sport", (0, 0, 0)


# ================================================================ F3 — SUBTITLE PILL KARAOKE
def karaoke_line(cv, s, cx, y, size, t, ts, te, a):
    words = s.split()
    f = font("InterDisplay-Black", size)
    sp = size * 0.28
    ws = [text_w(f, w) for w in words]
    total = sum(ws) + sp * (len(words) - 1)
    if total > 780:
        size = int(size * 780 / total); f = font("InterDisplay-Black", size)
        sp = size * 0.28; ws = [text_w(f, w) for w in words]; total = sum(ws) + sp * (len(words) - 1)
    step = max(0.12, (te - ts) * 0.7 / len(words))
    x = cx - total / 2
    for i, (w, ww) in enumerate(zip(words, ws)):
        on = t >= ts + i * step
        cur = on and (i == len(words) - 1 or t < ts + (i + 1) * step)
        col = YEL if cur else WHITE
        al = a * (1.0 if on else 0.35)
        if cur:
            k = 1 + 0.08 * (1 - ease_out((t - ts - i * step) / 0.15))
            cv.save(); cv.translate(x + ww / 2, y - size * 0.35); cv.scale(k, k); cv.translate(-(x + ww / 2), -(y - size * 0.35))
            draw_text(cv, w, x, y, f, col, al, shadow=None)
            cv.restore()
        else:
            draw_text(cv, w, x, y, f, col, al, shadow=None)
        x += ww + sp
    return total


def pill_w(s, size):
    f = font("InterDisplay-Black", size)
    words = s.split()
    return min(780, sum(text_w(f, w) for w in words) + size * 0.28 * (len(words) - 1))


def f3(shots):
    def heads(cv, cx):
        t = cx.t
        for a, (t0, t1, l1, l2, tl2) in active(t):
            u = ease_out((t - t0) / 0.2)
            if l2:
                w = max(pill_w(l1, 74), pill_w(l2, 84)) + 90
                top, h = 1120, 240
            else:
                w = pill_w(l1, 120) + 110
                top, h = 1150, 180
            cv.save(); cv.translate(CX, top + h / 2); cv.scale(0.9 + 0.1 * u, 0.9 + 0.1 * u); cv.translate(-CX, -(top + h / 2))
            rrect(cv, CX - w / 2, top, w, h, h / 2 if not l2 else 44, (10, 10, 12), 0.78 * a * u)
            if l2:
                karaoke_line(cv, l1, CX, top + 98, 74, t, t0, tl2, a * u)
                karaoke_line(cv, l2, CX, top + 200, 84, t, tl2, t1, a * u)
            else:
                karaoke_line(cv, l1, CX, top + 130, 120, t, t0, t1, a * u)
            cv.restore()
        hook_bag(cv, t, 1470)
        pointer(cv, cx, 860, 1250, YEL)

    def last(cv, cx):
        t = cx.t
        a = last_alpha(t)
        if a <= 0:
            return
        shade(cv, 300, 640, 0.0, 0.5 * a)
        cv.drawRect(skia.Rect.MakeLTRB(0, 640, W, H), paint((0, 0, 0), 0.5 * a))
        if t >= T["rate"]:
            k = ease_out((t - T["rate"]) / 0.25)
            rrect(cv, 60, 410, 700, 160, 80, (10, 10, 12), 0.8 * a * k)
            rating(cv, 110, 486, a * k, size=0.95)
        k = ease_out((t - T["chart"] - 0.1) / 0.3)
        x, y, w = 60, 610, 840
        rrect(cv, x, y, w, 700, 30, (12, 12, 14), 0.88 * a * k)
        cv.save(); cv.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, 700), 30, 30))
        cv.drawRect(skia.Rect.MakeXYWH(x, y, w, 96), paint(YEL, a * k))
        cv.restore()
        draw_text(cv, "SAIZ IKUT BERAT BADAN", x + w / 2, y + 64, font("InterDisplay-Black", 46), INK, a * k,
                  shadow=None, align="center")
        for i, (s, kg) in enumerate(SZ):
            col, row = (0, i) if i < 4 else (1, i - 4)
            cx0, yy = x + 40 + col * 400, y + 190 + row * 116
            ra = a * rows_in(t, i)
            rrect(cv, cx0 - 12, yy - 66, 376, 92, 46, WHITE, ra * 0.08)
            draw_text(cv, s, cx0 + 14, yy, font("InterDisplay-Black", 54), YEL, ra, shadow=None)
            draw_text(cv, kg + " kg", cx0 + 344, yy, font("InterDisplay-Bold", 50), YEL if kg_hl(t, i) else WHITE, ra,
                      shadow=None, align="right")
        na = a * env(t, T["notes"], 20.5, 0.3, 0.01)
        draw_text(cv, NOTE1, x + 452, y + 190 + 3 * 116 - 16, font("InterDisplay-Bold", 32), WHITE, na, shadow=None)
        draw_text(cv, NOTE2, x + 452, y + 190 + 3 * 116 + 22, font("InterDisplay-Medium", 28), (210, 210, 210), na,
                  shadow=None)
        cta_block(cv, t, 1440)

    return shots, [Fn(heads), Fn(last)], "neutral", (0, 0, 0)


# ================================================================ F4 — TYPEWRITER + YELLOW SIDE BAR
CPS = 0.032  # seconds per character


def typed(cv, s, x, y, f, color, a, t, ts, cursor):
    n = int((t - ts) / CPS) + 1
    if n <= 0:
        return 0
    sub = s[:min(n, len(s))]
    w = draw_text(cv, sub, x, y, f, color, a, shadow=(0, 4, 14, 220))
    if cursor and (n <= len(s) or int(t * 3) % 2 == 0):
        size = f.getSize()
        rrect(cv, x + w + 8, y - size * 0.72, size * 0.12, size * 0.8, 2, YEL, a)
    return w


def f4(shots):
    def heads(cv, cx):
        t = cx.t
        for a, (t0, t1, l1, l2, tl2) in active(t):
            shade(cv, 0, 720, 0.62 * a, 0.0)
            if l2:
                bh = ease_out((t - t0) / 0.2) * 230
                rrect(cv, 60, 250, 12, bh, 6, YEL, a)
                f1_, _ = fit(l1, 80, 780, "InterDisplay-Bold")
                typed(cv, l1, 100, 330, f1_, WHITE, a, t, t0, t < tl2)
                if t >= tl2:
                    f2_, _ = fit(l2, 106, 790)
                    typed(cv, l2, 100, 455, f2_, YEL, a, t, tl2, True)
            else:
                bh = ease_out((t - t0) / 0.2) * 160
                rrect(cv, 60, 290, 12, bh, 6, YEL, a)
                f, _ = fit(l1, 136, 790)
                typed(cv, l1, 100, 420, f, YEL, a, t, t0, True)
        hook_bag(cv, t)
        pointer(cv, cx, 320, 560, YEL)

    def last(cv, cx):
        t = cx.t
        a = last_alpha(t)
        if a <= 0:
            return
        cv.drawRect(skia.Rect.MakeLTRB(0, 0, W, H), paint((0, 0, 0), 0.55 * a))
        if t >= T["rate"]:
            k = ease_out((t - T["rate"]) / 0.25)
            rrect(cv, 60, 380, 12, 130 * k, 6, YEL, a)
            rating(cv, 100, 450, a * k)
        k = ease_out((t - T["chart"] - 0.1) / 0.35)
        x, y, w, h = 60, 580, 840, 640
        cv.save(); cv.clipRect(skia.Rect.MakeXYWH(x - 30, y - 30, w + 60, (h + 60) * k))
        rrect(cv, x, y, w, h, 28, YEL, 0.97 * a, shadow=(0, 12, 30, 140))
        draw_text(cv, "PILIH SIZE IKUT", x + 44, y + 82, font("InterDisplay-Black", 52), INK, a, shadow=None)
        draw_text(cv, "BERAT BADAN", x + 44, y + 142, font("InterDisplay-Black", 52), INK, a, shadow=None)
        cv.drawLine(x + 44, y + 176, x + w - 44, y + 176, paint(INK, a * 0.35, stroke=3))
        for i, (s, kg) in enumerate(SZ):
            col, row = (0, i) if i < 4 else (1, i - 4)
            cx0, yy = x + 44 + col * 390, y + 262 + row * 96
            ra = a * rows_in(t, i)
            draw_text(cv, s, cx0, yy, font("InterDisplay-Black", 56), INK, ra, shadow=None)
            if kg_hl(t, i):
                rrect(cv, cx0 + 112, yy - 52, 240, 68, 12, INK, ra)
                draw_text(cv, kg + " kg", cx0 + 340, yy, font("InterDisplay-Bold", 48), YEL, ra, shadow=None, align="right")
            else:
                draw_text(cv, kg + " kg", cx0 + 340, yy, font("InterDisplay-Bold", 48), INK, ra, shadow=None, align="right")
        na = a * env(t, T["notes"], 20.5, 0.3, 0.01)
        draw_text(cv, NOTE1, x + 434, y + 262 + 3 * 96 - 16, font("InterDisplay-Black", 32), INK, na, shadow=None)
        draw_text(cv, NOTE2, x + 434, y + 262 + 3 * 96 + 22, font("InterDisplay-SemiBold", 28), INK, na * 0.8, shadow=None)
        cv.restore()
        cta_block(cv, t, 1430)

    return shots, [Fn(heads), Fn(last)], "rich", (0, 0, 0)


# footage: set-E cuts, paired with a different style each so no video repeats an E pairing
def _mk(style, plan_name):
    _, _, tin, tdur, plan = PLANS[plan_name]
    return lambda: style(cut(plan, tin, tdur))


VIDEOS6 = {
    "F1_sticker": _mk(f1, "E3_editorial_index"),
    "F2_outline_stack": _mk(f2, "E4_highlight_sweep"),
    "F3_karaoke_pill": _mk(f3, "E1_pop_word"),
    "F4_typewriter": _mk(f4, "E2_edge_banner"),
}
