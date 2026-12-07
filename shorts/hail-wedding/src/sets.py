"""Locations, each built as sky / back / mid / front layers in world units.

Light and shadow are two flat tones split along hard diagonals.
"""
import numpy as np

from ink import Cv, ell, lerp, stipple, ticks, stroke_poly, blob_poly, dash_row, dash_curve, bricks, wood, crack, \
    swirl, roundel, stripes, rng_for
from palette import *
from props import paint_can, calendar, cobweb, clock_face, light_board

TILE = mix(COBALT_D, INK, 0.25)


def halfplane(p0, d, side=1, R=6000):
    p0 = np.asarray(p0, float)
    d = np.asarray(d, float) / np.linalg.norm(d)
    n = np.array([-d[1], d[0]]) * side
    return np.array([p0 - d * R, p0 + d * R, p0 + d * R + n * R, p0 - d * R + n * R])


def surface(cv, poly, light, shadow, p0, d, side=1, line=True, w=4.0, op=1.0):
    P = cv.fill(poly, light, wob=0.6, smooth=False)
    with cv.clip(P):
        cv.poly(halfplane(p0, d, side), shadow, op, grow=False)
    if line:
        cv.outline(P, w, pieces=3, smooth=False)
    return P


def rect(x0, y0, x1, y1):
    return np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], float)


def cloud(cv, cx, cy, w, h, col, line=True, k=0):
    rr = rng_for('cloud', cx, cy, k)
    pts = []
    n = 9
    for i in range(n):
        a = np.pi + np.pi * i / (n - 1)
        r = 1 + 0.25 * rr.uniform(-1, 1)
        pts.append((cx + np.cos(a) * w * 0.5 * r, cy + np.sin(a) * h * r))
    pts += [(cx + w * 0.5, cy + h * 0.15), (cx - w * 0.5, cy + h * 0.15)]
    P = cv.fill(np.array(pts), col, wob=1.5)
    if line:
        cv.ink(P[: int(len(P) * 0.75)], 2.4, INK, 0.5, smooth=False)
    return P


def moon(cv, cx, cy, r):
    for k, (rr, op) in enumerate(((r * 3.2, 0.12), (r * 2.3, 0.18), (r * 1.6, 0.28))):
        cv.poly(blob_poly(ell(cx, cy, rr, rr, 40), 2.0, rng_for('halo', k)), LILAC, op)
    m = ell(cx, cy, r, r, 30)
    cv.fill(m, mix(CREAM, WHITE, 0.4), wob=0.6)
    for (dx, dy, s) in ((-0.3, -0.2, 0.22), (0.25, 0.15, 0.16), (-0.05, 0.4, 0.12), (0.35, -0.35, 0.1)):
        cv.poly(blob_poly(ell(cx + dx * r, cy + dy * r, r * s, r * s * 0.8, 10), 0.6, rng_for('crater', dx)),
                CREAM_D, 0.8)
    cv.ink(m[5:22], 2.4, INK, 0.6, smooth=False)


def window(cv, x0, y0, x1, y1, glass, frame=CREAM, lit=False, cross=True, curtain=None):
    f = cv.shape(rect(x0 - 10, y0 - 10, x1 + 10, y1 + 10), frame, 3.4, wob=0.5, smooth=False)
    g = cv.fill(rect(x0, y0, x1, y1), glass, wob=0.4, smooth=False)
    with cv.clip(g):
        if curtain:
            cv.fill(np.array([(x0, y0), (x0 + (x1 - x0) * 0.35, y0), (x0 + (x1 - x0) * 0.2, y1), (x0, y1)]),
                    curtain, wob=0.6, smooth=False)
            for k in range(4):
                xx = x0 + (x1 - x0) * (0.06 + 0.07 * k)
                cv.fine([(xx, y0), (xx - 4, y1)], 1.5, 0.5)
        if not lit:
            cv.poly(np.array([(x0 + (x1 - x0) * 0.5, y0), (x0 + (x1 - x0) * 0.7, y0),
                              (x0 + (x1 - x0) * 0.3, y1), (x0 + (x1 - x0) * 0.1, y1)]), WHITE, 0.35)
    if cross:
        cv.ink([((x0 + x1) / 2, y0), ((x0 + x1) / 2, y1)], 5.0, frame, taper=(0.02, 0.02), press=0.05)
        cv.ink([(x0, (y0 + y1) / 2), (x1, (y0 + y1) / 2)], 5.0, frame, taper=(0.02, 0.02), press=0.05)
    cv.outline(g, 2.6, pieces=2, smooth=False)


def sign(cv, x, y, w, h, text, bg, fg, font='NanumBrush', size=None, rot=0):
    b = cv.shape(rect(x - w / 2, y - h / 2, x + w / 2, y + h / 2), bg, 3.6, wob=0.6, smooth=False)
    with cv.clip(b):
        wood(cv, x - w / 2, y - h / 2, x + w / 2, y + h / 2, plank=h / 2, color=FINE, op=0.25, w=1.2, seam=FINE)
    cv.text(x, y + (size or h * 0.6) * 0.36, text, size or h * 0.62, fg, font=font, weight='normal', rot=rot)


def wires(cv, pts, sag=60, w=2.2, op=0.85):
    for a, b in zip(pts, pts[1:]):
        a, b = np.asarray(a, float), np.asarray(b, float)
        m = (a + b) / 2 + (0, sag)
        cv.ink([a, m, b], w, INK, op, taper=(0.02, 0.02), press=0.1)


def pole(cv, x, y0, y1, w=30, col=mix(CREAM_D, STORM, 0.3), shade=None):
    P = cv.shape(np.array([(x - w / 2, y0), (x + w / 2, y0), (x + w * 0.6, y1), (x - w * 0.6, y1)]), col, 3.6,
                 wob=0.4, smooth=False)
    with cv.clip(P):
        cv.poly(rect(x + w * 0.1, y0 - 10, x + w, y1 + 10), shade or mix(col, COBALT_D, 0.35), 1.0)
        ticks(cv, P, 6, (4, 9), np.pi / 2, 0.2, 1.3, FINE, 0.5)
    cv.shape(rect(x - 90, y0 + 30, x + 90, y0 + 46), mix(col, INK, 0.3), 3.0, wob=0.3, smooth=False)
    for s in (-1, 1):
        cv.shape(ell(x + s * 70, y0 + 20, 8, 12, 8), WHITE, 2.0, wob=0.2)


