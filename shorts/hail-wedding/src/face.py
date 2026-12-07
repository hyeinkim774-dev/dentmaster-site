"""Shared face/hand builders: lidded eyes, brows, noses, mouths with teeth,
jaw-drop deformation, fingers with knuckles and nails."""
import numpy as np

from ink import Cv, ell, lerp, stipple, ticks, stroke_poly, blob_poly, catmull, dash_curve
from palette import *

MOUTH_DARK = mix(BRICK_D, INK, 0.55)
GUM = '#e2787c'
TONGUE = BRICK_L
TOOTH = WHITE


# ---------------------------------------------------------------- deform
def jaw_warp(P, mouth_y, drop, width=1.0, cx=0.0):
    """Push everything below the mouth line down by `drop` (lower jaw open)."""
    P = np.array(P, float)
    if drop == 0:
        return P
    y = P[:, 1]
    k = np.clip((y - (mouth_y - 6)) / 30.0, 0, 1)
    k = k * k * (3 - 2 * k)
    side = np.clip(1 - (np.abs(P[:, 0] - cx) / (260 * width)) ** 2, 0.55, 1)
    P[:, 1] += drop * k * side
    # stretched jowls narrow a touch when the jaw hangs
    P[:, 0] = cx + (P[:, 0] - cx) * (1 - 0.06 * k * drop / 60)
    return P


# ---------------------------------------------------------------- eyes
def eye(cv, cx, cy, rx, ry, e, side=1, lash_w=4.2, skin=SKIN, skin_d=SKIN_D):
    """Small lidded eye. e: dict(lid, wide, px, py, psize, squint, angry)."""
    lid = e.get('lid', 0.42)       # fraction of eye hidden by upper lid
    wide = e.get('wide', 0.0)      # shock: lilac disc, pin pupil
    squint = e.get('squint', 0.0)  # cheek pushes up from below
    px, py = e.get('px', 0.0), e.get('py', 0.0)
    rx2 = rx * (1 + 0.65 * wide)
    ry2 = ry * (1 + 1.25 * wide)
    if lid >= 0.98:
        # closed: lid crease + lash line
        cv.ink([(cx - rx * 1.05, cy - ry * 0.1), (cx, cy + ry * 0.35), (cx + rx * 1.05, cy - ry * 0.1)],
               lash_w, INK, taper=(0.25, 0.35))
        cv.fine([(cx - rx * 0.9, cy - ry * 0.75), (cx, cy - ry * 0.95), (cx + rx * 0.9, cy - ry * 0.7)], 1.6)
        return
    white = ell(cx, cy, rx2, ry2, 20)
    if wide < 0.5:
        # almond, flattened by lids
        t = np.linspace(0, 2 * np.pi, 22, endpoint=False)
        white = np.c_[cx + rx2 * np.cos(t), cy + ry2 * np.sin(t) * np.where(np.sin(t) < 0, 0.95, 0.8)]
    cv.fill(white, LILAC, wob=0.4)
    # pupil
    pr = e.get('psize', 1.0) * (ry * 0.55 if wide < 0.5 else ry * 0.22)
    pcx = cx + px * rx2 * 0.45
    pcy = cy + py * ry2 * 0.3 + (ry * 0.15 if wide < 0.5 else 0)
    cv.fill(ell(pcx, pcy, pr, pr * 1.05, 10), INK, wob=0.2)
    if wide < 0.5:
        cv.poly(ell(pcx - pr * 0.35, pcy - pr * 0.4, pr * 0.22, pr * 0.22, 6), WHITE, 0.9)
    # upper lid (skin) covering top of eye
    top = cy - ry2 - 2
    lid_y = cy - ry2 + 2 * ry2 * lid
    if e.get('angry'):
        # lid slants down toward nose
        a = (cx - rx2 * 1.2 * side, lid_y + ry * 0.5)
        b = (cx + rx2 * 1.2 * side, lid_y - ry * 0.35)
    else:
        a = (cx - rx2 * 1.2, lid_y + ry * 0.1)
        b = (cx + rx2 * 1.2, lid_y + ry * 0.1)
    if wide < 0.5:
        lidpoly = [(cx - rx2 * 1.25, top - ry), a, (cx, lid_y - ry * 0.15 * (0 if e.get('angry') else 1)), b,
                   (cx + rx2 * 1.25, top - ry)]
        cv.fill(lidpoly, skin, wob=0.3, smooth=False)
        lash = [a, (cx, lid_y - ry * 0.12 * (0 if e.get('angry') else 1)), b]
    else:
        lash = [(cx - rx2 * 1.02, cy - ry2 * 0.35), (cx, cy - ry2 * 1.02), (cx + rx2 * 1.02, cy - ry2 * 0.35)]
    # lower lid / squint cheek
    if squint > 0:
        sy = cy + ry2 * (1 - 1.3 * squint)
        cv.fill([(cx - rx2 * 1.3, cy + ry2 * 2.2), (cx - rx2 * 1.25, sy + ry * 0.3), (cx, sy - ry * 0.25),
                 (cx + rx2 * 1.25, sy + ry * 0.3), (cx + rx2 * 1.3, cy + ry2 * 2.2)], skin, wob=0.3, smooth=False)
        cv.ink([(cx - rx2 * 1.1, sy + ry * 0.25), (cx, sy - ry * 0.25), (cx + rx2 * 1.1, sy + ry * 0.25)], 2.2,
               INK, taper=(0.3, 0.3))
    # heavy upper lashes
    cv.ink(lash, lash_w, INK, taper=(0.2, 0.15), press=0.6)
    # lid crease above
    cv.ink([(cx - rx2 * 0.95, lash[0][1] - ry * 0.55 - wide * ry), (cx, lash[1][1] - ry * 0.7 - wide * ry * 1.2),
            (cx + rx2 * 1.0, lash[2][1] - ry * 0.5 - wide * ry)], 2.0, INK, 0.9, taper=(0.35, 0.3))
    # lower rim
    cv.fine([(cx - rx2 * 0.9, cy + ry2 * 0.55), (cx, cy + ry2 * 1.02), (cx + rx2 * 0.9, cy + ry2 * 0.55)], 1.6, 0.6)


