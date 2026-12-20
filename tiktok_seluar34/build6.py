"""Set F renders: new text styles on the new footage (python3 build6.py stills|full F1|all [times])."""
import sys, os
import build
from build import whoosh, pop, tick, chime
from videos6 import VIDEOS6

build.VO = os.path.join(build.ROOT, "audio", "VO_MASTER_NURIN.wav")
build.VIDEOS.clear(); build.VIDEOS.update(VIDEOS6)
CUTS = [1.55, 3.76, 5.18, 7.22, 9.42, 10.45, 11.28, 11.86, 12.6, 14.2]
HEADS_T = [0.0, 1.62, 3.88, 5.28, 7.28, 9.48, 10.7, 11.32, 11.92, 12.72]
build.SFX.update({
    "F1_sticker": [(t, pop(0.5)) for t in HEADS_T] + [(16.08, pop(0.6))],
    "F2_outline_stack": [(max(0.0, t - 0.12), whoosh(0.28, True, 0.8) * 0.4) for t in HEADS_T] + [(16.08, pop(0.55))],
    "F3_karaoke_pill": [(t - 0.2, whoosh(0.5, True, 0.35) * 0.28) for t in CUTS] + [(16.08, chime(0.25))],
    "F4_typewriter": [(t + k * 0.064, tick(2600, 0.03, 0.22)) for t in HEADS_T for k in range(5)] + [(16.08, pop(0.55))],
})
if __name__ == "__main__":
    mode, which = sys.argv[1], sys.argv[2]
    names = list(VIDEOS6) if which == "all" else [n for n in VIDEOS6 if n.startswith(which)]
    for n in names:
        if mode == "stills":
            build.stills(n, [float(x) for x in sys.argv[3].split(",")])
        else:
            build.full(n)