def tiles(cv, x0, x1, y_top, y_bot, col=TILE, light=None):
    """Korean tile roof band: wavy rows + ridge."""
    P = np.array([(x0 - 40, y_bot), (x0 + 20, y_top), (x1 - 20, y_top), (x1 + 40, y_bot)], float)
    cv.fill(P, col, wob=0.8, smooth=False)
    with cv.clip(P):
        if light:
            cv.poly(np.array([(x0 - 40, y_top), (x0 + (x1 - x0) * 0.45, y_top), (x0 + (x1 - x0) * 0.3, y_bot),
                              (x0 - 40, y_bot)]), light, 0.9)
        for x in np.arange(x0 - 30, x1 + 40, 26):
            cv.ink([(x, y_top + 4), (x + 3, (y_top + y_bot) / 2), (x - 4, y_bot)], 2.0, INK, 0.55, taper=(0.1, 0.3))
        for y in np.arange(y_top + 18, y_bot, 18):
            dash_row(cv, (x0 - 40, y), (x1 + 40, y), (14, 22), (2, 4), 1.4, mix(col, CREAM, 0.4), 0.6)
    cv.outline(P, 3.8, pieces=3, smooth=False)
    ridge = np.array([(x0 + 10, y_top - 16), (x1 - 10, y_top - 16), (x1 + 10, y_top + 4), (x0 - 10, y_top + 4)])
    cv.shape(ridge, mix(col, INK, 0.3), 3.2, wob=0.4, smooth=False)
    cv.ink([(x0 - 40, y_bot), (x0 - 70, y_bot - 24)], 6, mix(col, INK, 0.3))
    cv.ink([(x1 + 40, y_bot), (x1 + 70, y_bot - 24)], 6, mix(col, INK, 0.3))


