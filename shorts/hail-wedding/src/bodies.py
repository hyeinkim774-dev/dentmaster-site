"""Bodies, limbs and extras. Local units; body origin = feet on the ground."""
import numpy as np

from ink import Cv, ell, lerp, stipple, ticks, knit, stripes, dash_row, dash_curve, blob_poly, swirl
from palette import *

HAT = mix(BRICK_D, INK, 0.55)
SHOE = mix(BRICK_D, INK, 0.6)
TROUSER = COBALT_D


def check_cloth(cv, region, base, base_d, light_left=True, gap=30):
    """Mustard check: base fill + brick/cobalt crossing stripes + hard shade."""
    cv.fill(region, base, wob=0.8)
    stripes(cv, region, gap, 0.04, 3.2, BRICK, 0.85)
    stripes(cv, region, gap, np.pi / 2 + 0.04, 3.2, BRICK, 0.85)
    cv.sub(cv.ns + '_c2')
    stripes(cv, region, gap, 0.04, 1.3, COBALT_D, 0.6)
    stripes(cv, region, gap, np.pi / 2 + 0.04, 1.3, COBALT_D, 0.6)


# ------------------------------------------------------------------ BOSS
def boss_body(variant='stand'):
    cv = Cv(('boss_body', variant))
    cv.sub('legs')
    for s in (-1, 1):
        leg = np.array([(s * 30, -300), (s * 128, -300), (s * 122, -150), (s * 118, -40), (s * 50, -38),
                        (s * 40, -160)], float)
        cv.shape(leg, TROUSER, 4.0, wob=0.6)
        with cv.clip(leg):
            for x in np.arange(40, 130, 22):
                dash_row(cv, (s * x, -300), (s * (x - 4), -40), (6, 10), (5, 9), 1.3, COBALT_XL, 0.6)
            cv.fill(np.array([(s * 95, -300), (s * 140, -300), (s * 130, -30), (s * 100, -30)]),
                    mix(TROUSER, INK, 0.3), wob=0.4)
        cv.fine([(s * 70, -250), (s * 76, -200), (s * 72, -150)], 1.8, 0.6)
        shoe = np.array([(s * 40, -46), (s * 120, -50), (s * 170, -36), (s * 176, -12), (s * 150, 2), (s * 50, 2),
                         (s * 34, -18)], float)
        cv.shape(shoe, SHOE, 3.6, wob=0.4)
        cv.fill(ell(s * 130, -30, 22, 7, 8, rot=s * 0.15), mix(SHOE, CREAM, 0.35), wob=0.2)
        cv.poly(ell(s * 138, -32, 5, 2.5, 6), WHITE, 0.9)
    cv.sub('jacket')
    jacket = np.array([(-78, -728), (78, -728), (168, -694), (208, -630), (244, -540), (284, -420), (276, -316),
                       (236, -250), (150, -226), (40, -216), (0, -220), (-40, -216), (-150, -226), (-236, -250),
                       (-276, -316), (-284, -420), (-244, -540), (-208, -630), (-168, -694)], float)
    if variant == 'squash':
        jacket[:, 1] = -300 + (jacket[:, 1] + 300) * 0.92
        jacket[:, 0] *= 1.06
    check_cloth(cv, jacket, OCHRE, OCHRE_D)
    with cv.clip(jacket):
        cv.sub('jshade')
        cv.fill(np.array([(120, -740), (150, -640), (170, -520), (160, -400), (190, -240), (300, -240), (300, -740)]),
                OCHRE_D, wob=0.6, op=0.78)
        cv.fill(np.array([(-260, -340), (-150, -300), (0, -250), (150, -300), (260, -340), (260, -200), (-260, -200)]),
                OCHRE_D, wob=0.6, op=0.6)
    cv.outline(jacket, 4.4, pieces=4)
    # shirt V + belly buttons + tie
    cv.sub('shirt')
    shirt = np.array([(-58, -722), (58, -722), (46, -600), (84, -470), (104, -360), (70, -246), (0, -232),
                      (-70, -246), (-104, -360), (-84, -470), (-46, -600)], float)
    cv.shape(shirt, CREAM, 3.4, wob=0.6)
    with cv.clip(shirt):
        cv.fill(np.array([(20, -730), (90, -730), (90, -230), (40, -230), (52, -400)]), CREAM_D, wob=0.5)
        for k, y in enumerate((-560, -470, -385, -300)):
            cv.fine([(-30, y - 8), (-6, y + 4)], 1.6, 0.55)
            cv.fine([(30, y - 8), (6, y + 4)], 1.6, 0.55)
    for y in (-560, -470, -385, -300):
        b = ell(0, y, 7, 6, 8)
        cv.shape(b, WHITE, 1.8, wob=0.2, pieces=1)
    cv.sub('tie')
    tie = np.array([(-18, -700), (18, -700), (28, -600), (34, -520), (0, -488), (-34, -520), (-28, -600)], float)
    cv.shape(tie, BRICK, 3.0, wob=0.4)
    with cv.clip(tie):
        for y in np.arange(-700, -480, 18):
            cv.ink([(-40, y), (40, y + 16)], 2.2, BRICK_D, 0.8, taper=(0.1, 0.1))
    knot = np.array([(-22, -722), (22, -722), (16, -696), (-16, -696)], float)
    cv.shape(knot, BRICK, 2.6, wob=0.3)
    # lapels
    cv.sub('lapels')
    for s in (-1, 1):
        lap = np.array([(s * 58, -724), (s * 104, -712), (s * 96, -640), (s * 70, -560), (s * 46, -600)], float)
        cv.shape(lap, OCHRE_D, 3.2, wob=0.4)
        cv.fine([(s * 62, -700), (s * 90, -650)], 1.4, 0.6)
    # shirt collar points
    for s in (-1, 1):
        col = np.array([(s * 6, -726), (s * 64, -736), (s * 52, -700)], float)
        cv.shape(col, CREAM, 2.6, wob=0.3)
    # pocket square + watch chain
    cv.sub('pocket')
    pk = np.array([(-176, -600), (-120, -606), (-118, -584), (-178, -578)], float)
    cv.fill(pk, OCHRE_D, wob=0.3)
    cv.ink([(-178, -582), (-118, -588)], 2.4)
    sq = np.array([(-168, -606), (-158, -628), (-148, -612), (-138, -632), (-126, -606)], float)
    cv.shape(sq, BRICK_L, 2.2, wob=0.3)
    cv.sub('chain')
    ch = np.array([(-150, -420), (-100, -380), (-40, -366), (0, -372)])
    for i, p in enumerate(np.linspace(0, 1, 13)):
        q = lerp(ch[int(p * 2.99)], ch[int(p * 2.99) + 1], (p * 2.99) % 1)
        cv.shape(ell(q[0], q[1], 4.5, 3, 6, rot=0.5 * (i % 2)), GOLD, 1.4, wob=0.1, pieces=1)
    cv.poly(ell(-60, -372, 3, 3, 6), WHITE, 0.95)
    # jacket buttons, strained
    for y in (-420, -330):
        for s in (-1, 1):
            b = ell(s * 118, y, 10, 10, 10)
            cv.shape(b, HAT, 2.0, wob=0.2, pieces=1)
            cv.fine([(s * 128, y - 6), (s * 152, y - 14)], 1.5, 0.6)
    # front opening lines
    cv.ink([(-70, -246), (-104, -360), (-84, -470), (-46, -600)], 3.2)
    cv.ink([(70, -246), (104, -360), (84, -470), (46, -600)], 3.2)
    return cv


