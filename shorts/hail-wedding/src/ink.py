"""Hand-inked line + texture toolkit.

Every visible line in the film is a filled, variable-width polygon made by
`stroke_poly` (Catmull-Rom smoothing, pressure swell, pointed tips, slight
wobble). SVG `stroke` is never used.
"""
import hashlib
import os
import subprocess
from contextlib import contextmanager

import numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS = None

from palette import INK, FINE

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(ROOT, 'build', 'svgcache')
os.makedirs(CACHE, exist_ok=True)


# ---------------------------------------------------------------- randomness
def rng_for(*key):
    h = hashlib.md5(repr(key).encode()).hexdigest()
    return np.random.default_rng(int(h[:12], 16))


def vnoise(s, rng, period):
    """Smooth 1-D value noise in [-1, 1] sampled at positions s (>=0)."""
    s = np.asarray(s, float) / max(period, 1e-6)
    n = int(np.ceil(s.max() if s.size else 0)) + 3
    k = rng.uniform(-1, 1, n + 1)
    i = np.floor(s).astype(int)
    f = s - i
    f = f * f * (3 - 2 * f)
    return k[i] * (1 - f) + k[i + 1] * f


# ---------------------------------------------------------------- geometry
def _dedupe(P):
    P = np.asarray(P, float)
    if len(P) < 2:
        return P
    keep = np.r_[True, np.linalg.norm(np.diff(P, axis=0), axis=1) > 1e-6]
    return P[keep]


def catmull(P, closed=False, step=2.0):
    """Centripetal Catmull-Rom through the control points."""
    P = _dedupe(P)
    if closed and len(P) > 2 and np.linalg.norm(P[0] - P[-1]) < 1e-6:
        P = P[:-1]
    if len(P) < 3:
        return P
    if closed:
        Q = np.vstack([P[-1:], P, P[:2]])
    else:
        Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
    out = []
    for i in range(len(Q) - 3):
        p0, p1, p2, p3 = Q[i], Q[i + 1], Q[i + 2], Q[i + 3]
        d = np.linalg.norm(p2 - p1)
        n = max(2, int(d / step))
        t0 = 0.0
        t1 = t0 + max(np.linalg.norm(p1 - p0), 1e-4) ** 0.5
        t2 = t1 + max(d, 1e-4) ** 0.5
        t3 = t2 + max(np.linalg.norm(p3 - p2), 1e-4) ** 0.5
        t = np.linspace(t1, t2, n, endpoint=False)[:, None]
        A1 = (t1 - t) / (t1 - t0) * p0 + (t - t0) / (t1 - t0) * p1
        A2 = (t2 - t) / (t2 - t1) * p1 + (t - t1) / (t2 - t1) * p2
        A3 = (t3 - t) / (t3 - t2) * p2 + (t - t2) / (t3 - t2) * p3
        B1 = (t2 - t) / (t2 - t0) * A1 + (t - t0) / (t2 - t0) * A2
        B2 = (t3 - t) / (t3 - t1) * A2 + (t - t1) / (t3 - t1) * A3
        out.append((t2 - t) / (t2 - t1) * B1 + (t - t1) / (t2 - t1) * B2)
    if not closed:
        out.append(P[-1:])
    return np.vstack(out)


def resample(P, step):
    P = _dedupe(P)
    if len(P) < 2:
        return P, np.zeros(len(P)), 0.0
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    L = d[-1]
    n = max(2, int(L / step) + 1)
    s = np.linspace(0, L, n)
    return np.c_[np.interp(s, d, P[:, 0]), np.interp(s, d, P[:, 1])], s, L


def normals(P, closed=False):
    if closed:
        T = np.roll(P, -1, 0) - np.roll(P, 1, 0)
    else:
        T = np.gradient(P, axis=0)
    T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-9)
    return np.c_[-T[:, 1], T[:, 0]]