# ================================================================== STREET IN THE HAIL (storm day)
def street_hail():
    sky = Cv(('st_sky',))
    sky.sub('base')
    sky.poly(rect(-1700, -3300, 1700, 200), STORM)
    sky.poly(np.array([(-1700, -2300), (1700, -2700), (1700, -2350), (-1700, -1950)]), mix(STORM, SKY_DAY, 0.5))
    sky.poly(np.array([(-1700, -1700), (1700, -2100), (1700, -1850), (-1700, -1500)]), mix(STORM, LILAC, 0.5))
    sky.sub('clouds')
    for i, (x, y, w, h) in enumerate(((-900, -2900, 1100, 260), (300, -3000, 1300, 300), (-200, -2500, 900, 200),
                                      (900, -2400, 800, 220), (-1100, -2150, 900, 180), (500, -1900, 1100, 220))):
        cloud(sky, x, y, w, h, mix(COBALT_L, STORM, 0.35 + 0.1 * (i % 2)), k=i)
        cloud(sky, x + 60, y + 30, w * 0.7, h * 0.5, mix(COBALT_D, STORM, 0.5), line=False, k=i + 10)
    back = Cv(('st_back',))
    back.sub('roofs')
    for i, (x0, x1, yt, yb, h) in enumerate(((-1500, -700, -1700, -1580, 700), (-760, 100, -1840, -1700, 820),
                                             (40, 900, -1650, -1530, 700), (840, 1600, -1780, -1650, 760))):
        wall = rect(x0, yb, x1, yb + h)
        surface(back, wall, mix(SUN, STORM, 0.45), mix(SHADOW_VIOLET, STORM, 0.3), (x0 + (x1 - x0) * 0.6, yb),
                (-0.5, 1), side=1, w=3.0)
        for wx in np.arange(x0 + 80, x1 - 120, 220):
            window(back, wx, yb + 120, wx + 110, yb + 260, mix(GLASS_S, STORM, 0.2), mix(CREAM_D, STORM, 0.3))
        tiles(back, x0, x1, yt, yb, mix(TILE, STORM, 0.3), light=mix(COBALT_L, STORM, 0.5))
    back.sub('poles')
    pole(back, -980, -2050, -700, 26)
    pole(back, 1040, -2080, -700, 26)
    wires(back, [(-1700, -2000), (-1060, -2020), (-980, -2030), (960, -2060), (1700, -2040)], 80)
    wires(back, [(-1700, -1960), (-900, -1990), (1120, -2020), (1700, -2000)], 110, 1.8)
    mid = Cv(('st_mid',))
    mid.sub('shop')
    # Boss's two-storey shop: 마씨상회
    wall = rect(-760, -1460, 760, -140)
    surface(mid, wall, mix(SUN, STORM, 0.25), mix(SHADOW_VIOLET, STORM, 0.15), (250, -1460), (-0.55, 1), 1)
    with mid.clip(wall):
        bricks(mid, -760, -1460, 760, -140, 64, 28, FINE, 0.35, 1.5, chips=mix(SHADOW_VIOLET, STORM, 0.3))
    for wx in (-560, -110, 340):
        window(mid, wx, -1280, wx + 220, -1000, GLASS_S, CREAM, curtain=BRICK_L)
        mid.shape(rect(wx - 20, -990, wx + 240, -970), CREAM_D, 2.8, wob=0.3, smooth=False)
        for k in range(4):
            mid.shape(ell(wx + 30 + k * 55, -1000, 18, 14, 10), [BRICK, OCHRE, BRICK_L, LILAC][k], 2.2, wob=0.3)
    tiles(mid, -800, 800, -1600, -1460, TILE, light=mix(COBALT_L, STORM, 0.3))
    # awning + sign
    aw = np.array([(-800, -860), (800, -860), (860, -740), (-860, -740)], float)
    mid.fill(aw, BRICK, wob=0.6, smooth=False)
    with mid.clip(aw):
        for x in np.arange(-860, 860, 120):
            mid.poly(np.array([(x, -870), (x + 60, -870), (x + 75, -730), (x + 15, -730)]), CREAM, 1.0)
    mid.outline(aw, 4, pieces=3, smooth=False)
    for x in np.arange(-860, 860, 60):
        mid.ink([(x, -742), (x + 30, -716), (x + 60, -742)], 3.0, INK, 0.9, smooth=True)
    sign(mid, 0, -930, 640, 120, '마씨상회', CREAM, BRICK_D, size=96)
    # door + display windows
    door = rect(-130, -700, 130, -140)
    mid.shape(door, mix(BRICK_D, OCHRE_D, 0.4), 4, wob=0.4, smooth=False)
    with mid.clip(door):
        wood(mid, -130, -700, 130, -140, 52, True, FINE, 0.5, 1.3)
        mid.poly(rect(-90, -640, 90, -420), mix(GLASS_S, OCHRE_L, 0.4), 1.0)
    mid.shape(ell(90, -420, 12, 12, 10), GOLD, 2.4, wob=0.2)
    for x0 in (-640, 240):
        window(mid, x0, -680, x0 + 400, -300, GLASS_S, CREAM_D, cross=False)
        for k in range(5):
            mid.shape(rect(x0 + 30 + k * 74, -380 - (k % 2) * 40, x0 + 86 + k * 74, -300), [BRICK, OCHRE, COBALT_L,
                      CREAM, BRICK_L][k], 2.4, wob=0.4, smooth=False)
    # sidewalk + curb + street
    mid.sub('ground')
    sw = np.array([(-1700, -140), (1700, -140), (1700, -40), (-1700, -40)], float)
    surface(mid, sw, mix(CREAM_D, STORM, 0.35), mix(SHADOW_VIOLET, STORM, 0.3), (-200, -140), (1, 0.6), -1)
    for x in np.arange(-1700, 1700, 120):
        mid.fine([(x, -138), (x - 30, -42)], 1.6, 0.5)
    mid.shape(rect(-1700, -48, 1700, -20), mix(STEEL, STORM, 0.3), 3.2, wob=0.4, smooth=False)
    road = rect(-1700, -20, 1700, 1700)
    mid.fill(road, mix(STEEL_D, COBALT_D, 0.35), wob=0.5, smooth=False)
    with mid.clip(road):
        stipple(mid, rect(-1700, -20, 1700, 600), 10, (0.8, 2.0), FINE, 0.5)
        for x in np.arange(-1600, 1700, 420):
            mid.poly(np.array([(x, 700), (x + 220, 700), (x + 230, 740), (x + 10, 740)]), mix(CREAM, STORM, 0.3),
                     0.9)
        for k, (px, py, w) in enumerate(((-900, 160, 260), (500, 120, 360), (-200, 420, 300), (900, 460, 200), (-500, 1000, 400), (600, 1300, 300))):
            pd = ell(px, py, w, 26, 24)
            mid.fill(pd, mix(STORM, LILAC, 0.6), wob=1.2)
            mid.ink(pd[13:23], 2.0, INK, 0.5, smooth=False)
        for k in range(10):
            crack(mid, (-1500 + k * 330, rng_for('rc', k).uniform(30, 1500)), rng_for('rc2', k).uniform(0, 3),
                  120, 1.6, 0.3, FINE, 0.5)
    front = Cv(('st_front',))
    front.sub('hydrant')
    # near-foreground: mailbox post at left edge, hydrant at right
    mb = np.array([(-1010, -980), (-760, -980), (-760, -720), (-1010, -720)], float)
    front.shape(mb, BRICK, 4.4, wob=0.5, smooth=False)
    with front.clip(mb):
        front.poly(rect(-830, -990, -740, -700), BRICK_D, 1.0)
        front.ink([(-980, -900), (-800, -900)], 8, INK, taper=(0.02, 0.02))
    front.shape(rect(-910, -720, -860, 300), mix(INK, BRICK_D, 0.4), 4, wob=0.3, smooth=False)
    front.text(-890, -800, '우편', 50, CREAM, font='NanumBarunpen')
    return dict(sky=(sky, 0.25, 0.5), back=(back, 0.55, 0.75), mid=(mid, 1.0, 1.25), front=(front, 1.35, 1.25)), \
        (-1700, -3300, 1700, 1700)


GLASS_S = mix(SKY_DAY, LILAC, 0.4)


