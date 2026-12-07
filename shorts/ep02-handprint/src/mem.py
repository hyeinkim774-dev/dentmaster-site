"""Memories that glow in the panel's reflection: drawn as warm light figures with
thin lilac lines, composited twice (blurred glow + crisp) in the shots."""
import math

import numpy as np

import _ep1  # noqa: F401
from ink import Cv, ell, lerp, stipple, ticks, stroke_poly, blob_poly, catmull, dash_row, rng_for
from palette import *
from props2 import van_outline, WIN, VWHEELS, rect

MEM = mix(WHITE, OCHRE_L, 0.3)
MEM2 = mix(WHITE, LILAC, 0.45)
MEM3 = mix(OCHRE_L, BRICK_L, 0.35)
ML = mix(LILAC_D, COBALT_D, 0.35)


def limb(cv, a, b, c, w, color=MEM):
    cv.ink([a, b, c], w, color, taper=(0.05, 0.05), press=0.05, smooth=False)
    cv.ink([a, b, c], 2.2, ML, 0.7, taper=(0.3, 0.3), smooth=False)


def ik2(hip, foot, l1, l2, bend=1):
    hip, foot = np.asarray(hip, float), np.asarray(foot, float)
    d = foot - hip
    L = min(np.linalg.norm(d), l1 + l2 - 1)
    th = math.atan2(d[1], d[0])
    al = math.acos(max(-1, min(1, (l1 * l1 + L * L - l2 * l2) / (2 * l1 * L))))
    k = hip + l1 * np.array([math.cos(th - bend * al), math.sin(th - bend * al)])
    return k


def wheel_mem(cv, c, r, ang):
    cv.ink(np.vstack([ell(c[0], c[1], r, r, 24), ell(c[0], c[1], r, r, 24)[:3]]), 7, MEM, smooth=False)
    cv.ink(np.vstack([ell(c[0], c[1], r, r, 24), ell(c[0], c[1], r, r, 24)[:3]]), 2.0, ML, 0.7, smooth=False)
    for i in range(6):
        a = ang + i * math.pi / 3
        cv.ink([c, (c[0] + r * math.cos(a), c[1] + r * math.sin(a))], 1.8, MEM2, 0.9)
    cv.poly(ell(c[0], c[1], 6, 6, 8), MEM, 1.0)


# ------------------------------------------------------------------ 1. girl on a bike (riding right)
def girl_bike(k=0):
    cv = Cv(('mem_bike', k % 8))
    th = 2 * math.pi * (k % 8) / 8
    cv.sub('bike')
    rh, fh, cr = np.array([-80.0, 0]), np.array([84.0, 0]), np.array([-6.0, 4])
    seat, head = np.array([-34.0, -86]), np.array([58.0, -82])
    for a, b in ((rh, seat), (seat, cr), (cr, rh), (cr, head), (seat, head), (head, fh)):
        cv.ink([a, b], 6, MEM3, taper=(0.02, 0.02), press=0.05)
    wheel_mem(cv, rh, 56, th * 0.8)
    wheel_mem(cv, fh, 56, th * 0.8)
    cv.ink([head, head + (6, -30), head + (-14, -36)], 5, MEM)
    # basket with a flower
    bk = np.array([(64, -76), (112, -76), (106, -40), (70, -40)], float)
    cv.shape(bk, MEM2, 2.2, wob=0.3, line=ML)
    cv.poly(ell(94, -86, 12, 12, 10), MEM3, 1.0)
    cv.sub('girl')
    hip = seat + (2, -8)
    for side, ph in ((0, th + math.pi), (1, th)):
        pedal = cr + 26 * np.array([math.cos(ph), math.sin(ph)])
        knee = ik2(hip, pedal, 58, 58, bend=1)
        limb(cv, hip, knee, pedal, 14 if side else 12, MEM if side else MEM2)
    dress = np.array([(-48, -86), (-10, -86), (6, -120), (-6, -170), (-34, -172), (-50, -128)], float)
    cv.shape(dress, MEM3, 2.4, wob=0.3, line=ML)
    sh = np.array([-18.0, -164])
    hand = head + (-6, -28)
    el = ik2(sh, hand, 44, 44, bend=-1)
    limb(cv, sh, el, hand, 11)
    hd = ell(-14, -206, 30, 32, 18)
    cv.shape(hd, MEM, 2.4, wob=0.3, line=ML)
    flow = 4 * math.sin(th * 2)
    for dy in (-226, -196):
        cv.shape(ell(-52 - abs(flow), dy + flow, 16, 9, 10, rot=0.3), MEM2, 2.0, wob=0.2, line=ML)
    cv.fill(np.array([(-44, -214), (-30, -236), (4, -238), (16, -220), (-14, -222)]), MEM2, wob=0.2)
    cv.ink([(6, -206), (10, -204)], 3, ML)
    cv.ink([(0, -190), (8, -188), (14, -192)], 2.2, ML)
    return cv


