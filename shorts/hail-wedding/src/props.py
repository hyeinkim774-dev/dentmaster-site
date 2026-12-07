"""Props: the cobalt sedan and everything the script names."""
import numpy as np

from ink import Cv, ell, lerp, stipple, ticks, stroke_poly, blob_poly, catmull, dash_row, dash_curve, swirl, \
    roundel, stripes, wood, crack, rng_for
from face import eye, mouth, nose
from palette import *
from bodies import cat, pigeon, moth, spider

WELL = mix(INK, COBALT_D, 0.35)
TIRE = mix(INK, COBALT_D, 0.25)
GLASS = mix(COBALT_XL, LILAC, 0.4)

# ------------------------------------------------------------------ the sedan (side view, nose to the left)
WHEELS = [(-470, -100), (468, -100)]
WR = 104


def _car_outline():
    top = [(-772, -150), (-766, -224), (-738, -282), (-690, -310), (-560, -330), (-360, -340), (-300, -420),
           (-236, -508), (-120, -530), (150, -530), (290, -514), (370, -430), (432, -350), (600, -338),
           (712, -318), (760, -266), (774, -190), (768, -130)]
    bot = [(740, -84)]
    # rear arch
    for a in np.linspace(0, np.pi, 14):
        bot.append((WHEELS[1][0] + np.cos(a) * 128, WHEELS[1][1] + 18 - np.sin(a) * 128))
    bot += [(260, -70), (-260, -70)]
    for a in np.linspace(0, np.pi, 14):
        bot.append((WHEELS[0][0] + np.cos(a) * 128, WHEELS[0][1] + 18 - np.sin(a) * 128))
    bot += [(-748, -84)]
    return np.array(top + bot, float)


def car_back():
    cv = Cv(('car_back',))
    cv.sub('wells')
    for wx, wy in WHEELS:
        cv.fill(ell(wx, wy + 10, 126, 120, 24), WELL, wob=0.5)
    return cv


def wheel():
    cv = Cv(('wheel2',))
    cv.sub('tire')
    cv.shape(ell(0, 0, WR, WR, 30), TIRE, 4.2, wob=0.6)
    cv.fill(ell(0, 0, 76, 76, 24), CREAM, wob=0.4)
    cv.ink(np.vstack([ell(0, 0, 76, 76, 24), ell(0, 0, 76, 76, 24)[:2]]), 2.4)
    cv.shape(ell(0, 0, 58, 58, 22), STEEL, 3.0, wob=0.3)
    cv.fill(ell(14, 10, 50, 50, 20), STEEL_D, wob=0.3, op=0.5)
    roundel(cv, (0, 0), 30, INK, OCHRE, 0.8, petals=6, w=2.0)
    for a in np.linspace(0, 2 * np.pi, 10, endpoint=False):
        p0 = np.array([np.cos(a), np.sin(a)]) * 36
        p1 = np.array([np.cos(a), np.sin(a)]) * 54
        cv.ink([p0, p1], 2.0, INK, 0.8)
    cv.poly(ell(-22, -30, 9, 5, 8, rot=-0.6), WHITE, 0.95)
    for a in np.linspace(0, 2 * np.pi, 22, endpoint=False):
        p = np.array([np.cos(a), np.sin(a)])
        cv.fine([p * 86, p * 99], 1.6, 0.6)
    return cv


