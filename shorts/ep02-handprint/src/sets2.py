"""Close-up sets for episode 2: the van's sliding-door panel and its rear hatch, with
or without the striped lamp. Under plain light the paint looks flawless; under the
stripes every dent bends the lines."""
import numpy as np

import _ep1  # noqa: F401
from ink import Cv, ell, lerp, stipple, ticks, stroke_poly, blob_poly, dash_row, wood, bricks, rng_for
from palette import *
from props2 import GLASS2, INTERIOR, RUST, rect

STRIPE = mix(WHITE, OCHRE_L, 0.3)


def _cu_dents():
    r = rng_for('van_cu_dents')
    out = []
    tries = 0
    while len(out) < 30 and tries < 50000:
        tries += 1
        p = (r.uniform(-740, 740), r.uniform(-1180, 1080), r.uniform(58, 96))
        if all(np.hypot(p[0] - q[0], p[1] - q[1]) > 205 for q in out):
            out.append(p)
    # the three memory dents first: near the middle, high, middle and low
    out.sort(key=lambda d: np.hypot(d[0] + 60, d[1] + 200))
    return out


CU_DENTS = _cu_dents()


def _disp(D, state, x, y, k=0.9):
    dx = np.zeros_like(y)
    for (px, py, r), s in zip(D, state):
        if s <= 0:
            continue
        d2 = ((x - px) ** 2 + (y - py) ** 2) / (r * r)
        dx += s * r * k * np.exp(-d2) * np.sign(x - px + 1e-6) * np.minimum(1, np.abs(x - px) / r * 2.2)
    return dx


def _panel_frame(cv, lit):
    """Top glass strip, pinstripe, door seam, handle and sill shared by both lit states."""
    cv.sub('glass')
    g = rect(-900, -1700, 900, -1530)
    cv.poly(g, mix(INTERIOR, GLASS2, 0.3))
    cv.poly(np.array([(-500, -1700), (-380, -1700), (-460, -1530), (-580, -1530)]), WHITE, 0.25)
    cv.poly(np.array([(300, -1700), (360, -1700), (280, -1530), (220, -1530)]), WHITE, 0.2)
    cv.ink([(-900, -1530), (900, -1530)], 12, STEEL_D, taper=(0.01, 0.01), press=0.05)
    cv.ink([(-900, -1538), (900, -1538)], 3, WHITE, 0.8, taper=(0.01, 0.01))
    cv.sub('pin')
    cv.poly(np.array([(-900, -1470), (900, -1478), (900, -1418), (-900, -1410)]), BRICK, 1.0)
    cv.poly(np.array([(-900, -1356), (900, -1362), (900, -1346), (-900, -1340)]), BRICK_D, 0.95)
    cv.ink([(-900, -1470), (900, -1478)], 2.6, INK, 0.6)
    cv.sub('seam')
    cv.ink([(640, -1520), (646, 1240)], 5.0, INK, 0.9)
    cv.ink([(652, -1520), (658, 1240)], 2.0, OCHRE_L if not lit else STEEL, 0.7)
    h = np.array([(540, -1180), (576, -1180), (578, -960), (542, -960)], float)
    cv.shape(h, STEEL, 3.4, wob=0.3, smooth=False)
    cv.poly(ell(552, -1120, 6, 40, 8), WHITE, 0.85)
    cv.sub('sill')
    cv.poly(np.array([(-900, 1250), (900, 1230), (900, 1500), (-900, 1500)]), mix(INK, OCHRE_D, 0.45))
    cv.ink([(-900, 1250), (900, 1230)], 6.0, INK, 0.95)
    cv.ink([(-900, 1236), (900, 1216)], 2.4, OCHRE_L, 0.6)
    cv.sub('rust')
    rr = cv.rng('rust')
    for x, y, r in ((-640, 1150, 70), (420, 1190, 50)):
        b = blob_poly(ell(x, y, r, r * 0.6, 16), 8, rr)
        cv.poly(b, RUST, 0.9)
        stipple(cv, b, 60, (1.0, 2.4), BRICK_D, 0.8)