# ------------------------------------------------------------------ simple man (for movers, ball kid, father)
def man(cv, x, y, s=1.0, k=0, cap=True, lean=0.0, arms=None, big=True, color=MEM2):
    """Glow figure, feet at (x, y), facing right. arms: list of hand targets (world) or None."""
    ph = math.sin(k * math.pi / 2)
    hip = np.array([x, y - 150 * s])
    for side, a in ((0, ph), (1, -ph)):
        foot = np.array([x + 40 * a * s, y])
        knee = ik2(hip, foot, 80 * s, 80 * s, bend=-1)
        limb(cv, hip, knee, foot, 24 * s, MEM if side else MEM2)
    w = 70 * s if big else 52 * s
    sh = np.array([x + lean * 60 * s, y - 330 * s])
    torso = np.array([hip + (-w, 0), hip + (w, 0), sh + (w * 0.9, 0), sh + (w * 0.5, -20 * s),
                      sh + (-w * 0.5, -20 * s), sh + (-w * 0.9, 0)])
    cv.shape(torso, color, 2.6, wob=0.4, line=ML)
    hc = sh + (10 * s, -70 * s)
    cv.shape(ell(hc[0], hc[1], 46 * s, 50 * s, 18), MEM, 2.6, wob=0.3, line=ML)
    if cap:
        c = np.array([hc + (-46 * s, -10 * s), hc + (-40 * s, -44 * s), hc + (0, -58 * s), hc + (40 * s, -44 * s),
                      hc + (46 * s, -10 * s)])
        cv.shape(c, MEM3, 2.2, wob=0.2, line=ML)
        cv.ink([hc + (40 * s, -14 * s), hc + (82 * s, -8 * s)], 8 * s, MEM3)
    cv.ink([hc + (20 * s, -6 * s), hc + (30 * s, -8 * s)], 3, ML)
    cv.ink([hc + (14 * s, 18 * s), hc + (30 * s, 20 * s)], 3, ML)
    for i, t in enumerate(arms or []):
        s0 = sh + ((-1) ** i * w * 0.6, 10 * s)
        el = ik2(s0, t, 90 * s, 90 * s, bend=1)
        limb(cv, s0, el, np.asarray(t, float), 20 * s, MEM if i else MEM2)
        cv.poly(ell(t[0], t[1], 14 * s, 16 * s, 10), MEM, 1.0)
    return hc


# ------------------------------------------------------------------ 2. moving day: wardrobe
def movers(k=0, tilt=0.0):
    cv = Cv(('mem_movers', k % 4, round(tilt, 1)))
    cv.sub('ward')
    a = math.radians(-12 + tilt)
    c, s_ = math.cos(a), math.sin(a)
    Rm = np.array([[c, -s_], [s_, c]])
    box = np.array([(-110, -380), (110, -380), (110, 0), (-110, 0)], float) @ Rm.T + (40, -10)
    cv.shape(box, MEM3, 3.0, wob=0.3, line=ML, smooth=False)
    mid = (np.array([0.0, -380]) @ Rm.T + (40, -10), np.array([0.0, 0]) @ Rm.T + (40, -10))
    cv.ink(list(mid), 2.6, ML, 0.9)
    for sx in (-20, 20):
        p = np.array([sx, -190.0]) @ Rm.T + (40, -10)
        cv.poly(ell(p[0], p[1], 7, 7, 8), MEM, 1.0)
    mir = np.array([(30, -350), (90, -350), (90, -40), (30, -40)], float) @ Rm.T + (40, -10)
    cv.poly(mir, MEM2, 0.9)
    cv.ink([mir[0] + (10, 30), mir[3] + (30, -60)], 3, WHITE, 0.9)
    cv.sub('men')
    bl = np.array([-110.0, 0]) @ Rm.T + (40, -10)
    tr = np.array([110.0, -380]) @ Rm.T + (40, -10)
    br = np.array([110.0, 0]) @ Rm.T + (40, -10)
    man(cv, -200, 260, 0.9, k, cap=True, arms=[bl + (10, -20), bl + (30, -60)])
    man(cv, 300, 270, 0.8, k + 1, cap=False, big=False, arms=[br + (-10, -40), br + (-30, -80)], color=MEM)
    cv.sub('boxes')
    for (x, y, w, h) in ((-420, 270, 160, 120), (-400, 150, 130, 110)):
        b = rect(x, y - h, x + w, y)
        cv.shape(b, MEM2, 2.4, wob=0.3, line=ML, smooth=False)
        cv.ink([(x, y - h + 20), (x + w, y - h + 20)], 2.0, ML, 0.7)
    return cv, tr


