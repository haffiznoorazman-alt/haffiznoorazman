"""Shared timing (from the VO master word timestamps), product data and size chart builders."""
import json, os
from PIL import Image, ImageDraw
from engine import *

HERE = os.path.dirname(os.path.abspath(__file__))
VO_OFFSET = 0.15  # VO starts 0.15 s into each video
WORDS = json.load(open(os.path.join(HERE, "audio", "words_final.json")))


def wt(word, which="start", nth=0):
    hits = [w for w in WORDS if w["text"].strip(",.!").lower() == word.lower()]
    return hits[nth][which] + VO_OFFSET


T = {
    "hook_end": wt("Dah") - 0.05,                 # "Baju tidur yang laku satu Malaysia!"
    "sold": wt("Dah"),                            # "Dah lebih 100 ribu terjual!"
    "kain": wt("Kain"),
    "lembut": wt("lembut"),
    "ringan": wt("ringan"),
    "panas": wt("tak"),
    "selesa": wt("memang"),
    "leher": wt("Leher"),
    "longgar": wt("potongan"),
    "corak": wt("corak"),
    "size": wt("Ada"),
    "S": wt("S"), "M": wt("M"), "L": wt("L"),
    "pilih": wt("pilih"),
    "dada": wt("dada"),
    "cta": wt("Nak", nth=1),
    "klik": wt("klik"),
    "vo_end": wt("sekarang", "end"),
}
T["last"] = T["size"] - 0.15   # last scene (size chart + CTA) starts

# Source: product page size chart (screenshot). Chest = garment measurement,
# value pairs (inch, cm) exactly as listed. No weight guide is given by the seller.
SIZES = [
    ("S", "44.8″", "114 cm", "49.6″", "126 cm"),
    ("M", "49.6″", "126 cm", "50.8″", "129 cm"),
    ("L", "59.8″", "152 cm", "52.0″", "132 cm"),
]

INK = (24, 24, 28, 255)
GREY = (120, 120, 128, 255)
WHITE = (255, 255, 255, 255)
YELLOW = (255, 210, 40, 255)
PINK = (255, 62, 150, 255)
NAVY = (28, 42, 92, 255)
CREAM = (248, 242, 230, 255)


def txt(d, xy, s, fname, size, fill, anchor="la"):
    d.text(xy, s, font=font(fname, size), fill=fill, anchor=anchor)