# ================================================================== BODY SHOP (interior, day)
def bodyshop():
    WALL = mix(COBALT_L, LILAC, 0.45)
    WALL_D = mix(COBALT, LILAC_D, 0.4)
    back = Cv(('bs_back',))
    back.sub('wall')
    wall = rect(-1500, -2600, 1500, -200)
    back.fill(wall, WALL, wob=0.4, smooth=False)
    with back.clip(wall):
        back.poly(np.array([(-1500, -2600), (-600, -2600), (-1500, -1400)]), WALL_D, 1.0)
        back.poly(np.array([(700, -2600), (1500, -2600), (1500, -200), (1100, -200)]), WALL_D, 1.0)
        for y in np.arange(-2560, -200, 160):
            dash_row(back, (-1500, y), (1500, y), (40, 120), (10, 30), 1.6, FINE, 0.35)
        for k in range(8):
            crack(back, (rng_for('bsc', k).uniform(-1400, 1400), rng_for('bsc2', k).uniform(-2400, -400)),
                  rng_for('bsc3', k).uniform(0, 6), 110, 1.5, 0.3, FINE, 0.5)
    back.sub('window')
    # tall window on the left: source of the warm light shaft
    window(back, -1150, -2050, -650, -1150, mix(SKY_DAY, WHITE, 0.3), CREAM, lit=True)
    back.sub('sign')
    sign(back, 200, -2240, 760, 150, '판금 · 도색', BRICK, CREAM, size=104)
    back.sub('cans')
    shelf = rect(-1400, -980, -600, -950)
    for y in (-980, -720):
        back.shape(rect(-1400, y, -600, y + 26), OCHRE_D, 3.0, wob=0.3, smooth=False)
    back.sub('booth')
    booth = rect(500, -1900, 1450, -200)
    back.fill(booth, mix(CREAM, LILAC, 0.5), wob=0.5, smooth=False, op=0.95)
    with back.clip(booth):
        for x in np.arange(500, 1450, 70):
            back.ink([(x, -1900), (x + 10, -1100), (x - 6, -200)], 2.2, LILAC_D, 0.7, taper=(0.05, 0.05))
        back.poly(np.array([(500, -1900), (900, -1900), (700, -200), (500, -200)]), mix(LILAC_D, COBALT, 0.2), 0.35)
    back.outline(booth, 3.6, pieces=3, smooth=False)
    back.shape(rect(480, -1930, 1470, -1900), STEEL_D, 3.0, wob=0.3, smooth=False)
    for x in np.arange(520, 1450, 70):
        back.shape(ell(x, -1912, 8, 8, 8), STEEL, 1.6, wob=0.1)
    back.sub('floor')
    floor = rect(-1500, -220, 1500, 1700)
    back.fill(floor, mix(STEEL_D, LILAC_D, 0.5), wob=0.4, smooth=False)
    with back.clip(floor):
        for k, (x, y, r) in enumerate(((-600, 100, 120), (300, 300, 90), (900, 60, 140))):
            back.poly(blob_poly(ell(x, y, r, r * 0.3, 20), 4, rng_for('oil', k)), mix(INK, COBALT_D, 0.3), 0.35)
        for x in np.arange(-1500, 1500, 300):
            back.ink([(x, -220), (x * 1.6, 500)], 2.0, FINE, 0.5)
        stipple(back, floor, 4, (0.8, 2.0), FINE, 0.5)
    back.ink([(-1500, -220), (1500, -220)], 4.0)
    # light shaft from the window (warm, hard edged)
    light = Cv(('bs_light',))
    light.sub('l')
    light.poly(np.array([(-1150, -2050), (-650, -2050), (1100, 1700), (300, 1700)]), SUN, 0.28)
    light.poly(np.array([(-1100, -2050), (-900, -2050), (450, 1700), (300, 1700)]), SUN, 0.18)
    return dict(back=(back, 0.8, 1.0), light=(light, 0.8, 0.5)), (-1500, -2600, 1500, 1700)


