"""Render engine for the 20s vertical TikTok affiliate videos.

Base footage: shots with zoom/pan (Ken Burns), transitions, colour grade.
Overlays: Skia (antialiased) text, tracked pointers, bracket frames,
magnifier popups, size-chart panel and CTA.  Pointer targets are given in
SOURCE-clip pixel coordinates keyed by SOURCE time, then mapped through the
active shot's transform every frame, so pointers follow zooms and camera moves.
"""
import math, subprocess, json, os
import numpy as np
from PIL import Image
import skia

W, H, FPS = 1080, 1920, 30
FONT_DIR = "/usr/share/fonts/opentype/inter/"
_tf = {}


def tf(name):
    if name not in _tf:
        _tf[name] = skia.Typeface.MakeFromFile(FONT_DIR + name + ".otf")
    return _tf[name]


def font(name, size):
    f = skia.Font(tf(name), size)
    f.setEdging(skia.Font.Edging.kAntiAlias)
    f.setSubpixel(True)
    return f


# ---------------------------------------------------------------- easing
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ease_out(x):
    x = clamp(x); return 1 - (1 - x) ** 3


def ease_in_out(x):
    x = clamp(x); return 4 * x ** 3 if x < .5 else 1 - (-2 * x + 2) ** 3 / 2


def ease_back(x, s=1.4):
    x = clamp(x); return 1 + (s + 1) * (x - 1) ** 3 + s * (x - 1) ** 2


def lerp(a, b, t):
    return a + (b - a) * t


def interp_kf(kf, t):
    """kf: list of (time, value-tuple). linear interpolation, clamped."""
    if t <= kf[0][0]:
        return kf[0][1]
    for (t0, v0), (t1, v1) in zip(kf, kf[1:]):
        if t <= t1:
            u = (t - t0) / (t1 - t0) if t1 > t0 else 1
            return tuple(lerp(a, b, u) for a, b in zip(v0, v1))
    return kf[-1][1]


def env(t, t0, t1, fin=0.25, fout=0.2):
    """0..1 visibility envelope with fade in/out."""
    if t < t0 or t > t1:
        return 0.0
    a = clamp((t - t0) / fin) if fin > 0 else 1
    b = clamp((t1 - t) / fout) if fout > 0 else 1
    return min(a, b)


# ---------------------------------------------------------------- clips
CLIPS = {}


def register_clips(clip_dir):
    for f in sorted(os.listdir(clip_dir)):
        if f.endswith(".mp4"):
            p = os.path.join(clip_dir, f)
            o = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                         "stream=width,height:format=duration", "-of", "json", p])
            j = json.loads(o)
            CLIPS[f[:-4]] = dict(path=p, w=j["streams"][0]["width"], h=j["streams"][0]["height"],
                                 dur=float(j["format"]["duration"]))


