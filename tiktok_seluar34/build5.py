"""Set E renders: set-D styles on the new footage on the Nurin VO (python3 build5.py stills|full D1|all [times])."""
import sys, os
import build
from build import whoosh, pop, impact, tick, chime
from videos5 import VIDEOS5 as VIDEOS4

build.VO = os.path.join(build.ROOT, "audio", "VO_MASTER_NURIN.wav")
build.VIDEOS.clear(); build.VIDEOS.update(VIDEOS4)
CUTS = [1.55, 3.76, 5.18, 7.22, 9.42, 10.45, 11.28, 11.86, 12.6, 14.2]
W8 = lambda d=0.28, up=True: whoosh(d, up, 0.8) * 0.4
build.SFX.update({
    "E1_pop_word": [(0.0, impact(0.6))] + [(t - 0.05, pop(0.45)) for t in CUTS] + [(16.08, pop(0.6))],
    "E2_edge_banner": [(t - 0.1, W8()) for t in CUTS] + [(16.08, pop(0.55))],
    "E3_editorial_index": [(0.0, chime(0.22))] + [(t - 0.25, whoosh(0.55, True, 0.35) * 0.28) for t in CUTS]
                          + [(16.08, chime(0.25))],
    "E4_highlight_sweep": [(t - 0.1, W8(0.25, False)) for t in CUTS] + [(t, tick(1600, amp=0.3)) for t in (10.7, 11.32, 11.92, 12.72)]
                          + [(16.08, pop(0.55))],
})
if __name__ == "__main__":
    mode, which = sys.argv[1], sys.argv[2]
    names = list(VIDEOS4) if which == "all" else [n for n in VIDEOS4 if n.startswith(which)]
    for n in names:
        if mode == "stills":
            build.stills(n, [float(x) for x in sys.argv[3].split(",")])
        else:
            build.full(n)