# ------------------------------------------------------------------ 3. neighbourhood football
def kid_kick(k=0):
    cv = Cv(('mem_kid', k))
    cv.sub('kid')
    hip = np.array([0.0, -120])
    stand = np.array([-20.0, 0])
    kick = np.array([90.0, -50]) if k else np.array([-70.0, -30])
    kn = ik2(hip, stand, 62, 62, -1)
    limb(cv, hip, kn, stand, 18, MEM2)
    kn2 = ik2(hip, kick, 62, 62, -1 if k else 1)
    limb(cv, hip, kn2, kick, 18, MEM)
    shorts = np.array([(-30, -150), (30, -150), (40, -100), (-36, -100)], float)
    cv.shape(shorts, MEM3, 2.2, wob=0.2, line=ML)
    torso = np.array([(-34, -150), (34, -150), (30, -250), (-30, -250)], float)
    cv.shape(torso, MEM2, 2.4, wob=0.3, line=ML)
    cv.text(0, -180, '7', 50, ML, font='NanumSquareRound', weight='bold', op=0.8)
    for sgn in (-1, 1):
        sh = np.array([sgn * 28.0, -240])
        hd = sh + (sgn * 70, -40 if sgn > 0 else 20)
        el = ik2(sh, hd, 44, 44, sgn)
        limb(cv, sh, el, hd, 12, MEM)
    h = ell(4, -294, 36, 38, 16)
    cv.shape(h, MEM, 2.4, wob=0.3, line=ML)
    cv.fill(np.array([(-34, -300), (-30, -330), (0, -340), (34, -326), (36, -304), (10, -318)]), MEM3, wob=0.2)
    cv.ink([(16, -296), (22, -294)], 3, ML)
    cv.ink([(10, -276), (26, -272)], 2.6, ML)
    return cv


def ball(rot=0):
    cv = Cv(('mem_ball', rot % 6))
    cv.sub('b')
    b = ell(0, 0, 60, 60, 26)
    cv.shape(b, MEM, 3.0, wob=0.2, line=ML)
    with cv.clip(b):
        a0 = rot * math.pi / 9
        for i in range(5):
            a = a0 + i * 2 * math.pi / 5
            c = np.array([math.cos(a), math.sin(a)]) * 44
            pent = ell(c[0], c[1], 16, 16, 5, rot=a)
            cv.poly(pent, ML, 0.75)
        cv.poly(ell(0, 0, 18, 18, 5, rot=a0), ML, 0.75)
    cv.ink([(-30, -36), (-12, -48)], 5, WHITE, 0.9)
    return cv


# ------------------------------------------------------------------ 4. snow: father pushing the van
def mem_snow_bg():
    cv = Cv(('mem_snow_bg',))
    cv.sub('sky')
    cv.poly(rect(-1500, -2400, 1500, 1300), mix(COBALT_D, LILAC_D, 0.45))
    with cv.group(1.0, blur=90):
        cv.poly(ell(700, -1500, 500, 380, 30), MEM, 0.35)
        cv.poly(ell(-900, -500, 600, 300, 30), LILAC, 0.25)
    cv.sub('houses')
    for i, x in enumerate(range(-1500, 1500, 330)):
        h = 520 + (i * 137 % 260)
        hs = np.array([(x, -200), (x, -200 - h), (x + 150, -200 - h - 120), (x + 300, -200 - h), (x + 300, -200)],
                      float)
        cv.shape(hs, mix(COBALT_D, INK, 0.3), 3.0, wob=0.4, line=ML, smooth=False)
        cv.fill(np.array([(x - 10, -200 - h + 6), (x + 150, -200 - h - 128), (x + 310, -200 - h + 6),
                          (x + 290, -200 - h + 30), (x + 150, -200 - h - 96), (x + 10, -200 - h + 30)]),
                MEM2, wob=0.4, smooth=False)
        for wy in (-200 - h + 120, -200 - h + 300):
            if wy < -260:
                w = rect(x + 60 + (i % 2) * 90, wy, x + 140 + (i % 2) * 90, wy + 90)
                cv.poly(w, MEM3 if (i + wy) % 3 else MEM, 0.9)
    cv.sub('lamp')
    cv.ink([(-760, -200), (-760, -1100), (-700, -1160)], 14, mix(COBALT_D, INK, 0.4))
    with cv.group(1.0, blur=40):
        cv.poly(ell(-700, -1130, 120, 90, 20), MEM, 0.6)
        cv.poly(np.array([(-720, -1130), (-680, -1130), (-400, 400), (-1000, 400)]), MEM, 0.12)
    cv.poly(ell(-700, -1140, 26, 16, 12), WHITE, 1.0)
    cv.sub('ground')
    gr = np.array([(-1500, -260), (-600, -240), (400, -220), (1500, -250), (1500, 1300), (-1500, 1300)], float)
    cv.fill(gr, mix(WHITE, LILAC, 0.25), wob=1.5, smooth=False)
    with cv.clip(gr):
        cv.poly(np.array([(-1500, 200), (1500, 120), (1500, 1300), (-1500, 1300)]), mix(LILAC, WHITE, 0.2), 1.0)
        for y in (60, 110):
            cv.ink([(-1500, y), (1500, y - 40)], 18, mix(LILAC_D, LILAC, 0.5), 0.6)
        stipple(cv, gr, 3, (1, 3), WHITE, 0.9)
    return cv, (-1500, -2400, 1500, 1300)