class Reader:
    """Sequential frame reader for a shot (src_in, speed) at 30fps."""

    def __init__(self, clip, src_in, speed, nframes):
        c = CLIPS[clip]
        self.w, self.h = c["w"], c["h"]
        self.n = nframes
        cmd = ["ffmpeg", "-v", "error", "-ss", f"{src_in:.3f}", "-i", c["path"], "-vf",
               f"setpts=(PTS-STARTPTS)/{speed},fps={FPS}", "-frames:v", str(nframes),
               "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
        self.p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        self.i = -1
        self.last = None

    def get(self, k):
        while self.i < k:
            buf = self.p.stdout.read(self.w * self.h * 3)
            self.i += 1
            if len(buf) == self.w * self.h * 3:
                self.last = np.frombuffer(buf, np.uint8).reshape(self.h, self.w, 3)
        return self.last

    def close(self):
        try:
            self.p.stdout.close(); self.p.kill(); self.p.wait()
        except Exception:
            pass


class Shot:
    def __init__(self, clip, src_in, start, dur, speed=1.0, z=(1.0, 1.0), c=None, c1=None,
                 frame=(0, 0, W, H), radius=0, tin="cut", tin_dur=0.0, ease=ease_in_out, shake=0.0):
        self.clip, self.src_in, self.start, self.dur, self.speed = clip, src_in, start, dur, speed
        self.z = z
        cw, ch = CLIPS[clip]["w"], CLIPS[clip]["h"]
        self.c0 = c or (cw / 2, ch / 2)
        self.c1 = c1 or self.c0
        self.frame, self.radius = frame, radius
        self.tin, self.tin_dur = tin, tin_dur
        self.ease = ease
        self.shake = shake
        self.reader = None

    @property
    def end(self):
        return self.start + self.dur

    def src_time(self, t):
        return self.src_in + (t - self.start) * self.speed

    def params(self, t):
        u = self.ease(clamp((t - self.start) / self.dur))
        z = lerp(self.z[0], self.z[1], u)
        cx, cy = lerp(self.c0[0], self.c1[0], u), lerp(self.c0[1], self.c1[1], u)
        fx, fy, fw, fh = self.frame
        sw, sh = CLIPS[self.clip]["w"], CLIPS[self.clip]["h"]
        s = max(fw / sw, fh / sh) * z
        vw, vh = fw / s, fh / s
        x0 = clamp(cx - vw / 2, 0, sw - vw)
        y0 = clamp(cy - vh / 2, 0, sh - vh)
        return s, x0, y0, vw, vh

    def map(self, t, p):
        s, x0, y0, _, _ = self.params(t)
        return (self.frame[0] + (p[0] - x0) * s, self.frame[1] + (p[1] - y0) * s)

    def scale(self, t):
        return self.params(t)[0]

    def render(self, t, k):
        if self.reader is None:
            n = int(math.ceil((self.dur + 0.6) * FPS)) + 2
            self.reader = Reader(self.clip, self.src_in, self.speed, n)
        src = self.reader.get(k)
        s, x0, y0, vw, vh = self.params(t)
        fw, fh = self.frame[2], self.frame[3]
        img = Image.fromarray(src).resize((int(fw), int(fh)), Image.BICUBIC,
                                          box=(x0, y0, x0 + vw, y0 + vh))
        return np.asarray(img), src


# ---------------------------------------------------------------- drawing helpers
def paint(color, alpha=1.0, stroke=0, aa=True, shadow=None, blur=0):
    r, g, b, a = color if len(color) == 4 else (*color, 255)
    p = skia.Paint(AntiAlias=aa, Color=skia.Color(r, g, b, int(a * clamp(alpha))))
    if stroke:
        p.setStyle(skia.Paint.kStroke_Style)
        p.setStrokeWidth(stroke)
        p.setStrokeCap(skia.Paint.kRound_Cap)
        p.setStrokeJoin(skia.Paint.kRound_Join)
    if shadow:
        dx, dy, sg, sa = shadow
        p.setImageFilter(skia.ImageFilters.DropShadow(dx, dy, sg, sg, skia.Color(0, 0, 0, int(sa * clamp(alpha)))))
    if blur:
        p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    return p


def text_w(f, s):
    return f.measureText(s)


def draw_text(cv, s, x, y, f, color, alpha=1.0, shadow=(0, 3, 8, 150), align="left", tracking=0):
    if alpha <= 0:
        return 0
    if tracking:
        widths = f.getWidths(f.textToGlyphs(s))
        total = sum(widths) + tracking * (len(s) - 1)
        if align == "center":
            x -= total / 2
        elif align == "right":
            x -= total
        p = paint(color, alpha, shadow=shadow)
        for ch, wdt in zip(s, widths):
            cv.drawString(ch, x, y, f, p)
            x += wdt + tracking
        return total
    w = text_w(f, s)
    if align == "center":
        x -= w / 2
    elif align == "right":
        x -= w
    cv.drawString(s, x, y, f, paint(color, alpha, shadow=shadow))
    return w


def rrect(cv, x, y, w, h, r, color, alpha=1.0, stroke=0, shadow=None):
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, h), r, r), paint(color, alpha, stroke, shadow=shadow))