def van_panel_cu(state, lit=True):
    """Sliding-door skin. state: 30 dent strengths (0..1)."""
    cv = Cv(('van_panel', tuple(round(s, 2) for s in state), lit))
    cv.sub('bg')
    if not lit:
        cv.poly(rect(-900, -1700, 900, 1500), OCHRE)
        with cv.group(1.0, blur=60):
            cv.poly(np.array([(-900, -900), (-300, -1400), (200, -1400), (-900, 300)]), OCHRE_L, 0.8)
            cv.poly(ell(-250, -700, 240, 160, 30), WHITE, 0.5)
        with cv.group(1.0, blur=30):
            cv.poly(np.array([(300, 1300), (900, 400), (900, 1300)]), OCHRE_D, 0.8)
        # the dents are there, but almost invisible
        for (px, py, r), s in zip(CU_DENTS, state):
            if s > 0:
                cv.poly(ell(px, py + r * 0.1, r * 0.9, r * 0.5, 14), INK, 0.035 * s)
        cv.sub('scratch')
        rr = cv.rng('scr')
        for i in range(14):
            x, y = rr.uniform(-800, 800), rr.uniform(-1200, 1100)
            cv.fine([(x, y), (x + rr.uniform(-60, 60), y + rr.uniform(-10, 10))], 1.6, 0.35)
    else:
        cv.poly(rect(-900, -1700, 900, 1500), mix(OCHRE_D, INK, 0.25))
        cv.sub('stripes')
        ys = np.linspace(-1700, 1500, 170)
        xs = np.arange(-900, 960, 110)
        for i, x in enumerate(xs[:-1]):
            if i % 2:
                continue
            xa = x + _disp(CU_DENTS, state, np.full_like(ys, x), ys)
            xb = x + 58 + _disp(CU_DENTS, state, np.full_like(ys, x + 58), ys)
            P = np.vstack([np.c_[xa, ys], np.c_[xb, ys][::-1]])
            cv.poly(P, STRIPE, 0.95)
            cv.poly(np.vstack([np.c_[xa, ys], np.c_[xa + 10, ys][::-1]]), OCHRE_L, 0.9)
        cv.sub('dents')
        for (px, py, r), s in zip(CU_DENTS, state):
            if s <= 0:
                continue
            cv.poly(ell(px, py + r * 0.15, r * 0.9, r * 0.5, 16), INK, 0.24 * s)
            cv.ink(ell(px, py, r * 0.9, r * 0.6, 16)[2:8], 2.0, INK, 0.5 * s, smooth=False)
    _panel_frame(cv, lit)
    return cv, (-900, -1700, 900, 1500)


# ------------------------------------------------------------------ rear hatch with the handprint
def _handprint():
    """Ellipses (cx, cy, rx, ry, rot) of a big right hand pushed flat, fingers up."""
    E = [(40, 150, 170, 190, 0.0), (30, 40, 160, 120, 0.0)]
    fingers = [(-96, -40, -0.22, 220), (2, -70, -0.06, 260), (100, -64, 0.08, 248), (186, -20, 0.24, 196)]
    for (bx, by, a, L) in fingers:
        d = np.array([np.sin(a), -np.cos(a)])
        for t, rx in ((0.25, 50), (0.55, 46), (0.82, 42)):
            c = np.array([bx, by]) + d * L * t
            E.append((c[0], c[1], rx, L * 0.2, a))
    # thumb out to the left
    for t, rx in ((0.3, 54), (0.7, 48)):
        a = -1.05
        d = np.array([np.sin(a), -np.cos(a)])
        c = np.array([-110, 140]) + d * 200 * t
        E.append((c[0], c[1], 44, rx, a + np.pi / 2))
    return E


HANDPRINT = _handprint()


def _ell_d2(E, x, y):
    cx, cy, rx, ry, a = E
    c, s = np.cos(-a), np.sin(-a)
    u = (x - cx) * c - (y - cy) * s
    v = (x - cx) * s + (y - cy) * c
    return (u / rx) ** 2 + (v / ry) ** 2


