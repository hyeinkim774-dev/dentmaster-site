"""Cast of "Hail Before the Wedding" — all drawn in code.

Boss Ma   : giant pear body, tiny bowler on a huge lumpy head, dark mustache,
            mustard check suit, gold pinky ring.
Old Park  : tiny hunched dent master, bald wrinkled dome, pale goatee,
            brass loupe on the brow, knitted brick-red vest.
Chief Jang: tall rake of a body-shop chief, long chin, cobalt cap,
            paint-splattered cream coverall.
Local units: head pivot = neck (0,0), y up is negative.
"""
import numpy as np

from ink import Cv, ell, lerp, stipple, ticks, stroke_poly, blob_poly, catmull, knit, stripes, dash_curve, \
    dash_row, swirl, roundel
from face import eye, bags, brow, mouth, nose, jaw_warp, hand
from palette import *

HAT = mix(BRICK_D, INK, 0.55)
HAIR = mix(INK, BRICK_D, 0.25)

# ------------------------------------------------------------------ expressions
EXPR = {
    'normal': dict(eye=dict(lid=0.45), brow=0, mouth=dict(kind='closed', smile=1)),
    'blink': dict(eye=dict(lid=1.0), brow=0, mouth=dict(kind='closed', smile=1)),
    'angry': dict(eye=dict(lid=0.5, angry=True, psize=0.7), brow=20, flare=1.0,
                  mouth=dict(kind='open', open=14, smile=-6)),
    'smug': dict(eye=dict(lid=0.55, squint=0.25, px=0.4), brow=-6, chin=1,
                 mouth=dict(kind='smirk', smile=9)),
    'laugh': dict(eye=dict(lid=0.7, squint=0.55, px=0.3), brow=-8, chin=1, jd=10,
                  mouth=dict(kind='open', open=22, smile=10)),
    'joy': dict(eye=dict(lid=0.72, squint=0.7), brow=-10, cheeks=1, jd=14,
                mouth=dict(kind='grin', open=34, smile=20)),
    'shock': dict(eye=dict(wide=1.0), brow=-18, jd=46, hat=26,
                  mouth=dict(kind='open', open=40, smile=-4)),
    'gape': dict(eye=dict(wide=1.0), brow=-22, jd=92, hat=34,
                 mouth=dict(kind='open', open=70, smile=-6)),
    'sad': dict(eye=dict(lid=0.6, py=0.6, px=-0.3), brow=-10, sadbrow=1,
                mouth=dict(kind='frown', smile=7)),
    'sleep': dict(eye=dict(lid=1.0), brow=2, jd=8, mouth=dict(kind='o', open=16)),
    'talk': dict(eye=dict(lid=0.55, squint=0.25, px=0.3), brow=-4, chin=1, jd=6,
                 mouth=dict(kind='open', open=14, smile=6)),
    'worry': dict(eye=dict(lid=0.4, py=0.2), brow=-12, sadbrow=1, mouth=dict(kind='frown', smile=4)),
}


def expr(name, **over):
    e = {k: (dict(v) if isinstance(v, dict) else v) for k, v in EXPR[name].items()}
    for k, v in over.items():
        if isinstance(v, dict) and isinstance(e.get(k), dict):
            e[k].update(v)
        else:
            e[k] = v
    return e


# ------------------------------------------------------------------ BOSS MA
BOSS_HEAD = np.array([
    (0, -408), (-62, -402), (-118, -380), (-150, -350), (-166, -310), (-171, -262), (-176, -210),
    (-186, -152), (-199, -98), (-201, -60), (-184, -28), (-150, -8), (-104, 4), (-48, 14), (0, 16),
    (48, 14), (104, 4), (150, -8), (184, -28), (201, -60), (199, -98), (186, -152), (176, -210),
    (171, -262), (166, -310), (150, -350), (118, -380), (62, -402)], float)


