"""VIDEO 04 — Dark Dynamic: moody grade + vignette, zoom-punch transitions, word-by-word
karaoke subtitles synced to the VO timestamps, glass chips, yellow bracket pointers,
three glass size cards over the product in the last scene."""
from shared import *

VIGNETTE = 0.55
GLASS = (16, 16, 20, 165)


def glass(sp, pad=(26, 12), radius=None, outline=(255, 255, 255, 70)):
    r = radius if radius is not None else (sp.size[1] + 2 * pad[1]) // 2
    return boxed(sp, GLASS, pad=pad, radius=r, outline=outline, ow=2)


class Karaoke(Ov):
    """Shows the VO phrase by phrase; the word being spoken turns yellow."""

    def __init__(self, t0, t1, y):
        self.t0, self.t1, self.y = t0, t1, y
        ws = [dict(w, start=w["start"] + VO_OFFSET, end=w["end"] + VO_OFFSET) for w in WORDS]
        # phrases split on punctuation
        self.phr, cur = [], []
        for w in ws:
            cur.append(w)
            if w["text"][-1] in ",.!" or len(cur) >= 4:
                self.phr.append(cur)
                cur = []
        if cur:
            self.phr.append(cur)
        self.cache = {}

    def draw(self, cv, t, ctx):
        for pi, ph in enumerate(self.phr):
            ps = ph[0]["start"] - 0.06
            pe = self.phr[pi + 1][0]["start"] - 0.06 if pi + 1 < len(self.phr) else ph[-1]["end"] + 0.4
            if ps <= t < pe:
                cur = max([i for i, w in enumerate(ph) if w["start"] - 0.03 <= t] or [0])
                key = (pi, cur)
                if key not in self.cache:
                    parts = []
                    for i, w in enumerate(ph):
                        s = w["text"].upper()
                        parts.append(f"*{s}*" if i == cur else s)
                    self.cache[key] = rich_sprite(" ".join(parts), "black", 64, WHITE, hl=YELLOW,
                                                  stroke=5, stroke_color=(0, 0, 0, 255), shadow=4)
                q = ease((t - ps) / 0.12)
                paste(cv, self.cache[key], (540, self.y + (1 - q) * 18), "mm", q, 1.0)
                return


class GlassCards(Ov):
    def __init__(self, t0, t1, y):
        self.t0, self.t1, self.y = t0, t1, y
        self.cards = []
        for s, dc, dcm, pl, plcm in SIZES:
            w, h = 268, 392
            im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
            d = ImageDraw.Draw(im)
            d.rounded_rectangle([0, 0, w - 1, h - 1], radius=26, fill=(14, 14, 18, 190), outline=(255, 255, 255, 80), width=2)
            d.text((w / 2, 62), s, font=font("black", 78), fill=YELLOW, anchor="mm")
            d.line([(30, 116), (w - 30, 116)], fill=(255, 255, 255, 60), width=2)
            d.text((w / 2, 146), "LILIT DADA", font=font("bold", 21), fill=(200, 200, 205, 255), anchor="mm")
            d.text((w / 2, 190), dc, font=font("xbold", 50), fill=WHITE, anchor="mm")
            d.text((w / 2, 230), dcm, font=font("med", 22), fill=(190, 190, 196, 255), anchor="mm")
            d.text((w / 2, 280), "PANJANG", font=font("bold", 21), fill=(200, 200, 205, 255), anchor="mm")
            d.text((w / 2, 322), pl, font=font("xbold", 50), fill=WHITE, anchor="mm")
            d.text((w / 2, 360), plcm, font=font("med", 22), fill=(190, 190, 196, 255), anchor="mm")
            self.cards.append(im)

    def draw(self, cv, t, ctx):
        gap, w = 18, 268
        x0 = 490 - (3 * w + 2 * gap) / 2
        for i, c in enumerate(self.cards):
            ts = self.t0 + 0.1 * i
            a = fade_alpha(t, ts, self.t1, 0.25, 0.02)
            if a <= 0:
                continue
            p = ease((t - ts) / 0.35)
            x = x0 + i * (w + gap)
            y = self.y + (1 - p) * 90
            key = "SML"[i]
            nxt = T["SML"[i + 1]] if i < 2 else T["pilih"]
            sc = 1.0
            if T[key] - 0.05 <= t < nxt + 0.15:
                sc = 1.0 + 0.06 * ease((t - T[key] + 0.05) / 0.15)
            if sc > 1.0:
                ring = Image.new("RGBA", (w + 14, c.size[1] + 14), (0, 0, 0, 0))
                ImageDraw.Draw(ring).rounded_rectangle([0, 0, w + 13, c.size[1] + 13], radius=30, outline=YELLOW, width=5)
                paste(cv, ring, (x + w / 2, y + c.size[1] / 2), "mm", a, sc)
            paste(cv, c, (x + w / 2, y + c.size[1] / 2), "mm", a, sc)
            if t >= T["pilih"]:  # highlight chest value
                q = ease((t - T["pilih"]) / 0.3)
                d = ImageDraw.Draw(cv)
                cx = x + w / 2
                d.rounded_rectangle([cx - 110 * q, y + 130, cx + 110 * q, y + 245], radius=14,
                                    outline=YELLOW[:3] + (int(255 * a),), width=4)


