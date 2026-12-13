"""Render engine for the four 20s TikTok videos (1080x1920, 30 fps).

Numpy/OpenCV composes the footage layers, PIL draws the overlays, and the
frames are piped to ffmpeg. Pointers follow the product via LK optical-flow
tracking of anchor points picked on the source footage.
"""
import glob, math, subprocess, functools
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS, DUR = 1080, 1920, 30, 20.0
NF = int(FPS * DUR)
UP = "/root/.claude/uploads/23baeb35-5aae-5e88-b0c2-2ea8f47be341/"
S0 = 1920 / 1264.0          # source 720x1264 -> 1094x1920
XOFF = (720 * S0 - 1080) / 2  # 7 px crop each side

FONT = {
    "black": "/usr/share/fonts/opentype/inter/Inter-Black.otf",
    "xbold": "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf",
    "bold": "/usr/share/fonts/opentype/inter/Inter-Bold.otf",
    "semi": "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf",
    "med": "/usr/share/fonts/opentype/inter/Inter-Medium.otf",
    "reg": "/usr/share/fonts/opentype/inter/Inter-Regular.otf",
    "disp": "/usr/share/fonts/opentype/inter/InterDisplay-Black.otf",
    "dispb": "/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf",
    "serif": "/usr/share/fonts/truetype/crosextra/Caladea-Bold.ttf",
    "serifi": "/usr/share/fonts/truetype/crosextra/Caladea-BoldItalic.ttf",
}


@functools.lru_cache(None)
def font(name, size):
    return ImageFont.truetype(FONT[name], size)


def ease(x):  # ease-out cubic
    x = min(max(x, 0.0), 1.0)
    return 1 - (1 - x) ** 3


def ease_io(x):
    x = min(max(x, 0.0), 1.0)
    return 3 * x * x - 2 * x * x * x


def fade_alpha(t, t0, t1, fin=0.18, fout=0.15):
    if t < t0 or t >= t1:
        return 0.0
    a = 1.0
    if fin > 0:
        a = min(a, (t - t0) / fin)
    if fout > 0:
        a = min(a, (t1 - t) / fout)
    return max(0.0, min(1.0, a))


# ----------------------------------------------------------------- footage
class Clip:
    cache = {}

    def __init__(self, cid):
        self.path = glob.glob(UP + cid + "*.mp4")[0]
        self.cid = cid
        cap = cv2.VideoCapture(self.path)
        self.frames = []
        while True:
            ok, f = cap.read()
            if not ok:
                break
            self.frames.append(f)
        self.fps = 24.0

    @classmethod
    def get(cls, cid):
        if cid not in cls.cache:
            cls.cache[cid] = Clip(cid)
        return cls.cache[cid]

    def frame_at(self, t):
        i = int(round(t * self.fps))
        return self.frames[min(max(i, 0), len(self.frames) - 1)]


def base_to_src(p):
    return ((p[0] + XOFF) / S0, p[1] / S0)


def src_to_base(p):
    return (p[0] * S0 - XOFF, p[1] * S0)


@functools.lru_cache(None)
def track(cid, src_t0, dur, anchors, speed=1.0, ref=None):
    """Track anchor points (base coords at source time `ref`, default src_t0)
    through the timeline frames of a segment, forwards and backwards.
    Returns array [n_frames, k, 2] in base coords."""
    n = int(math.ceil(dur * FPS)) + 2
    times = [src_t0 + j / FPS * speed for j in range(n)]
    jr = 0 if ref is None else int(round((ref - src_t0) * FPS / speed))
    jr = min(max(jr, 0), n - 1)
    fwd = _track_seq(cid, times[jr:], anchors)
    bwd = _track_seq(cid, times[:jr + 1][::-1], anchors)[::-1]
    arr = np.concatenate([bwd[:-1], fwd], 0)
    return np.stack([arr[..., 0] * S0 - XOFF, arr[..., 1] * S0], -1)