def car_body(night=False, ribbons=False):
    cv = Cv(('car_body3', night))
    O = _car_outline()
    cv.sub('fill')
    body = cv.fill(O, COBALT, wob=0.8)
    with cv.clip(body):
        cv.sub('shade')
        # lower body in shadow, hard diagonal split
        cv.fill(np.array([(-800, -200), (-200, -190), (400, -150), (800, -170), (800, 0), (-800, 0)]), COBALT_D,
                wob=0.5)
        # sky reflection band along the shoulder
        cv.fill(np.array([(-760, -276), (-560, -318), (-360, -326), (432, -336), (740, -300), (760, -270),
                          (430, -300), (-360, -296), (-560, -290), (-740, -252)]), COBALT_L, wob=0.5)
        cv.fill(np.array([(-230, -500), (-120, -522), (150, -522), (280, -506), (150, -490), (-120, -492)]),
                COBALT_L, wob=0.4)
        cv.sub('streaks')
        for x in (-600, -150, 300, 620):
            cv.fill(np.array([(x, -322), (x + 40, -326), (x - 20, -230), (x - 60, -226)]), COBALT_XL, wob=0.3,
                    op=0.5)
    cv.sub('outline')
    cv.outline(O, 4.6, pieces=6)
    cv.sub('glass')
    front = np.array([(-318, -338), (-232, -490), (-120, -508), (10, -508), (10, -346)], float)
    rear = np.array([(40, -346), (40, -508), (140, -508), (276, -494), (352, -420), (396, -350)], float)
    for gw in (front, rear):
        g = cv.fill(gw, GLASS, wob=0.4)
        with cv.clip(g):
            for x in (-260, -120, 90, 230):
                cv.fill(np.array([(x, -520), (x + 34, -520), (x - 70, -330), (x - 104, -330)]), WHITE, wob=0.2,
                        op=0.55)
            cv.fill(np.array([(-340, -380), (420, -380), (420, -330), (-340, -330)]), mix(GLASS, COBALT, 0.35),
                    wob=0.3, op=0.8)
        cv.outline(g, 3.4, pieces=2)
    cv.sub('trim')
    cv.ink([(-740, -262), (-560, -300), (-340, -312), (440, -318), (740, -282)], 6.5, STEEL, taper=(0.04, 0.04),
           press=0.05)
    cv.ink([(-740, -258), (-560, -296), (-340, -308), (440, -314), (740, -278)], 1.8, INK, 0.8, taper=(0.04, 0.04))
    # door seams + handles
    for x in (-320, 30, 380):
        cv.ink([(x, -330 if x != 380 else -320), (x + 6, -220), (x + 4, -96)], 3.0, INK, 0.9, taper=(0.1, 0.1))
    cv.ink([(-320, -100), (380, -100)], 2.6, INK, 0.7)
    for x in (-60, 300):
        h = np.array([(x, -284), (x + 56, -286), (x + 54, -272), (x + 2, -270)], float)
        cv.shape(h, STEEL, 2.2, wob=0.2)
        cv.poly(ell(x + 14, -282, 6, 2, 6), WHITE, 0.9)
    # bumpers
    cv.sub('bumpers')
    fb = np.array([(-792, -170), (-760, -186), (-700, -170), (-700, -120), (-760, -104), (-796, -120)], float)
    rb = np.array([(792, -170), (760, -186), (700, -170), (700, -120), (760, -104), (796, -120)], float)
    for b in (fb, rb):
        cv.shape(b, STEEL, 3.4, wob=0.3)
        cv.fill(b[[3, 4, 5]].tolist() + [(b[3][0], -140)], STEEL_D, wob=0.2, op=0.7)
    cv.poly(ell(-770, -166, 10, 4, 6), WHITE, 0.9)
    # headlight + tail light
    cv.sub('lights')
    hl = ell(-738, -238, 30, 34, 18)
    cv.shape(hl, STEEL, 3.4, wob=0.3)
    cv.fill(ell(-740, -238, 21, 25, 16), OCHRE_L if night else CREAM, wob=0.2)
    cv.poly(ell(-746, -248, 7, 9, 8), WHITE, 0.95)
    tl = np.array([(744, -270), (766, -262), (770, -214), (748, -214)], float)
    cv.shape(tl, BRICK, 2.6, wob=0.2)
    # mirror + antenna
    cv.shape(np.array([(-300, -360), (-268, -380), (-250, -368), (-276, -348)], float), STEEL, 2.4, wob=0.2)
    cv.ink([(560, -338), (600, -560)], 2.4, INK, taper=(0.05, 0.5))
    # rocker panel dashes + fine marks
    dash_row(cv, (-640, -84), (640, -84), (8, 16), (6, 12), 1.6, COBALT_XL, 0.6)
    # hood glint
    cv.sub('glint')
    g0 = np.array([-560, -318])
    for a in (0, np.pi / 2):
        d = np.array([np.cos(a), np.sin(a)])
        cv.ink([g0 - d * 22, g0 + d * 22], 4.0, WHITE, taper=(0.5, 0.5))
    return cv


DENTS = None


def dent_list():
    global DENTS
    if DENTS is None:
        rng = rng_for('dents')
        pts = []
        # along roof, hood, trunk and shoulder line
        for _ in range(26):
            x = rng.uniform(-200, 270)
            pts.append((x, -522 + abs(x - 40) * 0.03 + rng.uniform(0, 10)))
        for _ in range(26):
            x = rng.uniform(-690, -380)
            pts.append((x, -330 + (x + 690) * -0.03 + rng.uniform(0, 26)))
        for _ in range(18):
            x = rng.uniform(450, 720)
            pts.append((x, -330 + rng.uniform(0, 26)))
        for _ in range(16):
            x = rng.uniform(-560, 700)
            pts.append((x, -296 + rng.uniform(0, 26)))
        DENTS = np.array(pts)
        rng.shuffle(DENTS)
    return DENTS


def car_dents(n):
    cv = Cv(('car_dents', n))
    D = dent_list()[:n]
    for i, (x, y) in enumerate(D):
        cv.sub(f'd{i}')
        r = 7 + (i * 37 % 7)
        cv.poly(ell(x, y + 2, r, r * 0.45, 10), COBALT_D, 0.95)
        cv.ink([(x - r, y + 1), (x, y + r * 0.55), (x + r, y + 1)], 1.6, INK, 0.7, taper=(0.4, 0.4))
        cv.ink([(x - r * 0.7, y - 1), (x, y - r * 0.3), (x + r * 0.6, y - 1)], 1.6, COBALT_XL, 0.95,
               taper=(0.4, 0.4))
    if n == 0:
        cv.poly(ell(0, -300, 1, 1, 4), COBALT, 0.0)
    return cv