def boss_head(e, key='boss'):
    cv = Cv(('boss_head_v3',))
    jd = e.get('jd', 0)
    MY = -116  # mouth line
    W = lambda P: jaw_warp(P, MY, jd, 1.0)
    cv.sub('lumps')
    rng = cv.rng('lumps')
    head = BOSS_HEAD.copy()
    # lumpy skull: fixed bumps on the dome
    ang = np.arctan2(head[:, 1] + 200, head[:, 0])
    bump = 7 * np.sin(ang * 5 + 1.3) + 5 * np.sin(ang * 9 + 0.4)
    top = head[:, 1] < -230
    head[top] += np.c_[np.cos(ang[top]), np.sin(ang[top])] * bump[top, None]
    head = W(head)
    # ears (behind)
    cv.sub('ears')
    for s in (-1, 1):
        ear = np.array([(s * 165, -246), (s * 192, -252), (s * 204, -226), (s * 198, -194), (s * 180, -178),
                        (s * 168, -190)])
        cv.shape(ear, SKIN, 3.2, wob=0.5)
        cv.ink([(s * 188, -238), (s * 194, -218), (s * 184, -198)], 2.2, op=0.8)
        cv.fill(ell(s * 186, -220, 5, 9, 8), SKIN_D, wob=0.3)
    # neck / double chin under-volume
    cv.sub('neck')
    neck = W(np.array([(-110, -30), (110, -30), (100, 6), (-100, 6)]))
    cv.fill(neck, SKIN_D, wob=0.5)
    cv.sub('skull')
    cv.fill(head, SKIN, wob=0.8)
    # hard-edged shadow side (light from upper left)
    cv.sub('shade')
    sh = head[(head[:, 0] > 40)]
    shade = np.vstack([[(130, -385)], [(150, -330), (140, -260), (150, -190), (160, -110), (150, -50)],
                       W(np.array([(110, -14), (170, -20), (199, -60), (199, -98), (186, -152), (176, -210),
                                   (171, -262), (166, -310), (150, -350)]))])
    with cv.clip(head):
        cv.fill(shade, SKIN_D, wob=0.6, smooth=False, op=0.95)
        # under-jowl and double chin shadow
        cv.fill(W(np.array([(-150, -36), (-90, -24), (0, -18), (90, -24), (150, -36), (160, 0), (0, 30),
                            (-160, 0)])), SKIN_D, wob=0.5)
        # highlights: forehead bump, cheek bulbs, chin pad
        cv.fill(ell(-70, -330, 46, 26, 14, rot=-0.3), SKIN_L, wob=0.6)
        cv.fill(ell(-35, -360, 20, 10, 10, rot=-0.2), SKIN_L, wob=0.4)
        ck = 4 if e.get('cheeks') else 0
        cv.fill(ell(-112, -150 - ck, 30, 18, 12, rot=0.3), SKIN_L, wob=0.5)
        cv.fill(ell(100, -148 - ck, 22, 13, 12, rot=-0.3), SKIN, wob=0.5)
        cv.fill(W(ell(-20, -66, 26, 11, 12)), SKIN_L, wob=0.4)
        # pores + stubble
        cv.sub('pores')
        stipple(cv, ell(0, -150, 150, 70, 20), 14, (0.5, 1.0), FINE, 0.45)
        cv.sub('stubble')
        stub = W(np.array([(-185, -120), (-80, -100), (0, -95), (80, -100), (185, -120), (190, -40),
                           (100, -8), (0, 0), (-100, -8), (-190, -40)]))
        stipple(cv, stub, 34, (0.5, 1.0), FINE, 0.45)
        # forehead creases following the skull
        cv.sub('creases')
        for i, y in enumerate((-292, -312, -334)):
            dy = e.get('brow', 0) * 0.25 * (1 - i * 0.2)
            half = 92 - i * 10
            cv.ink([(-half, y + 10 + dy), (-half * 0.45, y - 2 + dy), (0, y - 5 + dy), (half * 0.5, y - 1 + dy),
                    (half, y + 9 + dy)], 2.2 - i * 0.3, INK if i == 0 else FINE, 0.75, taper=(0.4, 0.4))
        cv.fine([(-140, -300), (-150, -260), (-148, -230)], 1.8, 0.5)
        cv.fine([(130, -330), (140, -290)], 1.6, 0.45)
    cv.sub('outline')
    cv.outline(head, 4.4, pieces=4)
    # hair tufts over the ears + comb-over strands
    cv.sub('hair')
    for s in (-1, 1):
        tuft = np.array([(s * 150, -300), (s * 170, -312), (s * 182, -292), (s * 190, -262), (s * 186, -236),
                         (s * 178, -214), (s * 168, -226), (s * 164, -258)], float)
        rr = cv.rng()
        tuft[:, 0] += rr.normal(0, 2, len(tuft))
        cv.fill(tuft, HAIR, wob=1.2)
        for k in range(6):
            y = -300 + k * 13
            cv.ink([(s * 174, y), (s * (190 + rr.uniform(0, 6)), y + 10)], 2.0, HAIR, taper=(0.2, 0.7))
    for k, x in enumerate((-40, -15, 12, 38)):
        cv.ink([(x - 30, -385 + abs(x) * 0.12), (x, -398 + abs(x) * 0.1), (x + 34, -392 + abs(x) * 0.2)], 2.0,
               HAIR, 0.9, taper=(0.4, 0.4))
    # eyes
    ee = e.get('eye', {})
    cv.sub('eyes')
    for s in (-1, 1):
        ex = s * 46
        bags(cv, ex + s * 2, -197 + (3 if ee.get('squint') else 0), 22, 3, 7.0, 2.1, side=s)
    for s in (-1, 1):
        cv.sub(f'eye{s}')
        eye(cv, s * 46, -220, 19, 11, ee, side=s, lash_w=4.6)
        # crow's feet
        for k in range(3):
            cv.fine([(s * 70, -226 + k * 7), (s * (84 + k * 2), -230 + k * 9)], 1.5, 0.5)
    # brows
    cv.sub('brows')
    b = e.get('brow', 0)
    for s in (-1, 1):
        if e.get('sadbrow'):
            brow(cv, s * 48, -258 + b * 0.3, 30, -10, 13, HAIR, side=s)
        else:
            brow(cv, s * 48, -256 - (-b if b < 0 else 0) * 0.9 + max(b, 0) * 0.4, 31, max(b, 0) * 1.3 - 2, 13, HAIR, side=s)
    # nose
    cv.sub('nose')
    nose(cv, 0, -162, 40, 44, SKIN, SKIN_D, SKIN_L, flare=e.get('flare', 0))
    # nasolabial folds
    cv.sub('folds')
    cheek_up = 6 if e.get('cheeks') else 0
    for s in (-1, 1):
        f = np.array([(s * 40, -170 - cheek_up), (s * 66, -146 - cheek_up), (s * 86, -110), (s * 92, -74)])
        f = jaw_warp(f, MY, jd * 0.35, 1.0)
        cv.ink(f, 3.0, INK, 0.9, taper=(0.3, 0.6))
        cv.fine(W(np.array([(s * 52, -176), (s * 80, -150), (s * 100, -112)])), 1.6, 0.45)
    # mouth + chin
    m = e.get('mouth', {})
    cv.sub('mouth')
    mouth(cv, 0, MY, 34 if m.get('kind') != 'grin' else 46, m)
    cv.sub('chin')
    cv.ink(W(np.array([(-36, -70), (0, -58), (36, -70)])), 2.4, INK, 0.8, taper=(0.4, 0.4))
    cv.ink(W(np.array([(-120, -26), (-60, -12), (0, -8), (60, -12), (120, -26)])), 2.8, INK, 0.85,
           taper=(0.35, 0.35))
    cv.fine(W(np.array([(-90, -2), (0, 6), (90, -2)])), 1.8, 0.5)
    # mustache: one dark jagged mass, rides up with a grin
    cv.sub('mustache')
    lift = 10 if m.get('kind') == 'grin' else (4 if m.get('kind') in ('open',) and m.get('smile', 0) > 4 else 0)
    spread = 1.12 if m.get('kind') == 'grin' else 1.0
    rr = cv.rng('mst')
    top_pts = np.array([(-82 * spread, -122 - lift * 1.6), (-60, -142), (-30, -150), (0, -146), (30, -150),
                        (60, -142), (82 * spread, -122 - lift * 1.6)])
    n_j = 15
    xs = np.linspace(-84 * spread, 84 * spread, n_j)
    bot = []
    for i, x in enumerate(xs):
        u = x / (84 * spread)
        base = -120 - lift + 12 * u * u - (lift * 1.5 * u * u)
        bot.append((x, base + (7 if i % 2 else -2) + rr.uniform(-2, 2)))
    must = np.vstack([top_pts, np.array(bot)[::-1]])
    cv.fill(must, HAIR, wob=0.8, smooth=False)
    for i in range(16):
        x = rr.uniform(-74, 74)
        y0 = -144 + abs(x) * 0.25
        cv.ink([(x, y0), (x * 1.08, y0 + 16 + rr.uniform(0, 6))], 1.6, mix(HAIR, CREAM, 0.25), 0.55,
               taper=(0.3, 0.6))
    cv.outline(must, 2.4, pieces=2)
    # sweat
    if e.get('sweat'):
        cv.sub('sweat')
        for (x, y, sz) in ((132, -300, 1.0), (-150, -250, 0.8), (150, -200, 0.7)):
            drop = np.array([(x, y - 18 * sz), (x + 8 * sz, y), (x, y + 8 * sz), (x - 8 * sz, y)])
            cv.shape(drop, COBALT_XL, 2.0, wob=0.3)
    # tiny bowler hat
    cv.sub('hat')
    hy = -400 - e.get('hat', 0)
    tilt = e.get('hat_tilt', -0.12)
    c_, s_ = np.cos(tilt), np.sin(tilt)
    R = lambda P: np.c_[P[:, 0] * c_ - (P[:, 1] - hy) * s_ + 18, P[:, 0] * s_ + (P[:, 1] - hy) * c_ + hy]
    brim = R(np.array([(-96, hy + 4), (-70, hy - 6), (0, hy - 10), (70, hy - 6), (96, hy + 2), (70, hy + 12),
                       (0, hy + 15), (-70, hy + 12)]))
    crown = R(np.array([(-62, hy), (-58, hy - 52), (-30, hy - 76), (0, hy - 80), (30, hy - 76), (58, hy - 52),
                        (62, hy)]))
    band = R(np.array([(-61, hy - 4), (61, hy - 4), (60, hy - 18), (-60, hy - 18)]))
    cv.fill(brim, HAT, wob=0.4)
    cv.fill(crown, HAT, wob=0.5)
    cv.fill(band, BRICK, wob=0.3, smooth=False)
    cv.fill(R(np.array([(-40, hy - 30), (-34, hy - 60), (-14, hy - 72), (-24, hy - 40)])),
            mix(HAT, CREAM, 0.25), wob=0.3)
    cv.outline(crown, 3.0, pieces=2)
    cv.outline(brim, 3.0, pieces=2)
    return cv


