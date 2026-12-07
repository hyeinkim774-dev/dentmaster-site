"""Props for episode 2: the father's old ochre van (side view, nose to the left),
its thirty hidden dents and the lamp stripes, the father's photo, the sale sign,
Park's dented lunchbox, snow and dust."""
import numpy as np

import _ep1  # noqa: F401
from ink import Cv, ell, lerp, stipple, ticks, stroke_poly, blob_poly, catmull, dash_row, dash_curve, roundel, \
    wood, rng_for, path_d, knit
from palette import *
import props as PR

GLASS2 = mix(COBALT_XL, LILAC, 0.45)
INTERIOR = mix(INK, COBALT_D, 0.5)
VWHEELS = [(-500, -100), (480, -100)]
VWR = 104
BELT = -444
RUST = mix(BRICK_D, OCHRE_D, 0.45)


def evenodd(cv, outer, holes, color, op=1.0):
    d = path_d(np.asarray(outer, float)) + ''.join(path_d(np.asarray(h, float)) for h in holes)
    cv._grow(np.asarray(outer, float))
    o = '' if op >= 0.999 else f' fill-opacity="{op:.3f}"'
    cv.raw(f'<path d="{d}" fill="{color}" fill-rule="evenodd"{o}/>')


def rect(x0, y0, x1, y1):
    return np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], float)


# ------------------------------------------------------------------ van geometry
def van_outline():
    top = [(-806, -150), (-810, -236), (-798, -300), (-762, -338), (-704, -372), (-680, -404),
           (-604, -640), (-568, -724), (-532, -756), (-460, -768), (0, -772), (660, -768), (744, -756),
           (784, -724), (796, -660), (800, -400), (804, -200), (800, -130)]
    bot = [(784, -84)]
    for a in np.linspace(0, np.pi, 14):
        bot.append((VWHEELS[1][0] + np.cos(a) * 128, VWHEELS[1][1] + 18 - np.sin(a) * 128))
    bot += [(300, -70), (-300, -70)]
    for a in np.linspace(0, np.pi, 14):
        bot.append((VWHEELS[0][0] + np.cos(a) * 128, VWHEELS[0][1] + 18 - np.sin(a) * 128))
    bot += [(-790, -84)]
    return np.array(top + bot, float)


WIN = {
    'shield': np.array([(-688, -412), (-580, -712), (-552, -714), (-656, -432)], float),
    'front': np.array([(-622, -452), (-528, -712), (-262, -712), (-262, -452)], float),
    'slide': np.array([(-232, -712), (222, -712), (222, -452), (-232, -452)], float),
    'rear': np.array([(252, -712), (712, -712), (754, -688), (758, -452), (252, -452)], float),
}


def van_back():
    cv = Cv(('van_back',))
    cv.sub('wells')
    for wx, wy in VWHEELS:
        cv.fill(ell(wx, wy + 10, 126, 120, 24), PR.WELL, wob=0.5)
    cv.sub('interior')
    cv.poly(np.array([(-690, -420), (-580, -730), (760, -730), (760, -440), (-690, -440)]), INTERIOR)
    # seat backs and headrests seen through the glass
    for x, w, h in ((-400, 120, 200), (-60, 150, 190), (110, 150, 190), (520, 330, 180)):
        sb = np.array([(x - w / 2, -440), (x - w / 2 + 10, -440 - h), (x + w / 2 - 10, -440 - h - 6),
                       (x + w / 2, -440)], float)
        cv.fill(sb, mix(INTERIOR, COBALT, 0.35), wob=0.4, smooth=False)
        cv.fill(ell(x, -460 - h, w * 0.3, 26, 12), mix(INTERIOR, COBALT, 0.45), wob=0.3)
    cv.ink(ell(-560, -520, 54, 20, 18, rot=-1.1), 6, mix(INK, COBALT_D, 0.2), smooth=True)
    return cv