def crumple(depth=1.0):
    """Belly-sized crater in the hood (side view)."""
    cv = Cv(('crumple', round(depth, 2)))
    cv.sub('c')
    cx, cy = -470, -334
    sag = 46 * depth
    P = np.array([(cx - 170, cy - 2), (cx - 80, cy + sag * 0.7), (cx, cy + sag), (cx + 80, cy + sag * 0.7),
                  (cx + 170, cy - 2), (cx, cy - 6)], float)
    cv.fill(P, COBALT_D, wob=0.6)
    cv.fill(np.array([(cx - 170, cy - 4), (cx - 60, cy + sag * 0.5), (cx + 40, cy + sag * 0.75),
                      (cx + 170, cy - 4), (cx, cy - 12)], float), WELL, wob=0.5, op=0.3)
    cv.ink([(cx - 140, cy + sag * 0.2), (cx - 40, cy + sag * 0.75), (cx + 60, cy + sag * 0.7)], 3.0, COBALT_XL,
           0.9, taper=(0.4, 0.4))
    # erase the old top edge above the crater with sky-coloured nothing: ink the new sagging line
    cv.ink([(cx - 176, cy - 4), (cx - 80, cy + sag * 0.72), (cx, cy + sag), (cx + 80, cy + sag * 0.72),
            (cx + 176, cy - 4)], 4.4)
    rng = cv.rng()
    for k in range(9):
        a = np.pi * (0.1 + 0.8 * k / 8)
        p0 = np.array([cx, cy + sag * 0.8])
        p1 = p0 + np.array([np.cos(a) * 150, np.sin(a) * 60]) * rng.uniform(0.6, 1)
        cv.ink([p0, lerp(p0, p1, 0.5) + rng.normal(0, 6, 2), p1], 2.2, INK, 0.8, taper=(0.3, 0.5))
    for k in range(5):
        x = cx + rng.uniform(-120, 120)
        cv.ink([(x, cy + 6), (x + 18, cy + 22)], 2.6, COBALT_XL, 0.9)
    return cv


def ribbon(t=0.0):
    """Wedding bow on the hood with fluttering tails (t = flutter phase)."""
    cv = Cv(('ribbon', round(t % (2 * np.pi), 2)))
    cv.sub('tails')
    for k, (dx, ln) in enumerate(((-30, 220), (20, 260))):
        xs = np.linspace(0, ln, 9)
        ys = 26 * np.sin(xs / 60 + t * 2 + k) * (xs / ln) + xs * 0.25
        c = np.c_[-560 + dx + xs, -380 + ys]
        P = stroke_poly(c, 22, cv.rng(), taper=(0.02, 0.15), press=0.1, jit=0.3)
        cv.poly(P, WHITE)
        cv.outline(P, 2.2, pieces=2)
    cv.sub('bow')
    for s in (-1, 1):
        loop = np.array([(-560, -372), (-560 + s * 60, -420), (-560 + s * 84, -390), (-560 + s * 60, -350)], float)
        cv.shape(loop, WHITE, 3.0, wob=0.4)
        cv.fine([(-560 + s * 14, -380), (-560 + s * 54, -396)], 1.5, 0.6)
    cv.shape(ell(-560, -376, 16, 14, 10), CREAM, 3.0, wob=0.3)
    # flowers
    for x, y, c in ((-610, -346, BRICK_L), (-520, -350, OCHRE_L), (-575, -340, LILAC)):
        roundel(cv, (x, y), 12, INK, c, 0.8, petals=5, w=1.6)
    return cv


# ------------------------------------------------------------------ hail
def hail(k=0, r=9):
    cv = Cv(('hail', k, r))
    cv.sub('h')
    rr = rng_for('hail', k)
    P = ell(0, 0, r, r * rr.uniform(0.85, 1.0), 12)
    P += rr.normal(0, r * 0.06, P.shape)
    cv.shape(P, WHITE, 2.2, wob=0.4, pieces=1)
    cv.fill(ell(r * 0.25, r * 0.25, r * 0.55, r * 0.5, 8), LILAC, wob=0.2)
    cv.poly(ell(-r * 0.35, -r * 0.35, r * 0.25, r * 0.18, 6), WHITE)
    return cv


def hail_streak(L=70, w=7):
    cv = Cv(('streak', L, w))
    cv.sub('s')
    P = stroke_poly([(0, -L), (0, -L * 0.4), (0, 0)], w, cv.rng(), taper=(0.9, 0.08), press=0.1, jit=0.2)
    cv.poly(P, WHITE, 0.75)
    return cv


def splash(k=0):
    cv = Cv(('splash', k))
    cv.sub('s')
    rr = rng_for('splash', k)
    for j in range(5):
        a = -np.pi / 2 + (j - 2) * 0.45 + rr.normal(0, 0.1)
        L = rr.uniform(10, 22)
        cv.ink([(0, 0), (np.cos(a) * L * 0.6, np.sin(a) * L * 0.6), (np.cos(a) * L, np.sin(a) * L + 3)], 2.2,
               WHITE, 0.9, taper=(0.2, 0.6))
    return cv