def mem_van(push=0.0):
    """The van, side view, in memory light; snow on the roof."""
    cv = Cv(('mem_van', round(push, 2)))
    O = van_outline()
    cv.sub('body')
    cv.shape(O, mix(OCHRE, LILAC, 0.35), 3.4, wob=0.6, line=ML)
    with cv.clip(O):
        cv.poly(rect(-900, -780, 900, -444), mix(CREAM, LILAC, 0.3), 1.0)
        cv.poly(np.array([(-900, -250), (900, -236), (900, 20), (-900, 20)]), mix(OCHRE_D, LILAC_D, 0.45), 1.0)
        cv.ink([(-800, -438), (810, -438)], 10, mix(BRICK, LILAC, 0.35))
    for k_, g in WIN.items():
        cv.shape(g, mix(INTERIOR_MEM, LILAC, 0.2), 2.4, wob=0.2, line=ML, smooth=False)
    cv.sub('snow')
    cv.fill(np.array([(-560, -760), (-460, -796), (0, -806), (660, -800), (760, -770), (700, -760), (0, -770),
                      (-460, -762)]), WHITE, wob=1.0)
    for wx, wy in VWHEELS:
        cv.shape(ell(wx, wy, 104, 104, 24), mix(INK, LILAC_D, 0.5), 3.0, wob=0.4, line=ML)
        cv.poly(ell(wx, wy, 60, 60, 20), mix(LILAC, WHITE, 0.3), 1.0)
    return cv


INTERIOR_MEM = mix(COBALT_D, LILAC_D, 0.5)


def girl_window(wave=0):
    cv = Cv(('mem_girlwin', wave))
    cv.sub('g')
    h = ell(0, 0, 44, 46, 18)
    for s in (-1, 1):
        cv.shape(ell(s * 50, -10, 16, 22, 10), MEM3, 2.0, wob=0.2, line=ML)
    cv.shape(h, MEM, 2.4, wob=0.3, line=ML)
    cv.fill(np.array([(-44, -10), (-36, -40), (0, -50), (36, -40), (44, -10), (20, -24), (-20, -24)]), MEM3,
            wob=0.2)
    for s in (-1, 1):
        cv.ink([(s * 16 - 5, 2), (s * 16 + 5, 2)], 3.4, ML)
    cv.ink([(-12, 20), (0, 28), (12, 20)], 3, ML)
    a = math.radians(-30 + 30 * wave)
    hand = np.array([70 + 30 * math.sin(a), -60 - 30 * math.cos(a)])
    cv.ink([(30, 40), hand], 14, MEM)
    cv.shape(ell(hand[0], hand[1], 16, 18, 10), MEM, 2.0, wob=0.2, line=ML)
    return cv