def van_body(lights=False):
    cv = Cv(('van_body_v1', lights))
    O = blob_poly(van_outline(), 0.6, rng_for('van_o'), True)
    holes = [WIN[k] for k in ('shield', 'front', 'slide', 'rear')]
    cv.sub('paint')
    evenodd(cv, O, holes, CREAM)
    with cv.clip(rect(-900, BELT + 6, 900, 20)):
        cv.poly(O, OCHRE)
    cv.sub('shade')
    with cv.clip(np.array([(560, -900), (900, -900), (900, 20), (380, 20)])):
        evenodd(cv, O, holes, CREAM_D)
        with cv.clip(rect(-900, BELT + 6, 900, 20)):
            cv.poly(O, OCHRE_D)
    with cv.clip(O):
        cv.poly(np.array([(-900, -250), (-200, -232), (400, -205), (900, -236), (900, 20), (-900, 20)]),
                OCHRE_D, 0.95)
        # warm reflection band under the beltline, cool sheen on the roof edge
        cv.fill(np.array([(-760, -410), (380, -404), (560, -404), (560, -378), (380, -380), (-760, -372)]),
                OCHRE_L, wob=0.4)
        cv.fill(np.array([(-500, -758), (520, -762), (520, -746), (-500, -742)]), WHITE, wob=0.3, op=0.6)
        for x in (-560, -120, 330):
            cv.fill(np.array([(x, -404), (x + 36, -404), (x - 30, -250), (x - 66, -250)]), OCHRE_L, wob=0.3,
                    op=0.55)
        cv.sub('pin')
        cv.ink([(-800, -438), (0, -436), (810, -438)], 11, BRICK, taper=(0.01, 0.01), press=0.05)
        cv.ink([(-800, -416), (0, -414), (810, -416)], 3.2, BRICK_D, 0.9, taper=(0.01, 0.01), press=0.05)
        cv.sub('rust')
        rr = cv.rng('rust')
        for (x, y, r) in ((-650, -196, 22), (618, -156, 26), (-120, -108, 16), (330, -112, 20), (770, -300, 14)):
            b = blob_poly(ell(x, y, r, r * 0.7, 12), 3.0, rr)
            cv.poly(b, RUST, 0.9)
            stipple(cv, b, 300, (0.6, 1.4), BRICK_D, 0.8)
        cv.sub('mud')
        ticks(cv, rect(-800, -150, 800, -80), 3, (4, 10), np.pi / 2 - 0.3, 0.4, 1.4, mix(OCHRE_D, INK, 0.4), 0.5)
    cv.sub('glass')
    for k, g in WIN.items():
        G = blob_poly(g, 0.3, cv.rng(), False)
        cv.poly(G, GLASS2, 0.42)
        with cv.clip(G):
            for x in (-640, -420, -100, 120, 380, 620):
                cv.poly(np.array([(x, -730), (x + 40, -730), (x - 60, -440), (x - 100, -440)]), WHITE, 0.32)
            cv.poly(rect(-800, -500, 800, -440), mix(GLASS2, INK, 0.3), 0.35)
        cv.outline(G, 3.2, pieces=2, smooth=False)
    # faded star sticker a child stuck on the back window long ago
    a = np.linspace(-np.pi / 2, 1.5 * np.pi, 11)[:-1]
    r = np.where(np.arange(10) % 2, 10, 24)
    star = np.c_[690 + r * np.cos(a), -626 + r * np.sin(a)]
    cv.poly(star, OCHRE_L, 0.75)
    cv.ink(np.vstack([star, star[:2]]), 1.6, OCHRE_D, 0.6, smooth=False)
    cv.sub('outline')
    cv.outline(O, 4.6, pieces=6)
    cv.sub('seams')
    cv.ink([(-652, -440), (-648, -250)], 3.0, INK, 0.9)
    cv.ink([(-262, -452), (-264, -112)], 3.0, INK, 0.9)
    cv.ink([(-232, -452), (-234, -112)], 3.0, INK, 0.9)
    cv.ink([(222, -452), (224, -112)], 3.0, INK, 0.9)
    cv.ink([(-372, -116), (300, -112)], 2.4, INK, 0.7)
    cv.ink([(226, -458), (760, -458)], 3.0, mix(STEEL_D, INK, 0.3), 0.9)
    cv.sub('handles')
    for x, y, w, h in ((-330, -414, 54, 14), (-206, -420, 14, 50)):
        hd = rect(x, y, x + w, y + h)
        cv.shape(hd, STEEL, 2.2, wob=0.2, smooth=False)
        cv.poly(ell(x + w * 0.3, y + 3, w * 0.2 + 2, 2, 6), WHITE, 0.9)
    cv.shape(ell(640, -330, 26, 26, 16), OCHRE, 2.6, wob=0.2)
    cv.ink(ell(640, -330, 17, 17, 14)[3:10], 1.6, OCHRE_D, 0.9, smooth=False)
    cv.sub('rack')
    for x in (-420, 120, 640):
        cv.shape(rect(x - 10, -800, x + 10, -770), STEEL_D, 2.2, wob=0.2, smooth=False)
    cv.ink([(-470, -800), (690, -800)], 9, STEEL_D, taper=(0.02, 0.02), press=0.05)
    cv.ink([(-470, -804), (690, -804)], 2.0, WHITE, 0.8, taper=(0.1, 0.1))
    cv.sub('bumpers')
    fb = np.array([(-832, -204), (-770, -210), (-756, -132), (-828, -122)], float)
    rb = np.array([(832, -204), (770, -210), (756, -132), (828, -122)], float)
    for b in (fb, rb):
        cv.shape(b, STEEL, 3.4, wob=0.3)
        cv.poly(np.array([b[0] + (6, 8), b[1] + (-4, 8), b[1] + (-2, 18), b[0] + (6, 18)]), WHITE, 0.7)
    cv.sub('lights')
    hl = ell(-800, -272, 16, 34, 16)
    cv.shape(hl, STEEL, 3.0, wob=0.2)
    cv.fill(ell(-802, -272, 9, 26, 12), WHITE if lights else CREAM, wob=0.2)
    cv.shape(ell(-806, -214, 8, 12, 10), OCHRE_L if lights else OCHRE, 2.0, wob=0.1)
    tl = rect(784, -530, 804, -330)
    cv.shape(tl, mix(BRICK, WHITE, 0.25) if lights else BRICK, 2.6, wob=0.2, smooth=False)
    cv.sub('mirror')
    cv.ink([(-636, -482), (-700, -520)], 5, INK)
    cv.shape(ell(-708, -540, 16, 28, 14), STEEL, 2.6, wob=0.2)
    cv.ink([(-670, -420), (-620, -470)], 5, mix(INK, COBALT_D, 0.3), taper=(0.1, 0.4))
    return cv


