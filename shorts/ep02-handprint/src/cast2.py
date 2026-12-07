"""Cast added for "The Handprint" (episode 2) — all drawn in code.

The daughter (Yun-hee, 40s): dark-brown bob with blunt bangs, thin round glasses,
brick raincoat with a belt and cream buttons, ochre knitted scarf, navy rain boots,
gold ring on the lit hand.
Local units: head pivot = neck (0,0), body feet at (0,0), y up is negative.
"""
from functools import lru_cache

import numpy as np

import _ep1  # noqa: F401  (puts episode-1 src on the path)
import chars
from chars import expr
from engine import Rig
from face import eye, bags, brow, mouth, nose, jaw_warp, hand
from ink import Cv, ell, lerp, stipple, ticks, stroke_poly, blob_poly, catmull, knit, stripes, dash_curve, dash_row
from palette import *
from rigs import parse_face, S, S_hand, SC

HAIR_D = mix(INK, BRICK_D, 0.42)
HAIR_S = mix(INK, BRICK_D, 0.15)
HAIR_HI = mix(BRICK_D, LILAC_D, 0.35)
COAT = BRICK_L
COAT_D = BRICK
TIGHTS = mix(INK, COBALT_D, 0.45)
BOOT = COBALT_D
SCARF = OCHRE

# expressions used by the daughter (and a few new ones for Park)
chars.EXPR.update({
    'polite': dict(eye=dict(lid=0.42), brow=-4, mouth=dict(kind='closed', smile=6)),
    'tight': dict(eye=dict(lid=0.5, py=0.3), brow=2, mouth=dict(kind='closed', smile=-2)),
    'puzzled': dict(eye=dict(lid=0.3, px=0.5), brow=-14, mouth=dict(kind='o', open=8)),
    'tearful': dict(eye=dict(lid=0.45, py=0.3), brow=-8, sadbrow=1, tears=0.5,
                    mouth=dict(kind='closed', smile=-3)),
    'soft': dict(eye=dict(lid=0.6, squint=0.35), brow=-4, sadbrow=1, tears=0.5,
                 mouth=dict(kind='closed', smile=9)),
    'laughcry': dict(eye=dict(lid=0.78, squint=0.7), brow=-10, sadbrow=1, jd=10, tears=1.0, cheeks=1,
                     mouth=dict(kind='grin', open=26, smile=14)),
    'cry': dict(eye=dict(lid=0.62, py=0.4), brow=-12, sadbrow=1, jd=8, tears=1.0,
                mouth=dict(kind='open', open=16, smile=-8)),
    'plead': dict(eye=dict(lid=0.4, py=-0.2), brow=-14, sadbrow=1, jd=4, tears=1.0,
                  mouth=dict(kind='open', open=10, smile=-4)),
    'gentle': dict(eye=dict(lid=0.62, squint=0.45), brow=-2, mouth=dict(kind='closed', smile=8)),
})

# ------------------------------------------------------------------ head
DAU_HEAD = np.array([
    (0, -330), (-56, -326), (-96, -300), (-114, -256), (-118, -206), (-114, -158), (-104, -114), (-86, -74),
    (-60, -44), (-30, -24), (0, -18), (30, -24), (60, -44), (86, -74), (104, -114), (114, -158), (118, -206),
    (114, -256), (96, -300), (56, -326)], float)

BACK_HAIR = np.array([
    (0, -376), (-74, -368), (-128, -330), (-154, -270), (-160, -200), (-156, -130), (-152, -70), (-160, -36),
    (-150, -18), (-118, -22), (-60, -28), (0, -30), (60, -28), (118, -22), (150, -18), (160, -36), (152, -70),
    (156, -130), (160, -200), (154, -270), (128, -330), (74, -368)], float)


def _bangs():
    top = [(-128, -292), (-104, -336), (-56, -366), (0, -376), (56, -366), (104, -336), (128, -292)]
    # blunt fringe with a few parted points, bottom edge just above the brows
    bot = [(124, -246), (96, -238), (70, -232), (52, -244), (34, -230), (8, -228), (-10, -240), (-30, -229),
           (-60, -232), (-84, -238), (-108, -242), (-124, -250)]
    return np.array(top + bot, float)


def _lock(s):
    return np.array([(s * 112, -262), (s * 100, -236), (s * 98, -180), (s * 102, -120), (s * 112, -64),
                     (s * 126, -36), (s * 150, -30), (s * 162, -44), (s * 156, -120), (s * 154, -200),
                     (s * 142, -262)], float)