def boss_arm_upper(side=1, dark=False):
    cv = Cv(('boss_up', side, dark))
    cv.sub('sleeve')
    s = side
    P = np.array([(-50, -20), (-20, -44), (30, -40), (54, -4), (52, 80), (46, 165), (0, 190), (-44, 168), (-52, 80)],
                 float)
    P[:, 0] *= s
    check_cloth(cv, P, OCHRE if not dark else OCHRE_D, OCHRE_D)
    with cv.clip(P):
        cv.fill(np.array([(s * 18, -50), (s * 70, -50), (s * 70, 200), (s * 10, 200)]),
                OCHRE_D if not dark else mix(OCHRE_D, BRICK_D, 0.4), wob=0.5, op=0.8)
    cv.outline(P, 4.0, pieces=2)
    cv.fine([(-30 * s, 120), (-10 * s, 140), (20 * s, 136)], 1.6, 0.6)
    return cv


def boss_arm_lower(side=1, dark=False):
    cv = Cv(('boss_lo', side, dark))
    cv.sub('sleeve')
    s = side
    P = np.array([(-46, -14), (0, -30), (46, -14), (44, 80), (40, 138), (0, 150), (-40, 138), (-44, 80)], float)
    check_cloth(cv, P, OCHRE if not dark else OCHRE_D, OCHRE_D)
    with cv.clip(P):
        cv.fill(np.array([(s * 16, -40), (s * 60, -40), (s * 60, 160), (s * 10, 160)]),
                OCHRE_D if not dark else mix(OCHRE_D, BRICK_D, 0.4), wob=0.5, op=0.8)
    cv.outline(P, 4.0, pieces=2)
    cuff = np.array([(-38, 132), (38, 132), (36, 162), (-36, 162)], float)
    cv.shape(cuff, CREAM if not dark else CREAM_D, 3.0, wob=0.3)
    cv.fill(ell(0, 147, 5, 5, 6), GOLD, wob=0.1)
    return cv