def bags(cv, cx, cy, rx, n=3, gap=7.0, w=2.0, side=1):
    for i in range(n):
        y = cy + i * gap
        s = 1 + 0.18 * i
        cv.ink([(cx - rx * s * 0.9, y), (cx - rx * 0.2, y + gap * 0.55), (cx + rx * s * 0.95, y - 1)],
               w * (1 - 0.18 * i), INK if i == 0 else FINE, 0.85 if i == 0 else 0.6, taper=(0.4, 0.4))


def brow(cv, cx, cy, half, angle, thick, color=INK, side=1, jag=True):
    """Jagged dark brow mass. angle >0 lowers the inner end (anger)."""
    rng = cv.rng()
    inner = np.array([cx - half * side, cy + angle])
    outer = np.array([cx + half * side, cy - angle * 0.4 + 2])
    mid = (inner + outer) / 2 + np.array([0, -thick * 0.5])
    top = catmull([inner + (0, -thick * 0.2), mid + (0, -thick * 0.55), outer + (0, -thick * 0.25)], False, 2)
    bot = catmull([outer + (0, thick * 0.3), mid + (0, thick * 0.5), inner + (0, thick * 0.55)], False, 2)
    if jag:
        top = top + np.c_[np.zeros(len(top)), -np.abs(rng.normal(0, thick * 0.14, len(top)))]
    cv.fill(np.vstack([top, bot]), color, wob=0.6, smooth=False)
    for i in range(int(half / 4)):
        t = rng.uniform(0, 1)
        p = lerp(inner, outer, t) + (0, rng.uniform(-thick * 0.5, thick * 0.2))
        d = np.array([side * 6, -4 - 3 * (1 - t)])
        cv.ink([p, p + d], 1.6, color, 0.9, taper=(0.3, 0.6))


# ---------------------------------------------------------------- mouth
def teeth_row(cv, x0, x1, y_edge, depth, up=True, n=None, gap_col=MOUTH_DARK):
    """Individual teeth hanging from (up=True) or standing on an edge."""
    rng = cv.rng()
    n = n or max(3, int((x1 - x0) / 13))
    xs = np.linspace(x0, x1, n + 1)
    for i in range(n):
        a, b = xs[i] + 0.7, xs[i + 1] - 0.7
        mid = (a + b) / 2
        edge_mid = (y_edge(a) + y_edge(b)) / 2
        d = depth * (0.85 + 0.25 * np.sin(np.pi * (i + 0.5) / n)) * rng.uniform(0.85, 1.05)
        s = 1 if up else -1
        P = [(a, y_edge(a) - s * 2), (b, y_edge(b) - s * 2), (b - 0.6, edge_mid + s * d * 0.8),
             (mid, edge_mid + s * d), (a + 0.6, edge_mid + s * d * 0.8)]
        cv.fill(P, TOOTH, wob=0.25)
        cv.fine([(b - 0.3, y_edge(b)), (b - 0.6, edge_mid + s * d * 0.85)], 1.1, 0.7)