def dau_head(e):
    cv = Cv(('dau_head_v1',))
    jd = e.get('jd', 0) * 0.6
    MY = -80
    W = lambda P: jaw_warp(P, MY, jd, 0.6)
    tears = e.get('tears', 0)
    cv.sub('backhair')
    bh = cv.fill(W(BACK_HAIR), HAIR_D, wob=0.6)
    with cv.clip(bh):
        cv.fill(np.array([(40, -400), (180, -400), (180, 0), (90, 0)]), HAIR_S, wob=0.4)
    cv.outline(bh, 4.0, pieces=3)
    cv.sub('neck')
    cv.fill(np.array([(-34, -40), (34, -40), (38, 24), (-38, 24)]), SKIN_D, wob=0.4)
    cv.ink([(-32, -20), (-36, 22)], 2.4, INK, 0.7)
    cv.ink([(32, -20), (36, 22)], 2.4, INK, 0.7)
    cv.sub('skull')
    head = W(DAU_HEAD)
    cv.fill(head, SKIN, wob=0.6)
    with cv.clip(head):
        cv.sub('shade')
        cv.fill(np.array([(60, -330), (84, -250), (70, -180), (84, -110), (56, -30), (140, -30), (140, -340)]),
                SKIN_D, wob=0.5, op=0.95)
        cv.fill(ell(-70, -110, 24, 14, 12), mix(SKIN_L, BRICK_L, 0.3), wob=0.3, op=0.55 + 0.3 * tears)
        cv.fill(ell(66, -110, 18, 11, 12), mix(SKIN_D, BRICK_L, 0.4), wob=0.3, op=0.5 + 0.3 * tears)
        cv.fill(ell(-40, -60, 16, 8, 10, rot=0.3), SKIN_L, wob=0.3, op=0.8)
        cv.sub('pores')
        stipple(cv, ell(0, -110, 90, 60, 18), 4, (0.5, 0.9), FINE, 0.35)
    cv.sub('outline')
    cv.outline(head, 4.0, pieces=4)
    ee = e.get('eye', {})
    for s in (-1, 1):
        cv.sub(f'bag{s}')
        bags(cv, s * 42, -150 + (3 if ee.get('squint') else 0), 15, 1, 6.0, 1.6, side=s)
        cv.sub(f'eye{s}')
        eye(cv, s * 42, -168, 15, 10, dict(ee, lid=ee.get('lid', 0.45)), side=s, lash_w=4.4)
        if ee.get('lid', 0.45) < 0.98:
            cv.ink([(s * 56, -172), (s * 66, -182)], 2.4, INK, taper=(0.1, 0.6))
            cv.ink([(s * 54, -168), (s * 66, -172)], 2.0, INK, 0.9, taper=(0.1, 0.6))
        if tears > 0 and ee.get('lid', 0.45) < 0.95:
            # wet shine along the lower rim
            cv.ink([(s * 42 - 11, -161), (s * 42, -158), (s * 42 + 11, -161)], 2.4, WHITE, 0.85, taper=(0.3, 0.3))
    cv.sub('brows')
    b = e.get('brow', 0)
    lift = min(-b if b < 0 else 0, 14) * 0.6
    for s in (-1, 1):
        if e.get('sadbrow'):
            brow(cv, s * 44, -210 - lift * 0.4, 20, -7, 6, HAIR_D, side=s, jag=False)
        else:
            brow(cv, s * 44, -212 - lift, 20, max(b, 0) * 0.6 - 2, 6, HAIR_D, side=s, jag=False)
    cv.sub('nose')
    nose(cv, 0, -116, 20, 28, SKIN, SKIN_D, SKIN_L, flare=e.get('flare', 0), hook=2)
    if tears > 0.6:
        cv.poly(ell(0, -112, 11, 8, 10), BRICK_L, 0.45)
    m = e.get('mouth', {})
    cv.sub('mouth')
    if m.get('kind', 'closed') in ('closed', 'smirk', 'frown'):
        lip = ell(0, MY + 8, 14, 5, 12)
        cv.poly(blob_poly(lip, 0.3, cv.rng()), mix(BRICK_L, SKIN_D, 0.3), 0.7)
    mouth(cv, 0, MY, 22 if m.get('kind') != 'grin' else 30, m)
    if m.get('smile', 0) > 5:
        for s in (-1, 1):
            cv.fine(W(np.array([(s * 36, -102), (s * 44, -86), (s * 42, -70)])), 1.6, 0.55)
    cv.sub('glasses')
    for s in (-1, 1):
        c = (s * 42, -168)
        cv.poly(ell(c[0], c[1], 30, 27, 22), LILAC, 0.14)
        ring = ell(c[0], c[1], 31, 28, 26)
        cv.ink(np.vstack([ring, ring[:3]]), 3.2, INK, 0.95, taper=(0.02, 0.02), press=0.05, smooth=False)
        cv.ink([(c[0] - 18, c[1] - 12), (c[0] - 6, c[1] - 22)], 3.4, WHITE, 0.85, taper=(0.4, 0.4))
        cv.ink([(c[0] - 20, c[1] + 2), (c[0] - 16, c[1] - 4)], 2.2, WHITE, 0.6, taper=(0.4, 0.4))
        cv.ink([(s * 73, -176), (s * 104, -184), (s * 118, -180)], 2.6, INK, 0.9, taper=(0.05, 0.3))
    cv.ink([(-12, -174), (0, -180), (12, -174)], 2.6, INK, 0.95, taper=(0.1, 0.1))
    if tears > 0:
        cv.sub('tears')
        for s in (-1, 1):
            if tears < 0.75 and s == 1:
                continue
            x0 = s * 46
            path = np.array([(x0, -150), (x0 + s * 4, -128), (x0 + s * 10, -104), (x0 + s * 12, -86)])
            n = 2 + int(tears * 2)
            path = path[:n]
            P = stroke_poly(path, 7, cv.rng(), taper=(0.1, 0.05), press=0.1)
            cv.poly(P, COBALT_XL, 0.85)
            cv.ink(path + (s * -1.5, 0), 2.0, WHITE, 0.9, taper=(0.2, 0.4))
            tip = path[-1]
            cv.shape(np.array([(tip[0], tip[1] - 6), (tip[0] + 6, tip[1] + 6), (tip[0], tip[1] + 11),
                               (tip[0] - 6, tip[1] + 6)]), COBALT_XL, 1.8, wob=0.2)
            cv.poly(ell(tip[0] - 2, tip[1] + 3, 1.8, 1.8, 6), WHITE, 0.95)
    cv.sub('bangs')
    bg = cv.fill(_bangs(), HAIR_D, wob=0.5, smooth=False)
    with cv.clip(bg):
        cv.fill(np.array([(30, -400), (160, -400), (160, -200), (60, -200)]), HAIR_S, wob=0.3)
        cv.fill(np.array([(-90, -350), (-40, -366), (10, -368), (-30, -352), (-80, -334)]), HAIR_HI, wob=0.4,
                op=0.8)
        rr = cv.rng('strand')
        for k in range(22):
            x = rr.uniform(-110, 110)
            cv.ink([(x * 0.7, -360), (x * 0.92, -300), (x, -246)], 1.4, HAIR_HI if x < 30 else HAIR_S, 0.75,
                   taper=(0.3, 0.6))
    cv.outline(bg, 3.6, pieces=3, smooth=False)
    for s in (-1, 1):
        cv.sub(f'lock{s}')
        L = cv.fill(W(_lock(s)), HAIR_D, wob=0.5)
        with cv.clip(L):
            if s > 0:
                cv.poly(W(_lock(s)) + (6, 0), HAIR_S, 0.9)
            for k in range(5):
                x = s * (106 + k * 9)
                cv.ink(W(np.array([(x, -250), (x + s * 3, -150), (x + s * 8, -50)])), 1.3, HAIR_HI, 0.7,
                       taper=(0.3, 0.5))
        cv.outline(L, 3.4, pieces=2, smooth=False)
    return cv