BUF = {"a": None}
_masks = {}


def _rmask(w, h, r):
    key = (w, h, int(r))
    if key not in _masks:
        from PIL import ImageDraw
        m = Image.new("L", (w * 2, h * 2), 0)
        ImageDraw.Draw(m).rounded_rectangle((0, 0, w * 2 - 1, h * 2 - 1), int(r * 2), fill=255)
        _masks[key] = (np.asarray(m.resize((w, h), Image.LANCZOS)).astype(np.float32) / 255)[..., None]
    return _masks[key]


def glass(cv, x, y, w, h, r, tint, tint_alpha, blur=22, border=None, border_alpha=0.35):
    """frosted panel: real backdrop blur done in numpy on the frame buffer, then tint + hairline border."""
    from PIL import ImageFilter
    buf = BUF["a"]
    m = cv.getTotalMatrix()
    tx, ty = m.getTranslateX(), m.getTranslateY()
    X, Y, Wd, Hd = int(x + tx), int(y + ty), int(w), int(h)
    x0, y0, x1, y1 = max(0, X), max(0, Y), min(W, X + Wd), min(H, Y + Hd)
    if buf is not None and x1 - x0 > 4 and y1 - y0 > 4 and tint_alpha > 0.01 and m.isTranslate():
        reg = buf[y0:y1, x0:x1, :3]
        bl = np.asarray(Image.fromarray(np.ascontiguousarray(reg)).filter(ImageFilter.GaussianBlur(blur / 2)))
        mask = _rmask(Wd, Hd, r)[y0 - Y:y1 - Y, x0 - X:x1 - X]
        k = mask * clamp(tint_alpha / 0.5)
        buf[y0:y1, x0:x1, :3] = (reg * (1 - k) + bl * k).astype(np.uint8)
    rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, h), r, r)
    cv.drawRRect(rr, paint(tint, tint_alpha))
    if border:
        cv.drawRRect(rr, paint(border, border_alpha, stroke=2))


def chevron(cv, tip, direction, size, color, alpha, width=4, shadow=(0, 2, 4, 140)):
    """open arrowhead (no circle) with tip at `tip` pointing along `direction` (unit vec)."""
    dx, dy = direction
    px, py = -dy, dx
    a = (tip[0] - dx * size + px * size * 0.62, tip[1] - dy * size + py * size * 0.62)
    b = (tip[0] - dx * size - px * size * 0.62, tip[1] - dy * size - py * size * 0.62)
    path = skia.Path()
    path.moveTo(*a); path.lineTo(*tip); path.lineTo(*b)
    cv.drawPath(path, paint(color, alpha, stroke=width, shadow=shadow))


# ---------------------------------------------------------------- overlay elements
class Ctx:
    """per-frame context handed to elements"""

    def __init__(self, t, shot, src, base):
        self.t, self.shot, self.src, self.base = t, shot, src, base

    def target(self, kf):
        """kf: list of (src_time, (x, y[, r])) in source px -> output coords (+ radius)."""
        st = self.shot.src_time(self.t)
        v = interp_kf(kf, st)
        x, y = self.shot.map(self.t, v[:2])
        r = v[2] * self.shot.scale(self.t) if len(v) > 2 else 0
        return x, y, r