# ================================================================== ALLEY (night / day)
def alley(day=False):
    if day:
        SKY = SKY_DAY
        LIT = SUN
        SHD = SHADOW_VIOLET
        BR_L = mix(BRICK_L, SUN, 0.45)
        BR_D = mix(BRICK_D, SHADOW_VIOLET, 0.55)
    else:
        SKY = NIGHT_SHADOW
        LIT = NIGHT_LIGHT
        SHD = mix(NIGHT_SHADOW, COBALT, 0.3)
        BR_L = mix(BRICK_L, NIGHT_LIGHT, 0.4)
        BR_D = mix(NIGHT_SHADOW, BRICK_D, 0.35)
    key = 'day' if day else 'night'
    sky = Cv(('al_sky', key))
    sky.sub('s')
    sky.poly(rect(-1700, -3400, 1700, -600), SKY)
    if day:
        sky.poly(np.array([(-1700, -2200), (1700, -2500), (1700, -2300), (-1700, -2000)]), mix(SKY, WHITE, 0.25))
        for i, (x, y, w, h) in enumerate(((-700, -2900, 700, 160), (600, -2700, 800, 180), (0, -2350, 500, 110))):
            cloud(sky, x, y, w, h, WHITE, k=i)
    else:
        for k in range(70):
            r = rng_for('star', k)
            x, y = r.uniform(-1700, 1700), r.uniform(-3400, -1600)
            s = r.uniform(1.5, 4)
            sky.poly(ell(x, y, s, s, 6), CREAM, r.uniform(0.4, 0.9))
        moon(sky, 380, -2780, 150)
        for i, (x, y, w, h) in enumerate(((-900, -2500, 700, 120), (900, -2300, 600, 100))):
            cloud(sky, x, y, w, h, mix(COBALT, NIGHT_SHADOW, 0.4), k=i + 30)
    back = Cv(('al_back', key))
    back.sub('endwall')
    # far end wall with the little dent shop
    ew = rect(-900, -1900, 900, -100)
    surface(back, ew, BR_L, BR_D, (500, -1900), (-0.5, 1), 1)
    with back.clip(ew):
        bricks(back, -900, -1900, 900, -100, 60, 26, FINE, 0.45, 1.5, chips=BR_D)
    tiles(back, -960, 960, -2040, -1900, mix(TILE, SKY, 0.15), light=mix(COBALT_L, LIT, 0.4))
    back.sub('shop')
    # garage opening: warm inside at night, shade by day
    gd = rect(-520, -1150, 520, -100)
    inside = OCHRE_L if not day else mix(SHD, INK, 0.25)
    back.fill(gd, inside, wob=0.4, smooth=False)
    with back.clip(gd):
        if not day:
            back.poly(np.array([(-520, -1150), (100, -1150), (-200, -100), (-520, -100)]), mix(OCHRE_L, WHITE, 0.3),
                      0.9)
            # silhouettes of tools on the back wall
            for k in range(8):
                x = -440 + k * 110
                back.ink([(x, -1060), (x + 6, -880)], 6, mix(OCHRE_D, BRICK_D, 0.5), 0.8, taper=(0.1, 0.4))
                back.fill(ell(x, -1070, 12, 16, 8), mix(OCHRE_D, BRICK_D, 0.5), wob=0.2, op=0.8)
        else:
            for k in range(8):
                x = -440 + k * 110
                back.ink([(x, -1060), (x + 6, -880)], 6, mix(SHD, INK, 0.5), 0.8, taper=(0.1, 0.4))
    back.outline(gd, 4.4, pieces=3, smooth=False)
    # half-raised roll-up door
    rd = rect(-540, -1180, 540, -900)
    back.fill(rd, mix(STEEL_D, SHD, 0.4), wob=0.4, smooth=False)
    with back.clip(rd):
        for y in np.arange(-1170, -900, 22):
            back.ink([(-540, y), (540, y + 2)], 2.0, INK, 0.6, taper=(0.02, 0.02))
    back.outline(rd, 3.6, pieces=2, smooth=False)
    sign(back, 0, -1330, 520, 150, '덴 트', CREAM, BRICK, size=110)
    back.text(0, -1232, '도색 없이 폅니다', 36, CREAM if not day else INK, font='NanumPen', weight='normal')
    back.sub('lamp')
    # wall lamp over the sign
    back.ink([(0, -1520), (0, -1440)], 4)
    back.shape(np.array([(-50, -1440), (50, -1440), (30, -1410), (-30, -1410)], float), COBALT_D, 3, wob=0.2,
               smooth=False)
    back.fill(ell(0, -1408, 20, 9, 10), OCHRE_L if not day else STEEL, wob=0.2)
    back.sub('ground')
    gr = rect(-1700, -110, 1700, 1800)
    back.fill(gr, mix(SHD, STEEL_D, 0.3), wob=0.4, smooth=False)
    with back.clip(gr):
        if not day:
            back.poly(np.array([(-600, -110), (600, -110), (1300, 1800), (-1200, 1800)]), mix(OCHRE_L, NIGHT_LIGHT, 0.5),
                      0.45)
        else:
            back.poly(np.array([(-1700, -110), (200, -110), (-700, 1800), (-1700, 1800)]), mix(SUN, STEEL, 0.4), 0.6)
        # cobbles
        rr = rng_for('cob', key)
        for y in np.arange(-100, 1800, 46):
            x = -1700 + (y % 92) * 0.5
            while x < 1700:
                w = rr.uniform(60, 90)
                back.ink([(x, y + 4), (x + w * 0.5, y), (x + w - 6, y + 5)], 1.6, FINE, 0.5, taper=(0.3, 0.3))
                x += w
        for k, (px, py, w) in enumerate(((-700, 300, 300), (500, 450, 260), (0, 120, 200), (-300, 1100, 380), (700, 1400, 300))):
            pd = ell(px, py, w, 30, 24)
            back.fill(pd, mix(SKY, LIT, 0.35) if not day else mix(SKY_DAY, WHITE, 0.2), wob=1.2)
            back.ink(pd[13:23], 2.0, INK, 0.5, smooth=False)
    back.ink([(-1700, -110), (1700, -110)], 3.6)
    sides = Cv(('al_sides', key))
    sides.sub('left')
    # side walls in perspective
    lw = np.array([(-1700, -2600), (-900, -1950), (-900, -110), (-1700, 400)], float)
    rw = np.array([(1700, -2600), (900, -1950), (900, -110), (1700, 400)], float)
    surface(sides, lw, BR_L, BR_D, (-1300, -2600), (0.25, 1), -1 if day else 1)
    with sides.clip(lw):
        for k in range(22):
            t = k / 21
            ya = lerp(-2600, 400, t)
            yb = lerp(-1950, -110, t)
            sides.ink([(-1700, ya), (-900, yb)], 1.6, FINE, 0.5, taper=(0.05, 0.05))
        for k in range(30):
            r = rng_for('lw', k, key)
            t = r.uniform(0.05, 0.95)
            x = lerp(-1700, -900, r.uniform(0, 1))
            yb = lerp(lerp(-2600, -1950, (x + 1700) / 800), lerp(400, -110, (x + 1700) / 800), t)
            sides.ink([(x, yb - 20), (x + 4, yb + 18)], 1.6, FINE, 0.5)
        window(sides, -1500, -1500, -1150, -1100, mix(SKY, LIT, 0.4) if not day else GLASS_S, CREAM_D,
               lit=not day)
    sides.outline(lw, 4.4, pieces=3, smooth=False)
    sides.sub('right')
    surface(sides, rw, BR_L, BR_D, (1300, -2600), (-0.25, 1), -1 if not day else 1)
    with sides.clip(rw):
        for k in range(22):
            t = k / 21
            sides.ink([(1700, lerp(-2600, 400, t)), (900, lerp(-1950, -110, t))], 1.6, FINE, 0.5,
                      taper=(0.05, 0.05))
        sides.shape(np.array([(1150, -1700), (1450, -1800), (1450, -1350), (1150, -1300)], float),
                    mix(OCHRE_D, BR_D, 0.3), 3.4, wob=0.4, smooth=False)
        for k in range(5):
            crack(sides, (1200 + k * 50, -900 + k * 120), 1.4, 120, 1.6, 0.3, INK, 0.6)
    sides.outline(rw, 4.4, pieces=3, smooth=False)
    sides.sub('wires')
    wires(sides, [(-1700, -2100), (-900, -1850), (900, -1880), (1700, -2150)], 120)
    wires(sides, [(-1700, -1950), (1700, -2000)], 260, 1.8)
    # wall-top where the cat sits
    sides.shape(np.array([(-1700, -2640), (-880, -1990), (-880, -1950), (-1700, -2590)], float), mix(BR_D, INK, 0.2),
                3.4, wob=0.3, smooth=False)
    return dict(sky=(sky, 0.3, 0.5), back=(back, 0.85, 1.0), sides=(sides, 1.05, 0.9)), (-1700, -3400, 1700, 1800)