def ell(cx, cy, rx, ry, n=16, rot=0.0, a0=0.0, a1=None):
    if a1 is None:
        a = np.linspace(a0, a0 + 2 * np.pi, n, endpoint=False)
    else:
        a = np.linspace(a0, a1, n)
    x, y = rx * np.cos(a), ry * np.sin(a)
    c, s = np.cos(rot), np.sin(rot)
    return np.c_[cx + c * x - s * y, cy + s * x + c * y]


def lerp(a, b, t):
    return np.asarray(a, float) * (1 - t) + np.asarray(b, float) * t


def inside(poly, pts):
    poly = np.asarray(poly, float)
    pts = np.asarray(pts, float)
    x, y = pts[:, 0], pts[:, 1]
    c = np.zeros(len(pts), bool)
    j = len(poly) - 1
    for i in range(len(poly)):
        xi, yi = poly[i]
        xj, yj = poly[j]
        hit = ((yi > y) != (yj > y)) & (x < (xj - xi) * (y - yi) / (yj - yi + 1e-12) + xi)
        c ^= hit
        j = i
    return c


# ---------------------------------------------------------------- the pen
def stroke_poly(pts, w=4.0, rng=None, taper=(0.22, 0.28), taper_abs=34.0,
                press=0.45, jit=0.55, wjit=0.22, smooth=True, w_end=None):
    """Points -> filled polygon of a pressured, tapered, slightly wobbly line."""
    rng = rng if rng is not None else np.random.default_rng(0)
    P = np.asarray(pts, float)
    if smooth and len(P) > 2:
        P = catmull(P, False, step=1.5)
    P0, _, L0 = resample(P, 1.0)
    if L0 < 0.5:
        return None
    step = float(np.clip(L0 / 60.0, 0.6, 1.6))
    P, s, L = resample(P, step)
    t = s / L
    ta = max(min(taper[0], taper_abs / L), 1e-3)
    tb = max(min(taper[1], taper_abs / L), 1e-3)
    a = np.clip(t / ta, 0, 1)
    b = np.clip((1 - t) / tb, 0, 1)
    tp = np.sin(a * np.pi / 2) ** 0.85 * np.sin(b * np.pi / 2) ** 0.85
    pr = 1 - press + press * np.sin(np.pi * np.clip(t, 0, 1)) ** 0.6
    wv = w * tp * pr * (1 + wjit * vnoise(s, rng, 22))
    if w_end is not None:
        wv *= lerp(1.0, w_end / max(w, 1e-6), t)
    wv = np.maximum(wv, 0.0)
    N = normals(P)
    C = P + N * (jit * vnoise(s, rng, 38))[:, None]
    left = C + N * (wv / 2)[:, None]
    right = C - N * (wv / 2)[:, None]
    return np.vstack([left, right[::-1]])


def blob_poly(pts, wob=1.0, rng=None, smooth=True):
    """Closed fill outline with a hand-cut edge."""
    rng = rng if rng is not None else np.random.default_rng(0)
    P = np.asarray(pts, float)
    if smooth and len(P) > 2:
        P = catmull(P, True, step=2.0)
    P = np.vstack([P, P[:1]])
    P, s, L = resample(P, 1.6)
    P = P[:-1]
    s = s[:-1]
    if wob > 0 and len(P) > 3:
        N = normals(P, closed=True)
        off = wob * (vnoise(s, rng, 26) + 0.35 * vnoise(s, rng, 6))
        P = P + N * off[:, None]
    return P


def smooth_closed(pts, step=2.0):
    return catmull(pts, True, step=step)


def path_d(poly):
    if poly is None or len(poly) < 3:
        return ''
    return 'M' + ' '.join(f'{x:.1f},{y:.1f}' for x, y in poly) + 'Z'