# ------------------------------------------------------------------ body
def dau_body(variant='stand'):
    cv = Cv(('dau_body_v1', variant))
    cv.sub('legs')
    for s in (-1, 1):
        leg = np.array([(s * 6, -330), (s * 48, -330), (s * 46, -150), (s * 44, -60), (s * 12, -60),
                        (s * 10, -160)], float)
        cv.shape(leg, TIGHTS, 3.2, wob=0.4)
        boot = np.array([(s * 6, -150), (s * 52, -152), (s * 54, -34), (s * 92, -22), (s * 96, 0), (s * 6, 0)],
                        float)
        cv.shape(boot, BOOT, 3.4, wob=0.4)
        with cv.clip(boot):
            cv.fill(np.array([(s * 30, -160), (s * 60, -160), (s * 100, 10), (s * 40, 10)]), mix(BOOT, INK, 0.35),
                    wob=0.3)
        cv.ink([(s * 10, -140), (s * 46, -140)], 2.0, COBALT_L, 0.8)
        cv.poly(ell(s * 22, -120, 5, 14, 8), COBALT_L, 0.6)
        cv.ink([(s * 8, -4), (s * 94, -4)], 3.6, mix(INK, COBALT_D, 0.2), 0.9)
    cv.sub('coat')
    coat = np.array([(-40, -652), (40, -652), (86, -632), (100, -596), (96, -520), (86, -476), (106, -400),
                     (126, -296), (60, -288), (0, -292), (-60, -288), (-126, -296), (-106, -400), (-86, -476),
                     (-96, -520), (-100, -596), (-86, -632)], float)
    C = cv.fill(coat, COAT, wob=0.5)
    with cv.clip(C):
        cv.fill(np.array([(30, -700), (70, -560), (50, -470), (80, -380), (66, -280), (160, -280), (160, -700)]),
                COAT_D, wob=0.4)
        cv.sub('stitch')
        dash_row(cv, (-120, -306), (120, -306), (6, 10), (4, 6), 1.4, FINE, 0.7)
        dash_row(cv, (-4, -640), (-4, -300), (6, 10), (4, 6), 1.4, FINE, 0.6)
        ticks(cv, C, 30, (3, 6), np.pi / 2, 0.3, 1.2, mix(BRICK_D, INK, 0.2), 0.4)
        # rain sheen
        for k, (x, y) in enumerate(((-70, -580), (-60, -420), (-90, -350), (-30, -500))):
            cv.ink([(x, y), (x + 6, y + 30)], 2.6, WHITE, 0.55, taper=(0.4, 0.4))
    cv.outline(C, 4.0, pieces=4)
    cv.sub('lapels')
    for s in (-1, 1):
        lap = np.array([(s * 6, -650), (s * 46, -650), (s * 66, -600), (s * 30, -540), (s * 6, -560)], float)
        cv.shape(lap, COAT if s < 0 else COAT_D, 3.0, wob=0.3)
    cv.sub('belt')
    belt = np.array([(-90, -484), (90, -484), (92, -458), (-92, -458)], float)
    cv.shape(belt, COAT_D, 3.0, wob=0.3, smooth=False)
    bk = np.array([(-20, -490), (12, -490), (12, -452), (-20, -452)], float)
    cv.shape(bk, OCHRE, 2.6, wob=0.2, smooth=False)
    cv.fill(np.array([(-12, -482), (4, -482), (4, -460), (-12, -460)]), COAT_D, wob=0.1)
    cv.ink([(10, -470), (42, -440), (36, -400)], 7, COAT_D, taper=(0.1, 0.3))
    cv.ink([(10, -470), (42, -440), (36, -400)], 2.0, INK, 0.7, taper=(0.1, 0.3))
    cv.sub('buttons')
    for s in (-1, 1):
        for y in (-604, -560, -424, -380):
            b = ell(s * 26, y, 8, 8, 10)
            cv.shape(b, CREAM, 2.2, wob=0.2)
            cv.poly(ell(s * 26 - 2, y - 2, 2.4, 2.4, 6), WHITE, 0.9)
    cv.sub('pockets')
    for s in (-1, 1):
        fl = np.array([(s * 52, -416), (s * 104, -420), (s * 106, -396), (s * 54, -392)], float)
        cv.shape(fl, COAT if s < 0 else COAT_D, 2.4, wob=0.2, smooth=False)
    return cv