def chart_table(style):
    """Horizontal table: SIZE | LILIT DADA | PANJANG. Returns dict with bg, fg, row rects, dada col rect."""
    if style == "clean":
        Wc, card, ink, sub, acc, hdr = 860, (255, 255, 255, 238), INK, GREY, (255, 205, 0, 120), None
    else:  # pink
        Wc, card, ink, sub, acc, hdr = 840, (255, 255, 255, 245), INK, (150, 110, 130, 255), (255, 62, 150, 60), PINK
    pad = 40
    top = 150 if style == "clean" else 168
    rowh = 104
    Hc = top + 64 + rowh * 3 + 70
    bg = Image.new("RGBA", (Wc, Hc), (0, 0, 0, 0))
    fg = Image.new("RGBA", (Wc, Hc), (0, 0, 0, 0))
    db, d = ImageDraw.Draw(bg), ImageDraw.Draw(fg)
    db.rounded_rectangle([0, 0, Wc - 1, Hc - 1], radius=34, fill=card)
    if hdr:
        db.rounded_rectangle([0, 0, Wc - 1, 132], radius=34, fill=hdr)
        db.rectangle([0, 100, Wc - 1, 132], fill=hdr)
        txt(d, (Wc / 2, 46), "PANDUAN SAIZ", "black", 50, WHITE, "mm")
        txt(d, (Wc / 2, 98), "Ukuran baju · inci (cm)", "semi", 27, (255, 235, 245, 255), "mm")
    else:
        txt(d, (pad, 40), "PANDUAN SAIZ", "black", 48, ink)
        txt(d, (pad, 100), "Ukuran baju · inci (cm)", "med", 27, sub)
    cols = [pad + 70, Wc * 0.47, Wc * 0.80]
    hy = top + 22
    txt(d, (cols[0], hy), "SIZE", "bold", 25, sub, "mm")
    txt(d, (cols[1], hy), "LILIT DADA", "bold", 25, sub, "mm")
    txt(d, (cols[2], hy), "PANJANG", "bold", 25, sub, "mm")
    y0 = top + 54
    db.line([(pad, y0), (Wc - pad, y0)], fill=(0, 0, 0, 40), width=2)
    rows = []
    for i, (s, dc, dcm, pl, plcm) in enumerate(SIZES):
        ry = y0 + i * rowh
        cy = ry + rowh / 2
        rows.append((pad - 14, ry + 8, Wc - pad + 14, ry + rowh - 8))
        # size badge (rounded square)
        bx = cols[0]
        badge_fill = ink if style == "clean" else PINK
        d.rounded_rectangle([bx - 38, cy - 38, bx + 38, cy + 38], radius=16, fill=badge_fill)
        txt(d, (bx, cy + 1), s, "black", 46, WHITE, "mm")
        txt(d, (cols[1], cy - 14), dc, "xbold", 50, ink, "mm")
        txt(d, (cols[1], cy + 30), dcm, "med", 25, sub, "mm")
        txt(d, (cols[2], cy - 14), pl, "xbold", 50, ink, "mm")
        txt(d, (cols[2], cy + 30), plcm, "med", 25, sub, "mm")
        if i < 2:
            db.line([(pad, ry + rowh), (Wc - pad, ry + rowh)], fill=(0, 0, 0, 28), width=2)
    fy = y0 + 3 * rowh + 36
    txt(d, (Wc / 2, fy), "*Beza 1–3 cm kerana ukuran manual", "med", 24, sub, "mm")
    dada_col = (cols[1] - 120, y0 + 6, cols[1] + 120, y0 + 3 * rowh - 6)
    return dict(bg=bg, fg=fg, rows=rows, dada=dada_col, acc=acc, size=(Wc, Hc), dada_head=(cols[1], hy))