# ------------------------------------------------------------------ OLD PARK
PARK_HEAD = np.array([
    (0, -300), (-52, -296), (-96, -276), (-124, -240), (-136, -196), (-134, -150), (-126, -112), (-112, -78),
    (-92, -52), (-64, -34), (-30, -24), (0, -22), (30, -24), (64, -34), (92, -52), (112, -78), (126, -112),
    (134, -150), (136, -196), (124, -240), (96, -276), (52, -296)], float)


def park_head(e, key='park'):
    cv = Cv(('park_head_v3',))
    jd = e.get('jd', 0) * 0.7
    MY = -92
    W = lambda P: jaw_warp(P, MY, jd, 0.7)
    cv.sub('lumps')
    head = PARK_HEAD.copy()
    ang = np.arctan2(head[:, 1] + 150, head[:, 0])
    bump = 6 * np.sin(ang * 6 + 0.2) + 4 * np.sin(ang * 11 + 2.0)
    top = head[:, 1] < -150
    head[top] += np.c_[np.cos(ang[top]), np.sin(ang[top])] * bump[top, None]
    head = W(head)
    cv.sub('ears')
    for s in (-1, 1):
        ear = np.array([(s * 128, -190), (s * 160, -206), (s * 176, -178), (s * 170, -138), (s * 150, -116),
                        (s * 130, -128)])
        cv.shape(ear, SKIN, 3.2, wob=0.5)
        cv.ink([(s * 152, -184), (s * 162, -160), (s * 150, -136)], 2.2, op=0.8)
        cv.fill(ell(s * 152, -162, 6, 12, 8), SKIN_D, wob=0.3)
        ticks(cv, ear, 8, (3, 6), np.pi / 2, 0.5, 1.1, FINE, 0.5)
    cv.sub('neck')
    cv.fill(np.array([(-46, -40), (46, -40), (50, 20), (-50, 20)]), SKIN_D, wob=0.5)
    cv.sub('skull')
    cv.fill(head, SKIN, wob=0.8)
    with cv.clip(head):
        cv.sub('shade')
        cv.fill(np.array([(70, -292), (110, -230), (92, -170), (104, -100), (86, -40), (150, -40), (150, -300)]),
                SKIN_D, wob=0.6, op=0.95)
        cv.fill(ell(-52, -246, 44, 24, 14, rot=-0.4), SKIN_L, wob=0.6)
        cv.fill(ell(10, -272, 22, 10, 10), SKIN_L, wob=0.4)
        cv.fill(ell(-82, -120, 20, 13, 10, rot=0.4), SKIN_L, wob=0.4)
        cv.fill(ell(80, -120, 16, 10, 10, rot=-0.4), SKIN, wob=0.4)
        # sunken temples
        cv.fill(ell(-112, -190, 14, 30, 10), SKIN_D, wob=0.4, op=0.7)
        cv.sub('wrinkles')
        # wrinkles wrap the dome
        for i, y in enumerate((-196, -210, -225, -242, -260)):
            half = 84 - i * 8
            dy = e.get('brow', 0) * 0.2
            cv.ink([(-half, y + 12 + dy), (-half * 0.5, y + 1 + dy), (0, y - 3 + dy), (half * 0.5, y + 1 + dy),
                    (half, y + 10 + dy)], 2.0 - i * 0.2, INK if i < 2 else FINE, 0.75, taper=(0.45, 0.45))
        for s in (-1, 1):
            cv.fine([(s * 100, -260), (s * 116, -224), (s * 118, -190)], 1.6, 0.45)
        cv.sub('pores')
        stipple(cv, ell(0, -140, 110, 70, 18), 10, (0.5, 0.9), FINE, 0.4)
        stipple(cv, ell(-30, -250, 70, 30, 14), 12, (0.8, 1.8), mix(SKIN_D, BRICK_D, 0.3), 0.45)
    cv.sub('outline')
    cv.outline(head, 4.2, pieces=4)
    ee = e.get('eye', {})
    for s in (-1, 1):
        cv.sub(f'bag{s}')
        bags(cv, s * 34, -136 + (3 if ee.get('squint') else 0), 17, 3, 6.0, 1.9, side=s)
        cv.sub(f'eye{s}')
        eye(cv, s * 34, -155, 13, 8, dict(ee, lid=ee.get('lid', 0.5)), side=s, lash_w=3.8)
        for k in range(3):
            cv.fine([(s * 52, -160 + k * 6), (s * (64 + k * 2), -164 + k * 8)], 1.4, 0.5)
    cv.sub('brows')
    b = e.get('brow', 0)
    for s in (-1, 1):
        if e.get('sadbrow'):
            brow(cv, s * 36, -186 + b * 0.3, 22, -8, 9, CREAM_D, side=s)
        else:
            brow(cv, s * 36, -184 - (-b if b < 0 else 0) * 0.8, 23, max(b, 0) * 0.8 - 1, 9, CREAM_D, side=s)
    cv.sub('nose')
    nose(cv, 0, -112, 30, 40, SKIN, SKIN_D, SKIN_L, flare=e.get('flare', 0), hook=-3)
    cv.sub('folds')
    for s in (-1, 1):
        cv.ink(W(np.array([(s * 30, -118), (s * 48, -100), (s * 58, -76)])), 2.6, INK, 0.85, taper=(0.3, 0.6))
    m = e.get('mouth', {})
    cv.sub('mouth')
    # pale goatee behind mouth, mouth drawn on top of the beard
    cv.sub('beard')
    rr = cv.rng('beard')
    bpts = [(-96, -120), (-70, -98), (-40, -96), (0, -100), (40, -96), (70, -98), (96, -120), (92, -70),
            (70, -40)]
    tipy = 40 + jd
    for i, x in enumerate(np.linspace(60, -60, 9)):
        y = -30 + (1 - (abs(x) / 60) ** 1.4) * (tipy + 30) + rr.uniform(-4, 4)
        bpts.append((x + (6 if i % 2 else -4), y + (10 if i % 2 else 0)))
    bpts += [(-70, -40), (-92, -70)]
    beard = W(np.array(bpts, float))
    beard[:, 1] = np.where(beard[:, 1] > -100, beard[:, 1], beard[:, 1])
    cv.fill(beard, CREAM, wob=1.0, smooth=False)
    with cv.clip(beard):
        cv.fill(np.array([(30, -110), (110, -110), (110, 80), (0, 80)]), CREAM_D, wob=0.6)
        for i in range(70):
            x = rr.uniform(-80, 80)
            y = rr.uniform(-100, 40 + jd)
            a = np.pi / 2 + x / 120
            cv.ink([(x, y), (x + np.cos(a) * 12, y + np.sin(a) * 12)], 1.4, mix(CREAM_D, BRICK_D, 0.3), 0.6,
                   taper=(0.3, 0.6))
    cv.outline(beard, 2.6, pieces=3)
    # mustache wisps
    for s in (-1, 1):
        mw = np.array([(s * 4, -100), (s * 30, -104), (s * 56, -92), (s * 66, -74), (s * 44, -84), (s * 18, -86)])
        if m.get('kind') == 'grin':
            mw[:, 1] -= 6
        cv.fill(mw, CREAM, wob=0.6)
        cv.outline(mw, 2.0, pieces=1)
        for k in range(4):
            cv.ink([(s * (12 + k * 11), -98), (s * (18 + k * 12), -84)], 1.2, mix(CREAM_D, BRICK_D, 0.3), 0.7)
    cv.sub('mouthdraw')
    mouth(cv, 0, MY + 6, 24 if m.get('kind') != 'grin' else 32, m)
    return cv