def mouth(cv, cx, cy, half, m, skin_d=SKIN_D):
    """m: dict(kind, open, smile). kinds: closed, smirk, open, grin, frown, o."""
    kind = m.get('kind', 'closed')
    op = m.get('open', 0.0)        # opening height in units
    smile = m.get('smile', 0.0)    # corner lift
    lx, rx = cx - half, cx + half
    if kind in ('closed', 'smirk', 'frown'):
        lift_l = smile * (0.4 if kind == 'smirk' else 1.0)
        lift_r = smile * (1.4 if kind == 'smirk' else 1.0)
        if kind == 'frown':
            lift_l = lift_r = -abs(smile or 6)
        pts = [(lx, cy - lift_l), (cx - half * 0.3, cy + 1.5), (cx + half * 0.3, cy + 1.5), (rx, cy - lift_r)]
        cv.ink(pts, 3.6, INK, taper=(0.3, 0.3))
        cv.fine([(cx - half * 0.45, cy + 9), (cx, cy + 11), (cx + half * 0.45, cy + 9)], 2.0, 0.55)
        for x, lf in ((lx, lift_l), (rx, lift_r)):
            cv.fine([(x, cy - lf - 4), (x + (3 if x < cx else -3), cy - lf + 3)], 1.6, 0.7)
        return
    if kind == 'o':
        w = half * 0.55
        o = ell(cx, cy + op * 0.5, w, op * 0.55 + 4, 16)
        cv.fill(o, MOUTH_DARK, wob=0.3)
        cv.fill(ell(cx, cy + op * 0.85, w * 0.6, op * 0.18 + 1.5, 10), TONGUE, wob=0.2)
        cv.outline(o, 3.0, pieces=2)
        cv.ink(ell(cx, cy + op * 0.5, w + 3, op * 0.55 + 7, 16)[[9, 10, 11, 12, 13, 14, 15, 0]], 2.2,
               skin_d, 0.9, smooth=True)
        return
    # open / grin: upper lip edge + lower lip edge, dark inside, teeth, tongue
    if kind == 'grin':
        lift = smile or 18
        def up_edge(x):
            u = (x - cx) / half
            return cy - lift * u * u + 2
        def lo_edge(x):
            u = (x - cx) / half
            return cy - lift * u * u + op * (1 - u * u) ** 0.8
    else:
        sag = m.get('sag', 0.0)
        def up_edge(x):
            u = (x - cx) / half
            return cy - smile * u * u + sag * (1 - u * u) * 0.3
        def lo_edge(x):
            u = (x - cx) / half
            return cy - smile * u * u + op * (1 - u * u) ** 0.65
    xs = np.linspace(lx, rx, 24)
    U = np.c_[xs, [up_edge(x) for x in xs]]
    Lw = np.c_[xs[::-1], [lo_edge(x) for x in xs[::-1]]]
    hole = np.vstack([U, Lw])
    # lip rims (darker skin ring)
    rim = np.vstack([U + (0, -5), Lw + (0, 6)])
    cv.fill(rim, skin_d, wob=0.3, smooth=False)
    cv.fill(hole, MOUTH_DARK, wob=0.2, smooth=False)
    with cv.clip(hole):
        if kind == 'grin':
            # gums above teeth
            G = np.vstack([U + (0, -3), np.c_[xs[::-1], [up_edge(x) + op * 0.22 for x in xs[::-1]]]])
            cv.poly(G, GUM)
            teeth_row(cv, lx + half * 0.18, rx - half * 0.18, lambda x: up_edge(x) + op * 0.17,
                      op * 0.36, up=True)
            teeth_row(cv, lx + half * 0.3, rx - half * 0.3, lambda x: lo_edge(x) - 1, op * 0.22, up=False,
                      n=max(3, int(half * 1.4 / 13)))
        else:
            teeth_row(cv, lx + half * 0.22, rx - half * 0.22, lambda x: up_edge(x) - 1,
                      min(12, op * 0.28 + 3), up=True)
            if op > 18:
                teeth_row(cv, lx + half * 0.32, rx - half * 0.32, lambda x: lo_edge(x) + 1,
                          min(9, op * 0.16 + 2), up=False)
            tg = ell(cx, lo_edge(cx) - op * 0.12, half * 0.55, op * 0.28 + 2, 16)
            cv.poly(blob_poly(tg, 0.4, cv.rng()), TONGUE)
            cv.fine([(cx, lo_edge(cx) - op * 0.3), (cx + 1, lo_edge(cx) - op * 0.05)], 1.4, 0.5)
    cv.ink(U, 3.4, INK, taper=(0.15, 0.15))
    cv.ink(Lw, 2.8, INK, 0.9, taper=(0.2, 0.2))
    cv.fine(Lw + (0, 9), 2.0, 0.45)


