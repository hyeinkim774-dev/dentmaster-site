"""Cut-out puppet compositor, camera, post-processing and subtitles."""
import math
import os
from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1080, 1920
FPS = 30
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


# ------------------------------------------------------------------ matrices
def T(x, y):
    return np.array([[1, 0, x], [0, 1, y], [0, 0, 1]], float)


def S(sx, sy=None):
    sy = sx if sy is None else sy
    return np.array([[sx, 0, 0], [0, sy, 0], [0, 0, 1]], float)


def R(deg):
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]], float)


def apply(M, p):
    return (M @ np.array([p[0], p[1], 1.0]))[:2]


# ------------------------------------------------------------------ sprites
_BLUR = {}


def sprite_img(sp, k=1, blur=0.0):
    key = (id(sp), k, round(blur, 1))
    if key not in _BLUR:
        im = sp.mip(k)
        if blur > 0:
            im = im.filter(ImageFilter.GaussianBlur(blur / k))
        _BLUR[key] = im.convert('RGBa')
    return _BLUR[key]


def draw(canvas, sp, M, op=1.0, blur=0.0, resample=Image.BICUBIC, tint=None):
    """Draw sprite `sp` whose local units map to screen by M (3x3)."""
    if op <= 0.003:
        return
    Mi = M @ T(*sp.origin) @ S(1.0 / sp.scale)
    eff = math.sqrt(abs(np.linalg.det(Mi[:2, :2])))
    k = 1
    while eff * k < 0.62 and k < 8 and sp.img.width // (k * 2) > 4:
        k *= 2
    Mk = Mi @ S(k)
    im = sprite_img(sp, k, blur)
    w, h = im.size
    corners = np.array([apply(Mk, p) for p in ((0, 0), (w, 0), (0, h), (w, h))])
    x0, y0 = np.floor(corners.min(0)).astype(int) - 1
    x1, y1 = np.ceil(corners.max(0)).astype(int) + 1
    x0, y0 = max(x0, 0), max(y0, 0)
    x1, y1 = min(x1, canvas.width), min(y1, canvas.height)
    if x1 <= x0 or y1 <= y0:
        return
    inv = np.linalg.inv(Mk) @ T(x0, y0)
    tile = im.transform((x1 - x0, y1 - y0), Image.AFFINE, data=tuple(inv[:2].ravel()), resample=resample)
    tile = tile.convert('RGBA')
    if op < 0.999:
        a = np.asarray(tile.getchannel('A'), np.float32) * op
        tile.putalpha(Image.fromarray(a.astype(np.uint8)))
    canvas.alpha_composite(tile, (int(x0), int(y0)))


# ------------------------------------------------------------------ camera
class Cam:
    """center (cx, cy) in world units, zoom Z (px per unit), roll in degrees."""

    def __init__(self, cx, cy, Z, roll=0.0, ref=None):
        self.cx, self.cy, self.Z, self.roll = cx, cy, Z, roll
        self.ref = ref or (cx, cy, Z)

    def M(self, p=1.0):
        rx, ry, rz = self.ref
        cx = rx + (self.cx - rx) * p
        cy = ry + (self.cy - ry) * p
        Z = rz ** (1 - p) * self.Z ** p if p != 1 else self.Z
        return T(W / 2, H / 2) @ R(self.roll * p) @ S(Z) @ T(-cx, -cy)

    def view_rect(self, p=1.0):
        M = self.M(p)
        inv = np.linalg.inv(M)
        pts = np.array([apply(inv, q) for q in ((0, 0), (W, 0), (0, H), (W, H))])
        return pts.min(0), pts.max(0)


# ------------------------------------------------------------------ easing / springs
def ease(t):
    t = min(max(t, 0.0), 1.0)
    return t * t * (3 - 2 * t)


def ease_out(t):
    t = min(max(t, 0.0), 1.0)
    return 1 - (1 - t) ** 3


def ease_in(t):
    t = min(max(t, 0.0), 1.0)
    return t ** 3


def track(keys, f, fn=ease):
    """keys: [(frame, value)], smooth interpolation (for cameras)."""
    if f <= keys[0][0]:
        return keys[0][1]
    for (f0, v0), (f1, v1) in zip(keys, keys[1:]):
        if f <= f1:
            t = fn((f - f0) / max(f1 - f0, 1e-6))
            return v0 + (v1 - v0) * t
    return keys[-1][1]


