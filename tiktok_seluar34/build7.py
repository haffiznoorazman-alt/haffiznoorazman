"""Set G renders: new footage + Mark VO (python3 build7.py stills|full G1|all [times])."""
import sys, os
import build
from build import whoosh, pop, tick, chime
from videos7 import VIDEOS7, HEADS_G, SLOTS

build.VO = os.path.join(build.ROOT, "audio", "VO_MASTER_MARK.wav")
build.VIDEOS.clear(); build.VIDEOS.update(VIDEOS7)
CUTS = [s for s, _ in SLOTS[1:]]
HT = [h[0] for h in HEADS_G]
build.SFX.update({
    "G1_sticker": [(t, pop(0.5)) for t in HT] + [(13.1, pop(0.5)), (17.6, pop(0.6))],
    "G2_outline_stack": [(max(0.0, t - 0.12), whoosh(0.28, True, 0.8) * 0.4) for t in HT] + [(17.6, pop(0.55))],
    "G3_karaoke_pill": [(t - 0.2, whoosh(0.5, True, 0.35) * 0.28) for t in CUTS] + [(17.6, chime(0.25))],
    "G4_typewriter": [(t + k * 0.064, tick(2600, 0.03, 0.22)) for t in HT for k in range(5)] + [(17.6, pop(0.55))],
})
if __name__ == "__main__":
    mode, which = sys.argv[1], sys.argv[2]
    names = list(VIDEOS7) if which == "all" else [n for n in VIDEOS7 if n.startswith(which)]
    for n in names:
        if mode == "stills":
            build.stills(n, [float(x) for x in sys.argv[3].split(",")])
        else:
            build.full(n)