def loupe(flip=0.0):
    """Brass loupe on a strap; flip 0 = up on brow, 1 = down over right eye."""
    cv = Cv(('loupe', round(flip, 2)))
    cv.sub('strap')
    cv.ink([(-128, -205), (-60, -232), (0, -238), (60, -232), (128, -205)], 7, BRICK_D, taper=(0.02, 0.02),
           press=0.1)
    cv.ink([(-128, -211), (-60, -238), (0, -244), (60, -238), (128, -211)], 1.6, INK, 0.9, taper=(0.02, 0.02))
    cv.sub('lens')
    if flip < 0.5:
        cx, cy, r = 34, -248, 26
    else:
        cx, cy, r = 36, -168, 28
    body = ell(cx, cy, r, r * 0.95, 20)
    cv.shape(body, OCHRE, 3.6, wob=0.4)
    cv.fill(ell(cx, cy, r * 0.7, r * 0.66, 18), COBALT_XL, wob=0.3)
    cv.fill(ell(cx - r * 0.25, cy - r * 0.25, r * 0.22, r * 0.14, 8, rot=-0.6), WHITE, wob=0.2)
    cv.ink(ell(cx, cy, r * 0.7, r * 0.66, 18)[list(range(9, 18)) + [0]], 2.0, OCHRE_D, smooth=True)
    for a in np.linspace(0, 2 * np.pi, 14, endpoint=False):
        p = np.array([cx, cy]) + np.array([np.cos(a), np.sin(a)]) * r * 0.85
        cv.fine([p, p + np.array([np.cos(a), np.sin(a)]) * 3], 1.2, 0.7)
    return cv