def van_beam():
    cv = Cv(('van_beam',))
    cv.sub('b')
    cv.poly(np.array([(-806, -300), (-806, -244), (-2100, -20), (-2100, -560)]), OCHRE_L, 0.2)
    cv.poly(np.array([(-806, -290), (-806, -256), (-1700, -160), (-1700, -400)]), WHITE, 0.16)
    cv.poly(ell(-812, -272, 40, 50, 16), WHITE, 0.4)
    return cv


def _van_dents():
    r = rng_for('van_dents_v1')
    out = []
    tries = 0
    while len(out) < 29 and tries < 20000:
        tries += 1
        if len(out) < 6:
            x, y = r.uniform(-620, -290), r.uniform(-420, -270)
        else:
            x, y = r.uniform(-200, 770), r.uniform(-420, -140)
        if np.hypot(x - VWHEELS[1][0], y - VWHEELS[1][1]) < 160 or np.hypot(x - VWHEELS[0][0], y - VWHEELS[0][1]) < 160:
            continue
        if abs(x - 222) < 14 or abs(x + 232) < 14 or abs(x - 640) < 40 and abs(y + 330) < 40:
            continue
        if all(np.hypot(x - a, y - b) > 52 for a, b, _ in out):
            out.append((x, y, 7 + (len(out) * 37 % 6)))
    # pop order: the first one Park pushes is on the sliding door, near the middle
    out.sort(key=lambda d: np.hypot(d[0] - 0, d[1] + 330))
    return out


VAN_DENTS = _van_dents()


def van_dents(k=0):
    """Dents k..28 still in (the first k are pushed out)."""
    cv = Cv(('van_dents', k))
    for i, (x, y, r) in enumerate(VAN_DENTS):
        if i < k:
            continue
        cv.sub(f'd{i}')
        cv.poly(ell(x, y + 2, r, r * 0.45, 10), OCHRE_D, 0.9)
        cv.ink([(x - r, y + 1), (x, y + r * 0.55), (x + r, y + 1)], 1.6, INK, 0.6, taper=(0.4, 0.4))
        cv.ink([(x - r * 0.7, y - 1), (x, y - r * 0.3), (x + r * 0.6, y - 1)], 1.6, OCHRE_L, 0.95, taper=(0.4, 0.4))
    cv.poly(ell(0, -300, 1, 1, 4), OCHRE, 0.0)
    return cv


