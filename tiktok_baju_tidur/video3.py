"""VIDEO 03 — Magazine Editorial: cream & navy palette, serif headlines, framed photo
opener, cross-fades, multi-callout fabric scene, triptych of patterns, split last
scene (product left, stacked size cards right)."""
from shared import *
from video1 import gradient_ov

NAVY_T = (24, 36, 84, 255)
CREAM_BG = (246, 240, 228)


def serif(text, size, color=NAVY_T, italic=False, hl=None, shadow=0, align="center"):
    return rich_sprite(text, "serifi" if italic else "serif", size, color, hl=hl, shadow=shadow, align=align, spacing=1.05)


def callout(text):
    sp = rich_sprite(text, "serif", 44, NAVY_T)
    return boxed(sp, (248, 242, 230, 240), pad=(26, 8), radius=10, outline=NAVY_T, ow=2)


def size_cards():
    """Vertical stacked cards for the right panel."""
    cards = []
    for s, dc, dcm, pl, plcm in SIZES:
        w, h = 400, 236
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle([0, 0, w - 1, h - 1], radius=20, fill=(255, 255, 255, 255), outline=(24, 36, 84, 60), width=2)
        d.text((52, h / 2), s, font=font("serif", 96), fill=NAVY_T, anchor="mm")
        d.line([(104, 30), (104, h - 30)], fill=(24, 36, 84, 50), width=2)
        d.text((128, 34), "LILIT DADA", font=font("bold", 21), fill=GREY)
        d.text((128, 58), dc, font=font("xbold", 46), fill=INK)
        d.text((272, 74), dcm, font=font("med", 22), fill=GREY)
        d.text((128, 128), "PANJANG", font=font("bold", 21), fill=GREY)
        d.text((128, 152), pl, font=font("xbold", 46), fill=INK)
        d.text((272, 168), plcm, font=font("med", 22), fill=GREY)
        cards.append(im)
    return cards


class CardsOv(Ov):
    def __init__(self, t0, t1, x, y0, gap=22):
        self.t0, self.t1, self.x, self.y0, self.gap = t0, t1, x, y0, gap
        self.cards = size_cards()

    def draw(self, cv, t, ctx):
        for i, c in enumerate(self.cards):
            ts = self.t0 + 0.12 * i
            a = fade_alpha(t, ts, self.t1, 0.3, 0.02)
            if a <= 0:
                continue
            p = ease((t - ts) / 0.35)
            y = self.y0 + i * (c.size[1] + self.gap)
            x = self.x + (1 - p) * 80
            key = "SML"[i]
            nxt = T["SML"[i + 1]] if i < 2 else T["pilih"]
            on = T[key] - 0.05 <= t < nxt + 0.2
            if on:  # sync emphasis: navy outline + slight lift
                lay = Image.new("RGBA", (c.size[0] + 12, c.size[1] + 12), (0, 0, 0, 0))
                ImageDraw.Draw(lay).rounded_rectangle([0, 0, c.size[0] + 11, c.size[1] + 11], radius=24, outline=NAVY_T, width=5)
                paste(cv, lay, (x - 6, y - 6 - 6), "lt", a)
                y -= 6
            paste(cv, c, (x, y), "lt", a)
            if t >= T["pilih"]:  # underline the chest value on every card
                q = ease((t - T["pilih"]) / 0.35)
                d = ImageDraw.Draw(cv)
                d.line([(x + 128, y + 112), (x + 128 + 220 * q, y + 112)], fill=(205, 150, 30, int(255 * a)), width=5)


