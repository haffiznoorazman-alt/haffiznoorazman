"""Set G — the user's new footage (n1–n4) cut to the Mark VO (audio/VO_MASTER_MARK.wav).

Mark master word times (Whisper on the master; the price line "Harga pun berpatutan" was cut out):
  0.00 Siapa kata seluar tiga suku lelaki ni tak boleh nampak smart? | 3.44 Sekali pakai, 4.22 terus nampak kemas. |
  5.26 Kain jenis selesa, 6.30 tebal dan 6.84 ada elastik 7.52 jadi tak rasa ketat bila bergerak. |
  8.94 Nak pakai 9.20 jogging, 10.02 badminton, 10.86 cycling 11.12 ataupun santai pun 12.16 memang sesuai. |
  13.10 Tengok review pembeli pun ramai puas hati. | 14.90 Kain selesa dan 15.78 saiz pun ngam. |
  16.84 Jangan tunggu lama. | 17.60 Tekan beg kuning sekarang sebelum terlepas. (ends 19.48)
Styles are the set-F text looks; the timing table and footage are new.
"""
from engine import Shot
import videos6

HEADS_G = [
    (0.00, 1.70, "SIAPA KATA", "SELUAR 3 SUKU", 1.16),
    (1.74, 3.30, "TAK BOLEH", "NAMPAK SMART?", 2.42),
    (3.44, 5.16, "SEKALI PAKAI", "TERUS KEMAS!", 4.22),
    (5.26, 6.22, "KAIN", "SELESA", 5.72),
    (6.30, 7.48, "TEBAL &", "ADA ELASTIK", 6.84),
    (7.52, 8.88, "TAK KETAT", "BILA BERGERAK", 8.32),
    (9.10, 9.98, "JOGGING", None, 0),
    (10.02, 10.82, "BADMINTON", None, 0),
    (10.86, 11.46, "CYCLING", None, 0),
    (11.50, 13.00, "SANTAI PUN", "MEMANG SESUAI!", 12.16),
]
LAST = 13.04
# waistband / drawstring on the worn clip n1 (source px by source time)
KF_BAND_N1 = [(2.3, (370, 545)), (2.9, (376, 590)), (3.2, (410, 625)), (3.5, (388, 630)), (3.7, (388, 632))]
TIMING = dict(heads=HEADS_G, last=LAST, rate=13.10, chart=14.80, rows=14.95, hl=15.78, notes=15.4, cta=17.60,
              hook=False, arrow=(6.84, 7.50), kf=KF_BAND_N1)

SLOTS = [(0.0, 1.74), (1.74, 1.64), (3.38, 1.82), (5.2, 1.04), (6.24, 1.26), (7.5, 1.4),
         (8.9, 1.08), (9.98, 0.86), (10.84, 0.62), (11.46, 1.58), (LAST, 20 - LAST)]
BAND = ("n1", 2.3, (1.0, 1.0), (352, 624))   # slot 4 — static frame so the elastic arrow lands cleanly

PLANS = {
    "G1_sticker": (videos6.f1, (880, 1150), "zoom", 0.18, [
        ("n3", 0.0, (1.0, 1.1), (360, 560)),
        ("n1", 0.0, (1.0, 1.06), (352, 620)),
        ("n1", 4.6, (1.05, 1.12), (352, 640)),
        ("n4", 2.0, (1.15, 1.25), (400, 500)),
        BAND,
        ("n1", 5.5, (1.0, 1.06), (352, 620)),
        ("n1", 0.6, (1.1, 1.15), (352, 760)),
        ("n2", 3.0, (1.1, 1.2), (380, 600)),
        ("n1", 6.5, (1.1, 1.15), (352, 760)),
        ("n3", 6.0, (1.05, 1.12), (360, 560)),
        ("n2", 7.0, (1.08, 1.0), (360, 600), 0.4),
    ]),
    "G2_outline_stack": (videos6.f2, (200, 1180), "whip", 0.2, [
        ("n1", 0.0, (1.0, 1.08), (352, 620)),
        ("n2", 0.3, (1.05, 1.15), (360, 600)),
        ("n1", 3.0, (1.0, 1.06), (352, 700)),
        ("n2", 3.2, (1.2, 1.3), (400, 600)),
        BAND,
        ("n1", 5.0, (1.0, 1.06), (352, 640)),
        ("n1", 1.2, (1.1, 1.15), (352, 760)),
        ("n3", 2.0, (1.15, 1.25), (380, 480)),
        ("n1", 6.0, (1.1, 1.15), (352, 760)),
        ("n4", 7.0, (1.0, 1.08), (360, 560)),
        ("n3", 5.0, (1.08, 1.0), (360, 560), 0.4),
    ]),
    "G3_karaoke_pill": (videos6.f3, (880, 1120), "fade", 0.22, [
        ("n4", 0.0, (1.0, 1.1), (300, 520)),
        ("n1", 5.5, (1.05, 1.12), (352, 620)),
        ("n1", 3.4, (1.0, 1.06), (352, 700)),
        ("n4", 2.6, (1.25, 1.35), (380, 420)),
        BAND,
        ("n2", 0.5, (1.05, 1.12), (360, 600)),
        ("n1", 0.2, (1.1, 1.15), (352, 760), 1.0, "cut"),
        ("n3", 4.0, (1.15, 1.25), (380, 480), 1.0, "cut"),
        ("n1", 5.0, (1.1, 1.15), (352, 760), 1.0, "cut"),
        ("n1", 6.2, (1.0, 1.05), (352, 620)),
        ("n4", 6.5, (1.08, 1.0), (360, 560), 0.45),
    ]),
    "G4_typewriter": (videos6.f4, (300, 560), "slideup", 0.22, [
        ("n2", 0.0, (1.0, 1.12), (360, 560)),
        ("n3", 1.0, (1.1, 1.2), (360, 460)),
        ("n1", 0.0, (1.0, 1.06), (352, 620)),
        ("n2", 3.0, (1.15, 1.25), (380, 600)),
        BAND,
        ("n4", 4.4, (1.1, 1.15), (440, 1000)),
        ("n1", 1.5, (1.1, 1.15), (352, 760), 1.0, "cut"),
        ("n2", 5.0, (1.1, 1.2), (360, 560), 1.0, "cut"),
        ("n1", 4.6, (1.1, 1.15), (352, 760), 1.0, "cut"),
        ("n1", 5.8, (1.0, 1.05), (352, 620)),
        ("n3", 6.0, (1.08, 1.0), (360, 560), 0.4),
    ]),
}


def cut(plan, tin, tdur):
    shots = []
    for i, ((st, d), p) in enumerate(zip(SLOTS, plan)):
        clip, src, z, c = p[:4]
        sp = p[4] if len(p) > 4 else 1.0
        tr = "cut" if i == 0 else (p[5] if len(p) > 5 else tin)
        shots.append(Shot(clip, src, st, d, speed=sp, z=z, c=c, tin=tr, tin_dur=0 if tr == "cut" else tdur))
    return shots


def make(name):
    style, origin, tin, tdur, plan = PLANS[name]

    def build():
        videos6.use_timing(**TIMING, origin=origin)
        return style(cut(plan, tin, tdur))
    return build


VIDEOS7 = {n: make(n) for n in PLANS}