class Pointer:
    """label + thin line + open arrowhead to a tracked target."""

    def __init__(self, t0, t1, kf, label, label_xy, color=(255, 255, 255), accent=(255, 205, 40),
                 font_name="Inter-Bold", size=46, box=None, gap=16, line=4, align="left"):
        self.t0, self.t1, self.kf, self.label, self.lxy = t0, t1, kf, label, label_xy
        self.color, self.accent, self.font = color, accent, font(font_name, size)
        self.box, self.gap, self.line, self.align, self.size = box, gap, line, align, size

    def draw(self, cv, cx):
        t = cx.t
        a = env(t, self.t0, self.t1, 0.18, 0.2)
        if a <= 0:
            return
        tx, ty, _ = cx.target(self.kf)
        grow = ease_out((t - self.t0) / 0.35)
        f = self.font
        tw = text_w(f, self.label)
        lx, ly = self.lxy
        if self.align == "right":
            lx -= tw
        pad = 18
        bx, by, bw, bh = lx - pad, ly - self.size * 0.95 - pad * 0.6, tw + 2 * pad, self.size * 1.25 + pad * 1.2
        slide = (1 - ease_out((t - self.t0) / 0.3)) * 18
        if self.box == "dark":
            glass(cv, bx, by + slide, bw, bh, bh / 2, (12, 12, 14), 0.55 * a, blur=16, border=(255, 255, 255), border_alpha=0.25 * a)
        elif self.box == "light":
            glass(cv, bx, by + slide, bw, bh, bh / 2, (255, 255, 255), 0.82 * a, blur=16)
        tcol = (20, 20, 22) if self.box == "light" else self.color
        draw_text(cv, self.label, lx, ly + slide, f, tcol, a, shadow=None if self.box == "light" else (0, 2, 8, 170))
        # anchor = box edge nearest target
        cxm, cym = bx + bw / 2, by + bh / 2
        ax = min(max(tx, bx + bh / 2), bx + bw - bh / 2)
        ay = by + bh if ty > cym else by
        if abs(ty - cym) < bh:  # target level with label -> come out of side
            ax = bx + bw if tx > cxm else bx
            ay = cym
        dx, dy = tx - ax, ty - ay
        L = math.hypot(dx, dy) or 1
        ux, uy = dx / L, dy / L
        end = L - self.gap
        if end <= 10:
            return
        ex, ey = ax + ux * end * grow, ay + uy * end * grow
        sx, sy = ax + ux * 6, ay + uy * 6
        cv.drawLine(sx, sy, ex, ey, paint(self.color, a, stroke=self.line, shadow=(0, 2, 5, 150)))
        if grow > 0.6:
            chevron(cv, (ex, ey), (ux, uy), 20, self.color, a * clamp((grow - 0.6) / 0.4), width=self.line)
        # subtle target ring pulse is NOT used (no circles at pointer ends) -> accent tick instead
        if grow >= 1:
            pulse = clamp((t - self.t0 - 0.35) / 0.5)
            if pulse < 1:
                rr = 26 + 30 * ease_out(pulse)
                cv.drawRoundRect(skia.Rect.MakeXYWH(tx - rr, ty - rr, 2 * rr, 2 * rr), rr * 0.35, rr * 0.35,
                                 paint(self.accent, a * (1 - pulse) * 0.8, stroke=3))


class Brackets:
    """premium corner-bracket frame around a tracked circular target (x, y, r)."""

    def __init__(self, t0, t1, kf, color=(255, 255, 255), pad=1.25, arm=0.42, width=4, label=None,
                 label_font="Inter-SemiBold", label_size=34, label_color=(255, 255, 255)):
        self.t0, self.t1, self.kf, self.color, self.pad, self.arm, self.w = t0, t1, kf, color, pad, arm, width
        self.label, self.lf, self.lc = label, font(label_font, label_size), label_color

    def draw(self, cv, cx):
        a = env(cx.t, self.t0, self.t1, 0.2, 0.2)
        if a <= 0:
            return
        x, y, r = cx.target(self.kf)
        k = ease_back((cx.t - self.t0) / 0.4, 1.2)
        R = r * self.pad * lerp(1.35, 1.0, k)
        arm = R * self.arm
        p = paint(self.color, a, stroke=self.w, shadow=(0, 2, 6, 150))
        for sx in (-1, 1):
            for sy in (-1, 1):
                cxp, cyp = x + sx * R, y + sy * R
                path = skia.Path()
                path.moveTo(cxp, cyp - sy * arm); path.lineTo(cxp, cyp); path.lineTo(cxp - sx * arm, cyp)
                cv.drawPath(path, p)
        if self.label:
            draw_text(cv, self.label, x, y + R + 52, self.lf, self.lc, a, align="center", tracking=3)


