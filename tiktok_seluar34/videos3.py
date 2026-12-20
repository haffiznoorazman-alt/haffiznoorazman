"""Set C — the four set-B edits re-timed to the Nurin voice-over.

Nurin VO (same script) after pause trim + 7% tempo, new phrase starts (s):
  hook 0.16 | design 3.79 | kering 6.14 | cuci 7.23 | pinggang 8.06 | tali 9.45 |
  poket 10.48 | size 12.01 | cutting 14.19 | pilih 14.98 | CTA 16.06 | VO end 18.39
Every set-B time is mapped through a piecewise-linear warp OLD->NEW, so cuts,
captions, arrows, chart and CTA land on the new words.  Footage keeps real-time
playback (shot speed is only lowered when a longer shot would run out of clip).
"""
import numpy as np
import engine
from engine import CLIPS
import videos2

ANCHORS = [(0, 0), (0.59, 0.16), (2.9, 3.70), (3.03, 3.79), (4.4, 6.12), (4.42, 6.14), (5.54, 7.23),
           (6.75, 7.90), (6.9, 8.04), (7.89, 9.45), (8.68, 10.46), (8.72, 10.50), (9.95, 11.88),
           (10.08, 12.01), (11.98, 14.19), (12.9, 14.98), (14.6, 16.0), (14.69, 16.06), (16.73, 18.39), (20, 20)]
_o = np.array([a for a, _ in ANCHORS]); _n = np.array([b for _, b in ANCHORS])


def warp(t):
    return float(np.interp(t, _o, _n))


def unwarp(t):
    return float(np.interp(t, _n, _o))


class Warped:
    """run a set-B Fn in its original (old) time base."""

    def __init__(self, fn):
        self.fn = fn

    def draw(self, cv, cx):
        self.fn(cv, unwarp(cx.t))


def retime(builder):
    def build():
        shots, els, grade, bg = builder()
        for s in shots:
            s0, s1 = warp(s.start), warp(s.start + s.dur)
            s.start, s.dur = s0, s1 - s0
            s.tin_dur = min(s.tin_dur, 0.3)
            clip_len = CLIPS[s.clip]["dur"] - 0.08
            need = s.dur * s.speed
            if s.src_in + need > clip_len:
                fit = (clip_len - s.src_in) / s.dur
                if fit >= 0.6:
                    s.speed = fit
                else:
                    s.speed = max(s.speed * 0.8, 0.6)
                    s.src_in = max(0.0, clip_len - s.dur * s.speed)
        out = []
        for e in els:
            if isinstance(e, videos2.Arrow):
                e.t0, e.t1 = warp(e.t0), warp(e.t1)
                out.append(e)
            else:
                out.append(Warped(e.fn))
        return shots, out, grade, bg
    return build


VIDEOS3 = {
    "C1_caption_bar_nurin": retime(videos2.b1),
    "C2_yellow_marker_nurin": retime(videos2.b2),
    "C3_cinematic_center_nurin": retime(videos2.b3),
    "C4_stacked_accent_nurin": retime(videos2.b4),
}