def van_stripes(k=0):
    """Lamp stripes on the lower body; they kink around every dent still in."""
    cv = Cv(('van_stripes', k))
    cv.sub('s')
    O = van_outline()
    D = [d for i, d in enumerate(VAN_DENTS) if i >= k]
    with cv.clip(O):
        with cv.clip(rect(-900, BELT + 8, 900, 20)):
            ys = np.linspace(BELT, -60, 46)
            for x in np.arange(-780, 800, 64):
                xa = np.full_like(ys, x, dtype=float)
                for (dx, dy, r) in D:
                    xa += 15 * np.exp(-((ys - dy) ** 2 + (x - dx) ** 2) / (r * r * 14.0)) * np.sign(x - dx + 1e-6)
                P = np.vstack([np.c_[xa, ys], np.c_[xa + 24, ys][::-1]])
                cv.poly(P, WHITE, 0.55)
    return cv


def van_lower(lights=False):
    """Van skin below the beltline, redrawn over a rod slid down inside the door."""
    base = van_body(lights)
    cv = Cv(('van_lower', lights))
    cv.defs = list(base.defs) + [f'<clipPath id="vanlower"><path d="M-900,{BELT + 8} L900,{BELT + 8} L900,20 '
                                 f'L-900,20Z"/></clipPath>']
    cv.els = ['<g clip-path="url(#vanlower)">'] + list(base.els) + ['</g>']
    cv.bb = list(base.bb)
    return cv


# ------------------------------------------------------------------ small props
def father_photo():
    """Faded snapshot: the father, cap pushed back, beside the new van; his small daughter on his shoulders."""
    cv = Cv(('father_photo_v1',))
    SEP = mix(CREAM, OCHRE_L, 0.35)
    cv.sub('frame')
    fr = rect(-150, -190, 150, 190)
    cv.shape(fr, mix(OCHRE_D, BRICK_D, 0.35), 4.0, wob=0.3, smooth=False)
    with cv.clip(fr):
        wood(cv, -150, -190, 150, 190, 40, True, FINE, 0.4, 1.2)
    pic = rect(-124, -164, 124, 164)
    cv.fill(pic, SEP, wob=0.2, smooth=False)
    with cv.clip(pic):
        cv.sub('sky')
        cv.poly(rect(-130, -170, 130, 20), mix(LILAC, CREAM, 0.5))
        cv.poly(np.array([(-130, -40), (-40, -80), (40, -50), (130, -90), (130, 20), (-130, 20)]),
                mix(COBALT_L, CREAM, 0.55))
        cv.poly(rect(-130, 60, 130, 170), mix(OCHRE_L, CREAM, 0.4))
        cv.sub('van')
        v = np.array([(-130, -40), (-40, -44), (-26, -30), (-20, 90), (-130, 96)], float)
        cv.fill(v, mix(OCHRE, CREAM, 0.25), wob=0.3, smooth=False)
        cv.poly(np.array([(-130, -36), (-46, -38), (-36, -20), (-130, -14)]), mix(GLASS2, CREAM, 0.3), 0.9)
        cv.ink([(-130, -10), (-24, -10)], 5, mix(BRICK, CREAM, 0.2))
        cv.fill(ell(-84, 96, 30, 30, 14), mix(INK, OCHRE_D, 0.4), wob=0.2)
        cv.fill(ell(-84, 96, 14, 14, 10), mix(STEEL, CREAM, 0.3), wob=0.1)
        cv.outline(v, 2.4, pieces=2, smooth=False)
        cv.sub('dad')
        cv.raw('<g transform="translate(-56,0)">')
        body = np.array([(40, 160), (46, 40), (70, 4), (110, -4), (150, 6), (170, 60), (176, 170)], float)
        cv.fill(body, mix(COBALT_L, CREAM, 0.25), wob=0.4)
        cv.outline(body, 2.4, pieces=2)
        head = ell(104, -38, 34, 40, 18)
        cv.fill(head, mix(SKIN, CREAM, 0.15), wob=0.3)
        cv.outline(head, 2.4, pieces=2)
        cap = np.array([(70, -56), (78, -86), (104, -96), (132, -84), (138, -58)], float)
        cv.fill(cap, OCHRE_D, wob=0.2)
        cv.ink([(66, -58), (42, -52)], 5, OCHRE_D)
        for s in (-1, 1):
            cv.ink([(104 + s * 13 - 6, -42), (104 + s * 13, -46), (104 + s * 13 + 6, -42)], 2.2)
            cv.ink([(104 + s * 13 - 8, -54), (104 + s * 13 + 7, -56)], 3.4, HAIR_FIX)
        cv.ink([(88, -24), (104, -20), (120, -24)], 3.6, HAIR_FIX)
        cv.ink([(92, -14), (104, -6), (116, -14)], 2.2)
        # arm resting on the van
        cv.ink([(50, 50), (30, 30), (20, 20)], 16, mix(COBALT_L, CREAM, 0.25), taper=(0.05, 0.05))
        cv.fill(ell(16, 20, 12, 10, 10), mix(SKIN, CREAM, 0.15), wob=0.2)
        cv.sub('girl')
        g = ell(112, -112, 20, 22, 14)
        cv.fill(np.array([(86, -86), (138, -86), (132, -64), (92, -64)]), mix(BRICK_L, CREAM, 0.2), wob=0.3)
        cv.fill(g, mix(SKIN, CREAM, 0.15), wob=0.2)
        cv.outline(g, 2.0, pieces=2)
        for s in (-1, 1):
            cv.fill(ell(112 + s * 24, -118, 8, 12, 8), HAIR_FIX, wob=0.2)
            cv.ink([(112 + s * 7 - 3, -112), (112 + s * 7 + 3, -112)], 2.2)
        cv.fill(np.array([(92, -128), (100, -138), (124, -138), (132, -126), (112, -124)]), HAIR_FIX, wob=0.2)
        cv.ink([(104, -100), (112, -96), (120, -100)], 2.0)
        cv.ink([(92, -80), (70, -100)], 7, mix(BRICK_L, CREAM, 0.2))
        cv.raw('</g>')
        cv.sub('fade')
        cv.poly(np.array([(-130, -170), (40, -170), (-130, 40)]), WHITE, 0.25)
        stipple(cv, pic, 30, (0.6, 1.4), mix(OCHRE_D, CREAM_D, 0.5), 0.5)
    cv.outline(pic, 2.4, pieces=2, smooth=False)
    cv.poly(np.array([(-150, -190), (-60, -190), (-150, -100)]), WHITE, 0.3)
    return cv