def dau_scarf(v=0):
    cv = Cv(('dau_scarf', v))
    cv.sub('wrap')
    wrap = np.array([(-58, -676), (0, -664), (58, -676), (64, -640), (36, -618), (0, -614), (-36, -618),
                     (-64, -640)], float)
    Wp = cv.fill(wrap, SCARF, wob=0.5)
    with cv.clip(Wp):
        knit(cv, Wp, 9, 8, 0.0, 1.2, OCHRE_D, 0.55)
        cv.fill(np.array([(20, -700), (80, -700), (80, -600), (30, -600)]), OCHRE_D, wob=0.3, op=0.8)
    cv.outline(Wp, 3.4, pieces=2)
    cv.sub('tail')
    tail = np.array([(-40, -634), (-10, -630), (-6, -560), (-14, -506), (-48, -508), (-46, -570)], float)
    T_ = cv.fill(tail, SCARF, wob=0.5)
    with cv.clip(T_):
        knit(cv, T_, 9, 8, 0.1, 1.2, OCHRE_D, 0.55)
        for y in (-560, -540):
            cv.poly(np.array([(-60, y), (0, y - 2), (0, y + 8), (-60, y + 10)]), OCHRE_L, 0.9)
    cv.outline(T_, 3.2, pieces=2)
    for k in range(6):
        x = -46 + k * 7
        cv.ink([(x, -508), (x + 1, -490)], 2.2, OCHRE_D, taper=(0.1, 0.5))
    return cv


