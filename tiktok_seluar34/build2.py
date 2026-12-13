"""Set B renders (python3 build2.py stills|full B1|all [times]). Same VO master, louder loudness."""
import sys, os
import numpy as np
import build
from build import whoosh, pop, impact, riser, tick
from videos2 import VIDEOS2

build.VO = os.path.join(build.ROOT, "audio", "VO_MASTER_LOUD.wav")
build.VIDEOS.clear(); build.VIDEOS.update(VIDEOS2)
W8 = lambda d=0.3, up=True: whoosh(d, up, 0.8) * 0.4
build.SFX.update({
    "B1_caption_bar": [(2.8, W8()), (4.3, W8()), (6.65, W8()), (8.58, W8()), (9.85, W8(0.35)), (14.62, pop(0.5))],
    "B2_yellow_marker": [(2.82, W8(0.25)), (4.32, W8(0.25)), (6.67, W8(0.25)), (8.6, W8(0.25)), (9.87, W8(0.28)),
                         (14.62, pop(0.5))],
    "B3_cinematic_center": [(2.7, whoosh(0.6, True, 0.35) * 0.3), (4.2, whoosh(0.6, True, 0.35) * 0.3),
                            (6.55, whoosh(0.6, True, 0.35) * 0.3), (8.5, whoosh(0.6, True, 0.35) * 0.3),
                            (9.7, whoosh(0.7, True, 0.4) * 0.3), (14.62, pop(0.45))],
    "B4_stacked_accent": [(2.85, W8(0.25, False)), (4.35, W8(0.25, False)), (6.7, W8(0.25, False)),
                          (8.63, W8(0.25, False)), (9.9, W8(0.3, False)), (14.62, pop(0.5))],
})
if __name__ == "__main__":
    mode, which = sys.argv[1], sys.argv[2]
    names = list(VIDEOS2) if which == "all" else [n for n in VIDEOS2 if n.startswith(which)]
    for n in names:
        if mode == "stills":
            build.stills(n, [float(x) for x in sys.argv[3].split(",")])
        else:
            build.full(n)