def _track_seq(cid, times, anchors):
    clip = Clip.get(cid)
    pts = np.array([base_to_src(a) for a in anchors], np.float32)
    out = [pts.copy()]
    prev = cv2.cvtColor(clip.frame_at(times[0]), cv2.COLOR_BGR2GRAY)
    span = max(90.0, float(np.ptp(pts[:, 0]) + np.ptp(pts[:, 1])) / 2 + 70)
    for tt in times[1:]:
        cur = cv2.cvtColor(clip.frame_at(tt), cv2.COLOR_BGR2GRAY)
        mask = np.zeros_like(prev)
        c = pts.mean(0)
        x0, y0 = int(max(0, c[0] - span)), int(max(0, c[1] - span))
        x1, y1 = int(min(prev.shape[1], c[0] + span)), int(min(prev.shape[0], c[1] + span))
        mask[y0:y1, x0:x1] = 255
        feats = cv2.goodFeaturesToTrack(prev, 200, 0.01, 6, mask=mask)
        if feats is not None and len(feats) >= 6:
            nxt, st, _ = cv2.calcOpticalFlowPyrLK(prev, cur, feats, None, winSize=(21, 21), maxLevel=3)
            good0 = feats[st[:, 0] == 1].reshape(-1, 2)
            good1 = nxt[st[:, 0] == 1].reshape(-1, 2)
            if len(good0) >= 6:
                M, inl = cv2.estimateAffinePartial2D(good0, good1, method=cv2.RANSAC, ransacReprojThreshold=2.0)
                if M is not None:
                    pts = (pts @ M[:, :2].T + M[:, 2]).astype(np.float32)
        out.append(pts.copy())
        prev = cur
    return np.array(out)


class ClipLayer:
    """A footage layer. kb = (z0, z1, (cx0, cy0), (cx1, cy1)) in base coords.
    rect = destination rect on canvas. tin = (type, dur) transition in."""

    def __init__(self, name, cid, t0, t1, src, kb=(1.0, 1.0, (540, 960), (540, 960)),
                 rect=(0, 0, W, H), tin=None, speed=1.0, grade=None, kb_ease=True):
        self.name, self.cid, self.t0, self.t1, self.src = name, cid, t0, t1, src
        self.kb, self.rect, self.tin, self.speed, self.grade = kb, rect, tin, speed, grade
        self.kb_ease = kb_ease
        self.tracks = {}

    def add_track(self, key, anchors, ref=None):
        """anchors in base coords as seen at source time `ref` (default: segment start)."""
        self.tracks[key] = (tuple(tuple(a) for a in anchors), ref)
        return self

    def local(self, t):
        return t - self.t0

    def zc(self, t):
        x = (t - self.t0) / max(1e-6, self.t1 - self.t0)
        e = ease_io(x) if self.kb_ease else x
        z0, z1, c0, c1 = self.kb
        z = z0 + (z1 - z0) * e
        cx = c0[0] + (c1[0] - c0[0]) * e
        cy = c0[1] + (c1[1] - c0[1]) * e
        rx, ry, rw, rh = self.rect
        z = max(z, rw / 1080.0, rh / 1920.0)
        hw, hh = rw / 2 / z, rh / 2 / z
        cx = min(max(cx, hw), 1080 - hw)
        cy = min(max(cy, hh), 1920 - hh)
        return z, cx, cy

    def matrix(self, t, extra_zoom=1.0):
        """Affine source->canvas."""
        z, cx, cy = self.zc(t)
        z *= extra_zoom
        rx, ry, rw, rh = self.rect
        # base = S0*src - (XOFF,0); out = z*(base - c) + rect_center
        a = z * S0
        tx = z * (-XOFF - cx) + rx + rw / 2
        ty = z * (-cy) + ry + rh / 2
        return np.array([[a, 0, tx], [0, a, ty]], np.float32)

    def base_to_out(self, t, p):
        z, cx, cy = self.zc(t)
        rx, ry, rw, rh = self.rect
        return (z * (p[0] - cx) + rx + rw / 2, z * (p[1] - cy) + ry + rh / 2)

    def tracked(self, key, t):
        anchors, ref = self.tracks[key]
        arr = track(self.cid, self.src, round(self.t1 - self.t0 + 0.5, 3), anchors, self.speed, ref)
        j = int(round((t - self.t0) * FPS))
        j = min(max(j, 0), len(arr) - 1)
        return [self.base_to_out(t, p) for p in arr[j]]

    def render(self, t, extra_zoom=1.0):
        clip = Clip.get(self.cid)
        f = clip.frame_at(self.src + (t - self.t0) * self.speed)
        M = self.matrix(t, extra_zoom)
        img = cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        if self.grade:
            img = self.grade(img)
        return img