# ---------------------------------------------------------------- nose
def nose(cv, cx, cy, w, h, skin, skin_d, skin_l, flare=0.0, hook=0.0):
    """Bulbous nose: bridge line, ball, wings, nostrils."""
    tip = (cx + hook, cy)
    ball = ell(cx + hook * 0.6, cy - h * 0.12, w * 0.55, h * 0.36, 16)
    wl = ell(cx - w * (0.55 + 0.08 * flare), cy + h * 0.02, w * 0.3 * (1 + 0.3 * flare), h * 0.24, 12)
    wr = ell(cx + w * (0.55 + 0.08 * flare), cy + h * 0.02, w * 0.3 * (1 + 0.3 * flare), h * 0.24, 12)
    for p in (wl, wr):
        cv.fill(p, skin, wob=0.3)
    cv.fill(ball, skin, wob=0.3)
    # shadow under nose / on far side
    cv.fill([(cx - w * 0.7, cy + h * 0.2), (cx, cy + h * 0.34), (cx + w * 0.8, cy + h * 0.18),
             (cx + w * 0.6, cy + h * 0.42), (cx - w * 0.5, cy + h * 0.42)], skin_d, wob=0.3, op=0.9)
    cv.fill(ell(cx + w * 0.3, cy - h * 0.05, w * 0.22, h * 0.28, 10), skin_d, wob=0.2, op=0.7)
    cv.fill(ell(cx - w * 0.15 + hook * 0.5, cy - h * 0.28, w * 0.2, h * 0.13, 10), skin_l, wob=0.2)
    # nostrils
    for s in (-1, 1):
        n = ell(cx + s * w * (0.32 + 0.05 * flare), cy + h * 0.2, w * (0.11 + 0.08 * flare), h * (0.07 + 0.05 * flare),
                10, rot=-s * 0.4)
        cv.fill(n, MOUTH_DARK, wob=0.1)
    # ink
    cv.ink([(cx - w * 0.85, cy + h * 0.05), (cx - w * 0.82, cy + h * 0.25), (cx - w * 0.45, cy + h * 0.33),
            (cx, cy + h * 0.38)], 3.0, taper=(0.3, 0.4))
    cv.ink([(cx + w * 0.88, cy + h * 0.0), (cx + w * 0.85, cy + h * 0.25), (cx + w * 0.45, cy + h * 0.33)],
           3.0, taper=(0.3, 0.4))
    cv.ink([(cx - w * 0.25, cy - h * 0.95), (cx - w * 0.45, cy - h * 0.45), (cx - w * 0.55, cy - h * 0.1)],
           2.4, op=0.9, taper=(0.5, 0.3))
    cv.ink([(cx + w * 0.55, cy - h * 0.4), (cx + w * 0.6, cy - h * 0.1)], 2.0, op=0.8, taper=(0.4, 0.4))
    stipple(cv, ball, 120, (0.5, 1.0), FINE, 0.5)


# ---------------------------------------------------------------- hands
def finger(base, ang, lens, bends, widths):
    """Centerline + left/right sides of a jointed finger."""
    pts = [np.asarray(base, float)]
    a = ang
    for L, b in zip(lens, bends):
        a += b
        pts.append(pts[-1] + np.array([np.cos(a), np.sin(a)]) * L)
    pts = np.array(pts)
    return pts, a