def laundry(t=0.0, day=False):
    """Clothesline across the alley; garments swing (t = phase)."""
    cv = Cv(('laundry', round(t % (2 * np.pi), 2), day))
    cv.sub('line')
    cv.ink([(-1300, -1900), (0, -1780), (1300, -1900)], 2.4, INK, 0.9, taper=(0.02, 0.02))
    items = [(-900, CREAM, 'shirt'), (-520, BRICK_L, 'sock'), (-260, COBALT_L, 'shirt'), (160, OCHRE, 'cloth'),
             (520, LILAC, 'shirt'), (860, CREAM, 'cloth')]
    for i, (x, col, kind) in enumerate(items):
        cv.sub(f'it{i}')
        y = -1900 + 120 * (1 - (x / 1300) ** 2)
        sw = np.sin(t + i * 1.3) * 10
        if not day:
            col = mix(col, NIGHT_SHADOW, 0.45)
        if kind == 'shirt':
            P = np.array([(x - 70, y), (x + 70, y), (x + 110, y + 50), (x + 80, y + 70), (x + 60 + sw, y + 220),
                          (x - 60 + sw, y + 220), (x - 80, y + 70), (x - 110, y + 50)], float)
        elif kind == 'sock':
            P = np.array([(x - 18, y), (x + 18, y), (x + 20 + sw, y + 120), (x + 60 + sw, y + 150),
                          (x + 50 + sw, y + 170), (x - 10 + sw, y + 160)], float)
        else:
            P = np.array([(x - 90, y), (x + 90, y), (x + 100 + sw * 1.4, y + 200), (x + 30 + sw, y + 180),
                          (x - 40 + sw, y + 210), (x - 100 + sw, y + 190)], float)
        cv.shape(P, col, 3.2, wob=0.6, smooth=False)
        with cv.clip(P):
            cv.poly(np.array([(x + 10, y - 10), (x + 140, y - 10), (x + 140, y + 240), (x + 50 + sw, y + 240)]),
                    mix(col, COBALT_D, 0.35), 0.8)
        for s in (-1, 1):
            cv.shape(rect(x + s * 40 - 5, y - 18, x + s * 40 + 5, y + 10), OCHRE_D, 1.6, wob=0.2, smooth=False)
    return cv


# ================================================================== SHOP INTERIOR (night / dawn)
def shop(dawn=False):
    WALL = mix(COBALT, LILAC_D, 0.35) if not dawn else mix(COBALT_L, LILAC, 0.25)
    WALL_D = mix(NIGHT_SHADOW, COBALT_D, 0.4) if not dawn else mix(COBALT, LILAC_D, 0.5)
    key = 'dawn' if dawn else 'night'
    back = Cv(('sh_back', key))
    back.sub('wall')
    wall = rect(-1500, -2600, 1500, -200)
    back.fill(wall, WALL, wob=0.4, smooth=False)
    with back.clip(wall):
        back.poly(np.array([(-1500, -2600), (-700, -2600), (-1500, -900)]), WALL_D, 1.0)
        back.poly(np.array([(900, -2600), (1500, -2600), (1500, -200), (1300, -200)]), WALL_D, 1.0)
        bricks(back, -1500, -2600, 1500, -200, 70, 30, INK, 0.3, 1.5, chips=WALL_D)
    back.sub('door')
    # open garage door at right: sky outside
    door = rect(700, -1700, 1350, -200)
    out_sky = NIGHT_SHADOW if not dawn else mix(NIGHT_LIGHT, LILAC, 0.35)
    back.fill(door, out_sky, wob=0.4, smooth=False)
    with back.clip(door):
        if not dawn:
            moon(back, 1080, -1380, 60)
            for k in range(14):
                r = rng_for('st2', k)
                back.poly(ell(r.uniform(720, 1340), r.uniform(-1680, -1000), 2.5, 2.5, 6), CREAM, 0.7)
        else:
            back.poly(rect(700, -1100, 1350, -700), mix(OCHRE_L, NIGHT_LIGHT, 0.4), 1.0)
            back.poly(ell(1000, -760, 120, 120, 30), mix(OCHRE_L, WHITE, 0.4), 1.0)
        # rooftops outside
        back.poly(np.array([(700, -720), (850, -800), (1000, -760), (1150, -840), (1350, -780), (1350, -200),
                            (700, -200)]), mix(INK, COBALT_D, 0.5), 1.0)
    back.outline(door, 4.4, pieces=2, smooth=False)
    back.shape(rect(690, -1760, 1360, -1700), mix(STEEL_D, WALL_D, 0.4), 3.4, wob=0.3, smooth=False)
    back.sub('pegboard')
    pb = rect(-1300, -1900, -500, -1200)
    back.shape(pb, mix(OCHRE_D, WALL_D, 0.3), 3.6, wob=0.4, smooth=False)
    with back.clip(pb):
        for x in np.arange(-1280, -500, 40):
            for y in np.arange(-1880, -1200, 40):
                back.poly(ell(x, y, 3, 3, 6), mix(INK, OCHRE_D, 0.5), 0.6, grow=False)
    for k, x in enumerate(np.arange(-1240, -560, 90)):
        L = 180 + 60 * (k % 3)
        if k % 3 == 0:
            back.shape(np.array([(x - 30, -1820), (x + 30, -1820), (x + 30, -1780), (x - 30, -1780)], float), STEEL,
                       2.4, wob=0.2, smooth=False)
            back.ink([(x, -1780), (x, -1580)], 9, OCHRE, taper=(0.05, 0.05), press=0.05)
        else:
            back.ink([(x, -1840), (x, -1840 + L), (x + 16, -1840 + L + 12)], 5, STEEL_D, taper=(0.05, 0.3))
            back.shape(rect(x - 8, -1860, x + 8, -1810), OCHRE, 1.8, wob=0.2, smooth=False)
    back.sub('bench')
    bench = rect(-1450, -620, -420, -560)
    back.shape(bench, OCHRE_D, 3.6, wob=0.3, smooth=False)
    with back.clip(bench):
        wood(back, -1450, -620, -420, -560, 30, False, FINE, 0.5, 1.3)
    for x in (-1400, -480):
        back.shape(rect(x - 20, -560, x + 20, -200), mix(OCHRE_D, INK, 0.3), 3.0, wob=0.3, smooth=False)
    vise = np.array([(-700, -700), (-600, -700), (-600, -620), (-700, -620)], float)
    back.shape(vise, COBALT_D, 3.0, wob=0.3, smooth=False)
    back.ink([(-720, -680), (-580, -680)], 6, STEEL)
    back.sub('shelf')
    back.shape(rect(-300, -2050, 350, -2020), OCHRE_D, 3.0, wob=0.3, smooth=False)
    back.sub('clock')
    back.sub('floor')
    floor = rect(-1500, -220, 1500, 1700)
    back.fill(floor, mix(OCHRE_D, WALL_D, 0.55), wob=0.4, smooth=False)
    with back.clip(floor):
        wood(back, -1500, -220, 1500, 500, 70, False, FINE, 0.45, 1.4)
        stipple(back, floor, 2, (0.8, 2.0), FINE, 0.5)
    back.ink([(-1500, -220), (1500, -220)], 4.0)
    light = Cv(('sh_light', key))
    light.sub('cone')
    # one warm lamp cone, hard edges
    light.poly(np.array([(-60, -1500), (60, -1500), (1500, 1700), (-1500, 1700)]), OCHRE_L, 0.22 if not dawn else 0.12)
    light.poly(np.array([(-40, -1500), (40, -1500), (800, 1700), (-800, 1700)]), OCHRE_L, 0.14 if not dawn else 0.08)
    if dawn:
        light.poly(np.array([(700, -1700), (1350, -1700), (0, 1700), (-1000, 1700)]), mix(NIGHT_LIGHT, OCHRE_L, 0.5),
                   0.2)
    return dict(back=(back, 0.85, 1.0), light=(light, 0.95, 0.5)), (-1500, -2600, 1500, 1700)