def grade_warm(img):
    f = img.astype(np.float32)
    f[..., 2] *= 1.03
    f[..., 0] *= 0.98
    f = (f - 128) * 1.05 + 128 + 3
    return np.clip(f, 0, 255).astype(np.uint8)


def grade_dark(img):
    f = img.astype(np.float32)
    f = (f - 128) * 1.08 + 122
    return np.clip(f, 0, 255).astype(np.uint8)


def grade_soft(img):
    f = img.astype(np.float32)
    f = f * 0.94 + 14
    return np.clip(f, 0, 255).astype(np.uint8)


class Fill:
    def __init__(self, t0, t1, color, rect=(0, 0, W, H), grad=None):
        self.t0, self.t1, self.color, self.rect, self.grad = t0, t1, color, rect, grad

    def apply(self, canvas, t):
        x, y, w, h = self.rect
        if self.grad is None:
            canvas[y:y + h, x:x + w] = self.color[::-1]
        else:
            c0 = np.array(self.color[::-1], np.float32)
            c1 = np.array(self.grad[::-1], np.float32)
            k = np.linspace(0, 1, h, dtype=np.float32)[:, None, None]
            canvas[y:y + h, x:x + w] = (c0 * (1 - k) + c1 * k).astype(np.uint8)


# ----------------------------------------------------------------- overlays
def rich_sprite(text, fname, size, color, hl=None, stroke=0, stroke_color=(0, 0, 0),
                shadow=0.0, align="center", spacing=1.15, tracking=0):
    """Multi-line text with *highlight* runs. Returns RGBA Image."""
    f = font(fname, size)
    lines = text.split("\n")
    runs_per_line = []
    for ln in lines:
        parts = ln.split("*")
        runs = [(p, (hl if (i % 2 == 1 and hl) else color)) for i, p in enumerate(parts) if p]
        runs_per_line.append(runs)

    def run_w(s):
        if tracking:
            return sum(f.getlength(ch) + tracking for ch in s) - tracking
        return f.getlength(s)

    lh = int(size * spacing)
    widths = [sum(run_w(r[0]) for r in runs) for runs in runs_per_line]
    pad = int(stroke + shadow * 2.5 + 8)
    Wd = int(max(widths) + 2 * pad)
    Hd = int(lh * len(lines) + size * 0.35 + 2 * pad)
    img = Image.new("RGBA", (Wd, Hd), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for li, runs in enumerate(runs_per_line):
        if align == "center":
            x = pad + (max(widths) - widths[li]) / 2
        elif align == "right":
            x = pad + (max(widths) - widths[li])
        else:
            x = pad
        y = pad + li * lh
        for s, col in runs:
            if tracking:
                for ch in s:
                    d.text((x, y), ch, font=f, fill=col, stroke_width=stroke, stroke_fill=stroke_color)
                    x += f.getlength(ch) + tracking
            else:
                d.text((x, y), s, font=f, fill=col, stroke_width=stroke, stroke_fill=stroke_color)
                x += f.getlength(s)
    if shadow:
        a = img.split()[3].filter(ImageFilter.GaussianBlur(shadow))
        sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
        sh.putalpha(a.point(lambda v: int(v * 0.55)))
        base = Image.new("RGBA", img.size, (0, 0, 0, 0))
        base.alpha_composite(sh, (0, int(shadow * 0.4)))
        base.alpha_composite(img)
        img = base
    return img


def boxed(sprite, fill, pad=(28, 14), radius=18, outline=None, ow=2):
    w, h = sprite.size
    img = Image.new("RGBA", (w + 2 * pad[0], h + 2 * pad[1]), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([0, 0, img.size[0] - 1, img.size[1] - 1], radius=radius, fill=fill,
                        outline=outline, width=ow)
    img.alpha_composite(sprite, pad)
    return img


def with_alpha(img, a):
    if a >= 0.999:
        return img
    im = img.copy()
    al = im.split()[3].point(lambda v: int(v * a))
    im.putalpha(al)
    return im


def paste(canvas, sprite, xy, anchor="mm", alpha=1.0, scale=1.0):
    if alpha <= 0.003:
        return
    sp = sprite
    if abs(scale - 1.0) > 0.01:
        sp = sp.resize((max(1, int(sp.size[0] * scale)), max(1, int(sp.size[1] * scale))), Image.BICUBIC)
    sp = with_alpha(sp, alpha)
    w, h = sp.size
    x, y = xy
    if anchor[0] == "m":
        x -= w / 2
    elif anchor[0] == "r":
        x -= w
    if anchor[1] == "m":
        y -= h / 2
    elif anchor[1] == "b":
        y -= h
    canvas.alpha_composite(sp, (int(round(x)), int(round(y))))


class Ov:
    t0 = 0
    t1 = 0

    def active(self, t):
        return self.t0 <= t < self.t1


class Text(Ov):
    def __init__(self, t0, t1, sprite, xy, anchor="mm", anim="fadeup", fin=0.22, fout=0.15, dist=40):
        self.t0, self.t1, self.sp, self.xy, self.anchor = t0, t1, sprite, xy, anchor
        self.anim, self.fin, self.fout, self.dist = anim, fin, fout, dist

    def draw(self, cv, t, ctx):
        a = fade_alpha(t, self.t0, self.t1, self.fin, self.fout)
        p = ease((t - self.t0) / self.fin) if self.fin else 1
        x, y = self.xy
        sc = 1.0
        if self.anim == "fadeup":
            y += (1 - p) * self.dist
        elif self.anim == "fadedown":
            y -= (1 - p) * self.dist
        elif self.anim == "slide":
            x -= (1 - p) * self.dist * 3
        elif self.anim == "slider":
            x += (1 - p) * self.dist * 3
        elif self.anim == "pop":
            q = min(1.0, (t - self.t0) / self.fin)
            sc = 0.6 + 0.4 * q + 0.12 * math.sin(q * math.pi) if q < 1 else 1.0
            a = min(a, 1.0) if q > 0.2 else a
        elif self.anim == "zoomout":
            sc = 1.25 - 0.25 * p
        paste(cv, self.sp, (x, y), self.anchor, a, sc)


class Wipe(Ov):
    """Reveal sprite left-to-right (typewriter-ish mask)."""

    def __init__(self, t0, t1, sprite, xy, anchor="lm", dur=0.45, fout=0.15):
        self.t0, self.t1, self.sp, self.xy, self.anchor, self.dur, self.fout = t0, t1, sprite, xy, anchor, dur, fout

    def draw(self, cv, t, ctx):
        p = ease((t - self.t0) / self.dur)
        a = fade_alpha(t, self.t0, self.t1, 0.01, self.fout)
        w, h = self.sp.size
        cw = max(1, int(w * p))
        sp = self.sp.crop((0, 0, cw, h))
        x, y = self.xy
        if self.anchor[0] == "m":
            x -= w / 2
        if self.anchor[1] == "m":
            y -= h / 2
        paste(cv, sp, (x, y), "lt", a)


class Line(Ov):
    """Animated straight line (underline/divider)."""

    def __init__(self, t0, t1, p0, p1, color, width=4, dur=0.35, fout=0.15):
        self.t0, self.t1, self.p0, self.p1, self.c, self.w, self.dur, self.fout = t0, t1, p0, p1, color, width, dur, fout

    def draw(self, cv, t, ctx):
        p = ease((t - self.t0) / self.dur)
        a = fade_alpha(t, self.t0, self.t1, 0.01, self.fout)
        x = self.p0[0] + (self.p1[0] - self.p0[0]) * p
        y = self.p0[1] + (self.p1[1] - self.p0[1]) * p
        d = ImageDraw.Draw(cv)
        col = self.c[:3] + (int(255 * a * (self.c[3] / 255 if len(self.c) > 3 else 1)),)
        d.line([self.p0, (x, y)], fill=col, width=self.w)


def resolve(ctx, t, target):
    """target: (x,y) fixed or ('layer', 'key', idx) tracked."""
    if isinstance(target[0], str):
        lay = ctx["layers"][target[0]]
        return lay.tracked(target[1], t)[target[2] if len(target) > 2 else 0]
    return target


def draw_arrowhead(d, tip, frm, col, size=18, width=4):
    ang = math.atan2(tip[1] - frm[1], tip[0] - frm[0])
    for s in (-1, 1):
        a2 = ang + math.pi + s * 0.5
        d.line([tip, (tip[0] + size * math.cos(a2), tip[1] + size * math.sin(a2))], fill=col, width=width)


class Pointer(Ov):
    """Thin leader line from a label to a (tracked) target, with an open arrowhead.
    elbow: if given, the line goes label -> elbow point (relative to target) -> target."""

    def __init__(self, t0, t1, target, label_sprite, label_xy, color=(255, 255, 255, 255),
                 width=4, label_anchor="mm", attach="auto", dur=0.3, arrow=True, follow=False,
                 label_off=None):
        self.t0, self.t1, self.target, self.sp, self.lxy = t0, t1, target, label_sprite, label_xy
        self.c, self.w, self.la, self.attach, self.dur, self.arrow = color, width, label_anchor, attach, dur, arrow
        self.label_off = label_off  # if set, label follows target with this offset

    def draw(self, cv, t, ctx):
        a = fade_alpha(t, self.t0, self.t1, 0.12, 0.18)
        if a <= 0:
            return
        tgt = resolve(ctx, t, self.target)
        lxy = self.lxy if self.label_off is None else (tgt[0] + self.label_off[0], tgt[1] + self.label_off[1])
        w, h = self.sp.size
        # label box in canvas coords
        lx, ly = lxy
        if self.la[0] == "m":
            lx -= w / 2
        elif self.la[0] == "r":
            lx -= w
        if self.la[1] == "m":
            ly -= h / 2
        elif self.la[1] == "b":
            ly -= h
        cxl, cyl = lx + w / 2, ly + h / 2
        # attach point on label edge closest to target
        if abs(tgt[1] - cyl) > h / 2 + 4 and abs(tgt[0] - cxl) < w / 2:
            start = (cxl, ly + h if tgt[1] > cyl else ly)
        else:
            start = (lx + w if tgt[0] > cxl else lx, cyl)
        p = ease((t - self.t0) / self.dur)
        # stop line a bit before target
        dx, dy = tgt[0] - start[0], tgt[1] - start[1]
        L = math.hypot(dx, dy) or 1
        end_full = (tgt[0] - dx / L * 8, tgt[1] - dy / L * 8)
        end = (start[0] + (end_full[0] - start[0]) * p, start[1] + (end_full[1] - start[1]) * p)
        layer = Image.new("RGBA", cv.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        # soft shadow line for contrast
        d.line([start, end], fill=(0, 0, 0, 90), width=self.w + 4)
        d.line([start, end], fill=self.c, width=self.w)
        if self.arrow and p > 0.85:
            draw_arrowhead(d, end, start, (0, 0, 0, 90), 20, self.w + 4)
            draw_arrowhead(d, end, start, self.c, 20, self.w)
        cv.alpha_composite(with_alpha(layer, a))
        pa = a * ease((t - self.t0 - self.dur * 0.4) / 0.2)
        paste(cv, self.sp, (lx, ly), "lt", pa)


class Box(Ov):
    """Outline box around a tracked region (two tracked corners or center+size)."""

    def __init__(self, t0, t1, tl, br, color=(255, 255, 255, 255), width=4, radius=16, style="rect", dur=0.35, pad=0):
        self.t0, self.t1, self.tl, self.br, self.c, self.w, self.r, self.style, self.dur = t0, t1, tl, br, color, width, radius, style, dur
        self.pad = pad

    def rect(self, ctx, t):
        a = resolve(ctx, t, self.tl)
        b = resolve(ctx, t, self.br)
        return (a[0] - self.pad, a[1] - self.pad, b[0] + self.pad, b[1] + self.pad)

    def draw(self, cv, t, ctx):
        a = fade_alpha(t, self.t0, self.t1, 0.1, 0.18)
        if a <= 0:
            return
        x0, y0, x1, y1 = self.rect(ctx, t)
        p = ease((t - self.t0) / self.dur)
        layer = Image.new("RGBA", cv.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        if self.style == "rect":
            # grow from centre
            cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
            sx = 0.85 + 0.15 * p
            r = [cx - (cx - x0) * sx, cy - (cy - y0) * sx, cx + (x1 - cx) * sx, cy + (y1 - cy) * sx]
            d.rounded_rectangle(r, radius=self.r, outline=(0, 0, 0, 80), width=self.w + 4)
            d.rounded_rectangle(r, radius=self.r, outline=self.c, width=self.w)
        else:  # corner brackets
            L = min(x1 - x0, y1 - y0) * 0.22 * (0.4 + 0.6 * p)
            for (cx, cy, sx, sy) in [(x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)]:
                for col, wd in [((0, 0, 0, 80), self.w + 4), (self.c, self.w)]:
                    d.line([(cx, cy + sy * L), (cx, cy), (cx + sx * L, cy)], fill=col, width=wd, joint="curve")
        cv.alpha_composite(with_alpha(layer, a))


class Magnifier(Ov):
    """Zoomed detail popup sampled from the composed footage."""

    def __init__(self, t0, t1, target, src_half, dest, zoom_label=None, color=(255, 255, 255, 255),
                 radius=26, connector=True, label_pos="below", shape="round"):
        self.t0, self.t1, self.target, self.sh, self.dest = t0, t1, target, src_half, dest
        self.label, self.c, self.r, self.conn, self.lp = zoom_label, color, radius, connector, label_pos

    def draw(self, cv, t, ctx):
        a = fade_alpha(t, self.t0, self.t1, 0.25, 0.18)
        if a <= 0:
            return
        p = ease((t - self.t0) / 0.3)
        tgt = resolve(ctx, t, self.target)
        frame = ctx["frame"]  # BGR numpy before overlays
        sw, shh = self.sh
        x0, y0 = int(tgt[0] - sw), int(tgt[1] - shh)
        x0 = min(max(x0, 0), W - 2 * sw)
        y0 = min(max(y0, 0), H - 2 * shh)
        crop = frame[y0:y0 + 2 * shh, x0:x0 + 2 * sw]
        dx, dy, dw, dh = self.dest
        sc = 0.7 + 0.3 * p
        dw2, dh2 = int(dw * sc), int(dh * sc)
        cx, cy = dx + dw / 2, dy + dh / 2
        zimg = cv2.resize(crop, (dw2, dh2), interpolation=cv2.INTER_CUBIC)
        zimg = cv2.cvtColor(zimg, cv2.COLOR_BGR2RGB)
        # light sharpen for crisp texture
        bl = cv2.GaussianBlur(zimg, (0, 0), 2)
        zimg = cv2.addWeighted(zimg, 1.35, bl, -0.35, 0)
        zi = Image.fromarray(zimg).convert("RGBA")
        mask = Image.new("L", (dw2, dh2), 0)
        ImageDraw.Draw(mask).rounded_rectangle([0, 0, dw2 - 1, dh2 - 1], radius=self.r, fill=255)
        zi.putalpha(mask)
        layer = Image.new("RGBA", cv.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        px, py = int(cx - dw2 / 2), int(cy - dh2 / 2)
        # source box + connector
        if self.conn:
            sb = [x0, y0, x0 + 2 * sw, y0 + 2 * shh]
            d.rounded_rectangle(sb, radius=10, outline=(0, 0, 0, 80), width=6)
            d.rounded_rectangle(sb, radius=10, outline=self.c, width=3)
            # connector from nearest source-box edge to popup edge
            scx, scy = (sb[0] + sb[2]) / 2, (sb[1] + sb[3]) / 2
            if abs(cy - scy) > abs(cx - scx):
                s_pt = (scx, sb[3] if cy > scy else sb[1])
                e_pt = (cx, py if cy > scy else py + dh2)
            else:
                s_pt = (sb[2] if cx > scx else sb[0], scy)
                e_pt = (px if cx > scx else px + dw2, cy)
            d.line([s_pt, e_pt], fill=(0, 0, 0, 80), width=6)
            d.line([s_pt, e_pt], fill=self.c, width=3)
        # shadow
        sh = Image.new("RGBA", cv.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle([px + 6, py + 12, px + dw2 + 6, py + dh2 + 12], radius=self.r, fill=(0, 0, 0, 110))
        sh = sh.filter(ImageFilter.GaussianBlur(14))
        layer = Image.alpha_composite(sh, layer)
        layer.alpha_composite(zi, (px, py))
        ImageDraw.Draw(layer).rounded_rectangle([px, py, px + dw2 - 1, py + dh2 - 1], radius=self.r, outline=self.c, width=4)
        cv.alpha_composite(with_alpha(layer, a))
        if self.label is not None:
            la = a * ease((t - self.t0 - 0.2) / 0.25)
            if self.lp == "below":
                paste(cv, self.label, (cx, py + dh2 + 22), "mt", la)
            elif self.lp == "inside":
                paste(cv, self.label, (cx, py + dh2 - 22), "mb", la)
            else:
                paste(cv, self.label, (cx, py - 22), "mb", la)


class DimArrow(Ov):
    """Double-headed dimension line between two (tracked) points."""

    def __init__(self, t0, t1, a, b, color=(255, 255, 255, 255), width=4, label=None, label_off=(0, -50), dur=0.4):
        self.t0, self.t1, self.a, self.b, self.c, self.w, self.label, self.lo, self.dur = t0, t1, a, b, color, width, label, label_off, dur

    def draw(self, cv, t, ctx):
        al = fade_alpha(t, self.t0, self.t1, 0.1, 0.18)
        if al <= 0:
            return
        pa, pb = resolve(ctx, t, self.a), resolve(ctx, t, self.b)
        p = ease((t - self.t0) / self.dur)
        m = ((pa[0] + pb[0]) / 2, (pa[1] + pb[1]) / 2)
        ea = (m[0] + (pa[0] - m[0]) * p, m[1] + (pa[1] - m[1]) * p)
        eb = (m[0] + (pb[0] - m[0]) * p, m[1] + (pb[1] - m[1]) * p)
        layer = Image.new("RGBA", cv.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        for col, wd in [((0, 0, 0, 90), self.w + 4), (self.c, self.w)]:
            d.line([ea, eb], fill=col, width=wd)
            draw_arrowhead(d, ea, eb, col, 22, wd)
            draw_arrowhead(d, eb, ea, col, 22, wd)
            # end ticks
            for e in (ea, eb):
                d.line([(e[0], e[1] - 22), (e[0], e[1] + 22)], fill=col, width=wd)
        cv.alpha_composite(with_alpha(layer, al))
        if self.label is not None:
            paste(cv, self.label, (m[0] + self.lo[0], m[1] + self.lo[1]), "mm", al * ease((t - self.t0 - 0.2) / 0.2))


class Custom(Ov):
    def __init__(self, t0, t1, fn):
        self.t0, self.t1, self.fn = t0, t1, fn

    def draw(self, cv, t, ctx):
        self.fn(cv, t, ctx)


def star_poly(cx, cy, r, ri=None):
    ri = ri or r * 0.45
    pts = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else ri
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    return pts


def bag_icon(size, color=(255, 205, 0, 255), stroke=None):
    """Simple shopping-bag glyph (yellow basket hint)."""
    s = size
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([s * 0.12, s * 0.32, s * 0.88, s * 0.95], radius=int(s * 0.1), fill=color)
    d.arc([s * 0.3, s * 0.08, s * 0.7, s * 0.52], 180, 360, fill=color, width=max(3, int(s * 0.08)))
    return img


def chevron_down(size, color, width=5):
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.line([(size * 0.15, size * 0.3), (size * 0.5, size * 0.68), (size * 0.85, size * 0.3)], fill=color, width=width, joint="curve")
    return img


def arrow_down(length, color, width=5, head=20):
    img = Image.new("RGBA", (head * 2 + 10, length + 10), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    cx = img.size[0] / 2
    for col, wd in [((0, 0, 0, 90), width + 4), (color, width)]:
        d.line([(cx, 4), (cx, length)], fill=col, width=wd)
        d.line([(cx - head, length - head), (cx, length), (cx + head, length - head)], fill=col, width=wd, joint="curve")
    return img


# ----------------------------------------------------------------- render
def render_video(name, layers, fills, overlays, out_path, transitions_fx=None, vignette=0.0, preview_times=None):
    """layers: list of ClipLayer (drawn in order). fills: list of (Fill, z) where z=-1 below
    clips, +1 above. overlays: list of Ov."""
    ctx = {"layers": {l.name: l for l in layers}}
    # overlap transitions need the outgoing layer alive while the new one comes in
    for i, lay in enumerate(layers):
        if lay.tin and lay.tin[0] in ("fade", "push", "pushup", "zoom"):
            for prev in layers[:i]:
                if abs(prev.t1 - lay.t0) < 1e-3:
                    prev.t1 = lay.t0 + lay.tin[1]
    vig = None
    if vignette:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
        vig = (1 - vignette * np.clip(r - 0.55, 0, 1) ** 1.5)[..., None].astype(np.float32)

    def compose(t):
        canvas = np.zeros((H, W, 3), np.uint8)
        for f, z in fills:
            if z < 0 and f.t0 <= t < f.t1:
                f.apply(canvas, t)
        for lay in layers:
            if not (lay.t0 <= t < lay.t1):
                continue
            rx, ry, rw, rh = lay.rect
            full = (rw, rh) == (W, H)
            tin = lay.tin
            lt = t - lay.t0
            if tin and lt < tin[1]:
                kind, d = tin
                p = lt / d
                if kind == "fade":
                    img = lay.render(t)
                    a = ease_io(p)
                    canvas[ry:ry + rh, rx:rx + rw] = (canvas[ry:ry + rh, rx:rx + rw].astype(np.float32) * (1 - a) + img[ry:ry + rh, rx:rx + rw].astype(np.float32) * a).astype(np.uint8)
                elif kind in ("push", "pushup"):
                    img = lay.render(t)
                    e = ease_io(p)
                    if kind == "push":
                        # new frame enters from the right, old slides out to the left
                        sh = int(W * (1 - e))
                        newc = np.empty_like(canvas)
                        if sh > 0:
                            newc[:, :sh] = canvas[:, W - sh:]
                        newc[:, sh:] = img[:, :W - sh]
                        canvas = newc
                        k = int(30 * math.sin(math.pi * e)) * 2 + 1
                        if k > 3:
                            canvas = cv2.blur(canvas, (k, 1))
                    else:
                        sh = int(H * (1 - e))
                        newc = np.empty_like(canvas)
                        if sh > 0:
                            newc[:sh] = canvas[H - sh:]
                        newc[sh:] = img[:H - sh]
                        canvas = newc
                        k = int(30 * math.sin(math.pi * e)) * 2 + 1
                        if k > 3:
                            canvas = cv2.blur(canvas, (1, k))
                elif kind == "zoom":
                    # punch-in: new layer starts zoomed and settles, with radial-ish blur
                    e = ease(p)
                    img = lay.render(t, extra_zoom=1.25 - 0.25 * e)
                    k = int(18 * (1 - e)) * 2 + 1
                    if k > 3:
                        img = cv2.GaussianBlur(img, (k, k), 0)
                    a = min(1.0, p * 2.5)
                    canvas[:] = (canvas.astype(np.float32) * (1 - a) + img.astype(np.float32) * a).astype(np.uint8)
                elif kind == "flash":
                    img = lay.render(t)
                    canvas[ry:ry + rh, rx:rx + rw] = img[ry:ry + rh, rx:rx + rw]
                    a = (1 - p) ** 2 * 0.85
                    canvas[:] = (canvas.astype(np.float32) * (1 - a) + 255 * a).astype(np.uint8)
                else:
                    img = lay.render(t)
                    canvas[ry:ry + rh, rx:rx + rw] = img[ry:ry + rh, rx:rx + rw]
            else:
                img = lay.render(t)
                canvas[ry:ry + rh, rx:rx + rw] = img[ry:ry + rh, rx:rx + rw]
        for f, z in fills:
            if z > 0 and f.t0 <= t < f.t1:
                f.apply(canvas, t)
        if vig is not None:
            canvas = (canvas.astype(np.float32) * vig).astype(np.uint8)
        return canvas

    def frame(i):
        t = i / FPS
        canvas = compose(t)
        ctx["frame"] = canvas
        rgb = Image.fromarray(cv2.cvtColor(canvas, cv2.COLOR_BGR2RGB)).convert("RGBA")
        for ov in overlays:
            if ov.active(t):
                ov.draw(rgb, t, ctx)
        return rgb.convert("RGB")

    if preview_times is not None:
        return [frame(int(round(tt * FPS))) for tt in preview_times]

    proc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                             "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "17",
                             "-pix_fmt", "yuv420p", "-r", str(FPS), out_path], stdin=subprocess.PIPE)
    for i in range(NF):
        proc.stdin.write(frame(i).tobytes())
    proc.stdin.close()
    proc.wait()