HAIR_FIX = mix(INK, BRICK_D, 0.3)


def sale_sign(fold=0.0):
    """Cardboard sign: 팝니다 in black marker."""
    cv = Cv(('sale_sign', round(fold, 2)))
    cv.sub('card')
    B = np.array([(-170, -110), (166, -116), (172, 112), (-166, 116)], float)
    C = cv.shape(B, mix(OCHRE_L, CREAM_D, 0.5), 3.4, wob=0.5, smooth=False)
    with cv.clip(C):
        cv.poly(np.array([(40, -130), (190, -130), (190, 130), (100, 130)]), mix(OCHRE_D, CREAM_D, 0.4), 0.55)
        for y in np.arange(-100, 110, 14):
            cv.fine([(-160, y), (160, y + 2)], 1.0, 0.25)
    cv.text(0, 34, '팝니다', 104, INK, font='NanumBrush', weight='normal')
    cv.ink([(-120, 62), (0, 70), (124, 58)], 5, INK, 0.9)
    cv.text(0, 96, '상태 좋음 · 문의', 26, mix(INK, BRICK_D, 0.3), font='NanumPen', weight='normal')
    for (x, y, a) in ((-166, -110, 0.6), (166, -112, -0.6)):
        t = np.array([(-30, -10), (30, -10), (30, 10), (-30, 10)], float)
        c, s_ = np.cos(a), np.sin(a)
        t = t @ np.array([[c, s_], [-s_, c]]) + (x, y)
        cv.poly(t, mix(CREAM, WHITE, 0.4), 0.85)
        cv.outline(t, 1.4, pieces=1, smooth=False)
    return cv