# ================================================================== CLOSE-UP SETS
def hood_cu(day='storm'):
    """Big hood seen from the windscreen: wiper at top, hood falls away to the chrome
    nose and the street beyond."""
    if day == 'storm':
        SKYC, REF = STORM, mix(COBALT_L, STORM, 0.4)
    else:
        SKYC, REF = SKY_DAY, COBALT_L
    cv = Cv(('hood_cu2', day))
    cv.sub('street')
    cv.poly(rect(-1300, -2200, 1300, 900), mix(SHADOW_VIOLET, SKYC, 0.4))
    # far street beyond the nose (bottom of frame)
    cv.poly(rect(-1300, 560, 1300, 900), mix(STEEL_D, COBALT_D, 0.35))
    for x in np.arange(-1300, 1300, 260):
        cv.poly(np.array([(x, 700), (x + 120, 700), (x + 130, 720), (x + 10, 720)]), mix(CREAM, SKYC, 0.3), 0.8)
    cv.sub('screen')
    scr = rect(-1300, -2200, 1300, -1040)
    cv.fill(scr, mix(GLASS_S, SKYC, 0.35), wob=0.3, smooth=False)
    with cv.clip(scr):
        for i, (x, y, w, h) in enumerate(((-600, -1900, 900, 200), (500, -1700, 900, 180))):
            cloud(cv, x, y, w, h, mix(COBALT_L, SKYC, 0.4) if day == 'storm' else WHITE, k=i + 50)
        for k, x in enumerate(range(-1300, 1300, 380)):
            cv.poly(rect(x, -1500 + (k % 3) * 60, x + 340, -1040), mix(SHADOW_VIOLET, SKYC, 0.5), 0.8)
        cv.poly(np.array([(-900, -2200), (-600, -2200), (-1000, -1040), (-1300, -1040)]), WHITE, 0.25)
    cv.sub('hood')
    hood = np.array([(-1300, -1040), (1300, -1060), (1250, 420), (1100, 560), (-1100, 560), (-1250, 420)], float)
    cv.fill(hood, COBALT, wob=0.3, smooth=False)
    with cv.clip(hood):
        cv.poly(np.array([(-1300, -1040), (1300, -1060), (1300, -820), (-1300, -700)]), REF, 1.0)
        cv.poly(np.array([(-1300, -200), (1300, 60), (1300, 900), (-1300, 900)]), COBALT_D, 1.0)
        for x in (-700, -100, 500):
            cv.poly(np.array([(x, -1040), (x + 90, -1040), (x - 200, 900), (x - 290, 900)]), COBALT_L, 0.4)
        cv.poly(np.array([(-1300, -720), (1300, -840), (1300, -800), (-1300, -680)]), COBALT_XL, 0.6)
        # raised centre crease and two side creases
        for x0, x1 in ((-40, -120), (-640, -900), (560, 820)):
            cv.ink([(x0, -1040), (x1, 560)], 3.4, INK, 0.65)
            cv.ink([(x0 + 14, -1040), (x1 + 16, 560)], 3.0, COBALT_XL, 0.8)
    cv.outline(hood, 5, pieces=3, smooth=False)
    cv.sub('nose')
    chrome = np.array([(-1110, 548), (1110, 548), (1080, 610), (-1080, 610)], float)
    cv.shape(chrome, STEEL, 4.4, wob=0.3, smooth=False)
    cv.poly(rect(-1080, 556, 1080, 572), WHITE, 0.7)
    # ornament: a little chrome sail on the nose
    orn = np.array([(-150, 560), (-128, 480), (-108, 430), (-96, 560)], float)
    cv.shape(orn, STEEL, 3.4, wob=0.3, smooth=False)
    cv.poly(np.array([(-126, 480), (-112, 446), (-108, 520)]), WHITE, 0.8)
    cv.sub('wiper')
    cv.ink([(-1100, -1000), (-500, -1080), (100, -1100)], 9, mix(INK, COBALT_D, 0.3), taper=(0.02, 0.2), press=0.1)
    cv.ink([(-1100, -1000), (-1180, -940)], 12, mix(INK, COBALT_D, 0.3))
    cv.ink([(500, -1010), (1100, -1090)], 9, mix(INK, COBALT_D, 0.3), taper=(0.2, 0.02), press=0.1)
    cv.ink([(-1300, -1040), (1300, -1060)], 6)
    return cv, (-1300, -2200, 1300, 900)


def hood_dent(k, r=40):
    """Hail dent seen on the hood: dark bowl, lit far rim, dark near rim, bent reflections."""
    cv = Cv(('hood_dent2', k, r))
    cv.sub('d')
    rr = rng_for('hd', k)
    a = rr.uniform(-0.3, 0.3)
    cv.poly(blob_poly(ell(0, 0, r * 1.25, r * 0.7, 20, rot=a), 1.0, rr), COBALT_D, 0.6)
    cv.poly(blob_poly(ell(0, r * 0.08, r, r * 0.52, 18, rot=a), 1.0, rr), mix(COBALT_D, INK, 0.35), 0.9)
    cv.ink(ell(0, 0, r, r * 0.55, 18, rot=a)[1:9], 2.8, INK, 0.85, smooth=False)
    cv.ink(ell(0, 0, r * 0.95, r * 0.5, 18, rot=a)[10:17], 4.0, COBALT_XL, 1.0, smooth=False)
    cv.ink([(-r * 0.3, -r * 0.05), (r * 0.1, r * 0.12)], 2.4, COBALT_L, 0.9)
    return cv