# ------------------------------------------------------------------ CHIEF JANG
JANG_HEAD = np.array([
    (0, -360), (-50, -356), (-88, -330), (-102, -290), (-104, -240), (-100, -190), (-92, -140), (-80, -96),
    (-60, -56), (-36, -24), (-14, -6), (0, -2), (14, -6), (36, -24), (60, -56), (80, -96), (92, -140),
    (100, -190), (104, -240), (102, -290), (88, -330), (50, -356)], float)


def jang_head(e, key='jang'):
    cv = Cv(('jang_head_v2',))
    jd = e.get('jd', 0) * 0.8
    MY = -108
    W = lambda P: jaw_warp(P, MY, jd, 0.5)
    cv.sub('ears')
    for s in (-1, 1):
        ear = np.array([(s * 98, -252), (s * 138, -270), (s * 150, -230), (s * 140, -186), (s * 112, -176),
                        (s * 98, -196)])
        cv.shape(ear, SKIN, 3.2, wob=0.5)
        cv.ink([(s * 128, -248), (s * 136, -222), (s * 124, -196)], 2.2, op=0.8)
    cv.sub('neck')
    cv.fill(np.array([(-40, -40), (40, -40), (44, 40), (-44, 40)]), SKIN_D, wob=0.5)
    cv.sub('skull')
    head = W(JANG_HEAD)
    cv.fill(head, SKIN, wob=0.8)
    with cv.clip(head):
        cv.sub('shade')
        cv.fill(np.array([(52, -350), (70, -260), (56, -200), (66, -120), (40, -40), (130, -40), (130, -360)]),
                SKIN_D, wob=0.6, op=0.95)
        # gaunt hollow cheeks
        for s in (-1, 1):
            cv.fill(ell(s * 70, -132, 18, 36, 12), SKIN_D, wob=0.4, op=0.85)
        cv.fill(ell(-50, -300, 30, 16, 12, rot=-0.2), SKIN_L, wob=0.5)
        cv.fill(ell(-72, -176, 14, 10, 10), SKIN_L, wob=0.4)
        cv.sub('stub')
        stipple(cv, W(np.array([(-90, -130), (90, -130), (40, -10), (-40, -10)])), 30, (0.5, 1.0), FINE, 0.5)
        cv.sub('lines')
        for i, y in enumerate((-286, -300)):
            cv.ink([(-58, y + 6), (0, y - 2), (58, y + 6)], 1.8, FINE, 0.6, taper=(0.4, 0.4))
    cv.sub('outline')
    cv.outline(head, 4.2, pieces=4)
    ee = e.get('eye', {})
    for s in (-1, 1):
        cv.sub(f'bag{s}')
        bags(cv, s * 34, -208, 15, 2, 6.0, 1.8, side=s)
        cv.sub(f'eye{s}')
        eye(cv, s * 34, -226, 13, 8, dict(ee, lid=ee.get('lid', 0.5)), side=s, lash_w=3.8)
    cv.sub('brows')
    b = e.get('brow', 0)
    for s in (-1, 1):
        if e.get('sadbrow'):
            brow(cv, s * 36, -256, 22, -8, 7, HAIR, side=s)
        else:
            brow(cv, s * 36, -254 - (-b if b < 0 else 0) * 0.8, 24, max(b, 0) * 0.8 - 3, 7, HAIR, side=s)
    cv.sub('nose')
    # long blade nose
    nose(cv, 4, -160, 24, 54, SKIN, SKIN_D, SKIN_L, flare=e.get('flare', 0), hook=6)
    cv.ink([(-8, -220), (-10, -190), (-14, -170)], 2.4, op=0.85)
    cv.sub('folds')
    for s in (-1, 1):
        cv.ink(W(np.array([(s * 26, -152), (s * 42, -124), (s * 46, -90)])), 2.4, INK, 0.85, taper=(0.3, 0.6))
    m = e.get('mouth', {})
    cv.sub('mouth')
    mouth(cv, 0, MY, 26, m)
    # pencil mustache
    cv.sub('must')
    for s in (-1, 1):
        cv.ink([(s * 2, -126), (s * 18, -128), (s * 34, -122)], 3.6, HAIR, taper=(0.1, 0.5))
    cv.sub('chin')
    cv.ink(W(np.array([(-16, -40), (0, -34), (16, -40)])), 2.2, INK, 0.8, taper=(0.4, 0.4))
    # cap
    cv.sub('cap')
    cap = np.array([(-108, -292), (-100, -340), (-70, -372), (0, -386), (70, -372), (100, -340), (108, -292)])
    cv.fill(cap, COBALT, wob=0.5)
    with cv.clip(cap):
        cv.fill(np.array([(30, -400), (130, -400), (130, -280), (50, -280)]), COBALT_D, wob=0.4)
        dash_curve(cv, [(-104, -300), (0, -314), (104, -300)], w=1.4, color=CREAM, op=0.6)
        for k in range(18):
            p = np.array([np.random.default_rng(k).uniform(-80, 80), np.random.default_rng(k + 50).uniform(-370, -310)])
            cv.poly(ell(p[0], p[1], 2.2, 1.8, 6), [OCHRE, BRICK_L, CREAM][k % 3], 0.85)
    cv.outline(cap, 3.4, pieces=2)
    visor = np.array([(-112, -300), (-60, -290), (0, -286), (90, -292), (170, -278), (178, -266), (110, -262),
                      (0, -266), (-110, -276)])
    cv.shape(visor, COBALT_D, 3.4, wob=0.4, pieces=2)
    cv.fill(ell(0, -384, 10, 5, 8), COBALT_D, wob=0.2)
    return cv