# ------------------------------------------------------------------ OLD PARK
def park_body(variant='stand'):
    cv = Cv(('park_body', variant))
    lean = 0 if variant == 'stand' else 1
    cv.sub('legs')
    for s in (-1, 1):
        leg = np.array([(s * 6, -150), (s * 58, -150), (s * 56, -60), (s * 60, -36), (s * 14, -34), (s * 12, -80)],
                       float)
        cv.shape(leg, COBALT, 3.6, wob=0.5)
        with cv.clip(leg):
            cv.fill(np.array([(s * 40, -160), (s * 70, -160), (s * 70, -20), (s * 44, -20)]), COBALT_D, wob=0.3)
        cuff = np.array([(s * 10, -60), (s * 62, -62), (s * 62, -38), (s * 10, -36)], float)
        cv.shape(cuff, COBALT_L, 3.0, wob=0.3)
        shoe = np.array([(s * 8, -40), (s * 60, -42), (s * 96, -26), (s * 98, -6), (s * 80, 2), (s * 14, 2),
                         (s * 4, -14)], float)
        cv.shape(shoe, SHOE, 3.4, wob=0.4)
        cv.poly(ell(s * 76, -24, 10, 4, 6), mix(SHOE, CREAM, 0.4), 0.9)
    cv.sub('torso')
    dx = 34 * lean
    torso = np.array([(-58 + dx, -322), (54 + dx, -326), (82 + dx * 0.6, -290), (90, -200), (84, -148), (0, -136),
                      (-84, -148), (-90, -210), (-82 + dx * 0.5, -290)], float)
    cv.shape(torso, CREAM, 3.6, wob=0.6)
    vest = np.array([(-44 + dx, -318), (-6 + dx, -250), (40 + dx, -320), (78 + dx * 0.6, -286), (86, -200),
                     (82, -150), (0, -138), (-82, -150), (-88, -210), (-78 + dx * 0.5, -288)], float)
    cv.fill(vest, BRICK, wob=0.6)
    with cv.clip(vest):
        knit(cv, vest, 10, 9, 0.0, 1.3, BRICK_D, 0.6)
        cv.fill(np.array([(40, -340), (110, -340), (110, -130), (30, -130), (56, -240)]), BRICK_D, wob=0.4, op=0.55)
    cv.outline(vest, 3.6, pieces=3)
    for y in (-240, -205, -170):
        b = ell(-4 + dx * 0.2 + (y + 240) * 0.05, y, 6, 6, 8)
        cv.shape(b, OCHRE, 1.6, wob=0.2, pieces=1)
    dash_row(cv, (-80, -156), (80, -156), (4, 7), (3, 5), 1.4, CREAM, 0.7)
    # chalk + pencil in vest pocket
    cv.sub('pocket')
    cv.fill(np.array([(30, -230), (66, -232), (64, -206), (32, -204)], float), BRICK_D, wob=0.3)
    cv.shape(np.array([(40, -258), (46, -258), (48, -226), (40, -226)], float), WHITE, 1.6, wob=0.2)
    cv.shape(np.array([(52, -262), (58, -262), (60, -226), (52, -226)], float), OCHRE, 1.6, wob=0.2)
    return cv