def lunchbox(lit=True, k=0):
    """Park's aluminium lunchbox, lid seen from above at a slant; one dent he never fixed."""
    cv = Cv(('lunchbox_v1', lit, k))
    cv.sub('box')
    side = np.array([(-300, -150), (300, -150), (310, 170), (-310, 170)], float)
    cv.shape(np.array([(-312, 110), (312, 110), (304, 220), (-304, 220)], float), STEEL_D, 3.4, wob=0.3,
             smooth=False)
    lid = np.array([(-330, -190), (330, -190), (344, 120), (-344, 120)], float)
    L = cv.shape(lid, STEEL, 4.0, wob=0.4, smooth=False)
    DX, DY, DR = 120, -40, 52
    with cv.clip(L):
        cv.poly(np.array([(80, -200), (360, -200), (360, 130), (200, 130)]), STEEL_D, 0.55)
        if lit:
            ys = np.linspace(-200, 130, 60)
            for x in np.arange(-340, 360, 76):
                xa = np.full_like(ys, x, dtype=float)
                xa += 26 * np.exp(-((ys - DY) ** 2 + (x - DX) ** 2) / (DR * DR * 1.6)) * np.sign(x - DX + 1e-6)
                P = np.vstack([np.c_[xa, ys], np.c_[xa + 28, ys][::-1]])
                cv.poly(P, WHITE, 0.7)
        cv.poly(ell(DX, DY + 6, DR, DR * 0.55, 18), INK, 0.2)
        cv.ink(ell(DX, DY, DR * 0.95, DR * 0.55, 18)[2:9], 2.2, INK, 0.55, smooth=False)
        cv.ink(ell(DX, DY, DR * 0.9, DR * 0.5, 18)[11:17], 2.6, WHITE, 0.8, smooth=False)
        # embossed rim + scratches
        cv.ink([(-300, -160), (300, -160), (312, 90), (-312, 90), (-300, -160)], 2.2, STEEL_D, 0.8, smooth=False)
        rr = cv.rng('scr')
        for i in range(18):
            x, y = rr.uniform(-300, 300), rr.uniform(-170, 100)
            cv.fine([(x, y), (x + rr.uniform(-30, 30), y + rr.uniform(-6, 6))], 1.2, 0.45)
    cv.sub('latch')
    lt = rect(-40, 100, 40, 150)
    cv.shape(lt, STEEL_D, 2.6, wob=0.2, smooth=False)
    cv.poly(ell(0, 124, 12, 6, 8), WHITE, 0.7)
    cv.text(-200, -100, '朴', 40, STEEL_D, font='NanumMyeongjo', weight='bold', op=0.6)
    return cv


def chopsticks():
    cv = Cv(('chopsticks',))
    cv.sub('c')
    for dy in (0, 16):
        cv.ink([(-260, dy), (260, dy - 10)], 9, mix(OCHRE_D, BRICK_D, 0.3), taper=(0.02, 0.25), press=0.05)
        cv.ink([(-260, dy - 3), (200, dy - 12)], 1.8, OCHRE_L, 0.8, taper=(0.1, 0.4))
    return cv


def snowflake(k=0):
    cv = Cv(('snow', k))
    cv.sub('s')
    r = [5, 7, 9][k % 3]
    cv.poly(blob_poly(ell(0, 0, r, r, 10), 0.6, rng_for('sf', k)), WHITE, 0.95)
    return cv


def mote(k=0):
    cv = Cv(('mote', k))
    cv.sub('m')
    cv.poly(ell(0, 0, 6, 6, 10), OCHRE_L, 0.35)
    cv.poly(ell(0, 0, 2.4, 2.4, 8), WHITE, 0.9)
    return cv


def glow(r=100, color=WHITE):
    cv = Cv(('glow', r, color))
    cv.sub('g')
    with cv.group(1.0, blur=r * 0.35):
        cv.poly(ell(0, 0, r, r, 32), color, 0.8)
    cv.bb = [-r * 2, -r * 2, r * 2, r * 2]
    return cv


def glow_ring(r=100):
    cv = Cv(('glowring', r))
    cv.sub('g')
    P = ell(0, 0, r, r * 0.8, 40)
    cv.ink(np.vstack([P, P[:3]]), r * 0.08, WHITE, 0.9, taper=(0.02, 0.02), press=0.05, smooth=False)
    cv.ink(np.vstack([P, P[:3]]) * 1.08, r * 0.03, OCHRE_L, 0.8, taper=(0.02, 0.02), press=0.05, smooth=False)
    return cv