def van_rear_cu(depth=1.0, lit=True):
    """Rear hatch, close: back window at the top, the handprint dent in the middle."""
    cv = Cv(('van_rear', round(depth, 2), lit))
    cv.sub('window')
    win = rect(-900, -1700, 900, -620)
    cv.poly(win, mix(INTERIOR, GLASS2, 0.3))
    with cv.clip(win):
        cv.poly(np.array([(-600, -1700), (-420, -1700), (-560, -620), (-740, -620)]), WHITE, 0.2)
        cv.poly(rect(-700, -1000, 700, -620), mix(INTERIOR, COBALT, 0.3), 0.8)
        # faded star sticker
        a = np.linspace(-np.pi / 2, 1.5 * np.pi, 11)[:-1]
        r = np.where(np.arange(10) % 2, 30, 72)
        star = np.c_[520 + r * np.cos(a), -1150 + r * np.sin(a)]
        cv.poly(star, OCHRE_L, 0.7)
        cv.ink(np.vstack([star, star[:2]]), 3, OCHRE_D, 0.5, smooth=False)
    cv.ink([(-900, -620), (900, -620)], 14, STEEL_D, taper=(0.01, 0.01), press=0.05)
    cv.ink([(-900, -628), (900, -628)], 3, WHITE, 0.8, taper=(0.01, 0.01))
    cv.sub('hatch')
    hatch = rect(-900, -606, 900, 1120)
    cv.poly(hatch, OCHRE if not lit else mix(OCHRE_D, INK, 0.25))
    E = HANDPRINT
    with cv.clip(hatch):
        if lit:
            ys = np.linspace(-606, 1120, 140)
            for i, x in enumerate(np.arange(-900, 960, 110)):
                if i % 2:
                    continue
                def dx(xx):
                    out = np.zeros_like(ys)
                    for e in E:
                        d2 = _ell_d2(e, np.full_like(ys, xx), ys)
                        out += depth * 22 * np.exp(-d2 * 0.9) * np.sign(xx - e[0] + 1e-6)
                    return np.clip(out, -70, 70)
                xa = x + dx(x)
                xb = x + 58 + dx(x + 58)
                P = np.vstack([np.c_[xa, ys], np.c_[xb, ys][::-1]])
                cv.poly(P, STRIPE, 0.95)
                cv.poly(np.vstack([np.c_[xa, ys], np.c_[xa + 10, ys][::-1]]), OCHRE_L, 0.9)
        else:
            with cv.group(1.0, blur=60):
                cv.poly(np.array([(-900, -200), (-200, -606), (200, -606), (-900, 600)]), OCHRE_L, 0.8)
        cv.sub('print')
        with cv.group(0.2 * depth if lit else 0.03 * depth):
            for e in E:
                cx, cy, rx, ry, a = e
                cv.poly(ell(cx, cy, rx, ry, 20, rot=a), INK, 1.0)
        if lit:
            for e in E[:2] + E[2::3]:
                cx, cy, rx, ry, a = e
                cv.ink(ell(cx, cy, rx * 0.95, ry * 0.95, 20, rot=a)[11:18], 2.4, OCHRE_L, 0.55 * depth, smooth=False)
    cv.sub('pin')
    cv.poly(np.array([(-900, -520), (900, -528), (900, -470), (-900, -462)]), BRICK, 1.0)
    cv.poly(np.array([(-900, -420), (900, -426), (900, -410), (-900, -404)]), BRICK_D, 0.95)
    cv.sub('lights')
    for x0, x1 in ((-900, -760), (760, 900)):
        cv.shape(rect(x0, -500, x1, 700), BRICK, 4.0, wob=0.3, smooth=False)
        cv.poly(rect(x0 + 40, -460, x1 - 40, 660), BRICK_L, 0.7)
    cv.sub('plate')
    pl = rect(-300, 760, 300, 1000)
    cv.shape(pl, CREAM, 4, wob=0.3, smooth=False)
    cv.ink([(-280, 780), (280, 780), (280, 980), (-280, 980), (-280, 780)], 2.4, COBALT_D, 0.8, smooth=False)
    for x in (-240, 240):
        cv.poly(ell(x, 800, 10, 10, 8), STEEL_D, 1.0)
    cv.shape(rect(-90, 610, 90, 660), STEEL, 3.0, wob=0.2, smooth=False)
    cv.sub('bumper')
    b = rect(-900, 1120, 900, 1330)
    cv.shape(b, STEEL, 5, wob=0.3, smooth=False)
    cv.poly(rect(-900, 1140, 900, 1170), WHITE, 0.7)
    cv.poly(rect(-900, 1330, 900, 1500), mix(INK, OCHRE_D, 0.45))
    cv.sub('rust')
    rr = cv.rng('rust')
    for x, y, r in ((-700, 1080, 60), (640, 1060, 46)):
        bl = blob_poly(ell(x, y, r, r * 0.6, 16), 8, rr)
        cv.poly(bl, RUST, 0.9)
        stipple(cv, bl, 60, (1.0, 2.4), BRICK_D, 0.8)
    return cv, (-900, -1700, 900, 1500)