class Magnifier:
    """magnified detail popup (circle or rounded square) fed from the SOURCE frame + connector line."""

    def __init__(self, t0, t1, kf, pos, radius=170, mag=2.2, shape="circle", color=(255, 255, 255), label=None,
                 label_size=40, label_font="Inter-Bold", label_side="below"):
        self.t0, self.t1, self.kf, self.pos, self.R, self.mag, self.shape = t0, t1, kf, pos, radius, mag, shape
        self.color, self.label, self.lf, self.ls, self.side = color, label, font(label_font, label_size), label_size, label_side

    def draw(self, cv, cx):
        a = env(cx.t, self.t0, self.t1, 0.25, 0.2)
        if a <= 0:
            return
        st = cx.shot.src_time(cx.t)
        sxy = interp_kf(self.kf, st)
        tx, ty = cx.shot.map(cx.t, sxy[:2])
        k = ease_back((cx.t - self.t0) / 0.45, 1.3)
        R = self.R * max(0.05, k)
        px, py = self.pos
        # source crop
        scale = cx.shot.scale(cx.t) * self.mag
        half = self.R / scale
        src = cx.src
        x0, y0 = int(max(0, sxy[0] - half)), int(max(0, sxy[1] - half))
        x1, y1 = int(min(src.shape[1], sxy[0] + half)), int(min(src.shape[0], sxy[1] + half))
        crop = Image.fromarray(np.ascontiguousarray(src[y0:y1, x0:x1])).resize((int(2 * self.R), int(2 * self.R)), Image.LANCZOS)
        rgba = np.dstack([np.asarray(crop), np.full((crop.size[1], crop.size[0]), 255, np.uint8)])
        img = skia.Image.fromarray(np.ascontiguousarray(rgba), colorType=skia.kRGBA_8888_ColorType)
        # connector
        dx, dy = px - tx, py - ty
        L = math.hypot(dx, dy) or 1
        ux, uy = dx / L, dy / L
        grow = ease_out((cx.t - self.t0) / 0.3)
        cv.drawLine(tx + ux * 14, ty + uy * 14, lerp(tx + ux * 14, px - ux * R, grow), lerp(ty + uy * 14, py - uy * R, grow),
                    paint(self.color, a * 0.9, stroke=3, shadow=(0, 2, 5, 140)))
        # small source-area bracket
        rr = 34
        cv.drawRoundRect(skia.Rect.MakeXYWH(tx - rr, ty - rr, 2 * rr, 2 * rr), 10, 10, paint(self.color, a * 0.9, stroke=3, shadow=(0, 2, 5, 140)))
        cv.save()
        if self.shape == "circle":
            path = skia.Path(); path.addCircle(px, py, R)
        else:
            path = skia.Path(); path.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(px - R, py - R, 2 * R, 2 * R), 36, 36))
        cv.drawPath(path, paint((0, 0, 0), a * 0.5, blur=18))
        cv.clipPath(path, skia.ClipOp.kIntersect, True)
        pp = skia.Paint(AntiAlias=True); pp.setAlphaf(a)
        cv.drawImageRect(img, skia.Rect.MakeXYWH(px - R, py - R, 2 * R, 2 * R), skia.SamplingOptions(skia.FilterMode.kLinear), pp)
        cv.restore()
        cv.drawPath(path, paint(self.color, a, stroke=4))
        if self.label:
            ly = py + R + self.ls + 22 if self.side == "below" else py - R - 26
            draw_text(cv, self.label, px, ly, self.lf, self.color, a * clamp((cx.t - self.t0 - 0.15) / 0.25), align="center", shadow=(0, 3, 10, 190))