def panel_cu(state):
    """Door panel with the striped lamp reflected in it.

    state: tuple of dent strengths (0..1) for the fixed dent list.
    Stripes bend around each dent; when a dent is pushed out its stripes snap straight.
    """
    cv = Cv(('panel', tuple(round(s, 2) for s in state)))
    cv.sub('bg')
    cv.poly(rect(-900, -1700, 900, 1500), COBALT_D)
    rng = rng_for('pdents')
    D = PANEL_DENTS
    cv.sub('stripes')
    ys = np.linspace(-1700, 1500, 160)

    def disp(x, y):
        dx = np.zeros_like(y)
        for (px, py, r), s in zip(D, state):
            if s <= 0:
                continue
            d2 = ((x - px) ** 2 + (y - py) ** 2) / (r * r)
            dx += s * r * 0.9 * np.exp(-d2) * np.sign(x - px + 1e-6) * np.minimum(1, np.abs(x - px) / r * 2.2)
        return dx

    xs = np.arange(-900, 940, 110)
    for i, x in enumerate(xs[:-1]):
        if i % 2:
            continue
        xa = x + disp(np.full_like(ys, x), ys)
        xb = x + 58 + disp(np.full_like(ys, x + 58), ys)
        P = np.vstack([np.c_[xa, ys], np.c_[xb, ys][::-1]])
        cv.poly(P, mix(WHITE, COBALT_XL, 0.25), 0.95)
        cv.poly(np.vstack([np.c_[xa, ys], np.c_[xa + 10, ys][::-1]]), COBALT_XL, 0.9)
    cv.sub('dents')
    for (px, py, r), s in zip(D, state):
        if s <= 0:
            continue
        cv.poly(ell(px, py + r * 0.15, r * 0.9, r * 0.5, 16), INK, 0.22 * s)
        cv.ink(ell(px, py, r * 0.9, r * 0.6, 16)[2:8], 2.0, INK, 0.5 * s, smooth=False)
    cv.sub('seam')
    cv.ink([(-900, -1400), (900, -1460)], 5.0, INK, 0.9)
    cv.ink([(-900, -1380), (900, -1440)], 2.0, COBALT_XL, 0.8)
    cv.ink([(-900, 1250), (900, 1220)], 5.0, INK, 0.9)
    h = np.array([(380, -1260), (640, -1270), (636, -1200), (384, -1192)], float)
    cv.shape(h, STEEL, 3.4, wob=0.3, smooth=False)
    cv.poly(ell(460, -1250, 30, 6, 8), WHITE, 0.9)
    return cv


def _panel_dents():
    r = rng_for('pd_list')
    out = []
    while len(out) < 22:
        p = (r.uniform(-700, 700), r.uniform(-1100, 1000), r.uniform(70, 120))
        if all(np.hypot(p[0] - q[0], p[1] - q[1]) > 230 for q in out):
            out.append(p)
    return out


PANEL_DENTS = _panel_dents()


def bench_cu():
    cv = Cv(('bench_cu',))
    cv.sub('wall')
    cv.poly(rect(-1300, -2200, 1300, -800), mix(COBALT, LILAC_D, 0.35))
    with cv.clip(rect(-1300, -2200, 1300, -800)):
        bricks(cv, -1300, -2200, 1300, -800, 90, 38, INK, 0.3, 1.6)
    cv.sub('top')
    top = rect(-1300, -820, 1300, 1400)
    cv.fill(top, OCHRE_D, wob=0.3, smooth=False)
    with cv.clip(top):
        wood(cv, -1300, -820, 1300, 1400, 120, False, FINE, 0.5, 1.6)
        cv.poly(np.array([(-300, -820), (500, -820), (1300, 1400), (-200, 1400)]), OCHRE_L, 0.35)
        for k in range(6):
            cv.poly(blob_poly(ell(rng_for('st', k).uniform(-1100, 1100), rng_for('st2', k).uniform(-600, 1300),
                                  60, 30, 14), 3, rng_for('st3', k)), mix(INK, BRICK_D, 0.3), 0.18)
    cv.ink([(-1300, -820), (1300, -820)], 5)
    return cv, (-1300, -2200, 1300, 1400)


def shelf_cu(dawn=False):
    cv = Cv(('shelf_cu', dawn))
    WALL = mix(COBALT, LILAC_D, 0.35) if not dawn else mix(COBALT_L, LILAC, 0.25)
    cv.sub('wall')
    cv.poly(rect(-1300, -2400, 1300, 900), WALL)
    with cv.clip(rect(-1300, -2400, 1300, 900)):
        bricks(cv, -1300, -2400, 1300, 900, 120, 52, INK, 0.3, 2.0)
        cv.poly(np.array([(-1300, -2400), (-300, -2400), (-1300, -800)]), mix(NIGHT_SHADOW, COBALT_D, 0.4), 0.9)
    cv.sub('window')
    window(cv, 300, -2100, 1100, -1200, NIGHT_SHADOW if not dawn else mix(NIGHT_LIGHT, LILAC, 0.35), CREAM_D,
           lit=True)
    cv.sub('shelf')
    cv.shape(rect(-1100, -300, 700, -240), OCHRE_D, 4, wob=0.4, smooth=False)
    with cv.clip(rect(-1100, -300, 700, -240)):
        wood(cv, -1100, -300, 700, -240, 30, False, FINE, 0.5, 1.4)
    for x in (-900, 500):
        cv.ink([(x, -240), (x + 80, -100), (x + 160, -240)], 6, mix(INK, OCHRE_D, 0.3))
    return cv, (-1300, -2400, 1300, 900)
