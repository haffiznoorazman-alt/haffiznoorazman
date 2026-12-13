"""VIDEO 02 — Pink Pop: macro-fabric opener, push/whip transitions, pop-in pink & white
label blocks, counter animation, corner-bracket pointers, split last scene
(product card on top, pink size table below)."""
from shared import *
from video1 import gradient_ov

PINK_D = (230, 40, 130, 255)


def block_lines(lines, size=78):
    """Stacked highlight blocks: list of (text, fg, bg)."""
    sps = []
    for txt_, fg, bg in lines:
        sp = rich_sprite(txt_, "black", size, fg)
        sps.append(boxed(sp, bg, pad=(22, 2), radius=14))
    return vstack(*sps, gap=-4)


class Counter(Ov):
    def __init__(self, t0, t1, xy):
        self.t0, self.t1, self.xy = t0, t1, xy
        self.sub = rich_sprite("TERJUAL", "black", 44, WHITE, tracking=8)
        self.rate = hstack(stars_sprite(5, 15), rich_sprite("4.7  ·  15.7K ulasan", "bold", 30, WHITE), gap=12)
        self.cache = {}

    def draw(self, cv, t, ctx):
        q = ease((t - self.t0) / 0.9)
        n = int(round(100 * q))
        if n not in self.cache:
            big = rich_sprite(f"{n} RIBU+", "black", 104, WHITE)
            self.cache[n] = big
        big = self.cache[n]
        card = boxed(vstack(big, self.sub, self.rate, gap=-14), PINK, pad=(40, 22), radius=34)
        a = fade_alpha(t, self.t0, self.t1, 0.2, 0.12)
        p = min(1.0, (t - self.t0) / 0.3)
        sc = 0.7 + 0.3 * ease(p) + 0.08 * math.sin(p * math.pi)
        paste(cv, card, self.xy, "mm", a, sc)


