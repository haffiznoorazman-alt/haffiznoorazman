"""Set C renders: set-B edits re-timed to the Nurin VO. python3 build3.py stills|full C1|all [times]"""
import sys, os
import build2  # registers set-B SFX
import build
from videos3 import VIDEOS3, warp

build.VO = os.path.join(build.ROOT, "audio", "VO_MASTER_NURIN.wav")
build.VIDEOS.clear(); build.VIDEOS.update(VIDEOS3)
for b, c in zip(["B1_caption_bar", "B2_yellow_marker", "B3_cinematic_center", "B4_stacked_accent"], VIDEOS3):
    build.SFX[c] = [(warp(t), s) for t, s in build.SFX[b]]
if __name__ == "__main__":
    mode, which = sys.argv[1], sys.argv[2]
    names = list(VIDEOS3) if which == "all" else [n for n in VIDEOS3 if n.startswith(which)]
    for n in names:
        if mode == "stills":
            build.stills(n, [float(x) for x in sys.argv[3].split(",")])
        else:
            build.full(n)