# ---------------------------------------------------------------- canvas
class Cv:
    """Accumulates SVG fill paths in local units, tracks bounds, renders."""

    def __init__(self, key):
        self.key = key
        self.els = []
        self.defs = []
        self.bb = [1e9, 1e9, -1e9, -1e9]
        self.ns = 'root'
        self.cnt = 0
        self._clip_id = 0

    # seeds: every named feature gets a fixed stream, so details stay put
    def sub(self, name):
        self.ns = name
        self.cnt = 0
        return self

    def rng(self, tag=None):
        self.cnt += 1
        return rng_for(self.key, self.ns, self.cnt if tag is None else tag)

    def _grow(self, P):
        if P is None or len(P) == 0:
            return
        self.bb[0] = min(self.bb[0], P[:, 0].min())
        self.bb[1] = min(self.bb[1], P[:, 1].min())
        self.bb[2] = max(self.bb[2], P[:, 0].max())
        self.bb[3] = max(self.bb[3], P[:, 1].max())

    def poly(self, P, fill, op=1.0, grow=True):
        d = path_d(P)
        if not d:
            return
        if grow:
            self._grow(P)
        o = '' if op >= 0.999 else f' fill-opacity="{op:.3f}"'
        self.els.append(f'<path d="{d}" fill="{fill}"{o}/>')

    def fill(self, pts, color, wob=1.0, smooth=True, op=1.0):
        P = blob_poly(pts, wob, self.rng(), smooth)
        self.poly(P, color, op)
        return P

    def ink(self, pts, w=4.0, color=INK, op=1.0, **kw):
        P = stroke_poly(pts, w, self.rng(), **kw)
        self.poly(P, color, op)

    def fine(self, pts, w=1.8, op=0.55, **kw):
        kw.setdefault('jit', 0.3)
        self.ink(pts, w, FINE, op, **kw)

    def outline(self, pts, w=4.0, color=INK, op=1.0, pieces=None, smooth=True,
                gap=0.0, **kw):
        """Closed contour inked as a few overlapping tapered strokes."""
        P = np.asarray(pts, float)
        if smooth and len(P) > 2:
            P = catmull(P, True, step=2.0)
        P = np.vstack([P, P[:1]])
        P, s, L = resample(P, 1.5)
        if L < 1:
            return
        rng = self.rng()
        k = pieces or int(np.clip(L / 260, 2, 6))
        cuts = np.sort((np.arange(k) + rng.uniform(0.1, 0.9) + rng.uniform(-0.18, 0.18, k)) / k)
        n = len(P) - 1
        for i in range(k):
            a = cuts[i]
            b = cuts[(i + 1) % k] + (1 if i == k - 1 else 0)
            ov = rng.uniform(0.02, 0.06)
            a0 = a - ov * 0.5 + gap
            b0 = b + ov * 0.5 - gap
            idx = (np.arange(int(a0 * n), int(b0 * n) + 1)) % n
            seg = P[idx]
            if len(seg) > 2:
                self.ink(seg, w, color, op, smooth=False, **kw)

    def shape(self, pts, color, w=4.0, wob=1.0, line=INK, pieces=None, op=1.0, smooth=True, **kw):
        if not smooth:
            P = np.asarray(pts, float)
            P = np.vstack([P, P[:1]])
            P, _, _ = resample(P, 3.0)
            P = P[:-1]
        else:
            P = pts
        P = self.fill(P, color, wob, op=op, smooth=smooth)
        if w > 0:
            self.outline(P, w, line, pieces=pieces, smooth=False, **kw)
        return P

    def raw(self, s):
        self.els.append(s)

    @contextmanager
    def clip(self, pts):
        self._clip_id += 1
        cid = f'c{abs(hash((self.key, self._clip_id))) % 10**9}_{self._clip_id}'
        self.defs.append(f'<clipPath id="{cid}"><path d="{path_d(np.asarray(pts, float))}"/></clipPath>')
        self.els.append(f'<g clip-path="url(#{cid})">')
        yield
        self.els.append('</g>')

    @contextmanager
    def group(self, op=1.0, blur=0.0):
        extra = ''
        if blur > 0:
            self._clip_id += 1
            fid = f'f{self._clip_id}'
            self.defs.append(f'<filter id="{fid}" x="-50%" y="-50%" width="200%" height="200%">'
                             f'<feGaussianBlur stdDeviation="{blur}"/></filter>')
            extra = f' filter="url(#{fid})"'
        self.els.append(f'<g opacity="{op:.3f}"{extra}>')
        yield
        self.els.append('</g>')

    def text(self, x, y, s, size, color=INK, font='NanumBarunpen', weight='bold',
             anchor='middle', rot=0, op=1.0, spacing=0):
        self._grow(np.array([[x - size * len(s) * 0.6, y - size], [x + size * len(s) * 0.6, y + size * 0.3]]))
        tr = f' transform="rotate({rot} {x} {y})"' if rot else ''
        self.els.append(f'<text x="{x}" y="{y}" font-family="{font}" font-weight="{weight}" '
                        f'font-size="{size}" fill="{color}" fill-opacity="{op}" text-anchor="{anchor}" '
                        f'letter-spacing="{spacing}"{tr}>{s}</text>')

    def svg(self, pad=10, bbox=None, scale=2.0):
        x0, y0, x1, y1 = bbox if bbox else (self.bb[0] - pad, self.bb[1] - pad,
                                            self.bb[2] + pad, self.bb[3] + pad)
        x0, y0 = np.floor(x0), np.floor(y0)
        w = max(1.0, np.ceil(x1 - x0))
        h = max(1.0, np.ceil(y1 - y0))
        W, H = int(round(w * scale)), int(round(h * scale))
        body = ''.join(self.els)
        defs = '<defs>' + ''.join(self.defs) + '</defs>' if self.defs else ''
        s = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
             f'viewBox="{x0:.0f} {y0:.0f} {w:.0f} {h:.0f}">{defs}{body}</svg>')
        return s, (float(x0), float(y0)), W, H

    def render(self, scale=2.0, pad=10, bbox=None):
        s, origin, W, H = self.svg(pad, bbox, scale)
        h = hashlib.md5(s.encode()).hexdigest()
        png = os.path.join(CACHE, h + '.png')
        if not os.path.exists(png):
            tag = f'.{os.getpid()}'     # unique per worker: parallel renders may hit the same sprite
            svgp = os.path.join(CACHE, h + tag + '.svg')
            with open(svgp, 'w') as f:
                f.write(s)
            subprocess.run(['rsvg-convert', '-f', 'png', '-o', png + tag + '.tmp', svgp], check=True)
            os.replace(png + tag + '.tmp', png)
            os.remove(svgp)
        img = Image.open(png).convert('RGBA')
        img.load()
        return Sprite(img, origin, scale)