def build():
    tr = ("push", 0.26)
    l_macro = ClipLayer("macro", "a29de2b0", 0.0, 1.35, 8.3, kb=(1.0, 1.35, (540, 960), (560, 900)), kb_ease=False)
    l_group = ClipLayer("group", "a82194ef", 1.35, T["sold"], 0.5, kb=(1.0, 1.08, (540, 820), (540, 780)), tin=tr)
    l_sold = ClipLayer("sold", "5139b910", T["sold"], T["kain"], 6.2, kb=(1.02, 1.1, (540, 820), (540, 780)), tin=tr)
    l_fab = ClipLayer("fab", "62ab25f4", T["kain"], T["ringan"], 7.0, kb=(1.05, 1.12, (500, 900), (480, 880)), tin=tr)
    l_fab.add_track("bow", [(420, 820), (380, 1110)], ref=7.0)
    l_dam = ClipLayer("dam", "a82194ef", T["ringan"], T["selesa"], 8.44, kb=(1.1, 1.18, (540, 900), (540, 900)), tin=("pushup", 0.26))
    l_dam.add_track("tex", [(540, 900)], ref=9.0)
    l_sel = ClipLayer("sel", "cb4c4e96", T["selesa"], T["leher"], 2.8, kb=(1.08, 1.0, (560, 1000), (560, 980)), tin=tr)
    l_neck = ClipLayer("neck", "ce75f2fb", T["leher"], T["longgar"], 5.95, kb=(1.15, 1.22, (620, 760), (630, 740)), tin=tr)
    l_neck.add_track("box", [(492, 318), (808, 505), (650, 492)], ref=6.2)
    l_lg = ClipLayer("lg", "8f6b6ec1", T["longgar"], T["corak"], 0.6, kb=(1.0, 1.04, (540, 1000), (540, 1000)), tin=tr)
    l_lg.add_track("hem", [(362, 1500), (722, 1500)], ref=1.0)
    third = (T["last"] - T["corak"]) / 3
    c1 = ClipLayer("c1", "5313cf34", T["corak"], T["corak"] + third, 4.0, kb=(1.1, 1.2, (520, 1000), (520, 960)), tin=("zoom", 0.18))
    c2 = ClipLayer("c2", "8f6b6ec1", T["corak"] + third, T["corak"] + 2 * third, 3.4, kb=(1.1, 1.2, (540, 1000), (540, 960)), tin=("zoom", 0.18))
    c3 = ClipLayer("c3", "cb4c4e96", T["corak"] + 2 * third, T["last"], 4.4, kb=(1.1, 1.2, (560, 1000), (560, 960)), tin=("zoom", 0.18))
    # last scene: product card on top, size table below on soft pink
    top_rect = (0, 0, W, 860)
    l_last = ClipLayer("last", "ce75f2fb", T["last"], DUR + 0.1, 0.1, kb=(1.0, 1.06, (540, 640), (540, 620)),
                       rect=top_rect, tin=("fade", 0.3))
    L = [l_macro, l_group, l_sold, l_fab, l_dam, l_sel, l_neck, l_lg, c1, c2, c3, l_last]
    F = [(Fill(T["last"], DUR + 1, (255, 236, 244), (0, 860, W, H - 860), grad=(252, 206, 226)), +1)]

    O = []
    # ---- HOOK
    hook = block_lines([("BAJU TIDUR", WHITE, PINK), ("LAKU SATU", INK, WHITE), ("MALAYSIA!", INK, YELLOW)], 84)
    O.append(Text(0.08, T["sold"] - 0.05, hook, (540, 1180), "mm", "pop", 0.3, 0.12))

    # ---- SOLD counter
    O.append(Counter(T["sold"] + 0.1, T["kain"], (540, 1250)))

    # ---- FABRIC: corner-bracket focus + pointer label
    O.append(Box(T["kain"] + 0.05, T["ringan"], ("fab", "bow", 0), ("fab", "bow", 0), WHITE, 5, 12, "corners", pad=95))
    O.append(Pointer(T["kain"] + 0.15, T["lembut"] + 0.15, ("fab", "bow", 0),
                     label("MILK SILK", "black", 46, WHITE, PINK, pad=(28, 12)), (720, 470), dur=0.28))
    O.append(Pointer(T["lembut"], T["ringan"], ("fab", "bow", 0),
                     label("LEMBUT", "black", 46, INK, WHITE, pad=(28, 12)), (730, 1250), dur=0.28))
    # ---- DAMASK texture: magnifier + check chips
    O.append(Magnifier(T["ringan"] + 0.05, T["selesa"], ("dam", "tex", 0), (110, 110), (560, 330, 380, 380),
                       color=WHITE, radius=30))
    chk = lambda s: label("✓  " + s, "black", 44, WHITE, PINK, pad=(26, 12))
    O.append(Text(T["ringan"] + 0.1, T["selesa"], chk("RINGAN"), (90, 1180), "lm", "slide", 0.22))
    O.append(Text(T["panas"], T["selesa"], chk("TAK PANAS"), (90, 1300), "lm", "slide", 0.22))

    # ---- SELESA
    sel = block_lines([("SELESA", WHITE, PINK), ("NAK TIDUR", INK, WHITE)], 88)
    O.append(Text(T["selesa"] + 0.05, T["leher"], sel, (540, 1300), "mm", "pop", 0.28))

    # ---- LEHER: brackets on the neckline + pointer
    O.append(Box(T["leher"] + 0.05, T["longgar"], ("neck", "box", 0), ("neck", "box", 1), WHITE, 6, 12, "corners", pad=6))
    O.append(Pointer(T["leher"] + 0.15, T["longgar"], ("neck", "box", 2),
                     label("LEHER BULAT LUAS", "black", 44, WHITE, PINK, pad=(26, 12)), (560, 1120),
                     color=WHITE, dur=0.3))

    # ---- LONGGAR: dimension across the hem (tracked)
    O.append(gradient_ov(T["longgar"], T["corak"], 1100, 1920, 120))
    O.append(DimArrow(T["longgar"], T["corak"], ("lg", "hem", 0), ("lg", "hem", 1), WHITE, 5,
                      label("POTONGAN LONGGAR", "black", 44, WHITE, PINK, pad=(26, 12)), (0, -95)))

    # ---- CORAK
    O.append(Text(T["corak"], T["last"], block_lines([("CORAK", WHITE, PINK), ("COMEL-COMEL!", INK, WHITE)], 84),
                  (540, 1250), "mm", "pop", 0.25))

    # ---- LAST SCENE
    def card_frame(cv, t, ctx):  # soft white frame line under the product card
        a = fade_alpha(t, T["last"], DUR + 1, 0.3, 0.01)
        d = ImageDraw.Draw(cv)
        d.line([(0, 860), (W, 860)], fill=(255, 255, 255, int(255 * a)), width=6)
    O.append(Custom(T["last"], DUR + 1, card_frame))
    chart = chart_table("pink")
    O.append(ChartOv(T["last"] + 0.1, DUR + 1, chart, (490, 780), "fadeup", hl_color=(255, 62, 150, 70),
                     dada_color=PINK))
    ptxt = label("Pilih ikut *ukuran dada*", "bold", 34, INK, WHITE, hl=PINK_D, pad=(24, 10))
    O.append(Text(T["pilih"], DUR + 1, ptxt, (490, 720), "mm", "fadeup", 0.25, 0.02))
    cta = cta_sprite("KLIK BEG KUNING SEKARANG", "black", 40, INK, YELLOW)
    O.append(CTAOv(T["cta"], DUR + 1, cta, (490, 1448), 140, 1500, 60, PINK_D))
    return L, F, O


if __name__ == "__main__":
    import sys
    L, F, O = build()
    render_video("v2", L, F, O, sys.argv[1] if len(sys.argv) > 1 else "v2.mp4")