class Text:
    """generic animated text line. anim: fade | up | pop | wipe | type"""

    def __init__(self, t0, t1, s, xy, font_name, size, color=(255, 255, 255), align="center", anim="up",
                 shadow=(0, 4, 12, 170), hl=None, hl_color=(255, 205, 40), tracking=0, fin=0.28, fout=0.2,
                 bg=None, bg_alpha=0.9, bg_pad=(26, 16), underline=None, italic_skew=0):
        self.t0, self.t1, self.s, self.xy, self.f = t0, t1, s, xy, font(font_name, size)
        self.size, self.color, self.align, self.anim, self.shadow = size, color, align, anim, shadow
        self.hl, self.hlc, self.tracking, self.fin, self.fout = hl, hl_color, tracking, fin, fout
        self.bg, self.bga, self.bgp, self.underline = bg, bg_alpha, bg_pad, underline

    def width(self):
        return text_w(self.f, self.s) + (self.tracking * (len(self.s) - 1) if self.tracking else 0)

    def draw(self, cv, cx):
        t = cx.t
        a = env(t, self.t0, self.t1, self.fin, self.fout)
        if a <= 0:
            return
        x, y = self.xy
        u = (t - self.t0) / max(self.fin, 0.01)
        w = self.width()
        left = x - w / 2 if self.align == "center" else (x - w if self.align == "right" else x)
        cv.save()
        if self.anim == "up":
            cv.translate(0, (1 - ease_out(u)) * 40)
        elif self.anim == "pop":
            k = ease_back(u, 1.8)
            cv.translate(left + w / 2, y - self.size * 0.35); cv.scale(lerp(0.6, 1, k), lerp(0.6, 1, k)); cv.translate(-(left + w / 2), -(y - self.size * 0.35))
        elif self.anim == "left":
            cv.translate(-(1 - ease_out(u)) * 60, 0)
        elif self.anim == "wipe":
            cv.clipRect(skia.Rect.MakeXYWH(left - 40, y - self.size * 1.4, (w + 80) * ease_out(u), self.size * 2.2))
        if self.bg:
            bx, by = left - self.bgp[0], y - self.size * 0.82 - self.bgp[1]
            rrect(cv, bx, by, w + 2 * self.bgp[0], self.size * 1.05 + 2 * self.bgp[1], 14, self.bg, a * self.bga,
                  shadow=(0, 6, 18, 90))
        if self.hl:
            # draw word-by-word with highlight colour for words in self.hl
            xx = left
            sp = text_w(self.f, " ")
            for i, word in enumerate(self.s.split(" ")):
                col = self.hlc if word.strip("!?,.").upper() in self.hl else self.color
                ww = draw_text(cv, word, xx, y, self.f, col, a, shadow=self.shadow, tracking=self.tracking)
                xx += ww + sp + self.tracking
        else:
            draw_text(cv, self.s, left, y, self.f, self.color, a, shadow=self.shadow, tracking=self.tracking)
        if self.underline:
            col, thick, delay = self.underline
            uu = ease_out((t - self.t0 - delay) / 0.4)
            if uu > 0:
                rrect(cv, left, y + self.size * 0.22, w * uu, thick, thick / 2, col, a)
        cv.restore()


class Custom:
    def __init__(self, fn):
        self.fn = fn

    def draw(self, cv, cx):
        self.fn(cv, cx)


# ---------------------------------------------------------------- size chart (real data from seller chart)
SIZES = [("M", "45–55"), ("L", "55–60"), ("XL", "60–70"), ("2XL", "70–75"), ("3XL", "75–85"), ("4XL", "85–95"),
         ("5XL", "95–110")]