def finger_poly(c, widths, tip_round=True):
    left, right = [], []
    n = len(c)
    for i in range(n):
        if i == 0:
            d = c[1] - c[0]
        elif i == n - 1:
            d = c[-1] - c[-2]
        else:
            d = c[i + 1] - c[i - 1]
        d = d / (np.linalg.norm(d) + 1e-9)
        nr = np.array([-d[1], d[0]])
        w = widths[min(i, len(widths) - 1)] * (1.12 if 0 < i < n - 1 else 1.0)
        left.append(c[i] + nr * w / 2)
        right.append(c[i] - nr * w / 2)
    d = c[-1] - c[-2]
    d = d / np.linalg.norm(d)
    tip = c[-1] + d * widths[-1] * 0.45
    return np.vstack([left, [tip], right[::-1]]), d


def hand(key, pose='open', dark=False, ring=False, size=1.0, chubby=1.0, mirror=False):
    """Hand in local units, wrist at (0,0), fingers toward +y.

    poses: open, fist, grip, point, rest, pinch.  One hand lit, one dark.
    """
    cv = Cv(('hand2', key, pose, dark, ring, size, chubby, mirror))
    sk = SKIN_D if dark else SKIN
    sk_d = mix(SKIN_D, BRICK_D, 0.45) if dark else SKIN_D
    sk_l = SKIN if dark else SKIN_L
    NAIL = mix(INK, BRICK_D, 0.35)
    sg = -1 if mirror else 1
    k = np.array([sg * size * chubby, size])
    def T(P):
        return np.asarray(P, float) * k
    palm = T([(-17, -2), (17, -2), (25, 18), (28, 42), (20, 52), (-16, 54), (-27, 44), (-26, 20)])
    knuck = T([(-17, 50), (-6, 53), (6, 53), (17, 49)])
    wid = np.array([11.5, 10.5, 9.5]) * size * chubby
    def draw_finger(c, w, nm, nail=True):
        cv.sub(nm)
        P, d = finger_poly(c, w)
        cv.fill(P, sk, wob=0.4)
        cv.outline(P, 2.6, pieces=2)
        for j in range(1, len(c) - 1):
            dd = c[j + 1] - c[j - 1]
            dd /= np.linalg.norm(dd)
            nr = np.array([-dd[1], dd[0]])
            ww = w[min(j, len(w) - 1)] * 0.36
            cv.fine([c[j] - nr * ww + dd * 1.5, c[j] + dd * 3.0, c[j] + nr * ww + dd * 1.5], 1.5, 0.75)
            cv.fine([c[j] - nr * ww * 0.6 - dd * 2.5, c[j] + nr * ww * 0.5 - dd * 2.0], 1.2, 0.5)
        cv.poly(ell(*(c[0] + (c[1] - c[0]) * 0.15), w[0] * 0.24, w[0] * 0.15, 8), sk_l, 0.9)
        if nail:
            tip = c[-1]
            nr = np.array([-d[1], d[0]])
            cv.fill([tip - nr * w[-1] * 0.3 - d * 2.5, tip - nr * w[-1] * 0.26 + d * 3.4,
                     tip + nr * w[-1] * 0.26 + d * 3.4, tip + nr * w[-1] * 0.3 - d * 2.5], NAIL, wob=0.15)
    def chain(base, ang, lens, bends):
        c, _ = finger(base, ang, np.array(lens) * size, bends, None)
        return c
    down = np.pi / 2
    fingers = []
    if pose in ('open', 'rest', 'point', 'pinch'):
        if pose == 'open':
            angs = [0.22, 0.06, -0.08, -0.24]
            bends = [(0, 0.06, 0.06)] * 4
        elif pose == 'rest':
            angs = [0.12, 0.03, -0.05, -0.14]
            bends = [(0.1, 0.35, 0.3)] * 4
        elif pose == 'point':
            angs = [0.05, 0, 0, 0]
            bends = [(0, 0.04, 0.04), (0.4, 1.5, 1.2), (0.4, 1.5, 1.2), (0.4, 1.5, 1.2)]
        else:
            angs = [0.15, 0.05, -0.05, -0.15]
            bends = [(0.3, 0.6, 0.5), (0.5, 0.9, 0.6), (0.6, 1.0, 0.7), (0.7, 1.0, 0.7)]
        lens = [(21, 15, 12), (23, 16, 13), (22, 15, 12), (17, 12, 10)]
        for i in range(4):
            c = chain(knuck[i] - T([(0, 6)])[0], down + sg * angs[i], lens[i], [sg * b for b in bends[i]])
            fingers.append((c, wid * (0.88 if i == 3 else 1.0)))
        cv.sub('palm')
        cv.fill(palm, sk, wob=0.5)
        cv.outline(palm, 2.8, pieces=2)
        for i, (c, w) in enumerate(fingers):
            draw_finger(c, w, f'f{i}')
    else:
        # fist / grip: back of hand, a row of folded fingers, thumb across
        cv.sub('palm')
        cv.fill(palm, sk, wob=0.5)
        cv.outline(palm, 2.8, pieces=2)
        drop = 18 if pose == 'fist' else 22
        for i in range(4):
            cv.sub(f'fold{i}')
            x0 = knuck[i][0]
            hw = wid[0] * (0.48 if i < 3 else 0.42)
            yb = knuck[i][1] - 4
            blk = np.array([(x0 - hw, yb), (x0 + hw, yb), (x0 + hw * 1.02, yb + drop * size * 0.7),
                            (x0 + hw * 0.6, yb + drop * size), (x0 - hw * 0.6, yb + drop * size),
                            (x0 - hw * 1.02, yb + drop * size * 0.7)])
            cv.fill(blk, sk, wob=0.3)
            cv.outline(blk, 2.4, pieces=2)
            cv.poly(ell(x0, yb + 3, hw * 0.55, 3.5 * size, 8), sk_l, 0.9)
            cv.fine([(x0 - hw * 0.6, yb + drop * size * 0.45), (x0, yb + drop * size * 0.52),
                     (x0 + hw * 0.6, yb + drop * size * 0.45)], 1.4, 0.7)
            if pose == 'grip':
                tip = np.array([x0, yb + drop * size])
                cv.fill([tip + T([(-3.5, -3)])[0], tip + T([(3.5, -3)])[0], tip + T([(3, 1.5)])[0],
                         tip + T([(-3, 1.5)])[0]], NAIL, wob=0.1)
    cv.sub('marks')
    cv.fill(T([(9, 4), (20, 6), (26, 22), (26, 42), (16, 48)]), sk_d, wob=0.3, op=0.8)
    for x in (-9, 0, 9):
        cv.fine(T([(x * 0.7, 12), (x, 40)]), 1.4, 0.4)
    stipple(cv, palm, 22, (0.5, 0.9), FINE, 0.4)
    cv.sub('thumb')
    if pose in ('fist', 'grip'):
        tc = chain(T([(-24, 26)])[0], down + sg * 0.15, (14, 12), [0, -sg * 1.25])
    elif pose == 'pinch':
        tc = chain(T([(-24, 26)])[0], down + sg * 0.55, (17, 14), [0, -sg * 0.35])
    else:
        tc = chain(T([(-24, 24)])[0], down + sg * 0.85, (17, 14), [-sg * 0.1, -sg * 0.15])
    draw_finger(tc, np.array([14, 12.5]) * size * chubby, 'thumb')
    if ring:
        cv.sub('ring')
        if pose in ('fist', 'grip'):
            p = knuck[3] + T([(0, 6)])[0]
            band = [p + T([(-6, -3)])[0], p + T([(6, -3)])[0], p + T([(6, 3)])[0], p + T([(-6, 3)])[0]]
        else:
            c = fingers[3][0]
            p = lerp(c[0], c[1], 0.5)
            dd = (c[1] - c[0]) / np.linalg.norm(c[1] - c[0])
            nr = np.array([-dd[1], dd[0]])
            ww = wid[0] * 0.5
            band = [p - nr * ww - dd * 3, p + nr * ww - dd * 3, p + nr * ww + dd * 3, p - nr * ww + dd * 3]
        cv.fill(band, GOLD, wob=0.15)
        cv.outline(band, 1.8, pieces=1)
        pc = np.mean(band, 0)
        cv.fill(ell(pc[0], pc[1], 5.5 * size, 4.5 * size, 8), BRICK, wob=0.15)
        cv.poly(ell(pc[0] - 1.5, pc[1] - 1.5, 1.5, 1.5, 6), WHITE)
    return cv