# ------------------------------------------------------------------ small props
def teacup():
    cv = Cv(('cup',))
    cv.sub('c')
    body = np.array([(-30, -40), (30, -40), (24, -6), (0, 4), (-24, -6)], float)
    cv.shape(body, CREAM, 3.0, wob=0.3)
    cv.fill(ell(0, -40, 30, 7, 14), mix(BRICK_D, OCHRE_D, 0.5), wob=0.2)
    cv.ink(np.vstack([ell(0, -40, 30, 7, 14), ell(0, -40, 30, 7, 14)[:2]]), 2.4)
    handle = [(28, -32), (44, -30), (42, -14), (24, -14)]
    cv.ink(handle, 4.0)
    roundel(cv, (0, -20), 8, BRICK, None, 0.8, petals=5, w=1.2)
    cv.shape(ell(0, 6, 42, 8, 16), CREAM, 2.6, wob=0.2)
    for k in range(3):
        x = -10 + k * 10
        cv.ink([(x, -50), (x - 6, -66), (x + 2, -82)], 1.8, WHITE, 0.6, taper=(0.4, 0.6))
    return cv


def photo():
    """Daughter in her veil, in a scalloped cream frame (held at the bottom)."""
    cv = Cv(('photo2',))
    cv.sub('frame')
    w, h = 110, 140
    out = []
    for i, (a, b) in enumerate((((-w, -h), (w, -h)), ((w, -h), (w, h)), ((w, h), (-w, h)), ((-w, h), (-w, -h)))):
        for t in np.linspace(0, 1, 12, endpoint=False):
            p = lerp(a, b, t)
            n = np.array([-(b[1] - a[1]), b[0] - a[0]], float)
            n /= np.linalg.norm(n)
            out.append(p - n * (5 if int(t * 12) % 2 else 0))
    cv.shape(np.array(out), WHITE, 3.0, wob=0.3, pieces=3, smooth=False)
    pic = np.array([(-88, -118), (88, -118), (88, 100), (-88, 100)], float)
    cv.fill(pic, LILAC, wob=0.3, smooth=False)
    with cv.clip(pic):
        cv.fill(np.array([(-90, -120), (10, -120), (-90, 40)]), mix(LILAC, WHITE, 0.4), wob=0.2)
        cv.sub('veil')
        veil = np.array([(-6, -110), (60, -70), (84, 20), (90, 110), (-90, 110), (-84, 20), (-60, -70)], float)
        cv.fill(veil, WHITE, wob=0.6, op=0.9)
        cv.sub('dress')
        cv.fill(np.array([(-60, 60), (60, 60), (80, 110), (-80, 110)], float), CREAM, wob=0.4)
        cv.sub('face')
        f = ell(0, -18, 40, 50, 20)
        cv.shape(f, SKIN, 2.6, wob=0.4)
        cv.fill(np.array([(-44, -50), (-20, -74), (20, -74), (44, -50), (40, -26), (20, -54), (-20, -54),
                          (-40, -26)], float), mix(INK, BRICK_D, 0.4), wob=0.4)
        for s in (-1, 1):
            cv.ink([(s * 10, -22), (s * 16, -16), (s * 24, -22)], 2.6)
            cv.fill(ell(s * 22, -4, 8, 5, 8), SKIN_L, wob=0.2)
        cv.ink([(-2, -10), (2, 0)], 1.6, op=0.7)
        cv.ink([(-12, 12), (0, 18), (12, 12)], 2.4)
        cv.fill(ell(0, 15, 6, 3, 8), BRICK, wob=0.1)
        cv.sub('crown')
        for x in (-24, -8, 8, 24):
            cv.fill(ell(x, -66, 7, 7, 8), OCHRE_L, wob=0.2)
        roundel(cv, (54, 60), 12, INK, BRICK_L, 0.8, petals=5)
        roundel(cv, (34, 74), 10, INK, OCHRE_L, 0.8, petals=5)
    cv.outline(pic, 2.6, pieces=2)
    cv.text(0, 128, '우리 딸', 20, BRICK_D, font='NanumPen', weight='normal')
    return cv


def estimate():
    cv = Cv(('estimate',))
    cv.sub('p')
    P = np.array([(-120, -150), (118, -156), (124, 150), (-116, 156)], float)
    cv.shape(P, WHITE, 3.0, wob=0.6, smooth=False)
    cv.text(0, -110, '견 적 서', 30, INK, font='NanumMyeongjo', weight='bold', spacing=4)
    for i, y in enumerate((-70, -36, -2)):
        dash_row(cv, (-90, y), (90, y), (6, 12), (4, 6), 1.3, FINE, 0.5)
    cv.text(-80, -46, '판금', 20, FINE, font='NanumPen', anchor='start')
    cv.text(-80, -12, '도색', 20, FINE, font='NanumPen', anchor='start')
    cv.text(10, 70, '7일', 64, BRICK, font='NanumBrush', weight='normal')
    cv.ink(ell(10, 50, 70, 44, 20)[list(range(14, 20)) + list(range(0, 13))], 3.4, BRICK, 0.9)
    cv.fill(ell(84, 118, 24, 24, 14), BRICK, wob=0.4, op=0.75)
    cv.text(84, 126, '印', 22, WHITE, font='NanumMyeongjo')
    return cv