def snap(keys, f, over=0.22, tau=4.5, period=8.0):
    """Pose holds that change in one frame, overshoot, and settle like a spring."""
    prev = keys[0][1]
    cur = keys[0][1]
    f0 = keys[0][0]
    for i, (fk, vk) in enumerate(keys):
        if f >= fk:
            prev = keys[i - 1][1] if i > 0 else vk
            cur = vk
            f0 = fk
    dt = f - f0
    return cur + (cur - prev) * over * math.exp(-dt / tau) * math.cos(2 * math.pi * dt / period)


def wob(f, period, amp, phase=0.0):
    return amp * math.sin(2 * math.pi * f / period + phase)


# ------------------------------------------------------------------ puppets
class Rig:
    """Jointed cut-out: parts with parent attach points, drawn in z order."""

    def __init__(self, name, parts, order):
        self.name = name
        self.parts = parts  # name -> dict(parent, at, fn)
        self.order = order

    def ops(self, root_M, pose, order=None):
        """pose: name -> dict(rot, dx, dy, sx, sy, var, op, hide)."""
        mats = {}
        out = []

        def mat(n):
            if n in mats:
                return mats[n]
            p = self.parts[n]
            ps = pose.get(n, {})
            base = root_M if p['parent'] is None else mat(p['parent'])
            ax, ay = p['at']
            m = base @ T(ax + ps.get('dx', 0), ay + ps.get('dy', 0)) @ R(ps.get('rot', 0)) @ \
                S(ps.get('sx', 1), ps.get('sy', 1))
            mats[n] = m
            return m

        for n in (order or self.order):
            ps = pose.get(n, {})
            if ps.get('hide'):
                continue
            sp = self.parts[n]['fn'](ps.get('var'))
            out.append((n, sp, mat(n), ps.get('op', 1.0)))
        for n in self.parts:
            mat(n)
        self.last = mats
        return out


def root(x, y, scale=1.0, flip=False, rot=0.0, sx=1.0, sy=1.0):
    return T(x, y) @ R(rot) @ S(scale * (-1 if flip else 1) * sx, scale * sy)