class Sprite:
    """A rendered part: image + where its pixel (0,0) sits in local units."""

    def __init__(self, img, origin, scale):
        self.img = img
        self.origin = origin
        self.scale = scale
        self._mips = {1: img}

    def mip(self, k):
        if k not in self._mips:
            im = self.img
            w, h = max(1, im.width // k), max(1, im.height // k)
            self._mips[k] = im.resize((w, h), Image.LANCZOS)
        return self._mips[k]


# ---------------------------------------------------------------- textures
def scatter_in(poly, n, rng, margin=0.0):
    poly = np.asarray(poly, float)
    x0, y0 = poly.min(0) + margin
    x1, y1 = poly.max(0) - margin
    pts = np.c_[rng.uniform(x0, x1, n * 3), rng.uniform(y0, y1, n * 3)]
    pts = pts[inside(poly, pts)]
    return pts[:n]


def stipple(cv, region, density, r=(0.6, 1.3), color=FINE, op=0.5):
    """Dots (pores, stubble, grit). density = dots per 1000 sq units."""
    rng = cv.rng()
    region = np.asarray(region, float)
    area = 0.5 * abs(np.dot(region[:, 0], np.roll(region[:, 1], 1)) -
                     np.dot(region[:, 1], np.roll(region[:, 0], 1)))
    n = int(area / 1000 * density)
    pts = scatter_in(region, n, rng)
    for p in pts:
        rr = rng.uniform(*r)
        cv.poly(ell(p[0], p[1], rr, rr * rng.uniform(0.7, 1.0), 6, rng.uniform(0, 3)), color, op, grow=False)


def ticks(cv, region, density, length=(4, 8), angle=0.0, spread=0.4, w=1.4,
          color=FINE, op=0.5, flow=None):
    """Short directional marks. flow(p)->angle overrides angle."""
    rng = cv.rng()
    region = np.asarray(region, float)
    area = 0.5 * abs(np.dot(region[:, 0], np.roll(region[:, 1], 1)) -
                     np.dot(region[:, 1], np.roll(region[:, 0], 1)))
    n = int(area / 1000 * density)
    for p in scatter_in(region, n, rng):
        a = (flow(p) if flow else angle) + rng.normal(0, spread)
        L = rng.uniform(*length)
        d = np.array([np.cos(a), np.sin(a)]) * L / 2
        bend = np.array([-d[1], d[0]]) * rng.uniform(-0.25, 0.25)
        P = stroke_poly([p - d, p + bend, p + d], w * rng.uniform(0.7, 1.2), rng,
                        taper=(0.45, 0.45), jit=0.1, smooth=True)
        cv.poly(P, color, op, grow=False)


def dash_row(cv, a, b, dash=(5, 9), gap=(4, 8), w=1.5, color=FINE, op=0.55, sag=0.0):
    """A row of short dashes between a and b (stitching, mortar, seams)."""
    rng = cv.rng()
    a, b = np.asarray(a, float), np.asarray(b, float)
    L = np.linalg.norm(b - a)
    if L < 1:
        return
    u = (b - a) / L
    nrm = np.array([-u[1], u[0]])
    s = rng.uniform(0, gap[1])
    while s < L:
        d = rng.uniform(*dash)
        e = min(L, s + d)
        m = (s + e) / 2
        sg = sag * 4 * (m / L) * (1 - m / L)
        P = stroke_poly([a + u * s + nrm * sg, a + u * m + nrm * (sg + rng.uniform(-0.6, 0.6)),
                         a + u * e + nrm * sg], w, rng, taper=(0.35, 0.35), jit=0.15)
        cv.poly(P, color, op, grow=False)
        s = e + rng.uniform(*gap)


def dash_curve(cv, pts, dash=(5, 9), gap=(4, 8), w=1.5, color=FINE, op=0.55):
    rng = cv.rng()
    P = catmull(np.asarray(pts, float), False, 1.5)
    P, s, L = resample(P, 1.0)
    pos = rng.uniform(0, gap[1])
    while pos < L:
        d = rng.uniform(*dash)
        i0, i1 = int(pos), int(min(L, pos + d))
        if i1 - i0 >= 2:
            cv.poly(stroke_poly(P[i0:i1 + 1], w, rng, taper=(0.35, 0.35), jit=0.1, smooth=False),
                    color, op, grow=False)
        pos += d + rng.uniform(*gap)


def knit(cv, region, col_w=9, row_h=8, angle=0.0, w=1.3, color=FINE, op=0.5):
    """Knitted V-stitch columns."""
    rng = cv.rng()
    region = np.asarray(region, float)
    c = region.mean(0)
    R = np.hypot(*(region.max(0) - region.min(0)))
    ca, sa = np.cos(angle), np.sin(angle)
    cols = np.arange(-R / 2, R / 2, col_w)
    rows = np.arange(-R / 2, R / 2, row_h)
    grid = np.array([[x, y] for x in cols for y in rows])
    world = c + np.c_[grid[:, 0] * ca - grid[:, 1] * sa, grid[:, 0] * sa + grid[:, 1] * ca]
    ok = inside(region, world)
    for (gx, gy), p, k in zip(grid, world, ok):
        if not k or rng.random() < 0.12:
            continue
        hw = col_w * 0.42
        v = [(-hw, -row_h * 0.45), (0, row_h * 0.4), (hw, -row_h * 0.45)]
        V = np.array([[p[0] + x * ca - y * sa, p[1] + x * sa + y * ca] for x, y in v])
        V += rng.normal(0, 0.4, V.shape)
        cv.poly(stroke_poly(V[:2], w, rng, taper=(0.4, 0.3), jit=0.1), color, op, grow=False)
        cv.poly(stroke_poly(V[1:], w, rng, taper=(0.3, 0.4), jit=0.1), color, op, grow=False)


def crack(cv, start, angle, length, w=1.8, branch=0.35, color=INK, op=0.85, depth=0):
    rng = cv.rng()
    pts = [np.asarray(start, float)]
    a = angle
    seg = length / 6
    for i in range(6):
        a += rng.normal(0, 0.45)
        pts.append(pts[-1] + np.array([np.cos(a), np.sin(a)]) * seg * rng.uniform(0.6, 1.3))
    cv.ink(pts, w, color, op, taper=(0.1, 0.6), smooth=False, jit=0.2)
    if depth < 2:
        for p in pts[2:-1]:
            if rng.random() < branch:
                crack(cv, p, a + rng.choice([-1, 1]) * rng.uniform(0.5, 1.1), length * 0.45,
                      w * 0.7, branch * 0.6, color, op, depth + 1)


def swirl(cv, c, r, turns=1.6, w=1.4, color=FINE, op=0.6):
    rng = cv.rng()
    t = np.linspace(0, turns * 2 * np.pi, 30)
    rr = r * (0.15 + 0.85 * t / t[-1])
    a0 = rng.uniform(0, 6.28)
    P = np.c_[c[0] + rr * np.cos(t + a0), c[1] + rr * np.sin(t + a0)]
    cv.ink(P, w, color, op, taper=(0.2, 0.4), smooth=False, jit=0.15)


def roundel(cv, c, r, color=FINE, fill=None, op=0.7, petals=8, w=1.3):
    rng = cv.rng()
    if fill:
        cv.poly(blob_poly(ell(c[0], c[1], r, r, 14), 0.4, rng), fill, 1.0, grow=False)
    cv.ink(np.vstack([ell(c[0], c[1], r, r, 18), ell(c[0], c[1], r, r, 18)[:2]]), w, color, op, jit=0.2)
    for k in range(petals):
        a = 2 * np.pi * k / petals + rng.uniform(-0.1, 0.1)
        p = np.array(c) + np.array([np.cos(a), np.sin(a)]) * r * 0.55
        cv.poly(ell(p[0], p[1], r * 0.16, r * 0.16, 6), color, op, grow=False)
    cv.poly(ell(c[0], c[1], r * 0.18, r * 0.18, 8), color, op, grow=False)


def bricks(cv, x0, y0, x1, y1, bw=46, bh=20, color=FINE, op=0.55, w=1.6, missing=0.25,
           crack_p=0.05, chips=None):
    """Brick/stone coursing: broken mortar lines + the odd crack."""
    rng = cv.rng()
    y = y0
    row = 0
    while y < y1:
        dash_row(cv, (x0, y), (x1, y), dash=(10, 40), gap=(3, 14), w=w, color=color, op=op)
        off = (bw / 2) * (row % 2) + rng.uniform(-4, 4)
        x = x0 - off
        while x < x1:
            if x > x0 and rng.random() > missing:
                cv.ink([(x + rng.uniform(-1, 1), y + 2), (x + rng.uniform(-1, 1), y + bh - 2)],
                       w, color, op, taper=(0.3, 0.3), jit=0.2)
            if chips and rng.random() < 0.12:
                cx, cy = x + rng.uniform(6, bw - 6), y + rng.uniform(4, bh - 4)
                cv.poly(blob_poly(ell(cx, cy, rng.uniform(3, 7), rng.uniform(2, 4), 7), 0.6, rng),
                        chips, 0.8, grow=False)
            if rng.random() < crack_p:
                crack(cv, (x + bw * 0.5, y + 2), np.pi / 2 + rng.normal(0, 0.5), bh * 2.2,
                      w * 1.1, 0.3, color, min(1, op + 0.2))
            x += bw * rng.uniform(0.9, 1.1)
        y += bh * rng.uniform(0.95, 1.05)
        row += 1


def wood(cv, x0, y0, x1, y1, plank=40, vertical=False, color=FINE, op=0.5, w=1.4, seam=INK):
    """Planks: hard seams + grain marks + knots."""
    rng = cv.rng()
    if vertical:
        x = x0
        while x < x1:
            cv.ink([(x, y0), (x + rng.uniform(-1, 1), (y0 + y1) / 2), (x, y1)], 2.4, seam, 0.85,
                   taper=(0.05, 0.05), jit=0.4)
            for _ in range(int((y1 - y0) / 60)):
                gx = x + rng.uniform(5, plank - 5)
                gy = rng.uniform(y0, y1)
                L = rng.uniform(18, 60)
                cv.ink([(gx, gy), (gx + rng.uniform(-2, 2), gy + L / 2), (gx + rng.uniform(-1, 1), gy + L)],
                       w, color, op, taper=(0.4, 0.4), jit=0.3)
            if rng.random() < 0.4:
                kx, ky = x + rng.uniform(8, plank - 8), rng.uniform(y0 + 20, y1 - 20)
                cv.ink(np.vstack([ell(kx, ky, 3.5, 7, 10), ell(kx, ky, 3.5, 7, 10)[:2]]), w, color, op + 0.1)
            x += plank
    else:
        y = y0
        while y < y1:
            cv.ink([(x0, y), ((x0 + x1) / 2, y + rng.uniform(-1, 1)), (x1, y)], 2.4, seam, 0.85,
                   taper=(0.05, 0.05), jit=0.4)
            for _ in range(int((x1 - x0) / 60)):
                gy = y + rng.uniform(5, plank - 5)
                gx = rng.uniform(x0, x1)
                L = rng.uniform(18, 70)
                cv.ink([(gx, gy), (gx + L / 2, gy + rng.uniform(-2, 2)), (gx + L, gy + rng.uniform(-1, 1))],
                       w, color, op, taper=(0.4, 0.4), jit=0.3)
            if rng.random() < 0.4:
                kx, ky = rng.uniform(x0 + 20, x1 - 20), y + rng.uniform(8, plank - 8)
                cv.ink(np.vstack([ell(kx, ky, 7, 3.5, 10), ell(kx, ky, 7, 3.5, 10)[:2]]), w, color, op + 0.1)
            y += plank


def stripes(cv, region, gap, angle, w, color, op=1.0, wob=0.6):
    """Painted pattern lines (checks, pinstripes) clipped to a region."""
    rng = cv.rng()
    region = np.asarray(region, float)
    c = region.mean(0)
    R = np.hypot(*(region.max(0) - region.min(0))) * 0.6
    u = np.array([np.cos(angle), np.sin(angle)])
    nrm = np.array([-u[1], u[0]])
    with cv.clip(region):
        for k in np.arange(-R, R, gap):
            a = c + nrm * k - u * R
            b = c + nrm * k + u * R
            pts = [lerp(a, b, t) + nrm * rng.normal(0, wob) for t in np.linspace(0, 1, 7)]
            cv.poly(stroke_poly(pts, w, rng, taper=(0.02, 0.02), press=0.15, jit=wob * 0.5, wjit=0.15),
                    color, op, grow=False)