def park_arm_upper(side=1):
    cv = Cv(('park_up', side))
    cv.sub('sleeve')
    P = np.array([(-24, -14), (0, -26), (24, -12), (24, 50), (22, 92), (0, 100), (-22, 92), (-24, 50)], float)
    cv.shape(P, CREAM, 3.4, wob=0.4)
    with cv.clip(P):
        cv.fill(np.array([(side * 8, -30), (side * 30, -30), (side * 30, 110), (side * 6, 110)]), CREAM_D, wob=0.3)
        cv.fine([(-14, 40), (0, 52), (14, 44)], 1.4, 0.6)
    roll = np.array([(-26, 72), (26, 72), (27, 98), (-27, 98)], float)
    cv.shape(roll, CREAM_D, 2.8, wob=0.3)
    return cv


def park_arm_lower(side=1):
    cv = Cv(('park_lo', side))
    cv.sub('arm')
    P = np.array([(-17, -10), (0, -20), (17, -10), (15, 50), (13, 88), (0, 94), (-13, 88), (-15, 50)], float)
    cv.shape(P, SKIN if side > 0 else SKIN_D, 3.0, wob=0.4)
    with cv.clip(P):
        cv.fill(np.array([(side * 5, -30), (side * 22, -30), (side * 22, 100), (side * 4, 100)]),
                SKIN_D if side > 0 else mix(SKIN_D, BRICK_D, 0.4), wob=0.3, op=0.8)
        ticks(cv, P, 30, (3, 6), np.pi / 2 + 0.3, 0.3, 1.1, FINE, 0.55)
    return cv