def calendar(marks=7):
    cv = Cv(('calendar', marks))
    cv.sub('c')
    P = np.array([(-100, -130), (100, -132), (102, 130), (-98, 132)], float)
    cv.shape(P, WHITE, 3.0, wob=0.5, smooth=False)
    cv.fill(np.array([(-100, -130), (100, -132), (100, -84), (-100, -84)], float), BRICK, wob=0.3, smooth=False)
    cv.text(0, -96, '7월', 30, WHITE, font='NanumBarunpen')
    k = 0
    for r in range(4):
        for c in range(7):
            x, y = -84 + c * 28, -60 + r * 46
            cv.fine([(x - 8, y), (x + 8, y)], 1.4, 0.5)
            if r == 1 and k < marks:
                cv.ink([(x - 10, y - 14), (x + 10, y + 6)], 3.0, BRICK)
                cv.ink([(x + 10, y - 14), (x - 10, y + 6)], 3.0, BRICK)
                k += 1
    cv.shape(ell(0, -140, 6, 6, 8), STEEL_D, 1.8, wob=0.1)
    return cv


def spraygun():
    cv = Cv(('spraygun',))
    cv.sub('g')
    cup = np.array([(-20, -110), (20, -110), (24, -50), (-24, -50)], float)
    cv.shape(cup, STEEL, 3.0, wob=0.3)
    cv.fill(np.array([(4, -108), (20, -108), (24, -52), (8, -52)], float), STEEL_D, wob=0.2, op=0.7)
    body = np.array([(-60, -50), (60, -50), (70, -30), (-50, -24)], float)
    cv.shape(body, STEEL, 3.0, wob=0.3)
    cv.shape(np.array([(-80, -46), (-60, -48), (-58, -30), (-80, -32)], float), BRICK, 2.4, wob=0.2)
    grip = np.array([(20, -30), (44, -30), (40, 60), (16, 60)], float)
    cv.shape(grip, mix(INK, COBALT_D, 0.4), 3.0, wob=0.3)
    cv.ink([(10, -24), (0, 10), (8, 30)], 3.0)
    return cv


def fan(angle=0.0):
    cv = Cv(('fan', round(angle % 120, 1)))
    cv.sub('cage')
    for k in range(3):
        a = np.radians(angle + k * 120)
        c, s = np.cos(a), np.sin(a)
        blade = np.array([(0, 0), (30, -90), (0, -120), (-26, -86)], float)
        B = np.c_[blade[:, 0] * c - blade[:, 1] * s, blade[:, 0] * s + blade[:, 1] * c]
        cv.shape(B, COBALT_L, 2.6, wob=0.3)
    cv.shape(ell(0, 0, 18, 18, 10), STEEL_D, 2.4, wob=0.2)
    ring = ell(0, 0, 132, 132, 36)
    cv.ink(np.vstack([ring, ring[:2]]), 4.0, INK, 0.9)
    for a in np.linspace(0, np.pi, 6, endpoint=False):
        d = np.array([np.cos(a), np.sin(a)]) * 130
        cv.ink([-d, d], 1.6, INK, 0.55)
    return cv


def paint_can(color=BRICK, w=60, h=74, label=True, dust=False, key=0):
    cv = Cv(('can', color, w, h, label, dust, key))
    cv.sub('c')
    body = np.array([(-w / 2, -h), (w / 2, -h), (w / 2, 0), (-w / 2, 0)], float)
    cv.shape(body, STEEL, 3.0, wob=0.4, smooth=False)
    cv.fill(np.array([(w * 0.15, -h), (w / 2, -h), (w / 2, 0), (w * 0.15, 0)], float), STEEL_D, wob=0.3, op=0.7)
    if label:
        lb = np.array([(-w / 2, -h * 0.75), (w / 2, -h * 0.75), (w / 2, -h * 0.25), (-w / 2, -h * 0.25)], float)
        cv.fill(lb, color, wob=0.3, smooth=False)
        cv.outline(lb, 1.8, pieces=1)
        roundel(cv, (0, -h * 0.5), min(w, h) * 0.14, INK, CREAM, 0.7, petals=6, w=1.2)
    cv.fill(ell(0, -h, w / 2, w * 0.12, 14), mix(STEEL, WHITE, 0.4), wob=0.2)
    cv.ink(np.vstack([ell(0, -h, w / 2, w * 0.12, 14), ell(0, -h, w / 2, w * 0.12, 14)[:2]]), 2.4)
    drip = np.array([(-w * 0.3, -h), (-w * 0.2, -h), (-w * 0.2, -h * 0.75), (-w * 0.25, -h * 0.7),
                     (-w * 0.3, -h * 0.8)], float)
    cv.fill(drip, color, wob=0.2)
    if dust:
        stipple(cv, ell(0, -h, w / 2, w * 0.12, 14), 400, (0.6, 1.3), CREAM_D, 0.9)
        stipple(cv, body, 60, (0.5, 1.2), CREAM_D, 0.7)
    return cv