def build():
    zm = ("zoom", 0.2)
    g = grade_dark
    l1 = ClipLayer("rack", "d6be117a", 0.0, 1.3, 0.0, kb=(1.0, 1.22, (540, 960), (540, 900)), grade=g, kb_ease=False)
    l2 = ClipLayer("grp", "5139b910", 1.3, T["sold"], 2.0, kb=(1.0, 1.06, (540, 900), (540, 860)), tin=zm, grade=g)
    l3 = ClipLayer("sold", "a82194ef", T["sold"], T["kain"], 2.4, kb=(1.0, 1.08, (540, 900), (540, 860)), tin=zm, grade=g)
    l4 = ClipLayer("fab", "a29de2b0", T["kain"], T["selesa"], 2.6, kb=(1.28, 1.42, (560, 800), (600, 760)), tin=zm, grade=g)
    l4.add_track("bow", [(650, 490), (480, 900)], ref=4.0)
    l5 = ClipLayer("sel", "a82194ef", T["selesa"], T["leher"], 4.2, kb=(1.05, 1.12, (540, 860), (540, 820)), tin=zm, grade=g)
    l6 = ClipLayer("neck", "ce75f2fb", T["leher"], T["longgar"], 5.9, kb=(1.18, 1.25, (300, 720), (290, 700)), tin=zm, grade=g)
    l6.add_track("box", [(72, 300), (440, 500), (230, 486)], ref=6.2)
    l7 = ClipLayer("lg", "cb4c4e96", T["longgar"], T["corak"], 1.65, kb=(1.0, 1.04, (540, 1000), (540, 1000)), tin=zm, grade=g)
    l7.add_track("hem", [(382, 1500), (692, 1500)], ref=2.0)
    th = (T["last"] - T["corak"]) / 3
    f1 = ClipLayer("f1", "a29de2b0", T["corak"], T["corak"] + th, 8.6, kb=(1.0, 1.15, (540, 960), (540, 960)), tin=zm, grade=g)
    f2 = ClipLayer("f2", "a82194ef", T["corak"] + th, T["corak"] + 2 * th, 8.8, kb=(1.1, 1.25, (540, 900), (540, 900)), tin=zm, grade=g)
    f3 = ClipLayer("f3", "d6be117a", T["corak"] + 2 * th, T["last"], 9.0, kb=(1.1, 1.25, (420, 900), (420, 900)), tin=zm, grade=g)
    l8 = ClipLayer("last", "d6be117a", T["last"], DUR + 0.1, 0.6, kb=(1.0, 1.06, (540, 860), (540, 820)), tin=zm, grade=g)
    L = [l1, l2, l3, l4, l5, l6, l7, f1, f2, f3, l8]

    O = []
    # ---- karaoke subtitles for the whole VO before the last scene
    kar = Karaoke(0, T["last"], 1265)
    O.append(kar)

    # ---- HOOK
    hook = rich_sprite("SOLD SATU\n*MALAYSIA!*", "disp", 120, WHITE, hl=YELLOW, stroke=0, shadow=10, spacing=0.98)
    O.append(Text(0.05, T["sold"], hook, (540, 1010), "mm", "zoomout", 0.3, 0.1))

    # ---- SOLD glass badge
    badge = glass(vstack(rich_sprite("100 RIBU+", "black", 92, YELLOW),
                         rich_sprite("TERJUAL", "black", 40, WHITE, tracking=8),
                         hstack(stars_sprite(5, 15), rich_sprite("4.7  ·  15.7K ulasan", "semi", 30, WHITE), gap=12),
                         gap=-16), pad=(40, 24), radius=34)
    O.append(Text(T["sold"] + 0.12, T["kain"], badge, (540, 1050), "mm", "pop", 0.3))

    # ---- FABRIC: magnifier + glass chips stacking
    O.append(Magnifier(T["kain"] + 0.15, T["selesa"], ("fab", "bow", 1), (110, 110), (540, 260, 400, 400),
                       color=YELLOW, radius=30, connector=True))
    chips = [("MILK SILK", "kain"), ("LEMBUT", "lembut"), ("RINGAN", "ringan"), ("TAK PANAS", "panas")]
    for i, (s, key) in enumerate(chips):
        sp = glass(rich_sprite("✓  " + s, "black", 40, WHITE), pad=(24, 10))
        O.append(Text(T[key], T["selesa"], sp, (80, 300 + i * 96), "lm", "slide", 0.22))

    # ---- LEHER
    O.append(Box(T["leher"] + 0.04, T["longgar"], ("neck", "box", 0), ("neck", "box", 1), YELLOW, 6, 12, "corners", pad=6))
    O.append(Pointer(T["leher"] + 0.12, T["longgar"], ("neck", "box", 2),
                     glass(rich_sprite("LEHER *BULAT LUAS*", "black", 42, WHITE, hl=YELLOW)), (600, 1120),
                     color=YELLOW, dur=0.28))

    # ---- LONGGAR
    O.append(DimArrow(T["longgar"], T["corak"], ("lg", "hem", 0), ("lg", "hem", 1), YELLOW, 5,
                      glass(rich_sprite("POTONGAN *LONGGAR*", "black", 42, WHITE, hl=YELLOW)), (0, -100)))

    # ---- LAST SCENE: glass size cards over the product + CTA
    def darken(cv, t, ctx):
        a = fade_alpha(t, T["last"], DUR + 1, 0.3, 0.01)
        arr = np.zeros((H, W, 4), np.uint8)
        arr[..., 3] = (np.linspace(40, 175, H)[:, None] * a).astype(np.uint8)
        cv.alpha_composite(Image.fromarray(arr, "RGBA"))
    O.append(Custom(T["last"], DUR + 1, darken))
    O.append(Text(T["last"] + 0.05, DUR + 1, rich_sprite("PANDUAN *SAIZ*", "disp", 70, WHITE, hl=YELLOW, shadow=6),
                  (490, 770), "mm", "fadedown", 0.3, 0.02))
    O.append(Text(T["last"] + 0.15, DUR + 1, rich_sprite("Ukuran baju · inci (cm)  ·  beza 1–3 cm", "semi", 26,
                                                          (225, 225, 230, 255), shadow=4), (490, 830), "mm", "fadedown", 0.3, 0.02))
    O.append(GlassCards(T["last"] + 0.15, DUR + 1, 880))
    O.append(Text(T["pilih"], DUR + 1, glass(rich_sprite("Pilih ikut *ukuran dada*", "bold", 34, WHITE, hl=YELLOW), pad=(24, 10)),
                  (490, 1318), "mm", "fadeup", 0.25, 0.02))
    cta = cta_sprite("KLIK BEG KUNING SEKARANG", "black", 40, INK, YELLOW)
    O.append(CTAOv(T["cta"], DUR + 1, cta, (490, 1430), 130, 1488, 62, YELLOW))
    return L, [], O


if __name__ == "__main__":
    import sys
    L, F, O = build()
    render_video("v4", L, F, O, sys.argv[1] if len(sys.argv) > 1 else "v4.mp4", vignette=VIGNETTE)
