"""Set E — the four set-D styles re-cut on the user's NEW footage (n1–n4), same Nurin VO.

n1 = worn, mirror selfie (8 s) · n2 = rack, hand pulls one leg out · n3 = rack of four, hand sweeps ·
n4 = close-up of one pair held by hand (hem visible at the bottom).
"""
import os
import engine
from engine import Shot
import videos4
from videos4 import H0

engine.register_clips(os.path.join(os.environ.get("SCRATCH", "/tmp/claude-0/s/224999275748/scratchpad"), "clips2"))

KF_HEM_N4 = [(4.4, (470, 1015)), (5.5, (480, 1020)), (6.2, (430, 1015))]
# section slots (master s): hook, B, C, D, kain, jahitan, jogging, futsal, hiking, hari-hari, last scene
SLOTS = [(0.0, 1.55), (1.55, 2.21), (3.76, 1.42), (5.18, 2.04), (7.22, 2.2), (9.42, 1.03),
         (10.45, 0.83), (11.28, 0.58), (11.86, 0.74), (12.6, 1.6), (H0, 5.8)]


def cut(plan, tin, tdur):
    shots = []
    for i, ((st, d), p) in enumerate(zip(SLOTS, plan)):
        clip, src, z, c = p[:4]
        sp = p[4] if len(p) > 4 else 1.0
        tr = "cut" if i == 0 else (p[5] if len(p) > 5 else tin)
        shots.append(Shot(clip, src, st, d, speed=sp, z=z, c=c, tin=tr, tin_dur=0 if tr == "cut" else tdur))
    return shots


HEM = ("n4", 4.4, (1.15, 1.18), (440, 1264), 0.9)   # hem sits ~y1490 in frame

PLANS = {
    "E1_pop_word": ("d1", (900, 1220), "zoom", 0.18, [
        ("n3", 0.0, (1.0, 1.12), (360, 560)),
        ("n1", 0.0, (1.0, 1.08), (352, 620)),
        ("n2", 0.6, (1.1, 1.2), (330, 640)),
        ("n3", 2.5, (1.2, 1.3), (380, 480)),
        ("n4", 2.0, (1.1, 1.2), (400, 500)),
        HEM,
        ("n1", 2.0, (1.0, 1.05), (352, 640)),
        ("n1", 3.5, (1.1, 1.15), (352, 700)),
        ("n1", 4.6, (1.0, 1.05), (352, 640)),
        ("n1", 5.5, (1.0, 1.05), (352, 620)),
        ("n2", 7.0, (1.08, 1.0), (360, 600), 0.5),
    ]),
    "E2_edge_banner": ("d2", (860, 1300), "whip", 0.2, [
        ("n2", 0.0, (1.0, 1.12), (360, 560)),
        ("n1", 5.5, (1.05, 1.12), (352, 620)),
        ("n3", 0.0, (1.15, 1.25), (360, 420)),
        ("n4", 0.0, (1.0, 1.08), (300, 500)),
        ("n2", 3.0, (1.15, 1.25), (380, 600)),
        ("n4", 4.8, (1.15, 1.18), (440, 1264), 0.9),
        ("n1", 1.0, (1.05, 1.1), (352, 640)),
        ("n1", 2.8, (1.1, 1.15), (352, 700)),
        ("n1", 4.2, (1.0, 1.05), (352, 640)),
        ("n1", 6.0, (1.0, 1.05), (352, 620)),
        ("n4", 7.0, (1.08, 1.0), (360, 560), 0.5),
    ]),
    "E3_editorial_index": ("d3", (720, 1260), "fade", 0.25, [
        ("n4", 0.0, (1.0, 1.1), (300, 520)),
        ("n3", 1.0, (1.1, 1.2), (360, 460)),
        ("n1", 2.0, (1.0, 1.08), (352, 700)),
        ("n2", 5.0, (1.1, 1.2), (360, 540)),
        ("n4", 2.5, (1.25, 1.35), (380, 420)),
        HEM,
        ("n1", 0.3, (1.0, 1.05), (352, 620), 1.0, "cut"),
        ("n1", 3.0, (1.0, 1.05), (352, 700), 1.0, "cut"),
        ("n1", 5.0, (1.0, 1.05), (352, 640), 1.0, "cut"),
        ("n1", 6.2, (1.0, 1.05), (352, 620)),
        ("n3", 6.0, (1.08, 1.0), (360, 560), 0.55),
    ]),
    "E4_highlight_sweep": ("d4", (300, 620), "slideup", 0.22, [
        ("n1", 0.0, (1.0, 1.1), (352, 620)),
        ("n2", 0.3, (1.05, 1.15), (360, 600)),
        ("n4", 7.0, (1.15, 1.25), (360, 520)),
        ("n3", 4.0, (1.15, 1.25), (380, 480)),
        ("n2", 3.2, (1.2, 1.3), (400, 600)),
        ("n4", 4.6, (1.15, 1.18), (440, 1264), 0.9),
        ("n1", 2.2, (1.0, 1.05), (352, 640), 1.0, "cut"),
        ("n1", 3.6, (1.1, 1.15), (352, 700), 1.0, "cut"),
        ("n1", 5.0, (1.0, 1.05), (352, 640), 1.0, "cut"),
        ("n1", 0.0, (1.0, 1.05), (352, 620)),
        ("n2", 6.5, (1.1, 1.0), (360, 600), 0.5),
    ]),
}


def make(name):
    style, hem_from, tin, tdur, plan = PLANS[name]

    def build():
        videos4.OVR.update(shots=cut(plan, tin, tdur), hem=KF_HEM_N4, hem_from=hem_from)
        try:
            return getattr(videos4, style)()
        finally:
            videos4.OVR.update(shots=None, hem=None, hem_from=None)
    return build


VIDEOS5 = {n: make(n) for n in PLANS}