def dau_arm_upper(side=1):
    cv = Cv(('dau_up', side))
    P = np.array([(-28, -14), (0, -28), (28, -12), (26, 90), (22, 170), (0, 180), (-22, 170), (-26, 90)], float)
    C = cv.fill(P, COAT, wob=0.4)
    with cv.clip(C):
        cv.fill(np.array([(side * 6, -40), (side * 40, -40), (side * 40, 200), (side * 4, 200)]), COAT_D, wob=0.3)
        cv.fine([(-18, 60), (0, 66), (18, 60)], 1.4, 0.5)
    cv.outline(C, 3.4, pieces=2)
    return cv


def dau_arm_lower(side=1):
    cv = Cv(('dau_lo', side))
    P = np.array([(-22, -12), (0, -24), (22, -10), (20, 90), (18, 150), (0, 158), (-18, 150), (-20, 90)], float)
    C = cv.fill(P, COAT, wob=0.4)
    with cv.clip(C):
        cv.fill(np.array([(side * 6, -40), (side * 36, -40), (side * 36, 180), (side * 4, 180)]), COAT_D, wob=0.3)
    cv.outline(C, 3.2, pieces=2)
    cuff = np.array([(-22, 128), (22, 128), (21, 156), (-21, 156)], float)
    cv.shape(cuff, COAT_D, 2.6, wob=0.2, smooth=False)
    cv.shape(ell(side * 12, 142, 5, 5, 8), CREAM, 1.6, wob=0.1)
    return cv


# ------------------------------------------------------------------ rig
@lru_cache(maxsize=None)
def S_dau_head(var):
    return dau_head(parse_face(var)).render(SC)


def dau_rig():
    P = {
        'body': dict(parent=None, at=(0, 0), fn=lambda v: S(dau_body, v or 'stand')),
        'head': dict(parent='body', at=(0, -650), fn=S_dau_head),
        'scarf': dict(parent='body', at=(0, 0), fn=lambda v: S(dau_scarf, v or 0)),
        'armL_up': dict(parent='body', at=(-88, -618), fn=lambda v: S(dau_arm_upper, -1)),
        'armL_lo': dict(parent='armL_up', at=(0, 170), fn=lambda v: S(dau_arm_lower, -1)),
        'handL': dict(parent='armL_lo', at=(0, 152),
                      fn=lambda v: S_hand('dau', v, False, True, 1.05, 0.78, True)),
        'armR_up': dict(parent='body', at=(88, -618), fn=lambda v: S(dau_arm_upper, 1)),
        'armR_lo': dict(parent='armR_up', at=(0, 170), fn=lambda v: S(dau_arm_lower, 1)),
        'handR': dict(parent='armR_lo', at=(0, 152),
                      fn=lambda v: S_hand('dauR', v, True, False, 1.05, 0.78, False)),
    }
    return Rig('dau', P, ['body', 'armR_up', 'armR_lo', 'handR', 'head', 'scarf', 'armL_up', 'armL_lo', 'handL'])


DAU = dau_rig()


def coat_sleeve(L=600, dark=False):
    """Forearm from the wrist (0,0) back along -y into the raincoat cuff and sleeve (close-ups)."""
    cv = Cv(('coat_sleeve', L, dark))
    cv.sub('arm')
    arm = np.array([(-14, 8), (14, 8), (16, -40), (-16, -40)], float)
    cv.shape(arm, SKIN_D if dark else SKIN, 3.0, wob=0.3, smooth=False)
    cv.sub('sleeve')
    sl = np.array([(-26, -34), (26, -34), (34, -L), (-34, -L)], float)
    S_ = cv.shape(sl, COAT_D if dark else COAT, 3.4, wob=0.4, smooth=False)
    with cv.clip(S_):
        cv.fill(np.array([(8, -20), (40, -20), (40, -L - 10), (12, -L - 10)], float), COAT_D, wob=0.3)
        for k in range(4):
            cv.fine([(-18, -150 - k * 110), (0, -140 - k * 110), (18, -150 - k * 110)], 1.4, 0.6)
    cuff = np.array([(-27, -30), (27, -30), (29, -74), (-29, -74)], float)
    cv.shape(cuff, COAT_D, 2.8, wob=0.3, smooth=False)
    cv.shape(ell(14, -52, 6, 6, 8), CREAM, 1.6, wob=0.1)
    return cv


@lru_cache(maxsize=None)
def HAND2(who, pose, dark, ring, size, chubby, mirror, sc):
    return hand(who, pose, dark, ring, size, chubby, mirror).render(sc)