# ---------------------------------------------------------------- grade
def make_grade(kind):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt(((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H / 2) / (H * 0.75)) ** 2)
    vig = np.clip(1 - 0.35 * np.clip(d - 0.35, 0, 1) ** 1.6, 0, 1)[..., None]
    if kind == "clean":
        lut = np.clip((np.arange(256) * 1.03 + 6), 0, 255)
        lut = np.stack([lut * 1.01, lut, lut * 0.985], 1)
        vig = vig * 0 + 1
    elif kind == "sport":
        x = np.arange(256) / 255.0
        c = np.clip(0.5 + (x - 0.5) * 1.12, 0, 1) * 255
        lut = np.stack([c * 1.0, c * 1.0, c * 1.03], 1)
    elif kind == "warm":
        x = np.arange(256) / 255.0
        c = np.clip(0.5 + (x - 0.5) * 1.05, 0, 1) * 255
        lut = np.stack([c * 1.04 + 4, c * 1.0 + 2, c * 0.93], 1)
    else:
        x = np.arange(256) / 255.0
        c = np.clip(0.5 + (x - 0.5) * 1.08, 0, 1) * 255
        lut = np.stack([c * 1.02, c, c * 0.97], 1)
    lut = np.clip(lut, 0, 255).astype(np.uint8)
    return lut, vig.astype(np.float32)


def apply_grade(img, grade):
    lut, vig = grade
    out = np.empty_like(img)
    for ch in range(3):
        out[..., ch] = lut[img[..., ch], ch]
    if vig.min() < 0.999:
        out = (out.astype(np.float32) * vig).astype(np.uint8)
    return out