def build():
    fd = ("fade", 0.3)
    l_hook = ClipLayer("hook", "a82194ef", 0.0, T["sold"], 1.0, kb=(1.12, 1.02, (540, 760), (540, 760)),
                       rect=(60, 420, 960, 1110))
    l_sold = ClipLayer("sold", "8f6b6ec1", T["sold"], T["kain"], 0.2, kb=(1.0, 1.08, (540, 960), (560, 1000)), tin=fd,
                       grade=grade_soft)
    l_fab = ClipLayer("fab", "62ab25f4", T["kain"], T["selesa"], 5.8, kb=(1.0, 1.04, (540, 960), (540, 960)), tin=fd)
    l_fab.add_track("pts", [(250, 540), (420, 820), (340, 1120), (300, 1450)], ref=7.0)
    l_sel = ClipLayer("sel", "8f6b6ec1", T["selesa"], T["leher"], 2.6, kb=(1.12, 1.04, (560, 980), (560, 1000)), tin=fd,
                      grade=grade_soft)
    l_neck = ClipLayer("neck", "d6be117a", T["leher"], T["longgar"], 7.55, kb=(1.12, 1.18, (380, 720), (380, 700)), tin=fd)
    l_neck.add_track("box", [(95, 330), (470, 548), (280, 532)], ref=7.8)
    l_lg = ClipLayer("lg", "5313cf34", T["longgar"], T["corak"], 0.7, kb=(1.0, 1.03, (540, 1000), (540, 1000)), tin=fd)
    l_lg.add_track("hem", [(342, 1500), (692, 1500)], ref=1.0)
    gw = 354
    tri = [ClipLayer(f"tri{i}", cid, T["corak"] + 0.12 * i, T["last"], src,
                     kb=(1.0, 1.06, (cx, 1050), (cx, 1010)), rect=(i * (gw + 9), 0, gw, H), tin=("fade", 0.25))
           for i, (cid, src, cx) in enumerate([("5313cf34", 4.2, 520), ("8f6b6ec1", 3.6, 545), ("cb4c4e96", 4.0, 560)])]
    l_last = ClipLayer("last", "cb4c4e96", T["last"], DUR + 0.1, 2.2, kb=(1.0, 1.05, (545, 1000), (545, 980)),
                       rect=(0, 0, 470, H), tin=("fade", 0.3))
    L = [l_hook, l_sold, l_fab, l_sel, l_neck, l_lg] + tri + [l_last]
    F = [(Fill(0, T["sold"] + 0.31, CREAM_BG), -1),
         (Fill(T["corak"], T["last"] + 0.31, CREAM_BG), -1),
         (Fill(T["last"], DUR + 1, CREAM_BG, (470, 0, W - 470, H)), +1)]

    O = []
    # ---- HOOK: editorial headline above framed photo
    O.append(Text(0.05, T["sold"], serif("Baju tidur yang", 58, italic=True), (540, 225), "mm", "fadeup", 0.3, 0.1))
    O.append(Text(0.25, T["sold"], serif("Laku Satu Malaysia", 90), (540, 325), "mm", "fadeup", 0.3, 0.1))
    O.append(Line(0.6, T["sold"], (400, 392), (680, 392), NAVY_T, 3, 0.4, 0.1))

    def frame_border(cv, t, ctx):
        d = ImageDraw.Draw(cv)
        d.rectangle([60, 420, 1019, 1529], outline=NAVY_T, width=3)
    O.append(Custom(0, T["sold"], frame_border))

    # ---- SOLD: big serif stat, left aligned
    O.append(gradient_ov(T["sold"], T["kain"], 900, 1920, 150))
    O.append(Text(T["sold"] + 0.1, T["kain"], serif("100 ribu+", 150, WHITE, shadow=6, align="left"), (70, 1170), "lm", "slide", 0.3))
    O.append(Text(T["sold"] + 0.3, T["kain"], serif("terjual", 70, (255, 224, 150, 255), italic=True, shadow=5, align="left"),
                  (78, 1295), "lm", "slide", 0.3))
    O.append(Line(T["sold"] + 0.5, T["kain"], (82, 1370), (470, 1370), WHITE, 3, 0.4))
    rate = hstack(stars_sprite(5, 15, (255, 214, 120, 255)), rich_sprite("4.7  ·  15.7K ulasan", "semi", 30, WHITE, shadow=3), gap=12)
    O.append(Text(T["sold"] + 0.6, T["kain"], rate, (80, 1420), "lm", "fadeup", 0.3))

    # ---- FABRIC: four callouts with leader lines to tracked points
    words = [("Milk silk", "kain"), ("Lembut", "lembut"), ("Ringan", "ringan"), ("Tak panas", "panas")]
    ys = [520, 790, 1060, 1330]
    for i, ((w_, key), y) in enumerate(zip(words, ys)):
        O.append(Pointer(T[key] + 0.02, T["selesa"], ("fab", "pts", i), callout(w_), (770, y),
                         color=(248, 242, 230, 255), width=3, dur=0.3))

    # ---- SELESA
    O.append(gradient_ov(T["selesa"], T["leher"], 1000, 1920, 150))
    O.append(Text(T["selesa"] + 0.05, T["leher"], serif("Selesa", 130, WHITE, shadow=6, align="left"), (70, 1250), "lm", "fadeup", 0.3))
    O.append(Text(T["selesa"] + 0.25, T["leher"], serif("nak tidur", 76, (255, 224, 150, 255), italic=True, shadow=5, align="left"),
                  (80, 1370), "lm", "fadeup", 0.3))

    # ---- LEHER
    O.append(Box(T["leher"] + 0.05, T["longgar"], ("neck", "box", 0), ("neck", "box", 1), (248, 242, 230, 255), 3, 18, "rect"))
    O.append(Pointer(T["leher"] + 0.15, T["longgar"], ("neck", "box", 2), callout("Leher bulat luas"), (560, 1150),
                     color=(248, 242, 230, 255), width=3, dur=0.3))

    # ---- LONGGAR
    O.append(DimArrow(T["longgar"], T["corak"], ("lg", "hem", 0), ("lg", "hem", 1), (248, 242, 230, 255), 3,
                      callout("Potongan longgar"), (0, -95)))

    # ---- CORAK triptych
    O.append(Text(T["corak"] + 0.3, T["last"], boxed(serif("Corak comel-comel", 64), (248, 242, 230, 245), pad=(34, 14), radius=8,
                                                     outline=NAVY_T, ow=2), (540, 1300), "mm", "fadeup", 0.3))

    # ---- LAST: product left, size cards right, CTA spanning
    def divider(cv, t, ctx):
        ImageDraw.Draw(cv).line([(470, 0), (470, H)], fill=NAVY_T, width=3)
    O.append(Custom(T["last"], DUR + 1, divider))
    O.append(Text(T["last"] + 0.05, DUR + 1, serif("Panduan saiz", 58, align="left"), (500, 250), "lm", "fadeup", 0.3, 0.02))
    O.append(Text(T["last"] + 0.15, DUR + 1, rich_sprite("UKURAN BAJU · INCI (CM)", "bold", 22, GREY, tracking=2, align="left"),
                  (504, 312), "lm", "fadeup", 0.3, 0.02))
    O.append(CardsOv(T["last"] + 0.15, DUR + 1, 500, 360))
    O.append(Text(T["last"] + 0.3, DUR + 1, rich_sprite("*Beza 1–3 cm (ukuran manual)", "med", 22, GREY, align="left"),
                  (504, 1145), "lm", "fadeup", 0.3, 0.02))
    O.append(Text(T["pilih"], DUR + 1, serif("Pilih ikut *ukuran dada*", 44, hl=(190, 130, 20, 255), italic=True, align="left"),
                  (500, 1215), "lm", "fadeup", 0.25, 0.02))
    cta = cta_sprite("KLIK BEG KUNING SEKARANG", "black", 38, WHITE, NAVY_T)
    O.append(CTAOv(T["cta"], DUR + 1, cta, (500, 1420), 140, 1472, 66, YELLOW))
    return L, F, O


if __name__ == "__main__":
    import sys
    L, F, O = build()
    render_video("v3", L, F, O, sys.argv[1] if len(sys.argv) > 1 else "v3.mp4")