# ------------------------------------------------------------------ post
class Post:
    def __init__(self, seed=7):
        rng = np.random.default_rng(seed)
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        d = np.sqrt(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H / 2) / (H * 0.6)) ** 2)
        self.vig = (1 - 0.2 * np.clip(d - 0.55, 0, 1) ** 1.6 / 0.45 ** 1.6).astype(np.float32)[..., None]
        self.vig = np.clip(self.vig, 0.8, 1)
        # slow stain field: large soft blotches, bigger than the frame so it can drift
        st = Image.fromarray((rng.random((520, 300)) * 255).astype(np.uint8)).resize((1500, 2600), Image.BICUBIC)
        st = st.filter(ImageFilter.GaussianBlur(60))
        a = np.asarray(st, np.float32) / 255.0
        a = (a - a.mean()) / (a.std() + 1e-6)
        st2 = Image.fromarray((rng.random((130, 75)) * 255).astype(np.uint8)).resize((1500, 2600), Image.BICUBIC)
        st2 = st2.filter(ImageFilter.GaussianBlur(14))
        b = np.asarray(st2, np.float32) / 255.0
        b = (b - b.mean()) / (b.std() + 1e-6)
        self.stain = np.clip(0.7 * a + 0.3 * b, -3, 3).astype(np.float32)
        self.grain = [rng.normal(0, 1, (H, W)).astype(np.float32) for _ in range(6)]
        self.lift = np.array([30, 17, 12], np.float32) / 255.0

    def __call__(self, img, f, zoomblur=0.0, flash=0.0):
        """img: PIL RGB 1080x1920 -> processed PIL RGB."""
        img = img.filter(ImageFilter.GaussianBlur(0.6))
        img = img.filter(ImageFilter.UnsharpMask(radius=5, percent=60, threshold=0))
        if zoomblur > 0.001:
            img = zoom_blur(img, zoomblur)
        # chroma softer than luma
        ycc = img.convert('YCbCr')
        y, cb, cr = ycc.split()
        cb = cb.filter(ImageFilter.GaussianBlur(2.2))
        cr = cr.filter(ImageFilter.GaussianBlur(2.2))
        img = Image.merge('YCbCr', (y, cb, cr)).convert('RGB')
        a = np.asarray(img, np.float32) / 255.0
        # registration slip: red 2px right, blue 1px left/up
        a[..., 0] = np.roll(a[..., 0], 2, axis=1)
        a[..., 2] = np.roll(np.roll(a[..., 2], -1, axis=1), -1, axis=0)
        # drifting stain
        ox = int(100 + 60 * math.sin(f / 170.0))
        oy = int(200 + f * 0.45) % 500
        st = self.stain[oy:oy + H, ox:ox + W]
        a *= (1 - 0.035 * st[..., None] * np.array([0.6, 0.9, 1.1], np.float32))
        # soft bloom
        small = Image.fromarray(np.clip(a * 255, 0, 255).astype(np.uint8)).resize((W // 4, H // 4), Image.BILINEAR)
        sa = np.asarray(small, np.float32) / 255.0
        lum = sa @ np.array([0.3, 0.59, 0.11], np.float32)
        hi = np.clip((lum - 0.62) / 0.38, 0, 1)[..., None] * sa
        hb = Image.fromarray((hi * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(7)).resize((W, H),
                                                                                                   Image.BILINEAR)
        a += 0.16 * np.asarray(hb, np.float32) / 255.0
        if flash > 0:
            a = a + flash * (1 - a) * 0.8
        # warm grade + lifted brown blacks
        a *= np.array([1.035, 1.0, 0.93], np.float32)
        a = self.lift + (1 - self.lift) * np.clip(a, 0, 1)
        a *= self.vig
        # fine luma-only grain
        g = self.grain[f % 6]
        g = np.roll(g, (f * 37) % H, axis=0)
        a += (g * (2.6 / 255.0))[..., None]
        return Image.fromarray(np.clip(a * 255 + 0.5, 0, 255).astype(np.uint8))


def zoom_blur(img, amt, n=7):
    """Radial zoom smear about the centre (whip transitions)."""
    acc = np.zeros((H, W, 3), np.float32)
    for i in range(n):
        s = 1 + amt * i / (n - 1)
        w, h = int(W * s), int(H * s)
        im = img.resize((w, h), Image.BILINEAR)
        l, t = (w - W) // 2, (h - H) // 2
        acc += np.asarray(im.crop((l, t, l + W, t + H)), np.float32)
    return Image.fromarray((acc / n).astype(np.uint8))


# ------------------------------------------------------------------ subtitles
FONT = '/usr/share/fonts/truetype/nanum/NanumSquareRoundEB.ttf'


@lru_cache(maxsize=256)
def _sub_layer(text, size=92):
    font = ImageFont.truetype(FONT, size)
    im = Image.new('RGBA', (W, 300), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    bb = d.textbbox((0, 0), text, font=font, stroke_width=10)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    x = (W - tw) // 2 - bb[0]
    y = (300 - th) // 2 - bb[1]
    # soft drop shadow, dark rim, yellow face
    sh = Image.new('RGBA', (W, 300), (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((x + 5, y + 7), text, font=font, fill=(23, 11, 8, 150), stroke_width=12,
                            stroke_fill=(23, 11, 8, 150))
    sh = sh.filter(ImageFilter.GaussianBlur(4))
    im.alpha_composite(sh)
    d.text((x, y), text, font=font, fill=(0xff, 0xe2, 0x1a, 255), stroke_width=10, stroke_fill=(23, 11, 8, 255))
    return im


def subtitle(img, text, age, y_center=1450):
    if not text:
        return img
    lay = _sub_layer(text)
    if age < 3:
        k = [0.35, 0.6, 0.85][age]
        lay = lay.filter(ImageFilter.GaussianBlur([2.0, 1.2, 0.5][age]))
        a = np.asarray(lay.getchannel('A'), np.float32) * k
        lay = lay.copy()
        lay.putalpha(Image.fromarray(a.astype(np.uint8)))
    base = img.convert('RGBA')
    base.alpha_composite(lay, (0, y_center - 150))
    return base.convert('RGB')