# ------------------------------------------------------------------ CHIEF JANG
def jang_body(variant='stand'):
    cv = Cv(('jang_body', variant))
    rng = cv.rng('splat')
    cv.sub('legs')
    for s in (-1, 1):
        leg = np.array([(s * 4, -470), (s * 62, -470), (s * 58, -200), (s * 56, -40), (s * 16, -40), (s * 14, -220)],
                       float)
        cv.shape(leg, CREAM, 3.6, wob=0.6)
        with cv.clip(leg):
            cv.fill(np.array([(s * 36, -480), (s * 70, -480), (s * 70, -30), (s * 40, -30)]), CREAM_D, wob=0.4)
        shoe = np.array([(s * 10, -46), (s * 60, -48), (s * 104, -28), (s * 104, -6), (s * 84, 2), (s * 14, 2),
                         (s * 6, -18)], float)
        cv.shape(shoe, SHOE, 3.4, wob=0.4)
    cv.sub('torso')
    torso = np.array([(-46, -862), (46, -862), (104, -830), (110, -700), (100, -560), (82, -470), (0, -456),
                      (-82, -470), (-100, -560), (-110, -700), (-104, -830)], float)
    cv.shape(torso, CREAM, 4.0, wob=0.6)
    with cv.clip(torso):
        cv.fill(np.array([(50, -880), (76, -760), (64, -600), (90, -450), (140, -450), (140, -880)]), CREAM_D, wob=0.5)
    cv.sub('details')
    dash_row(cv, (0, -850), (2, -470), (5, 8), (3, 5), 1.6, FINE, 0.7)
    for s in (-1, 1):
        pk = np.array([(s * 22, -760), (s * 84, -764), (s * 82, -700), (s * 24, -698)], float)
        cv.outline(pk, 2.4, pieces=1)
        dash_row(cv, (s * 26, -754), (s * 80, -756), (4, 6), (3, 5), 1.2, FINE, 0.6)
    belt = np.array([(-90, -520), (90, -520), (88, -496), (-88, -496)], float)
    cv.shape(belt, COBALT_D, 3.0, wob=0.3)
    cv.shape(np.array([(-12, -524), (12, -524), (12, -492), (-12, -492)], float), STEEL, 2.0, wob=0.2)
    # screwdriver + rag
    cv.shape(np.array([(56, -540), (68, -540), (70, -470), (54, -470)], float), BRICK, 2.2, wob=0.2)
    cv.ink([(62, -470), (62, -420)], 4.0, STEEL_D, taper=(0.05, 0.4))
    rag = np.array([(-80, -500), (-60, -500), (-50, -420), (-66, -400), (-86, -430)], float)
    cv.shape(rag, COBALT_L, 2.4, wob=0.6)
    # paint splatter everywhere
    cv.sub('splat')
    with cv.clip(np.vstack([torso])):
        for k in range(60):
            p = (rng.uniform(-100, 100), rng.uniform(-850, -470))
            r = rng.uniform(1.5, 5)
            cv.poly(blob_poly(ell(p[0], p[1], r, r * rng.uniform(0.6, 1), 7), 0.5, rng),
                    [COBALT, BRICK, OCHRE, BRICK_L][k % 4], 0.85, grow=False)
    cv.sub('collar')
    for s in (-1, 1):
        cv.shape(np.array([(s * 4, -862), (s * 56, -870), (s * 66, -824), (s * 30, -836)], float), CREAM, 3.0,
                 wob=0.3)
    return cv


def jang_arm_upper(side=1):
    cv = Cv(('jang_up', side))
    P = np.array([(-30, -16), (0, -30), (30, -14), (28, 110), (24, 200), (0, 212), (-24, 200), (-28, 110)], float)
    cv.shape(P, CREAM, 3.6, wob=0.5)
    with cv.clip(P):
        cv.fill(np.array([(side * 10, -40), (side * 40, -40), (side * 40, 220), (side * 8, 220)]), CREAM_D, wob=0.4)
        cv.poly(ell(-8, 80, 4, 3, 6), COBALT, 0.8)
        cv.poly(ell(10, 150, 3, 2.5, 6), BRICK, 0.8)
    return cv


def jang_arm_lower(side=1):
    cv = Cv(('jang_lo', side))
    P = np.array([(-24, -14), (0, -26), (24, -12), (20, 100), (17, 186), (0, 194), (-17, 186), (-20, 100)], float)
    cv.shape(P, CREAM, 3.4, wob=0.5)
    with cv.clip(P):
        cv.fill(np.array([(side * 8, -40), (side * 34, -40), (side * 34, 200), (side * 6, 200)]), CREAM_D, wob=0.4)
    cuff = np.array([(-22, 160), (22, 160), (20, 192), (-20, 192)], float)
    cv.shape(cuff, CREAM_D, 2.8, wob=0.3)
    return cv