class ChartOv(Ov):
    """Draws a size chart with synced row highlights (S/M/L) and a chest-column emphasis."""

    def __init__(self, t0, t1, chart, xy, anim="fadeup", hl_color=None, dada_color=None, dist=60):
        self.t0, self.t1, self.c, self.xy, self.anim = t0, t1, chart, xy, anim
        self.hl = hl_color or chart["acc"]
        self.dada_color = dada_color or (255, 190, 0, 255)
        self.dist = dist

    def draw(self, cv, t, ctx):
        a = fade_alpha(t, self.t0, self.t1, 0.3, 0.05)
        p = ease((t - self.t0) / 0.35)
        x, y = self.xy
        if self.anim == "fadeup":
            y += (1 - p) * self.dist
        elif self.anim == "slider":
            x += (1 - p) * self.dist * 4
        w, h = self.c["size"]
        x0, y0 = int(x - w / 2), int(y)
        # drop shadow
        sh = Image.new("RGBA", (w + 80, h + 80), (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle([40, 52, w + 40, h + 40], radius=34, fill=(0, 0, 0, 90))
        sh = sh.filter(ImageFilter.GaussianBlur(18))
        paste(cv, sh, (x0 - 40, y0 - 40), "lt", a)
        paste(cv, self.c["bg"], (x0, y0), "lt", a)
        # row highlight synced with VO "S, M dan L"
        layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        for i, key in enumerate("SML"):
            ts = T[key] - 0.05
            te = (T["SML"[i + 1]] - 0.05) if i < 2 else T["pilih"]
            if ts <= t < te + 0.25:
                ha = min(1.0, (t - ts) / 0.12) * (1 - max(0.0, (t - te) / 0.25))
                r = self.c["rows"][i]
                col = self.hl[:3] + (int(self.hl[3] * ha),)
                d.rounded_rectangle(r, radius=18, fill=col)
        # chest column emphasis while VO says "pilih ikut ukuran dada"
        if t >= T["pilih"]:
            q = ease((t - T["pilih"]) / 0.35)
            r = self.c["dada"]
            cx = (r[0] + r[2]) / 2
            rr = (cx - (cx - r[0]) * q, r[1], cx + (r[2] - cx) * q, r[3])
            d.rounded_rectangle(rr, radius=18, outline=self.dada_color, width=4)
        paste(cv, layer, (x0, y0), "lt", a)
        paste(cv, self.c["fg"], (x0, y0), "lt", a)


def cta_sprite(text, fname="black", size=46, color=INK, pill=YELLOW, icon=True, pad=(34, 20), outline=None):
    sp = rich_sprite(text, fname, size, color)
    if icon:
        ic = bag_icon(int(size * 1.15), color=color if pill else YELLOW)
        w = ic.size[0] + 14 + sp.size[0]
        hgt = max(ic.size[1], sp.size[1])
        im = Image.new("RGBA", (w, hgt), (0, 0, 0, 0))
        im.alpha_composite(ic, (0, (hgt - ic.size[1]) // 2 - 4))
        im.alpha_composite(sp, (ic.size[0] + 14, (hgt - sp.size[1]) // 2))
        sp = im
    if pill:
        sp = boxed(sp, pill, pad=pad, radius=(sp.size[1] + 2 * pad[1]) // 2, outline=outline)
    return sp


class CTAOv(Ov):
    """CTA label + bouncing thin downward arrow toward the yellow basket area (bottom-left)."""

    def __init__(self, t0, t1, sprite, xy, arrow_x, arrow_y0, arrow_len=110, color=WHITE, anim="pop", anchor="mm"):
        self.t0, self.t1, self.sp, self.xy = t0, t1, sprite, xy
        self.ax, self.ay, self.al, self.c, self.anim, self.anchor = arrow_x, arrow_y0, arrow_len, color, anim, anchor
        self.arrow = arrow_down(arrow_len, color, 5, 20)

    def draw(self, cv, t, ctx):
        a = fade_alpha(t, self.t0, self.t1, 0.2, 0.02)
        q = min(1.0, (t - self.t0) / 0.28)
        sc = 0.75 + 0.25 * ease(q) + 0.07 * math.sin(q * math.pi) if self.anim == "pop" else 1.0
        paste(cv, self.sp, self.xy, self.anchor, a, sc)
        # gentle bounce
        b = 12 * abs(math.sin((t - self.t0) * math.pi * 1.6))
        aa = a * ease((t - self.t0 - 0.15) / 0.2)
        paste(cv, self.arrow, (self.ax, self.ay + b), "mt", aa)


def stars_sprite(n=5, r=17, color=YELLOW, gap=6):
    w = int(n * (2 * r + gap))
    im = Image.new("RGBA", (w, 2 * r + 4), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for i in range(n):
        d.polygon(star_poly(r + i * (2 * r + gap), r + 2, r), fill=color)
    return im


def hstack(*sprites, gap=12, valign="m"):
    w = sum(s.size[0] for s in sprites) + gap * (len(sprites) - 1)
    h = max(s.size[1] for s in sprites)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    x = 0
    for s in sprites:
        im.alpha_composite(s, (x, (h - s.size[1]) // 2 if valign == "m" else 0))
        x += s.size[0] + gap
    return im


def vstack(*sprites, gap=8, align="c"):
    w = max(s.size[0] for s in sprites)
    h = sum(s.size[1] for s in sprites) + gap * (len(sprites) - 1)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    y = 0
    for s in sprites:
        x = (w - s.size[0]) // 2 if align == "c" else 0
        im.alpha_composite(s, (x, y))
        y += s.size[1] + gap
    return im


def label(text, fname="bold", size=34, color=INK, fill=(255, 255, 255, 235), pad=(22, 10), radius=None,
          outline=None, hl=None):
    sp = rich_sprite(text, fname, size, color, hl=hl)
    r = radius if radius is not None else (sp.size[1] + 2 * pad[1]) // 2
    return boxed(sp, fill, pad=pad, radius=r, outline=outline)