def rod(L=420, bend=True):
    """Thin steel dent rod with a bent tip and a wooden handle."""
    cv = Cv(('rod', L, bend))
    cv.sub('r')
    pts = [(0, 0), (L * 0.5, 0), (L, 0)]
    if bend:
        pts.append((L + 22, -16))
    cv.ink(pts, 6.5, STEEL_D, taper=(0.02, 0.25), press=0.05, smooth=False)
    cv.ink([(0, -2), (L * 0.5, -2), (L, -2)], 1.8, WHITE, 0.9, taper=(0.3, 0.3))
    h = np.array([(-120, -11), (4, -9), (4, 9), (-120, 11)], float)
    cv.shape(h, OCHRE, 3.0, wob=0.3)
    with cv.clip(h):
        for x in range(-110, 0, 14):
            cv.fine([(x, -8), (x + 10, 8)], 1.4, 0.6)
    cv.poly(ell(L * 0.62, -2, 10, 2.4, 6), WHITE)
    return cv


def tool_roll(open_t=1.0, taken=0):
    """Leather roll with eight rods in pockets; open_t 0..1 unrolls left->right."""
    cv = Cv(('roll', round(open_t, 2), taken))
    cv.sub('leather')
    W_ = 560 * max(open_t, 0.12)
    L = np.array([(-280, -160), (-280 + W_, -160), (-280 + W_, 160), (-280, 160)], float)
    L = cv.fill(np.vstack([L, L[:1]]), mix(BRICK_D, OCHRE_D, 0.45), wob=0.8, smooth=False)
    with cv.clip(L):
        stipple(cv, L, 20, (0.8, 1.8), BRICK_D, 0.5)
        for k in range(8):
            x = -250 + k * 66
            if x > -280 + W_ - 30:
                continue
            if k >= taken:
                cv.ink([(x + 8, -150), (x + 8, 120), (x + 22, 140)], 6.0, STEEL_D, taper=(0.02, 0.2), press=0.05)
                cv.ink([(x + 6, -150), (x + 6, 110)], 1.6, WHITE, 0.85, taper=(0.3, 0.3))
                hd = np.array([(x - 2, -230), (x + 18, -230), (x + 18, -150), (x - 2, -150)], float)
                cv.shape(hd, OCHRE, 2.6, wob=0.3)
            pocket = np.array([(x - 18, -20), (x + 36, -20), (x + 36, 160), (x - 18, 160)], float)
            cv.fill(pocket, mix(BRICK_D, OCHRE_D, 0.25), wob=0.4)
            dash_row(cv, (x - 16, -16), (x + 34, -16), (5, 8), (3, 5), 1.4, CREAM, 0.8)
            cv.ink([(x - 18, -20), (x - 18, 160)], 2.0, INK, 0.7)
    cv.outline(L, 3.6, pieces=3)
    if open_t < 1:
        rollx = -280 + W_
        cyl = np.array([(rollx - 20, -166), (rollx + 30, -166), (rollx + 30, 166), (rollx - 20, 166)], float)
        cv.shape(cyl, mix(BRICK_D, OCHRE_D, 0.6), 3.4, wob=0.4)
        for y in (-120, -40, 40, 120):
            cv.fine([(rollx - 14, y), (rollx + 24, y + 6)], 1.6, 0.6)
    cv.ink([(-300, 0), (-360, 20), (-400, 10)], 4.0, mix(BRICK_D, INK, 0.3), taper=(0.1, 0.5))
    return cv


def light_board(on=True):
    """Striped reading lamp: a tall panel of alternating bright/dark bars."""
    cv = Cv(('lightboard', on))
    cv.sub('frame')
    F = np.array([(-90, -620), (90, -620), (90, -160), (-90, -160)], float)
    cv.shape(F, mix(INK, COBALT_D, 0.4), 4.0, wob=0.4, smooth=False)
    for k in range(7):
        y0 = -600 + k * 62
        bar = np.array([(-74, y0), (74, y0), (74, y0 + 30), (-74, y0 + 30)], float)
        cv.fill(bar, WHITE if on else STEEL_D, wob=0.3, smooth=False)
    cv.ink([(0, -160), (0, -20)], 9, STEEL_D, taper=(0.02, 0.02), press=0.05)
    for s in (-1, 1):
        cv.ink([(0, -30), (s * 90, 0)], 8, STEEL_D, taper=(0.02, 0.2), press=0.05)
    cv.ink([(60, -160), (110, -60), (90, 0)], 3.0, INK, 0.8)
    return cv


def clock_face():
    cv = Cv(('clockface',))
    cv.sub('c')
    cv.shape(ell(0, 0, 80, 80, 30), CREAM, 4.0, wob=0.4)
    cv.ink(np.vstack([ell(0, 0, 70, 70, 30), ell(0, 0, 70, 70, 30)[:2]]), 2.0, OCHRE_D, 0.9)
    for k in range(12):
        a = k * np.pi / 6
        d = np.array([np.sin(a), -np.cos(a)])
        cv.ink([d * 56, d * 66], 3.0 if k % 3 == 0 else 1.8)
    cv.fill(ell(0, 0, 5, 5, 8), INK, wob=0.1)
    return cv


def clock_hand(L, w):
    cv = Cv(('chand', L, w))
    cv.sub('h')
    cv.ink([(0, 8), (0, -L * 0.5), (0, -L)], w, INK, taper=(0.05, 0.5), press=0.1)
    return cv