# ---------------------------------------------------------------- main render
def hblur(img, amount):
    if amount < 1:
        return img
    k = int(amount)
    acc = img.astype(np.uint16)
    n = 1
    for s in range(2, k + 1, max(1, k // 6)):
        acc += np.roll(img, s, axis=1); acc += np.roll(img, -s, axis=1); n += 2
    return (acc // n).astype(np.uint8)


def compose_base(shots, t, f, bg_color, cache):
    """returns base RGB frame, active shot, its source frame."""
    active = [s for s in shots if s.start - 1e-6 <= t < s.end + (shots[shots.index(s) + 1].tin_dur if shots.index(s) + 1 < len(shots) else 0)]
    cur = None
    for s in shots:
        if s.start - 1e-6 <= t:
            cur = s
    canvas = np.empty((H, W, 3), np.uint8); canvas[:] = bg_color
    k_cur = f - int(round(cur.start * FPS))
    img, src = cur.render(t, k_cur)
    i = shots.index(cur)
    prev = shots[i - 1] if i > 0 else None
    td = cur.tin_dur
    u = (t - cur.start) / td if td > 0 else 1
    fx, fy, fw, fh = [int(v) for v in cur.frame]

    def place(dst, im, frame, dx=0):
        x, y, w, h = [int(v) for v in frame]
        x += int(dx)
        xs0, xs1 = max(0, -x), min(w, W - x)
        if xs1 > xs0:
            dst[y:y + h, x + xs0:x + xs1] = im[:, xs0:xs1]

    if prev is not None and u < 1 and cur.tin in ("fade", "zoom", "whip", "slideup"):
        kp = f - int(round(prev.start * FPS))
        pimg, _ = prev.render(min(t, prev.end + td), kp)
        e = ease_in_out(u)
        if cur.tin == "fade":
            place(canvas, pimg, prev.frame)
            tmp = canvas.copy(); place(tmp, img, cur.frame)
            canvas = (canvas.astype(np.float32) * (1 - e) + tmp.astype(np.float32) * e).astype(np.uint8)
        elif cur.tin == "zoom":
            # outgoing punches in, incoming settles from 1.18 -> 1 with crossfade
            zo = 1 + 0.25 * e
            pim = Image.fromarray(pimg); pw, ph = pim.size
            pim = np.asarray(pim.resize((pw, ph), Image.BILINEAR, box=(pw * (1 - 1 / zo) / 2, ph * (1 - 1 / zo) / 2, pw * (1 + 1 / zo) / 2, ph * (1 + 1 / zo) / 2)))
            zi = 1.18 - 0.18 * e
            cim = Image.fromarray(img); cw, chh = cim.size
            cim = np.asarray(cim.resize((cw, chh), Image.BILINEAR, box=(cw * (1 - 1 / zi) / 2, chh * (1 - 1 / zi) / 2, cw * (1 + 1 / zi) / 2, chh * (1 + 1 / zi) / 2)))
            a = clamp(u * 1.6)
            place(canvas, pim, prev.frame)
            tmp = canvas.copy(); place(tmp, cim, cur.frame)
            canvas = (canvas.astype(np.float32) * (1 - a) + tmp.astype(np.float32) * a).astype(np.uint8)
        elif cur.tin == "whip":
            off = e * W
            bl = 60 * math.sin(math.pi * u)
            place(canvas, hblur(pimg, bl), prev.frame, -off)
            place(canvas, hblur(img, bl), cur.frame, W - off)
        elif cur.tin == "slideup":
            off = int(e * fh)
            place(canvas, pimg, prev.frame)
            x, y, w, h = [int(v) for v in cur.frame]
            yy = y + fh - off
            vis = min(h, H - yy)
            if vis > 0:
                canvas[yy:yy + vis, x:x + w] = img[:vis]
    else:
        place(canvas, img, cur.frame)
    if cur.shake:
        k = clamp(1 - (t - cur.start) / 0.35)
        if k > 0:
            dx = int(cur.shake * k * math.sin(t * 90)); dy = int(cur.shake * k * math.cos(t * 70))
            canvas = np.roll(np.roll(canvas, dx, 1), dy, 0)
    if cur.tin == "flash" and u < 1:
        fl = (1 - u) ** 2
        canvas = (canvas.astype(np.float32) * (1 - fl) + 255 * fl).astype(np.uint8)
    # release finished readers
    for s in shots:
        if s.reader is not None and t > s.end + 1.0:
            s.reader.close(); s.reader = None
    return canvas, cur, src


def render(name, shots, elements, out_path, grade="neutral", bg_color=(0, 0, 0), under=None, frames=None,
           still_dir=None, audio=None):
    """under: list of callables drawn BEFORE footage-level elements (e.g. backgrounds for windowed shots)."""
    g = make_grade(grade)
    total = int(20 * FPS)
    rng = frames if frames is not None else range(total)
    enc = None
    if frames is None:
        cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"]
        if audio:
            cmd += ["-i", audio]
        cmd += ["-map", "0:v"] + (["-map", "1:a", "-c:a", "aac", "-b:a", "192k", "-ar", "48000"] if audio else [])
        cmd += ["-c:v", "libx264", "-preset", "slow", "-crf", "17", "-profile:v", "high", "-pix_fmt", "yuv420p",
                "-r", str(FPS), "-g", "60", "-movflags", "+faststart", "-t", "20", out_path]
        enc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    buf = np.zeros((H, W, 4), np.uint8)
    surf = skia.Surface(buf)
    BUF["a"] = buf
    for f in rng:
        t = f / FPS
        base, cur, src = compose_base(shots, t, f, bg_color, None)
        base = apply_grade(base, g)
        buf[..., :3] = base; buf[..., 3] = 255
        cx = Ctx(t, cur, src, base)
        with surf as cv:
            for e in elements:
                if hasattr(e, "t0") and not (e.t0 - 0.05 <= t <= e.t1 + 0.05):
                    continue
                e.draw(cv, cx)
        if enc:
            enc.stdin.write(buf.tobytes())
        if still_dir is not None:
            Image.fromarray(buf[..., :3].copy()).save(os.path.join(still_dir, f"{name}_{f:03d}.jpg"), quality=88)
    for s in shots:
        if s.reader:
            s.reader.close(); s.reader = None
    if enc:
        enc.stdin.close(); enc.wait()