# ------------------------------------------------------------------ EXTRAS
def cat(tail=0.0, blink=False):
    """Alley cat sitting on a wall, seen side-on, facing left."""
    cv = Cv(('cat', round(tail, 2), blink))
    C = mix(INK, COBALT_D, 0.45)
    cv.sub('tail')
    t = np.linspace(0, 1, 8)
    tx = 40 + 40 * t + 18 * np.sin(t * 3 + tail) * t
    ty = -10 - 70 * t ** 0.8 + 14 * np.sin(t * 4 + tail * 1.3) * t
    from ink import stroke_poly
    P = stroke_poly(np.c_[tx, ty], 14, cv.rng(), taper=(0.05, 0.4), press=0.1, jit=0.2)
    cv.poly(P, C)
    cv.outline(P, 2.2, pieces=2)
    cv.sub('body')
    body = np.array([(-40, -10), (-44, -60), (-30, -96), (0, -104), (30, -86), (48, -40), (46, -6), (-38, -4)],
                    float)
    cv.shape(body, C, 3.2, wob=0.6)
    ticks(cv, body, 40, (4, 8), np.pi / 2, 0.4, 1.3, COBALT_L, 0.6)
    cv.sub('head')
    head = np.array([(-64, -110), (-60, -136), (-52, -158), (-40, -140), (-20, -142), (-10, -160), (-2, -134),
                     (0, -110), (-20, -94), (-50, -94)], float)
    cv.shape(head, C, 3.2, wob=0.4)
    for x in (-42, -20):
        if blink:
            cv.ink([(x - 6, -120), (x + 6, -120)], 2.2, OCHRE_L)
        else:
            cv.fill(ell(x, -120, 6, 5, 10), OCHRE_L, wob=0.1)
            cv.fill(ell(x, -120, 1.6, 4.5, 6), INK, wob=0.05)
    for s in (-1, 1):
        cv.fine([(-34, -108), (-34 + s * 0 - 26, -104 + s * 4)], 1.1, 0.7)
    return cv


def pigeon(flap=0, key=0):
    cv = Cv(('pigeon', flap, key))
    G = mix(COBALT_L, CREAM, 0.3)
    cv.sub('b')
    body = np.array([(-30, -10), (-20, -30), (10, -34), (34, -20), (40, -6), (10, 4), (-20, 2)], float)
    cv.shape(body, G, 2.6, wob=0.4)
    head = ell(-30, -34, 12, 11, 10)
    cv.shape(head, mix(G, COBALT_D, 0.4), 2.4, wob=0.3)
    cv.fill(ell(-34, -36, 2.4, 2.4, 6), INK, wob=0.1)
    cv.fill(np.array([(-42, -34), (-52, -31), (-42, -29)], float), OCHRE, wob=0.1)
    wing = np.array([(-6, -24), (24, -60 if flap else -24), (40, -50 if flap else -14), (16, -10)], float)
    cv.shape(wing, mix(G, COBALT, 0.3), 2.4, wob=0.3)
    for k in range(3):
        cv.fine([(4 + k * 8, -18), (14 + k * 8, -10)], 1.2, 0.6)
    cv.ink([(-6, 2), (-8, 14)], 2.0, BRICK)
    cv.ink([(8, 2), (8, 14)], 2.0, BRICK)
    return cv


def moth(flap=0):
    cv = Cv(('moth', flap))
    cv.sub('m')
    w = 10 if flap else 4
    cv.shape(np.array([(-2, -4), (-14, -w - 4), (-16, -2), (-6, 4)], float), CREAM, 1.4, wob=0.2)
    cv.shape(np.array([(2, -4), (14, -w - 4), (16, -2), (6, 4)], float), CREAM_D, 1.4, wob=0.2)
    cv.fill(ell(0, 0, 3, 7, 8), OCHRE_D, wob=0.1)
    return cv


def spider(k=0):
    cv = Cv(('spider', k))
    cv.sub('s')
    cv.fill(ell(0, 0, 7, 8, 10), INK, wob=0.2)
    cv.fill(ell(0, -9, 4, 4, 8), INK, wob=0.2)
    for s in (-1, 1):
        for j in range(4):
            a = -0.9 + j * 0.6 + (0.15 if k % 2 else 0) * (1 if j % 2 else -1)
            p0 = np.array([0, -2])
            p1 = p0 + np.array([s * np.cos(a) * 12, np.sin(a) * 10 - 6])
            p2 = p1 + np.array([s * 6, 10])
            cv.ink([p0, p1, p2], 1.6, INK, smooth=False, taper=(0.1, 0.5))
    return cv