def cobweb():
    cv = Cv(('cobweb',))
    cv.sub('w')
    c = np.array([0.0, 0.0])
    spokes = [np.array([np.cos(a), np.sin(a)]) * 160 for a in np.linspace(0.05, np.pi / 2 - 0.05, 6)]
    for s in spokes:
        cv.ink([c, s * 0.5, s], 1.4, WHITE, 0.75, taper=(0.1, 0.5))
    for r in (40, 70, 100, 130):
        pts = [s / 160 * r + np.array([4, 4]) * (i % 2) for i, s in enumerate(spokes)]
        cv.ink(pts, 1.2, WHITE, 0.6, taper=(0.2, 0.2))
    return cv


def lamp(on=True):
    cv = Cv(('lamp', on))
    cv.sub('l')
    cv.ink([(0, -400), (0, -60)], 3.0, INK)
    shade = np.array([(-70, 0), (-40, -56), (40, -56), (70, 0)], float)
    cv.shape(shade, COBALT_D, 3.4, wob=0.3)
    cv.fill(np.array([(10, -54), (40, -56), (70, 0), (30, 0)], float), mix(COBALT_D, INK, 0.3), wob=0.2)
    cv.fill(ell(0, 4, 26, 18, 14), OCHRE_L if on else STEEL, wob=0.2)
    cv.ink(ell(0, 4, 26, 18, 14)[list(range(7, 14)) + [0]], 2.2)
    if on:
        g = np.array([-6.0, 6.0])
        for a in (0, np.pi / 2):
            d = np.array([np.cos(a), np.sin(a)])
            cv.ink([g - d * 18, g + d * 18], 3.4, WHITE, taper=(0.5, 0.5))
    return cv


def chalk_ring(r=14, k=0):
    cv = Cv(('chalk', r, k))
    cv.sub('c')
    P = ell(0, 0, r, r * 0.8, 14, rot=k * 0.7)
    cv.ink(np.vstack([P, P[:3]]), 2.6, WHITE, 0.9, jit=0.8)
    return cv


def zzz():
    cv = Cv(('zzz',))
    cv.sub('z')
    for i, (x, y, s) in enumerate(((0, 0, 1.0), (30, -40, 0.8), (54, -74, 0.6))):
        cv.ink([(x, y), (x + 26 * s, y), (x, y + 26 * s), (x + 26 * s, y + 26 * s)], 4 * s, COBALT_D, smooth=False)
    return cv


def sparkle(size=30):
    cv = Cv(('sparkle', size))
    cv.sub('s')
    for a in (0, np.pi / 2):
        d = np.array([np.cos(a), np.sin(a)])
        cv.ink([-d * size, d * size], size * 0.16, WHITE, taper=(0.5, 0.5))
    for a in (np.pi / 4, 3 * np.pi / 4):
        d = np.array([np.cos(a), np.sin(a)])
        cv.ink([-d * size * 0.45, d * size * 0.45], size * 0.09, WHITE, taper=(0.5, 0.5))
    return cv


def impact_lines(r0=60, r1=140, n=10, key=0):
    cv = Cv(('impact', r0, r1, n, key))
    cv.sub('i')
    rr = rng_for('imp', key)
    for k in range(n):
        a = 2 * np.pi * k / n + rr.uniform(-0.15, 0.15)
        d = np.array([np.cos(a), np.sin(a)])
        cv.ink([d * r0, d * (r0 + (r1 - r0) * rr.uniform(0.6, 1))], 5, INK, taper=(0.1, 0.7))
    return cv


def car_stripes(n_dents=60):
    """Lamp stripes reflected in the door panels; they kink where dents remain."""
    cv = Cv(('car_stripes', n_dents))
    cv.sub('s')
    door = np.array([(-318, -318), (380, -326), (384, -104), (-318, -100)], float)
    D = [d for d in dent_list()[:n_dents] if -330 < d[0] < 390 and d[1] > -320]
    with cv.clip(door):
        ys = np.linspace(-330, -90, 40)
        for x in np.arange(-300, 380, 70):
            xa = np.full_like(ys, x)
            for (dx, dy) in D:
                xa += 14 * np.exp(-((ys - dy) ** 2 + (x - dx) ** 2) / 900.0)
            P = np.vstack([np.c_[xa, ys], np.c_[xa + 26, ys][::-1]])
            cv.poly(P, WHITE, 0.55)
    return cv


def car_lower(night=False):
    """Door skin below the window line, redrawn over rods slid into the door."""
    base = car_body(night)
    cv = Cv(('car_lower', night))
    cv.defs = list(base.defs) + ['<clipPath id="lowerclip"><path d="M-800,-318 L800,-330 L800,0 L-800,0Z"/></clipPath>']
    cv.els = ['<g clip-path="url(#lowerclip)">'] + list(base.els) + ['</g>']
    cv.bb = list(base.bb)
    return cv


