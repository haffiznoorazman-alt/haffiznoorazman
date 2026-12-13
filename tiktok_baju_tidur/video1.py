"""VIDEO 01 — Clean Editorial: white/yellow minimal type, white-flash cuts, slow push-ins,
thin white pointers, size chart in a clean white card over the group shot."""
from shared import *


def gradient_ov(t0, t1, y0, y1, max_a=150, color=(0, 0, 0)):
    g = Image.new("RGBA", (W, y1 - y0), (0, 0, 0, 0))
    a = np.linspace(0, 1, y1 - y0) ** 1.4 * max_a
    arr = np.zeros((y1 - y0, W, 4), np.uint8)
    arr[..., :3] = color
    arr[..., 3] = a[:, None].astype(np.uint8)
    g = Image.fromarray(arr, "RGBA")
    return Text(t0, t1, g, (0, y0), "lt", anim="none", fin=0.2, fout=0.1)


def build():
    L = []
    hook = ClipLayer("hook", "5139b910", 0.0, T["sold"], 0.2, kb=(1.0, 1.10, (540, 820), (540, 760)), grade=grade_warm)
    sold = ClipLayer("sold", "cb4c4e96", T["sold"], T["kain"], 0.4, kb=(1.06, 1.14, (560, 1000), (580, 980)),
                     tin=("flash", 0.22), grade=grade_warm)
    fab = ClipLayer("fab", "a29de2b0", T["kain"], T["selesa"], 6.0, kb=(1.0, 1.06, (540, 900), (540, 900)),
                    tin=("flash", 0.22), grade=grade_warm)
    fab.add_track("bow", [(540, 700), (600, 640)], ref=7.0)
    sel = ClipLayer("sel", "5313cf34", T["selesa"], T["leher"], 1.6, kb=(1.05, 1.12, (520, 1050), (520, 1000)),
                    tin=("flash", 0.22), grade=grade_warm)
    neck = ClipLayer("neck", "62ab25f4", T["leher"], T["longgar"], 4.6, kb=(1.18, 1.26, (430, 780), (430, 760)),
                     tin=("flash", 0.22), grade=grade_warm)
    neck.add_track("box", [(258, 298), (572, 478), (415, 452)], ref=5.0)
    hem = ClipLayer("hem", "a82194ef", T["longgar"], T["corak"], 8.0, kb=(1.0, 1.04, (540, 900), (540, 900)),
                    tin=("flash", 0.22), grade=grade_warm)
    hem.add_track("hands", [(120, 300), (1000, 300)], ref=8.5)
    corak = ClipLayer("corak", "d6be117a", T["corak"], T["last"], 0.2, kb=(1.0, 1.08, (540, 900), (540, 860)),
                      tin=("flash", 0.22), grade=grade_warm)
    last = ClipLayer("last", "5139b910", T["last"], DUR + 0.1, 3.9, kb=(1.0, 1.05, (540, 760), (540, 720)),
                     tin=("flash", 0.22), grade=grade_warm)
    L = [hook, sold, fab, sel, neck, hem, corak, last]

    O = []
    # ---- HOOK (0 – 2.7s): lower third so faces stay clear
    O.append(gradient_ov(0, T["sold"], 1000, 1920, 170))
    k1 = rich_sprite("BAJU TIDUR", "bold", 40, WHITE, tracking=10, shadow=4)
    k2 = rich_sprite("LAKU SATU\n*MALAYSIA!*", "black", 104, WHITE, hl=YELLOW, shadow=6, spacing=1.02)
    O.append(Text(0.05, T["sold"], k1, (540, 1150), "mm", "fadeup", 0.25))
    O.append(Text(0.15, T["sold"], k2, (540, 1320), "mm", "fadeup", 0.3))
    O.append(Line(0.55, T["sold"], (330, 1468), (750, 1468), YELLOW, 6, 0.4))

    # ---- SOLD (2.7 – 5.0s)
    O.append(gradient_ov(T["sold"], T["kain"], 0, 700, 0, (0, 0, 0)))
    big = rich_sprite("100 RIBU+", "black", 112, WHITE, shadow=7)
    sub = rich_sprite("TERJUAL", "xbold", 46, YELLOW, tracking=8, shadow=4)
    rate = hstack(stars_sprite(5, 16), rich_sprite("4.7  ·  15.7K ulasan", "semi", 32, WHITE, shadow=3), gap=14)
    card = vstack(big, sub, rate, gap=-18)
    card = boxed(card, (0, 0, 0, 105), pad=(40, 26), radius=36)
    O.append(Text(T["sold"] + 0.05, T["kain"], card, (540, 360), "mm", "pop", 0.3))

    # ---- FABRIC (5.0 – 8.4s): pointer + magnified detail
    O.append(Pointer(T["kain"] + 0.05, T["lembut"] + 0.1, ("fab", "bow", 0),
                     label("MILK SILK", "black", 44, INK, (255, 255, 255, 240), pad=(26, 12)), (300, 360), dur=0.3))
    O.append(Magnifier(T["lembut"], T["selesa"], ("fab", "bow", 0), (120, 120), (100, 980, 430, 430)))
    O.append(Text(T["lembut"] + 0.2, T["panas"], label("LEMBUT & *RINGAN*", "black", 42, INK, hl=(200, 140, 0, 255)),
                  (315, 1470), "mm", "fadeup", 0.22))
    O.append(Text(T["panas"], T["selesa"], label("TAK *PANAS*", "black", 42, INK, hl=(200, 140, 0, 255)),
                  (315, 1470), "mm", "fadeup", 0.22))

    # ---- SELESA (8.4 – 10.2s)
    O.append(gradient_ov(T["selesa"], T["leher"], 1100, 1920, 150))
    s1 = rich_sprite("SELESA\n*NAK TIDUR*", "black", 92, WHITE, hl=YELLOW, shadow=6, spacing=1.02)
    O.append(Text(T["selesa"] + 0.05, T["leher"], s1, (540, 1330), "mm", "fadeup", 0.28))
    O.append(Line(T["selesa"] + 0.4, T["leher"], (360, 1450), (720, 1450), YELLOW, 6, 0.35))

    # ---- LEHER (10.2 – 11.6s): outline box tracked on the neckline + pointer
    O.append(Box(T["leher"] + 0.05, T["longgar"], ("neck", "box", 0), ("neck", "box", 1), WHITE, 4, 22, "rect"))
    O.append(Pointer(T["leher"] + 0.15, T["longgar"], ("neck", "box", 2),
                     label("LEHER BULAT *LUAS*", "black", 44, INK, hl=(200, 140, 0, 255)), (560, 1150), dur=0.3))

    # ---- LONGGAR (11.6 – 12.65s): dimension line across the skirt held open
    O.append(DimArrow(T["longgar"], T["corak"], ("hem", "hands", 0), ("hem", "hands", 1), WHITE, 5,
                      label("POTONGAN *LONGGAR*", "black", 44, INK, hl=(200, 140, 0, 255)), (0, 95)))

    # ---- CORAK (12.65 – 14.15s)
    O.append(gradient_ov(T["corak"], T["last"], 1150, 1920, 140))
    c1 = rich_sprite("CORAK\n*COMEL-COMEL*", "black", 92, WHITE, hl=YELLOW, shadow=6, spacing=1.02)
    O.append(Text(T["corak"] + 0.03, T["last"], c1, (540, 1340), "mm", "fadeup", 0.26))

    # ---- LAST SCENE (14.15 – 20s): product + size chart + CTA together
    O.append(gradient_ov(T["last"], DUR + 1, 560, 1920, 185))
    chart = chart_table("clean")
    O.append(ChartOv(T["last"] + 0.05, DUR + 1, chart, (500, 770), "fadeup"))
    ptxt = label("Pilih ikut *ukuran dada*", "bold", 34, WHITE, (0, 0, 0, 170), hl=YELLOW, pad=(24, 10))
    O.append(Text(T["pilih"], DUR + 1, ptxt, (500, 712), "mm", "fadeup", 0.25, 0.02))
    cta = cta_sprite("KLIK BEG KUNING SEKARANG", "black", 40)
    O.append(CTAOv(T["cta"], DUR + 1, cta, (500, 1428), 130, 1488, 62, WHITE))
    return L, [], O


if __name__ == "__main__":
    import sys
    L, F, O = build()
    render_video("v1", L, F, O, sys.argv[1] if len(sys.argv) > 1 else "v1.mp4")