def father_push(k=0):
    """Father in a padded jacket, side on facing left, leaning in with both palms on the van's back."""
    cv = Cv(('mem_father', k % 4))
    ph = [0, 1, 0, -1][k % 4]
    cv.sub('legs')
    hip = np.array([120.0, -300])
    for side, fx in ((0, 250 + 30 * ph), (1, 330 - 30 * ph)):
        foot = np.array([fx, 0.0])
        knee = ik2(hip, foot, 160, 160, bend=1)
        limb(cv, hip, knee, foot, 46, MEM2 if side else MEM)
        cv.shape(ell(fx - 20, -10, 44, 20, 12), mix(LILAC_D, INK, 0.3), 2.0, wob=0.2, line=ML)
    cv.sub('body')
    sh = np.array([-30.0, -560])
    jacket = np.array([hip + (60, 20), hip + (-60, 30), sh + (-70, 20), sh + (-40, -40), sh + (60, -50),
                       sh + (110, 10), hip + (100, -60)], float)
    J = cv.fill(jacket, MEM2, wob=0.6)
    with cv.clip(J):
        for t in np.linspace(0.15, 0.85, 5):
            a, b = lerp(hip + (-80, 30), sh + (-80, 20), t), lerp(hip + (120, 0), sh + (120, -40), t)
            cv.ink([a, (a + b) / 2 + (0, 10), b], 2.2, ML, 0.6)
    cv.outline(J, 2.8, ML, pieces=3)
    hd = sh + (-40, -110)
    cv.shape(ell(hd[0], hd[1], 64, 70, 18), MEM, 2.8, wob=0.3, line=ML)
    cap = np.array([hd + (-66, -10), hd + (-50, -66), hd + (10, -84), hd + (66, -44), hd + (68, -4)])
    cv.shape(cap, MEM3, 2.4, wob=0.3, line=ML)
    cv.shape(ell(hd[0] + 26, hd[1] - 92, 24, 22, 12), MEM, 2.0, wob=0.3, line=ML)
    cv.ink([hd + (-54, -6), hd + (-36, -4)], 4, ML)
    cv.ink([hd + (-70, 26), hd + (-44, 30)], 5, ML)
    scarf = np.array([sh + (-60, -20), sh + (40, -30), sh + (60, 10), sh + (-50, 20)], float)
    cv.shape(scarf, MEM3, 2.2, wob=0.3, line=ML)
    cv.sub('arms')
    for i, ty in enumerate((-640, -520)):
        s0 = sh + (20 - i * 40, 0)
        hand = np.array([-200.0, ty + 4 * ph])
        el = ik2(s0, hand + (40, 0), 120, 120, bend=-1)
        limb(cv, s0, el, hand + (40, 0), 40, MEM if i else MEM2)
        cv.shape(np.array([hand + (0, -40), hand + (34, -30), hand + (44, 20), hand + (6, 34)]), MEM, 2.2, wob=0.2,
                 line=ML)
    return cv


# ------------------------------------------------------------------ 5. Park's wife hands him the lunchbox
def wife_mem():
    cv = Cv(('mem_wife',))
    cv.sub('w')
    body = np.array([(-200, 400), (-170, 120), (-90, 40), (90, 40), (170, 120), (200, 400)], float)
    cv.shape(body, MEM2, 3.0, wob=0.4, line=ML)
    apron = np.array([(-100, 120), (100, 120), (120, 400), (-120, 400)], float)
    cv.shape(apron, MEM, 2.6, wob=0.4, line=ML)
    cv.ink([(-100, 130), (-150, 110)], 6, MEM3)
    hd = ell(0, -60, 84, 96, 20)
    cv.shape(hd, MEM, 3.0, wob=0.3, line=ML)
    cv.fill(np.array([(-90, -60), (-80, -130), (0, -160), (80, -130), (90, -60), (40, -110), (-40, -110)]),
            mix(ML, LILAC_D, 0.4), wob=0.3)
    cv.shape(ell(0, -170, 46, 36, 14), mix(ML, LILAC_D, 0.4), 2.4, wob=0.3, line=ML)
    for s in (-1, 1):
        cv.ink([(s * 34 - 12, -50), (s * 34, -58), (s * 34 + 12, -50)], 3.4, ML)
    cv.ink([(-26, -4), (0, 8), (26, -4)], 3.4, ML)
    cv.poly(ell(-50, -24, 16, 10, 10), MEM3, 0.6)
    cv.poly(ell(50, -24, 16, 10, 10), MEM3, 0.6)
    box = np.array([(-120, 200), (120, 200), (126, 290), (-126, 290)], float)
    cv.shape(box, mix(WHITE, STEEL, 0.4), 2.8, wob=0.3, line=ML, smooth=False)
    cv.shape(np.array([(-20, 180), (20, 180), (24, 210), (-24, 210)], float), MEM3, 2.0, wob=0.2, line=ML)
    for s in (-1, 1):
        limb(cv, (s * 120, 90), (s * 160, 200), (s * 120, 250), 30, MEM2)
        cv.shape(ell(s * 116, 252, 22, 18, 10), MEM, 2.0, wob=0.2, line=ML)
    return cv