def moon_disc(r=60):
    cv = Cv(('moondisc', r))
    cv.sub('m')
    for k, (rr, op) in enumerate(((r * 2.2, 0.15), (r * 1.5, 0.25))):
        cv.poly(blob_poly(ell(0, 0, rr, rr, 30), 1.0, rng_for('mh', k)), LILAC, op)
    m = ell(0, 0, r, r, 26)
    cv.fill(m, mix(CREAM, WHITE, 0.4), wob=0.5)
    cv.poly(ell(-r * 0.3, -r * 0.2, r * 0.22, r * 0.18, 8), CREAM_D, 0.8)
    cv.poly(ell(r * 0.3, r * 0.25, r * 0.15, r * 0.12, 8), CREAM_D, 0.8)
    cv.ink(m[4:20], 2.2, INK, 0.6, smooth=False)
    return cv


def thread(L=100):
    cv = Cv(('thread', L))
    cv.sub('t')
    cv.ink([(0, 0), (0.5, L * 0.5), (0, L)], 1.4, WHITE, 0.8, taper=(0.05, 0.05), press=0.05)
    return cv


def crate():
    cv = Cv(('crate',))
    cv.sub('c')
    B = np.array([(-110, -130), (110, -130), (110, 0), (-110, 0)], float)
    cv.shape(B, OCHRE_D, 3.6, wob=0.4, smooth=False)
    with cv.clip(B):
        wood(cv, -110, -130, 110, 0, 44, False, FINE, 0.5, 1.3)
        cv.poly(np.array([(30, -140), (120, -140), (120, 10), (60, 10)]), mix(OCHRE_D, BRICK_D, 0.4), 0.7)
    cv.ink([(-100, -120), (100, -10)], 6, mix(OCHRE_D, INK, 0.3))
    return cv


def chalk_text(s='200'):
    cv = Cv(('chalktext2', s))
    cv.sub('t')
    for k in range(10):
        a = 2 * np.pi * k / 10
        cv.text(7 * np.cos(a), 7 * np.sin(a), s, 150, INK, font='NanumPen', weight='normal', op=0.55)
    cv.text(0, 0, s, 150, WHITE, font='NanumPen', weight='normal', op=0.95)
    cv.ink([(-120, 30), (0, 46), (130, 26)], 6, WHITE, 0.85, jit=1.5)
    return cv


def chalk_stick():
    cv = Cv(('chalkstick',))
    cv.sub('c')
    cv.shape(np.array([(-6, -40), (6, -40), (7, 40), (-7, 40)], float), WHITE, 1.8, wob=0.3, smooth=False)
    return cv


def mist(k=0):
    cv = Cv(('mist', k))
    cv.sub('m')
    rr = rng_for('mist', k)
    for j in range(6):
        p = rr.normal(0, 30, 2)
        cv.poly(blob_poly(ell(p[0], p[1], rr.uniform(14, 30), rr.uniform(10, 22), 12), 2.0, rr), LILAC, 0.25)
    return cv


def tear():
    cv = Cv(('tear',))
    cv.sub('t')
    cv.shape(np.array([(0, -16), (8, 0), (0, 8), (-8, 0)], float), COBALT_XL, 2.0, wob=0.2)
    return cv


def sleeve(L=600, dark=False):
    """Forearm, rolled cuff and shirt sleeve running back from the wrist (0,0) along -y,
    for close-up hands that enter from off-frame."""
    cv = Cv(('sleeve', L, dark))
    cv.sub('arm')
    arm = np.array([(-15, 8), (15, 8), (18, -60), (19, -96), (-19, -96), (-18, -60)], float)
    cv.shape(arm, SKIN_D if dark else SKIN, 3.0, wob=0.4, smooth=False)
    with cv.clip(arm):
        cv.fill(np.array([(5, 20), (24, 20), (24, -110), (6, -110)], float),
                mix(SKIN_D, BRICK_D, 0.4) if dark else SKIN_D, wob=0.3, op=0.8)
        ticks(cv, arm, 24, (3, 6), np.pi / 2 + 0.3, 0.3, 1.1, FINE, 0.55)
    cv.sub('sleeve')
    sl = np.array([(-25, -112), (25, -112), (31, -L), (-31, -L)], float)
    cv.shape(sl, CREAM_D if dark else CREAM, 3.4, wob=0.4, smooth=False)
    with cv.clip(sl):
        cv.fill(np.array([(8, -100), (36, -100), (36, -L - 10), (10, -L - 10)], float), CREAM_D, wob=0.3)
        for k in range(4):
            cv.fine([(-16, -170 - k * 100), (0, -158 - k * 100), (16, -168 - k * 100)], 1.4, 0.6)
    roll = np.array([(-27, -88), (27, -88), (28, -118), (-28, -118)], float)
    cv.shape(roll, CREAM_D, 2.8, wob=0.3, smooth=False)
    return cv


def one_dent(x=-60, y=-250, r=12):
    """A single hail dent (same drawing as car_dents) at a chosen spot on the door skin."""
    cv = Cv(('one_dent', x, y, r))
    cv.sub('d')
    cv.poly(ell(x, y + 2, r, r * 0.45, 10), COBALT_D, 0.95)
    cv.ink([(x - r, y + 1), (x, y + r * 0.55), (x + r, y + 1)], 1.6, INK, 0.7, taper=(0.4, 0.4))
    cv.ink([(x - r * 0.7, y - 1), (x, y - r * 0.3), (x + r * 0.6, y - 1)], 1.6, COBALT_XL, 0.95, taper=(0.4, 0.4))
    return cv
