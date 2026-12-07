"""The 22 shots of "The Handprint" (episode 2).

Same contract as episode 1: each shot has a duration, subtitle chunks, transition type,
sfx cues (local frame, name, gain) and `frame(f)` -> (draw items, camera, fx).
"""
import math
from functools import lru_cache

import numpy as np

from _ep1 import ep1 as E
import props as PR
import props2 as P2
import sets2 as S2
import mem as MEM
from cast2 import DAU, S_dau_head, HAND2, coat_sleeve
from engine import *
from ink import rng_for, Cv, ell
from palette import *
from rigs import PARK, face_key

P, LOC, It, prop, q = E.P, E.LOC, E.It, E.prop, E.q
layer_items, rig_items, held, world_mats = E.layer_items, E.rig_items, E.held, E.world_mats
ik, merge, face, breathe, clampcam, camk, shake = E.ik, E.merge, E.face, E.breathe, E.clampcam, E.camk, E.shake
Shot, ch, sub_band, chalk_hand = E.Shot, E.ch, E.sub_band, E.chalk_hand
shop_dressing, park_items, park_base = E.shop_dressing, E.park_items, E.park_base
alley_day_back, alley_day_front, HAND_HI = E.alley_day_back, E.alley_day_front, E.HAND_HI
CS, BOARD, PARK_SHOP, PARK_DAY = E.CS, E.BOARD, E.PARK_SHOP, E.PARK_DAY
E.SHOULDER['dau'] = {'L': (-88, -618), 'R': (88, -618), 'a': 170, 'b': 152}

VAN = (150, 200)
VS = 0.8
DAU_SHOP = (600, 250)
PANEL_B = (-900, -1700, 900, 1500)
ALL1 = tuple([1.0] * len(S2.CU_DENTS))
N_SIDE = len(P2.VAN_DENTS)
SHADE = mix(INK, COBALT_D, 0.5)


@lru_cache(maxsize=None)
def CU2(name, *args):
    cv, bounds = getattr(S2, name)(*args)
    return cv.render(1.0), bounds


@lru_cache(maxsize=None)
def MEMS(name, *args, sc=2.0):
    out = getattr(MEM, name)(*args)
    if isinstance(out, tuple):
        return out[0].render(sc), out[1]
    return out.render(sc), None


@lru_cache(maxsize=None)
def stripe_overlay():
    cv = Cv(('stripe_overlay',))
    cv.sub('s')
    for x in range(-600, 620, 110):
        cv.poly(np.array([(x, -1100), (x + 56, -1100), (x + 56, 1100), (x, 1100)], float), WHITE, 1.0)
    return cv.render(0.5)


def ch2(*pairs):
    return list(pairs)


# ------------------------------------------------------------------ shared builders
def van_items(cam, x, y, s=VS, k=None, lights=False, wrot=0.0, between=None, sy=1.0, p=1.0, blur=0.0,
              beam=0.0, sign=None):
    M = cam.M(p) @ T(x, y) @ S(s, s * sy)
    out = [It(P(P2.van_back), M, 1, blur)]
    for wx, wy in P2.VWHEELS:
        out.append(It(P(PR.wheel), M @ T(wx, wy) @ R(wrot), 1, blur))
    if between:
        out += between(M)
    out.append(It(P(P2.van_body, lights), M, 1, blur))
    if k is not None:
        out.append(It(P(P2.van_dents, int(k)), M, 1, blur))
        out.append(It(P(P2.van_stripes, int(k)), M, 0.95, blur))
    if sign is not None:
        sx, sy_, rot, op = sign
        out.append(It(P(P2.sale_sign, sc=2.0), M @ T(sx, sy_) @ R(rot) @ S(0.62), op, blur))
    if beam > 0:
        out.append(It(P(P2.van_beam), M, beam, blur))
    return out, M


def driver(var, wave=None):
    """Daughter's head (and a waving hand) seen through the driver's window."""
    def fn(M):
        out = [It(S_dau_head(var), M @ T(-400, -452) @ S(CS / VS))]
        if wave is not None:
            out.append(It(P(coat_sleeve, 500, False), M @ T(-560 + 30 * math.sin(wave), -700) @ R(170 + 20 * math.sin(wave))
                          @ S(0.9)))
            out.append(It(HAND2('dau', 'open', False, True, 1.05, 0.78, True, 4.0),
                          M @ T(-560 + 30 * math.sin(wave), -700) @ R(170 + 20 * math.sin(wave)) @ S(0.9)))
        return out
    return fn


def dau_items(cam, x, y, pose, s=CS, blur=0.0, attach=None, flip=False):
    return rig_items(DAU, cam, x, y, pose, s=s, blur=blur, attach=attach, flip=flip)


def dau_base(f, keys, seed=30, talk=None, micro=12):
    fc = face(f, keys, seed=seed, talk=talk, micro=micro)
    return {'body': {'sy': breathe(f, 85, 0.012, seed)}, 'head': {'var': fc, 'rot': E.wob(f, 120, 2, seed)}}


def dau_rest(pose):
    return merge(pose, ik('dau', 'L', (-40, -340), 1), ik('dau', 'R', (40, -340), -1),
                 {'handL': {'var': 'rest'}, 'handR': {'var': 'rest'}})


def motes(cam, f, n=14, seed=0, area=None, scale=1.6, op=1.0):
    (x0, y0), (x1, y1) = area or cam.view_rect()
    out = []
    for i in range(n):
        r = rng_for('mote', seed, i)
        x = x0 + (x1 - x0) * r.uniform(0, 1) + 30 * math.sin(f * 0.03 + i)
        y = y1 - ((f * r.uniform(0.6, 1.6) / cam.Z * 2 + r.uniform(0, 1) * (y1 - y0)) % (y1 - y0))
        tw = 0.5 + 0.5 * math.sin(f * 0.2 + i * 1.7)
        out.append(It(P(P2.mote, i % 3), cam.M() @ T(x, y) @ S(scale / cam.Z * 2), op * (0.4 + 0.6 * tw)))
    return out


_DARK = {}


def _dark(sp):
    """Same sprite filled with the shade colour (alpha kept): a dark rim that makes light figures read."""
    d = _DARK.get(id(sp))
    if d is None:
        from ink import Sprite
        from PIL import Image
        img = sp.img.convert('RGBA')
        c = tuple(int(SHADE[i:i + 2], 16) for i in (1, 3, 5))
        solid = Image.new('RGBA', img.size, c + (255,))
        solid.putalpha(img.getchannel('A'))
        d = _DARK[id(sp)] = (sp, Sprite(solid, sp.origin, sp.scale))
    return d[1]


def glowing(sp, M, op=1.0, blur=12):
    """Memory figure: dark rim, soft glow, then crisp light on top."""
    return [It(_dark(sp), M, op * 0.7, max(5, blur * 0.6)), It(sp, M @ S(1.04), op * 0.7, blur),
            It(sp, M, op, 0)]


def pop_state(f, pops, base=ALL1):
    st = list(base)
    for pf, i in pops:
        t = f - pf
        if t >= 0:
            st[i] = [0.55, -0.15, 0.05, 0.0][min(t, 3)]
    return tuple(round(s, 2) for s in st)


def chalk_rings(cam, state, popped_at=None, f=0):
    out = []
    for i, (px, py, r) in enumerate(S2.CU_DENTS):
        op = 1.0
        if popped_at and i in popped_at:
            op = max(0, 1 - (f - popped_at[i]) / 4)
        if state[i] >= 0.99 or op < 1:
            if op > 0:
                out.append(It(P(PR.chalk_ring, 14, i), cam.M() @ T(px, py) @ S(r / 14 * 1.1), op))
    return out


def cu_dent(i):
    return S2.CU_DENTS[i][:2]


# ================================================================== S01 glossy panel
class S01(Shot):
    name = '매끈한 문짝'
    dur = 66
    chunks = ch('이 차엔', '자국이 없다.')
    sfx = [(0, 'room', 0.45), (6, 'hum_lo', 0.35), (30, 'glint', 0.4), (63, 'whoosh', 0.6)]

    def frame(self, f):
        cx, cy, Z = camk(f, [(0, -260, -560, 0.78), (66, -150, -400, 0.86)], drift=(4, 4))
        cam = clampcam(Cam(cx, cy, Z), PANEL_B)
        sp, _ = CU2('van_panel_cu', ALL1, False)
        items = [It(sp, cam.M())]
        gx = -1100 + 1900 * ease(f / 66)
        items.append(prop(P(P2.glow, 300, WHITE, sc=0.5), cam, gx, -760, 1.0, op=0.35))
        items.append(prop(P(P2.glow, 160, OCHRE_L, sc=0.5), cam, gx * 0.6 + 200, 300, 1.0, op=0.3))
        if f >= 30:
            t = f - 30
            items.append(prop(P(PR.sparkle, 40), cam, -380 + t * 4, -650, 2.2 * max(0, 1 - t / 14) + 0.01, rot=t * 5,
                              op=max(0, 1 - t / 14)))
        a = f * 0.09
        items.append(prop(P(PR.moth, int(f / 2) % 2), cam, 300 * math.cos(a) - 100, -420 + 160 * math.sin(a * 1.6),
                          4.0))
        items += motes(cam, f, 16, seed=1)
        return items, cam, {}


# ================================================================== S02 the lamp clicks on
class S02(Shot):
    name = '줄무늬 등'
    dur = 66
    chunks = ch('줄무늬 등을', '켜기 전까지는.')
    sfx = [(0, 'room', 0.4), (17, 'switch', 0.85), (18, 'hum', 0.5), (21, 'buzz', 0.4), (24, 'boing', 0.25),
           (63, 'whoosh', 0.6)]

    def frame(self, f):
        cx, cy, Z = camk(f, [(0, -150, -400, 0.86), (18, -130, -380, 0.88), (26, -20, -240, 0.74),
                             (66, 30, -170, 0.79)], drift=(4, 4))
        if f >= 18:
            Z *= 1 + 0.07 * math.exp(-(f - 18) / 4) * math.cos((f - 18) * 0.8)
        cam = clampcam(Cam(cx, cy, Z), PANEL_B)
        off, _ = CU2('van_panel_cu', ALL1, False)
        on, _ = CU2('van_panel_cu', ALL1, True)
        items = [It(off, cam.M())]
        lit = f >= 18 and f not in (20, 23)
        if lit:
            items.append(It(on, cam.M(), 1.0 if f >= 25 else 0.85))
        else:
            items.append(prop(P(P2.glow, 300, WHITE, sc=0.5), cam, -300 + 10 * f, -760, 1.0, op=0.3))
        items += motes(cam, f, 14, seed=2, op=0.7 if lit else 1.0)
        fx = {'flash': 0.3 * max(0, 1 - (f - 18) / 4) if f >= 18 else 0}
        return items, cam, fx


# ================================================================== S03 night alley: the van arrives
class S03(Shot):
    name = '밤 · 골목 덴트집'
    dur = 66
    chunks = ch('밤,', '골목 덴트집.')
    trans = 'blur'
    sfx = [(0, 'night', 0.5), (0, 'engine', 0.5), (34, 'brake', 0.55), (44, 'idle', 0.35), (52, 'meow', 0.4),
           (63, 'whoosh', 0.6)]

    def frame(self, f):
        cx, cy, Z = camk(f, [(0, 60, -760, 0.62), (40, 0, -660, 0.68), (66, -10, -700, 0.78)])
        cam = clampcam(Cam(cx, cy, Z, ref=(0, -760, 0.62)), LOC('alley', False)[1])
        items = layer_items('alley', cam, ['sky', 'back'], args=(False,), extra={'sky': T(f * 0.6, 0)})
        a = f * 0.5
        items.append(prop(P(PR.moth, int(f / 2) % 2), cam, 60 * math.cos(a), -1400 + 30 * math.sin(a * 1.7), 1.4,
                          p=0.85))
        x = 40 + 1800 * (1 - ease_out(min(1, f / 34)))
        bounce = snap([(0, 0), (34, 1)], f, over=0.5, tau=5, period=10) - 1 if f >= 34 else 0
        wrot = -(x - 40) / (P2.VWR * 0.78) * 57.3
        fc = face(f, [(0, 'tight'), (40, 'tight', {'py': 0.6, 'lid': 0.55})], seed=31)
        vi, _ = van_items(cam, x, 170, 0.78, lights=True, wrot=wrot, sy=1 + 0.035 * bounce, between=driver(fc),
                          beam=0.9 + 0.1 * math.sin(f * 1.3))
        items += vi
        items += layer_items('alley', cam, ['sides'], args=(False,))
        items.append(prop(P(E.ST.laundry, q((f * 0.18) % (2 * math.pi), 2), False), cam, 0, 0, 1.0))
        tail = q((f * 0.15) % (2 * math.pi), 2.5)
        items.append(prop(P(PR.cat, tail, (f % 70) < 3 or 52 <= f < 55), cam, 175, -1402, 1.35))
        return items, cam, {}


# ================================================================== S04 the old yellow van rolls into the shop
class S04(Shot):
    name = '낡은 노란 승합차'
    dur = 66
    chunks = ch('낡은 노란', '승합차.')
    trans = 'soft'
    sfx = [(0, 'room', 0.35), (0, 'idle', 0.45), (24, 'brake', 0.4), (28, 'creak', 0.45), (40, 'idle_off', 0.4),
           (52, 'door', 0.45), (63, 'whoosh', 0.6)]

    def frame(self, f):
        cx, cy, Z = camk(f, [(0, -240, -230, 1.3), (26, -150, -240, 1.3), (44, 300, -300, 1.32),
                             (66, 520, -330, 1.4)], drift=(3, 3))
        cam = clampcam(Cam(cx, cy, Z), LOC('shop', False)[1])
        items = layer_items('shop', cam, ['back'], args=(False,))
        items += shop_dressing(cam, f)
        x = VAN[0] + 1500 * (1 - ease_out(min(1, f / 24)))
        bounce = snap([(0, 0), (24, 1)], f, over=0.6, tau=6, period=11) - 1 if f >= 24 else 0
        wrot = -(x - VAN[0]) / (P2.VWR * VS) * 57.3
        fc = face(f, [(0, 'tight', {'py': 0.5}), (30, 'tight', {'px': -0.6})], seed=32)
        vi, _ = van_items(cam, x, VAN[1], lights=f < 40, wrot=wrot, sy=1 + 0.03 * bounce,
                          between=driver(fc) if f < 50 else None)
        items += vi
        items.append(prop(P(PR.light_board, False), cam, BOARD[0], BOARD[1], 0.8))
        turn = snap([(0, 0), (14, 1)], f)
        pp = park_base(f, [(0, 'normal', {'px': 0.6}), (14, 'normal', {'px': 0.9, 'brow': -10}),
                           (40, 'normal', {'px': 0.7, 'lid': 0.55})], seed=33, loupe=1.0 if f >= 34 else 0.0)
        pp = merge(pp, ik('park', 'R', (60, -110), -1), ik('park', 'L', (-60, -110), 1),
                   {'handR': {'var': 'rest'}, 'handL': {'var': 'rest'}})
        pp['head']['rot'] = 6 * turn + E.wob(f, 60, 2)
        if 30 <= f < 40:
            pp = merge(pp, ik('park', 'R', (40, -290), -1), {'handR': {'var': 'pinch'}})
        items += park_items(cam, PARK_SHOP[0] - 60, PARK_SHOP[1], pp)
        if f < 30:
            for k in range(3):
                t = (f + k * 9) % 27
                items.append(prop(P(PR.mist, k), cam, x + 820 * VS + t * 8, VAN[1] - 110 + -t * 3, 1.4 + t * 0.06,
                                  op=0.6 * (1 - t / 27)))
        items += layer_items('shop', cam, ['light'], args=(False,))
        return items, cam, {}


# ================================================================== S05 the father's photo in her hands
class S05(Shot):
    name = '아버지 사진'
    dur = 66
    chunks = ch('아버지가 남긴', '차다.')
    trans = 'soft'
    sfx = [(0, 'room', 0.35), (6, 'paper', 0.3), (24, 'glint', 0.4), (44, 'sniff', 0.4), (63, 'whoosh', 0.6)]

    def frame(self, f):
        cx, cy, Z = camk(f, [(0, 520, -260, 1.05), (66, 470, -280, 1.12)], drift=(6, 4))
        cam = clampcam(Cam(cx, cy, Z), LOC('shop', False)[1])
        items = layer_items('shop', cam, ['back'], args=(False,), blur=9)
        vi, _ = van_items(cam, VAN[0], VAN[1], blur=7)
        items += vi
        items += layer_items('shop', cam, ['light'], args=(False,))
        k = 2.05 * (1 + 0.06 * ease(f / 66))
        rot = E.wob(f, 70, 1.6) - 2
        Mp = T(540, 690 + 8 * math.sin(f * 0.07)) @ R(rot) @ S(k)
        items.append(It(P(P2.father_photo, sc=5.0), Mp))
        if 18 <= f < 40:
            t = (f - 18) / 22
            items.append(It(P(PR.sparkle, 40), Mp @ T(-120 + 240 * t, -170 + 300 * t) @ S(1.2), math.sin(math.pi * t)))
        # left (lit, ring) and right (dark) hands hold the frame's lower corners
        rub = 6 * math.sin(f * 0.35) if 30 <= f < 60 else 0
        ML_ = Mp @ T(-164, 104) @ R(-80) @ S(1.9)
        MR_ = Mp @ T(164, 110 + rub * 0.4) @ R(84 + rub) @ S(1.9)
        items += [It(P(coat_sleeve, 520, False, sc=4.0), ML_),
                  It(HAND2('dau', 'grip', False, True, 1.05, 0.78, True, 8.0), ML_),
                  It(P(coat_sleeve, 520, True, sc=4.0), MR_),
                  It(HAND2('dauR', 'grip', True, False, 1.05, 0.78, False, 8.0), MR_)]
        items += motes(cam, f, 10, seed=5)
        return items, cam, {}


# ================================================================== S06 the sale sign
SIGN_W = (146, -262)


class S06(Shot):
    name = '팝니다'
    dur = 66
    chunks = ch('딸은', '내일 차를 판다.')
    trans = 'zoom'
    sfx = [(0, 'room', 0.35), (4, 'paper', 0.4), (17, 'slap', 0.7), (28, 'tape', 0.5), (40, 'tape', 0.4),
           (52, 'sigh', 0.45), (63, 'whoosh', 0.6)]
    POS = (330, 262)

    def frame(self, f):
        cx, cy, Z = camk(f, [(0, 270, -120, 1.7), (16, 250, -130, 1.78), (30, 230, -135, 1.86), (66, 250, -120, 1.8)],
                         drift=(3, 3))
        if f >= 17:
            Z *= 1 + 0.03 * math.exp(-(f - 17) / 4)
        cam = clampcam(Cam(cx, cy, Z), LOC('shop', False)[1])
        dx, dy = shake(f, [17], 6, 5)
        cam.cx += dx / Z
        cam.cy += dy / Z
        items = layer_items('shop', cam, ['back'], args=(False,), blur=1.5)
        items += shop_dressing(cam, f, blur=1.5)
        vi, Mv = van_items(cam, VAN[0], VAN[1])
        items += vi
        x, y = self.POS
        keys = [(0, 'tight', {'px': -0.6}), (17, 'tight', {'px': -0.7, 'lid': 0.5}), (30, 'tight', {'px': -0.5, 'py': 0.4}),
                (44, 'tearful', {'px': -0.3, 'py': 0.6, 'tears': 0.0}), (52, 'tearful', {'lid': 0.75, 'py': 0.7, 'tears': 0.0})]
        pose = dau_base(f, keys, seed=34)
        pose['head']['rot'] = snap([(0, -4), (17, -8), (44, 4)], f)
        on_window = f >= 17
        if f < 12:
            tgt = (-60, -420)
            pose = merge(pose, ik('dau', 'L', tgt, 1), ik('dau', 'R', (60, -420), -1),
                         {'handL': {'var': 'grip'}, 'handR': {'var': 'grip'}})
        elif f < 17:
            t = (f - 12) / 5
            tgt = (-60 - 260 * t, -420 - 120 * t)
            pose = merge(pose, ik('dau', 'L', tgt, 1), ik('dau', 'R', (90, -360), -1),
                         {'handL': {'var': 'open'}, 'handR': {'var': 'rest'}})
        else:
            sweep = 0 if f < 26 else min(1, (f - 26) / 18)
            wx = 250 - 80 * ease(sweep) + (6 * math.sin(f * 0.9) if 26 <= f < 46 else 0)
            gx = (wx - x) / CS
            gy = (-200 - y) / CS
            pose = merge(pose, ik('dau', 'L', (gx, gy), 1), {'handL': {'var': 'open'}})
            if f < 48:
                pose = merge(pose, ik('dau', 'R', (90, -360), -1), {'handR': {'var': 'rest'}})
            else:
                pose = merge(pose, ik('dau', 'R', (-10, -560), -1), {'handR': {'var': 'rest'}})
        if on_window:
            rot = snap([(17, -10), (18, 0)], f, over=0.5)
            items.append(prop(P(P2.sale_sign, sc=2.0), cam, SIGN_W[0], SIGN_W[1], 0.6, rot=rot))
        else:
            mm = world_mats(DAU, x, y, pose)
            hp = apply(mm['handL'], (0, 50))
            t = 0 if f < 12 else (f - 12) / 5
            sxw = hp[0] * (1 - t) + SIGN_W[0] * t
            syw = (hp[1] - 40) * (1 - t) + SIGN_W[1] * t
            items.append(prop(P(P2.sale_sign, sc=2.0), cam, sxw, syw, 0.6, rot=-8 * (1 - t)))
        items += dau_items(cam, x, y, pose)
        items += layer_items('shop', cam, ['light'], args=(False,))
        return items, cam, {}


# ================================================================== S07 "just a polish, please"
class S07(Shot):
    name = '광만 내 주세요'
    dur = 66
    chunks = ch('"광만', '내 주세요."')
    trans = 'soft'
    sfx = [(0, 'room', 0.35), (4, 'murmur', 0.35), (36, 'murmur', 0.3), (48, 'hmm', 0.45), (63, 'whoosh', 0.6)]
    DP = (430, 300)
    PP = (-150, 330)

    def frame(self, f):
        cx, cy, Z = camk(f, [(0, 170, -60, 1.5), (30, 130, -55, 1.55), (66, 90, -50, 1.62)], drift=(3, 3))
        cam = clampcam(Cam(cx, cy, Z), LOC('shop', False)[1])
        items = layer_items('shop', cam, ['back'], args=(False,), blur=2)
        items += shop_dressing(cam, f, blur=2)
        vi, _ = van_items(cam, VAN[0], VAN[1], blur=1.5)
        items += vi
        items.append(prop(P(PR.light_board, False), cam, BOARD[0], BOARD[1], 0.8, blur=1.5))
        keys = [(0, 'polite', {'px': -0.6}), (14, 'polite', {'px': -0.7, 'smile': 8}), (30, 'polite', {'px': -0.5}),
                (44, 'tight', {'px': -0.7}), (56, 'polite', {'px': -0.7, 'lid': 0.5})]
        pose = dau_base(f, keys, seed=35, talk=(2, 54))
        pose['head']['rot'] = snap([(0, -6), (20, -2), (40, -8)], f)
        pose['head']['dy'] = snap([(0, 0), (50, 6), (56, 0)], f)
        pose = merge(pose, ik('dau', 'L', (-10, -330), 1), ik('dau', 'R', (30, -320), -1),
                     {'handL': {'var': 'rest'}, 'handR': {'var': 'grip'}})
        items += dau_items(cam, *self.DP, pose)
        pk = [(0, 'normal', {'px': 0.8, 'lid': 0.5}), (24, 'normal', {'px': -0.8, 'lid': 0.55}),
              (36, 'normal', {'px': 0.9, 'brow': -12, 'lid': 0.35}), (48, 'smug', {'px': 0.8}),
              (58, 'normal', {'px': 0.8, 'lid': 0.6})]
        pp = park_base(f, pk, seed=36, loupe=0.0)
        pp['head']['var'] = face(f, pk, seed=36, micro=0)
        pp['head']['rot'] = snap([(0, 4), (24, -6), (36, 6), (48, 2)], f)
        pp['head']['dy'] = snap([(0, 0), (50, 8), (54, 0)], f)
        pp = merge(pp, ik('park', 'R', (60, -60), -1), ik('park', 'L', (-60, -60), 1),
                   {'handR': {'var': 'rest'}, 'handL': {'var': 'rest'}})
        if 24 <= f < 36:
            pp = merge(pp, ik('park', 'L', (-150, -200), 1), {'handL': {'var': 'point'}})
        items += park_items(cam, *self.PP, pp)
        items += layer_items('shop', cam, ['light'], args=(False,))
        return items, cam, {}


# ================================================================== S08 the striped lamp goes on
class S08(Shot):
    name = '줄무늬 등을 켠다'
    dur = 99
    chunks = ch('영감이', '줄무늬 등을', '켠다.')
    trans = 'zoom'
    sfx = [(0, 'room', 0.4), (20, 'click', 0.6), (38, 'scrape', 0.5), (66, 'switch', 0.85), (67, 'hum', 0.5),
           (70, 'buzz', 0.35), (74, 'gasp', 0.4), (96, 'whoosh', 0.6)]

    def frame(self, f):
        cx, cy, Z = camk(f, [(0, -590, -10, 1.45), (30, -560, -10, 1.52), (40, -470, -40, 1.2),
                             (64, -430, -40, 1.15), (70, -10, -150, 0.76), (99, 10, -150, 0.79)])
        cam = clampcam(Cam(cx, cy, Z), LOC('shop', False)[1])
        items = layer_items('shop', cam, ['back'], args=(False,))
        items += shop_dressing(cam, f)
        on = f >= 66
        bx = BOARD[0] + (-60 + 60 * ease(min(1, max(0, (f - 36) / 26))))
        vi, _ = van_items(cam, VAN[0], VAN[1], k=0 if on else None)
        items += vi
        dk = [(0, 'polite', {'px': -0.5}), (40, 'polite', {'px': -0.8, 'lid': 0.5}), (66, 'puzzled'),
              (70, 'shock'), (78, 'puzzled', {'px': -0.5}), (90, 'puzzled', {'px': 0.2})]
        dp = dau_base(f, dk, seed=37)
        dp['head']['rot'] = snap([(0, -4), (66, 4), (78, -6)], f)
        if f >= 70:
            dp = merge(dp, ik('dau', 'L', (-160, -560), 1), ik('dau', 'R', (40, -380), -1),
                       {'handL': {'var': 'open'}, 'handR': {'var': 'rest'}})
        else:
            dp = dau_rest(dp)
        items += dau_items(cam, *DAU_SHOP, dp)
        items.append(prop(P(PR.light_board, on), cam, bx, BOARD[1], 0.8))
        loupe = 1.0 if f >= 20 else 0.0
        pp = park_base(f, [(0, 'normal'), (20, 'normal', {'lid': 0.55}), (66, 'smug', {'lid': 0.5})], seed=38,
                       loupe=loupe)
        if 30 <= f < 66:
            pp = merge(pp, ik('park', 'R', (150, -200), -1), ik('park', 'L', (110, -180), 1),
                       {'handR': {'var': 'grip'}, 'handL': {'var': 'grip'}})
        elif f >= 66:
            pp = merge(pp, ik('park', 'R', (130, -150), -1), {'handR': {'var': 'point'}},
                       ik('park', 'L', (-60, -130), 1))
        else:
            pp = merge(pp, ik('park', 'R', (40, -110), -1), ik('park', 'L', (-40, -100), 1),
                       {'handR': {'var': 'rest'}, 'handL': {'var': 'rest'}})
            if 16 <= f < 24:
                pp = merge(pp, ik('park', 'R', (40, -290), -1), {'handR': {'var': 'pinch'}})
        px = PARK_SHOP[0] + (bx - BOARD[0]) * 0.9
        items += park_items(cam, px, PARK_SHOP[1], pp)
        items += layer_items('shop', cam, ['light'], args=(False,))
        fx = {'flash': 0.25 * max(0, 1 - (f - 66) / 4) if f >= 66 else 0}
        return items, cam, fx


# ================================================================== S09 stripes bend: thirty dents
class S09(Shot):
    name = '자국 서른 개'
    dur = 66
    chunks = ch('줄이 휜다.', '자국이 서른 개.')
    trans = 'zoom'
    sfx = [(0, 'hum', 0.3), (2, 'boing', 0.35), (10, 'boing', 0.2)] + \
          [(18 + int(j * 1.1), 'chalk', 0.3) for j in range(0, 30, 3)] + [(50, 'chalk_long', 0.6), (63, 'whoosh', 0.6)]

    def frame(self, f):
        cx, cy, Z = camk(f, [(0, -60, -340, 0.92), (16, -30, -260, 0.84), (30, 0, -160, 0.68), (66, 10, -120, 0.66)])
        cam = clampcam(Cam(cx, cy, Z), PANEL_B)
        s = 1.0
        if f < 22:
            s = 1 + 0.35 * math.exp(-f / 6) * math.cos(f * 0.9)
        s = round(s * 10) / 10
        st = tuple([s] * len(S2.CU_DENTS))
        sp, _ = CU2('van_panel_cu', st, True)
        items = [It(sp, cam.M())]
        D = S2.CU_DENTS
        order = sorted(range(len(D)), key=lambda i: (D[i][1] // 450, D[i][0]))
        b0, b1 = sub_band(cam, 120)
        hand_pos = None
        for j, i in enumerate(order):
            t0 = 18 + j * 1.1
            px, py, r = D[i]
            if f >= t0:
                t = f - t0
                sc = r / 14 * 1.1 * (1 + 0.3 * math.exp(-t / 2) * math.cos(t))
                items.append(It(P(PR.chalk_ring, 14, i), cam.M() @ T(px, py) @ S(sc), 1))
                cand = (px + r * 0.7, py - r * 0.5)
                if not (b0 - 60 < cand[1] < b1):
                    hand_pos = cand
        if f >= 50:
            t = min(1, (f - 50) / 7)
            items.append(It(P(PR.chalk_text, '30'), cam.M() @ T(-40, -1060) @ S(2.8 * ease_out(t) + 0.01), t))
            hand_pos = (-300 + 520 * t, -1000 + 40 * math.sin(t * 9))
        if hand_pos and 18 <= f < 60:
            hx, hy = hand_pos
            hx += E.wob(f, 6, 6)
            items += chalk_hand(cam, (hx, hy), 4.2, 30, write=E.wob(f, 5, 5))
        return items, cam, {}


# ================================================================== S10 Park on three crates, rod in the door
SLOT_X = -60
ROD_ANG2 = 68
STACK3 = (1.23, 1.12, 0.62)
PARK_X3 = -40


def crate_stack3(cam, x, floor, blur=0.0, n=3):
    out = []
    y = floor
    offs = (-8, 6, -4)
    rots = (0, -1.5, 2.0)
    for i in range(n):
        out.append(prop(P(PR.crate), cam, x + offs[i], y, STACK3[i], rot=rots[i], blur=blur))
        y -= 130 * STACK3[i]
    return out, y


def van_rod(cam, e, Mv, k, pp, lean):
    u = np.array([math.cos(math.radians(ROD_ANG2)), math.sin(math.radians(ROD_ANG2))])
    slot = np.array([VAN[0] + SLOT_X * VS, VAN[1] + P2.BELT * VS])
    origin = slot - u * e
    grip = origin - u * 58 * E.ROD_S
    items = [It(P(PR.rod, 420, True, sc=2.5), cam.M() @ T(*origin) @ R(ROD_ANG2) @ S(E.ROD_S))]
    items.append(It(P(P2.van_lower, False), Mv))
    items.append(It(P(P2.van_dents, k), Mv))
    items.append(It(P(P2.van_stripes, k), Mv, 0.95))
    ci, top = crate_stack3(cam, PARK_X3, VAN[1] + 130)
    items += ci
    Mp = root(PARK_X3, top, CS, rot=6 * lean)
    g = np.linalg.inv(Mp) @ np.array([grip[0], grip[1], 1.0])
    sh = np.array(E.SHOULDER['park']['R'], float)
    d = g[:2] - sh
    d /= np.linalg.norm(d)
    tgt = g[:2] - d * 34
    pp = merge(pp, ik('park', 'R', (tgt[0], tgt[1]), -1), {'handR': {'var': 'grip'}},
               ik('park', 'L', (-74, -178), 1), {'handL': {'var': 'rest'}}, {'body': {'var': 'reach'}})
    items += rig_items(PARK, cam, PARK_X3, top, pp, rot=6 * lean)
    return items, slot


class S10(Shot):
    name = '하나를 민다'
    dur = 66
    chunks = ch('영감이', '하나를 민다.')
    trans = 'soft'
    sfx = [(0, 'room', 0.35), (4, 'creak', 0.45), (12, 'slide', 0.55), (34, 'scrape', 0.4), (50, 'huff', 0.5),
           (56, 'press', 0.5), (63, 'whoosh', 0.6)]

    def frame(self, f):
        cx, cy, Z = camk(f, [(0, 120, -200, 1.75), (40, 80, -230, 2.05), (66, 70, -240, 2.25)], drift=(3, 3))
        cam = clampcam(Cam(cx, cy, Z), LOC('shop', False)[1])
        items = layer_items('shop', cam, ['back'], args=(False,), blur=2)
        items += shop_dressing(cam, f, blur=2)
        e = 110 - 50 * ease(min(1, max(0, (f - 8) / 26))) + 2.5 * math.sin(f * 1.1)
        if f >= 52:
            e -= 14 * snap([(52, 0), (53, 1)], f, over=0.4)
        vi, Mv = van_items(cam, VAN[0], VAN[1], k=0)
        items += vi
        lean = snap([(0, 0), (8, 1), (52, 1.6), (60, 1.2)], f)
        keys = [(0, 'normal', {'lid': 0.55, 'px': 0.4}), (16, 'angry', {'open': 0, 'kind': 'closed', 'lid': 0.6}),
                (34, 'normal', {'lid': 0.62, 'squint': 0.5, 'px': 0.5}),
                (50, 'angry', {'open': 10, 'kind': 'open', 'lid': 0.7, 'smile': -4}),
                (58, 'normal', {'lid': 0.5, 'squint': 0.4, 'px': 0.6})]
        pp = park_base(f, keys, seed=40, loupe=1.0)
        ri, slot = van_rod(cam, e, Mv, 0, pp, lean)
        items += ri
        items += layer_items('shop', cam, ['light'], args=(False,))
        return items, cam, {}


# ================================================================== memory shots
class _Mem(Shot):
    trans = 'zoom'
    POP_I = 0

    def base(self, f, cam_keys, pops_before=()):
        D0 = cu_dent(self.POP_I)
        pops = [(-10, i) for i in pops_before] + [(2, self.POP_I)]
        st = pop_state(f, pops)
        punch = 0.12 * math.exp(-(f - 2) / 3) if f >= 2 else 0
        cx, cy, Z = camk(f, cam_keys, drift=(4, 4))
        cam = clampcam(Cam(cx, cy, Z * (1 + punch)), PANEL_B)
        items = [It(CU2('van_panel_cu', st, True)[0], cam.M())]
        items += chalk_rings(cam, st, {self.POP_I: 2}, f)
        px, py = D0
        if f >= 2:
            t = f - 2
            items.append(It(P(P2.glow_ring, 100, sc=1.0), cam.M() @ T(px, py) @ S(1 + t * 0.35),
                            max(0, 1 - t / 18)))
            items.append(It(P(PR.sparkle, 40), cam.M() @ T(px + 20, py - 30) @ S(2.6 * (1 + 0.15 * math.sin(t))) @ R(t * 6),
                            max(0, 1 - t / 12)))
        if -4 <= f < 2:
            items.append(It(P(PR.sparkle, 20), cam.M() @ T(px, py) @ S(1 + (f + 4) * 0.2), 0.35))
        return items, cam, st


class S11(_Mem):
    name = '톡 · 자전거'
    dur = 117
    chunks = [('톡.', 18), ('반사 속으로', 33), ('자전거 탄 꼬마가', 33), ('지나간다.', 33)]
    sfx = [(0, 'hum', 0.25), (2, 'tok', 0.95), (3, 'sparkle', 0.4), (12, 'shimmer', 0.5), (40, 'bikebell', 0.35),
           (52, 'freewheel', 0.3), (76, 'bikebell', 0.3), (90, 'giggle', 0.3), (114, 'whoosh', 0.6)]
    POP_I = 0

    def frame(self, f):
        D0 = cu_dent(0)
        cam_keys = [(0, D0[0], D0[1], 0.95), (16, D0[0] + 60, D0[1] + 160, 0.74), (60, D0[0] + 120, D0[1] + 150, 0.72),
                    (117, D0[0] + 200, D0[1] + 120, 0.76)]
        items, cam, st = self.base(f, cam_keys)
        if f >= 6:
            items.append(prop(P(P2.glow, 260, OCHRE_L, sc=0.5), cam, D0[0], D0[1], 1.4,
                              op=0.35 * min(1, (f - 6) / 10) * (1 if f < 100 else max(0, 1 - (f - 100) / 14))))
        if 16 <= f < 116:
            t = (f - 16) / 96
            x = -1200 + 2500 * t
            y = D0[1] - 60 + 14 * math.sin(f * 0.4)
            fade = min(1, (f - 16) / 8) * min(1, (116 - f) / 10)
            sp = MEMS('girl_bike', (f // 3) % 8)[0]
            M = cam.M() @ T(x + 6 * math.sin(f * 0.5), y) @ S(2.7)
            items.append(prop(P(P2.glow, 200, SHADE, sc=0.5), cam, x, y - 230, 2.2, op=0.55 * fade))
            items += glowing(sp, M, fade, 14)
        return items, cam, {}


class S12(_Mem):
    name = '톡 · 장롱'
    dur = 84
    chunks = [('톡.', 18), ('이삿날', 33), ('장롱 모서리.', 33)]
    sfx = [(0, 'hum', 0.25), (2, 'tok', 0.95), (3, 'sparkle', 0.4), (12, 'shimmer', 0.45)] + \
          [(18 + 6 * k, 'step', 0.28) for k in range(6)] + [(55, 'thud', 0.55), (56, 'tok', 0.35), (81, 'whoosh', 0.6)]
    POP_I = 1
    HIT = 55

    def frame(self, f):
        D1 = cu_dent(1)
        cam_keys = [(0, D1[0], D1[1], 0.95), (16, D1[0] + 180, D1[1] + 420, 0.7), (50, D1[0] - 90, D1[1] + 390, 0.74),
                    (84, D1[0] - 110, D1[1] + 330, 0.8)]
        items, cam, st = self.base(f, cam_keys, pops_before=(0,))
        if f >= self.HIT:
            dx, dy = shake(f, [self.HIT], 9, 6)
            cam.cx += dx / cam.Z
            cam.cy += dy / cam.Z
        if f >= 6:
            items.append(prop(P(P2.glow, 280, OCHRE_L, sc=0.5), cam, D1[0], D1[1] + 100, 1.4,
                              op=0.35 * min(1, (f - 6) / 10)))
        if f >= 14:
            tilt = 0 if f < self.HIT - 5 else 16 * ease(min(1, (f - self.HIT + 5) / 5))
            tilt = round(tilt / 2) * 2
            sp, tr = MEMS('movers', (f // 6) % 4, float(tilt))
            sc = 1.6 + 0.2 * ease(min(1, (f - 14) / 40))
            k = min(1, (f - 14) / (self.HIT - 14))
            hx, hy = D1
            ox_hit = hx - tr[0] * sc
            oy_hit = hy - tr[1] * sc
            ox = ox_hit + 900 * (1 - ease_out(k))
            oy = oy_hit + 30 * math.sin(f * 0.5)
            fade = min(1, (f - 14) / 8) * (1 if f < 76 else max(0, 1 - (f - 76) / 8))
            items.append(prop(P(P2.glow, 200, SHADE, sc=0.5), cam, ox + 40 * sc, oy - 120 * sc, 3.0, op=0.5 * fade))
            items += glowing(sp, cam.M() @ T(ox, oy) @ S(sc), fade, 14)
            if f >= self.HIT:
                t = f - self.HIT
                items.append(It(P(PR.impact_lines, 60, 150, 10, 1), cam.M() @ T(hx, hy) @ S(2.0 + t * 0.1),
                                max(0, 1 - t / 8)))
        return items, cam, {}


class S13(_Mem):
    name = '톡 · 축구공'
    dur = 51
    chunks = [('톡.', 18), ('동네 축구공.', 33)]
    sfx = [(0, 'hum', 0.25), (2, 'tok', 0.95), (3, 'sparkle', 0.4), (8, 'shimmer', 0.4), (14, 'kick', 0.5),
           (27, 'boing', 0.45), (33, 'yay', 0.3), (48, 'whoosh', 0.6)]
    POP_I = 2
    HIT = 27

    def frame(self, f):
        D2 = cu_dent(2)
        cam_keys = [(0, D2[0], D2[1], 0.95), (14, D2[0] - 260, D2[1] + 240, 0.7), (51, D2[0] - 160, D2[1] + 200, 0.8)]
        items, cam, st = self.base(f, cam_keys, pops_before=(0, 1))
        if f >= self.HIT:
            dx, dy = shake(f, [self.HIT], 8, 6)
            cam.cx += dx / cam.Z
            cam.cy += dy / cam.Z
        if f >= 6:
            items.append(prop(P(P2.glow, 260, OCHRE_L, sc=0.5), cam, D2[0] - 300, D2[1] + 300, 1.6,
                              op=0.35 * min(1, (f - 6) / 8)))
        kx, ky = D2[0] - 640, D2[1] + 420
        if f >= 6:
            items.append(prop(P(P2.glow, 200, SHADE, sc=0.5), cam, kx, ky - 300, 2.4, op=0.5 * min(1, (f - 6) / 6)))
        if f >= 6:
            fade = min(1, (f - 6) / 6)
            jump = -60 * math.sin(math.pi * min(1, (f - 33) / 10)) if 33 <= f < 43 else 0
            items += glowing(MEMS('kid_kick', 1 if f >= 14 else 0)[0], cam.M() @ T(kx, ky + jump) @ S(2.0), fade, 12)
            foot = (kx + 90 * 2.0, ky - 50 * 2.0)
            if f < 14:
                bpos, bs = (foot[0] + 50, foot[1] + 10), 1.4
            elif f < self.HIT:
                t = (f - 14) / (self.HIT - 14)
                bpos = (foot[0] + (D2[0] - foot[0]) * t, foot[1] + (D2[1] - foot[1]) * t - 260 * math.sin(math.pi * t))
                bs = 1.4 + 1.6 * t * t
            else:
                t = f - self.HIT
                bpos = (D2[0] - 30 * t, D2[1] + 18 * t + 1.2 * t * t)
                bs = 3.0 - 0.06 * t
            items += glowing(MEMS('ball', f // 2)[0], cam.M() @ T(*bpos) @ S(bs), fade, 10)
            if f >= self.HIT:
                t = f - self.HIT
                items.append(It(P(PR.impact_lines, 60, 150, 10, 2), cam.M() @ T(*D2) @ S(2.0 + t * 0.1),
                                max(0, 1 - t / 8)))
        return items, cam, {}


# ================================================================== S14 she laughs, then cries
def dau_head_cam(x, y, f, keys_z, dy_screen=-140):
    Mh = root(x, y, CS)
    hc = apply(Mh, (0, -650 - 170))
    Z = track(keys_z, f, ease)
    cx = hc[0] + E.wob(f, 90, 3)
    cy = hc[1] - dy_screen / Z + E.wob(f, 110, 2)
    return Cam(cx, cy, Z)


class S14(Shot):
    name = '웃다가 운다'
    dur = 66
    chunks = ch('딸이', '웃다가, 운다.')
    trans = 'soft'
    sfx = [(0, 'room', 0.3), (2, 'giggle', 0.45), (12, 'giggle', 0.4), (22, 'giggle', 0.3), (36, 'sniff', 0.5),
           (44, 'sob', 0.55), (56, 'sob', 0.45), (63, 'whoosh', 0.6)]

    def frame(self, f):
        x, y = DAU_SHOP
        cam = dau_head_cam(x, y, f, [(0, 6.0), (33, 6.2), (66, 6.4)], dy_screen=-230)
        cam = clampcam(cam, LOC('shop', False)[1])
        items = layer_items('shop', cam, ['back'], args=(False,), blur=10)
        vi, _ = van_items(cam, VAN[0], VAN[1], k=12, blur=9)
        items += vi
        keys = [(0, 'laugh', {'tears': 0.3, 'jd': 6}), (8, 'laughcry'), (16, 'laugh', {'tears': 0.6, 'jd': 8}),
                (24, 'laughcry'), (33, 'tearful', {'tears': 0.8}), (40, 'cry'), (50, 'cry', {'lid': 0.85}),
                (58, 'cry', {'lid': 0.7, 'jd': 14})]
        pose = dau_base(f, keys, seed=41, micro=0)
        shakeh = 4 * math.sin(f * math.pi / 4) if f < 30 else 0
        pose['head']['rot'] = snap([(0, -4), (33, 2), (40, 7)], f) + shakeh
        pose['head']['dy'] = (4 * abs(math.sin(f * math.pi / 4)) if f < 30 else 0) + snap([(0, 0), (40, 8)], f)
        if f < 18:
            pose = merge(pose, ik('dau', 'L', (-60, -520), 1), ik('dau', 'R', (40, -380), -1),
                         {'handL': {'var': 'rest'}, 'handR': {'var': 'rest'}})
        elif f < 32:
            pose = merge(pose, ik('dau', 'L', (-70, -820), 1), ik('dau', 'R', (40, -380), -1),
                         {'handL': {'var': 'pinch'}, 'handR': {'var': 'rest'}})
        else:
            hy = -735 + 10 * math.sin(f * 0.6) if f >= 44 else -560 - 170 * ease((f - 32) / 12)
            pose = merge(pose, ik('dau', 'L', (-24, hy), 1), ik('dau', 'R', (40, -400), -1),
                         {'handL': {'var': 'open'}, 'handR': {'var': 'rest'}})
        items += dau_items(cam, x, y, pose)
        items += layer_items('shop', cam, ['light'], args=(False,))
        return items, cam, {}


# ================================================================== S15 the big handprint on the hatch
class S15(Shot):
    name = '커다란 손바닥'
    dur = 99
    chunks = ch('마지막은', '트렁크 위', '커다란 손바닥.')
    trans = 'zoom'
    sfx = [(0, 'hum', 0.3), (8, 'whoosh_s', 0.35), (36, 'shimmer', 0.5), (58, 'whoosh_s', 0.3), (76, 'tap', 0.35),
           (96, 'whoosh', 0.6)]

    def frame(self, f):
        cx, cy, Z = camk(f, [(0, -40, -1150, 0.95), (12, -40, -1100, 0.95), (36, 40, 120, 0.74),
                             (70, 60, 200, 0.8), (99, 70, 220, 0.9)], drift=(4, 4))
        cam = clampcam(Cam(cx, cy, Z), PANEL_B)
        sp, _ = CU2('van_rear_cu', 1.0, True)
        items = [It(sp, cam.M())]
        if f >= 30:
            items.append(prop(P(P2.glow, 300, OCHRE_L, sc=0.5), cam, 90, 160, 1.6, op=0.25 * min(1, (f - 30) / 12)))
        if f >= 50:
            k = ease_out(min(1, (f - 50) / 16))
            # arm reaches in from the right so it stays clear of the subtitle band
            hx = 330 + 700 * (1 - k) + E.wob(f, 30, 6)
            hy = 150 + 200 * (1 - k) + E.wob(f, 24, 5)
            if f >= 74:
                hy -= 10 * snap([(74, 0), (75, 1)], f)
            M = cam.M() @ T(hx, hy) @ R(138) @ S(5.4)
            items += [It(P(PR.sleeve, 700, True, sc=4.0), M), It(HAND_HI('parkR', 'open', True, 0.95, 0.85, False, 8.0), M)]
        items += motes(cam, f, 12, seed=15)
        return items, cam, {}


# ================================================================== S16 memory: father pushing the van in the snow
class S16(Shot):
    name = '눈 오던 날'
    dur = 99
    chunks = ch('눈 오던 날,', '아버지가', '차를 밀던 자리.')
    trans = 'blur'
    sfx = [(0, 'snowbed', 0.55), (2, 'shimmer', 0.45), (6, 'spin', 0.4), (12, 'huff', 0.45), (40, 'huff', 0.45),
           (44, 'spin', 0.35), (70, 'huff', 0.4), (72, 'giggle', 0.25), (96, 'whoosh', 0.6)]
    VX = -260
    VY = 250

    def frame(self, f):
        vx = self.VX - 1.6 * f
        hands = (vx + 800, -330)
        cx, cy, Z = camk(f, [(0, hands[0] - 40, hands[1] + 40, 1.9), (10, hands[0] - 60, hands[1] + 30, 1.8),
                             (46, vx + 720, -330, 0.78), (99, vx + 700, -340, 0.82)], drift=(5, 4))
        bg, b = MEMS('mem_snow_bg', sc=1.0)
        cam = clampcam(Cam(cx, cy, Z), b)
        items = [It(bg, cam.M(0.9))]
        vsp = MEMS('mem_van')[0]
        rock = 2 * math.sin(f * 0.8)
        Mv = cam.M() @ T(vx, self.VY) @ R(rock * 0.15)
        gw = (f // 6) % 2
        items.append(It(vsp, Mv))
        items += glowing(MEMS('girl_window', gw)[0], Mv @ T(560, -590) @ S(1.0), 1.0, 6)
        fk = (f // 7) % 4
        items += glowing(MEMS('father_push', fk)[0], cam.M() @ T(vx + 1000 - 6, self.VY + 8 * abs(math.sin(f * 0.4))),
                         1.0, 8)
        # breath puffs
        for k in range(3):
            t = (f + k * 12) % 36
            mx = vx + 1000 - 70 - 64 + -t * 3
            my = self.VY - 670 + 28 - t * 4
            items.append(prop(P(PR.mist, k), cam, mx, my, 1.8 + t * 0.06, op=0.8 * (1 - t / 36)))
        # snow kicked up by the spinning back wheel
        wx, wy = vx + P2.VWHEELS[1][0], self.VY - 20
        for i in range(10):
            r = rng_for('spray', i)
            t = (f * 1.3 + i * 7) % 20
            items.append(prop(P(P2.snowflake, i % 3), cam, wx + 40 + t * r.uniform(10, 18),
                              wy - t * r.uniform(6, 12) + 0.6 * t * t, 2.2, op=1 - t / 20))
        # falling snow
        (x0, y0), (x1, y1) = cam.view_rect()
        for i in range(70):
            r = rng_for('snowfall', i)
            depth = r.uniform(0.6, 1.6)
            x = x0 + (x1 - x0) * r.uniform(0, 1) + 40 * math.sin(f * 0.05 + i)
            y = y0 + ((f * 3.0 * depth / cam.Z * 2 + r.uniform(0, 1) * (y1 - y0 + 200)) % (y1 - y0 + 200)) - 100
            items.append(prop(P(P2.snowflake, i % 3), cam, x, y, depth * 1.8 / cam.Z * 1.2, op=0.9))
        # it is a reflection: faint stripes and a warm haze over everything
        items.append(It(stripe_overlay(), T(540, 960) @ S(1.0), 0.07))
        items.append(It(P(P2.glow, 300, OCHRE_L, sc=0.5), T(540, 960) @ S(2.6), 0.12))
        return items, cam, {}


# ================================================================== S17 her hand on his wrist
class S17(Shot):
    name = '그건…'
    dur = 36
    chunks = [('"그건…', 36)]
    trans = 'soft'
    sfx = [(0, 'hum', 0.25), (9, 'grab', 0.6), (11, 'tok', 0.15)]

    def frame(self, f):
        cam = Cam(260 + 2 * f, 230, 1.3)
        cam = clampcam(cam, PANEL_B)
        items = [It(CU2('van_rear_cu', 1.0, True)[0], cam.M(), 1.0, 10)]
        k = 1 + 0.05 * ease(f / 36)
        F = T(540, 900) @ S(k) @ T(-540, -900)
        jolt = shake(f, [10], 10, 6)
        pw = np.array([700.0, 1130.0]) + jolt
        a = 145
        rod_dir = math.radians(-35)
        fold = pw + 4.2 * np.array([-math.sin(math.radians(a)) * 62, math.cos(math.radians(a)) * 62])
        items.append(It(P(PR.rod, 420, True, sc=2.5), F @ T(*fold) @ R(-35) @ S(1.6) @ T(60, 0)))
        Mp = F @ T(*pw) @ R(a) @ S(4.2)
        items += [It(P(PR.sleeve, 700, True, sc=4.0), Mp), It(HAND_HI('parkR', 'grip', True, 0.95, 0.85, False, 8.0), Mp)]
        # her hand sweeps in from the right and closes on his wrist
        t = ease_out(min(1, max(0, (f - 2) / 8)))
        tgt = pw + np.array([60, -10])
        hp = tgt + np.array([520, -160]) * (1 - t)
        pose = 'open' if f < 10 else 'grip'
        Mh = F @ T(*hp) @ R(78 - 10 * (1 - t)) @ S(4.7)
        items += [It(P(coat_sleeve, 620, False, sc=4.0), Mh), It(HAND2('dau', pose, False, True, 1.05, 0.78, True, 8.0), Mh)]
        return items, cam, {}


# ================================================================== S18 "leave it."
class S18(Shot):
    name = '두세요'
    dur = 45
    chunks = [('두세요."', 45)]
    trans = 'soft'
    sfx = [(0, 'room', 0.3), (2, 'sniff', 0.45), (30, 'drip', 0.45), (42, 'whoosh_s', 0.45)]

    def frame(self, f):
        x, y = DAU_SHOP
        cam = dau_head_cam(x, y, f, [(0, 5.0), (45, 5.4)], dy_screen=-150)
        cam = clampcam(cam, LOC('shop', False)[1])
        items = layer_items('shop', cam, ['back'], args=(False,), blur=10)
        vi, _ = van_items(cam, VAN[0], VAN[1], k=N_SIDE, blur=9)
        items += vi
        keys = [(0, 'plead'), (18, 'plead', {'lid': 0.55}), (28, 'tearful', {'tears': 1.0}),
                (36, 'soft', {'tears': 1.0, 'lid': 0.5})]
        pose = dau_base(f, keys, seed=42, talk=(0, 16), micro=0)
        pose['head']['rot'] = snap([(0, 4), (20, 0), (36, -3)], f)
        pose['head']['dy'] = snap([(0, 0), (36, 6), (40, 0)], f)
        pose = dau_rest(pose)
        items += dau_items(cam, x, y, pose)
        Mh = root(x, y, CS)
        if f >= 14:
            t = f - 14
            p0 = apply(Mh, (46 + 6, -650 - 80))
            items.append(prop(P(PR.tear), cam, p0[0] + 0.3 * t, p0[1] + 0.25 * t * t, 0.5))
        if 30 <= f < 40:
            p = apply(Mh, (-42 - 18, -650 - 186))
            items.append(prop(P(PR.sparkle, 20), cam, p[0], p[1], 0.35 * math.sin(math.pi * (f - 30) / 10) + 0.01))
        items += layer_items('shop', cam, ['light'], args=(False,))
        return items, cam, {}


# ================================================================== S19 Park puts the rod down
class S19(Shot):
    name = '막대를 내려놓는다'
    dur = 66
    chunks = ch('영감이', '막대를 내려놓는다.')
    trans = 'soft'
    sfx = [(0, 'room', 0.35), (10, 'hmm', 0.4), (26, 'whoosh_s', 0.35), (44, 'clack', 0.6), (54, 'tap', 0.4),
           (63, 'whoosh', 0.6)]
    PP = (-330, 330)
    CR = (-170, 330)

    def frame(self, f):
        cx, cy, Z = camk(f, [(0, -260, 110, 2.15), (40, -240, 120, 2.05), (66, -220, 125, 2.15)], drift=(3, 3))
        cam = clampcam(Cam(cx, cy, Z), LOC('shop', False)[1])
        items = layer_items('shop', cam, ['back'], args=(False,), blur=2)
        items += shop_dressing(cam, f, blur=2)
        vi, _ = van_items(cam, VAN[0], VAN[1], k=N_SIDE)
        items += vi
        items.append(prop(P(PR.crate), cam, *self.CR, 1.23))
        top = self.CR[1] - 130 * 1.23
        keys = [(0, 'normal', {'px': 0.8, 'lid': 0.5}), (10, 'gentle', {'px': 0.8}), (26, 'normal', {'px': 0.3, 'py': 0.6}),
                (46, 'normal', {'px': 0.6, 'lid': 0.6}), (54, 'gentle', {'px': -0.4})]
        pp = park_base(f, keys, seed=43, loupe=1.0 if f < 50 else 0.0)
        pp['head']['dy'] = snap([(0, 0), (12, 10), (18, 0)], f)
        pp['head']['rot'] = snap([(0, 3), (26, -6), (46, 0), (54, -4)], f)
        rod = P(PR.rod, 420, True, sc=2.5)
        if f < 24:
            pp = merge(pp, ik('park', 'R', (60, -260), -1), {'handR': {'var': 'grip'}},
                       ik('park', 'L', (-40, -100), 1), {'handL': {'var': 'rest'}})
            att = [('handR', lambda m: held(rod, m, 'handR', cam, 0.6, (0, 40), rot=-90, offset=(-60, 0)))]
            items += park_items(cam, *self.PP, pp, attach=att)
        elif f < 44:
            t = ease((f - 24) / 20)
            mm = world_mats(PARK, *self.PP, merge(pp, ik('park', 'R', (60, -260), -1)))
            g0 = apply(mm['handR'], (0, 40))
            g1 = (self.CR[0] - 40, top - 8)
            gx, gy = g0[0] + (g1[0] - g0[0]) * t, g0[1] + (g1[1] - g0[1]) * t
            Mp = root(*self.PP, CS)
            loc = np.linalg.inv(Mp) @ np.array([gx, gy, 1.0])
            pp = merge(pp, ik('park', 'R', (loc[0], loc[1] - 40), -1), {'handR': {'var': 'grip'}},
                       ik('park', 'L', (-40, -100), 1), {'handL': {'var': 'rest'}})
            items += park_items(cam, *self.PP, pp)
            items.append(It(rod, cam.M() @ T(gx, gy) @ R(-90 * (1 - t)) @ S(0.6) @ T(60, 0)))
        else:
            items.append(prop(rod, cam, self.CR[0] - 40 + 60 * 0.6, top - 6 + 2 * snap([(44, 0), (45, 1)], f, over=0.6), 0.6))
            if f < 52:
                pp = merge(pp, ik('park', 'R', (200, -40), -1), {'handR': {'var': 'open'}})
            else:
                pat = 8 * abs(math.sin((f - 52) * math.pi / 5))
                pp = merge(pp, ik('park', 'R', (330, -250 - pat), -1), {'handR': {'var': 'open'}})
            pp = merge(pp, ik('park', 'L', (-40, -100), 1), {'handL': {'var': 'rest'}})
            items += park_items(cam, *self.PP, pp)
        items += layer_items('shop', cam, ['light'], args=(False,))
        return items, cam, {}


# ================================================================== S20 morning: she drives away
class S20(Shot):
    name = '아침 · 떠난다'
    dur = 99
    chunks = ch('아침,', '딸은 차를 몰고', '떠난다.')
    trans = 'blur'
    sfx = [(0, 'morning', 0.45), (4, 'engine', 0.45), (24, 'honk', 0.5), (34, 'flutter', 0.4), (34, 'drive', 0.5),
           (46, 'paper', 0.4), (52, 'flutter', 0.35), (96, 'whoosh', 0.6)]
    VY = 170

    def frame(self, f):
        cx, cy, Z = camk(f, [(0, 120, -250, 0.74), (36, 90, -240, 0.76), (99, 300, -200, 0.86)])
        cam = clampcam(Cam(cx, cy, Z), LOC('alley', True)[1])
        items = alley_day_back(cam, f)
        go = max(0, f - 34)
        x = 60 - 2200 * ease_in(min(1, go / 64)) - 6 * go
        wrot = -(x - 60) / (P2.VWR * 0.78) * 57.3
        fc = face(f, [(0, 'soft', {'px': 0.8}), (30, 'soft', {'px': 0.9, 'smile': 12})], seed=44)
        sign = (-5, -582, 0, 1.0) if f < 44 else None
        vi, Mv = van_items(cam, x, self.VY, 0.78, wrot=wrot, between=driver(fc, wave=f * 0.5 if f < 70 else None),
                           sign=sign)
        items += vi
        if f >= 44:
            t = f - 44
            x44 = 60 - 2200 * ease_in(10 / 64) - 60
            w0 = (x44 - 5 * 0.78, self.VY - 582 * 0.78)
            sx = w0[0] + 9 * t + 60 * math.sin(t * 0.25)
            sy = w0[1] - 30 * math.sin(min(t, 20) * 0.15) + 0.06 * t * t
            items.append(prop(P(P2.sale_sign, sc=2.0), cam, sx, sy, 0.48, rot=25 * math.sin(t * 0.3)))
        for k in range(4):
            t = (f + k * 8) % 32
            if f > 4:
                ex = x + 820 * 0.78 + t * 10
                items.append(prop(P(PR.mist, k), cam, ex, self.VY - 90 - t * 2, 1.4 + t * 0.07, op=0.7 * (1 - t / 32)))
        pk = [(0, 'normal', {'px': -0.8, 'lid': 0.5}), (24, 'gentle', {'px': -0.9}), (60, 'gentle', {'px': -1.0})]
        pp = park_base(f, pk, seed=45, loupe=0.0)
        wave = 20 * math.sin(f * 0.5) if 20 <= f < 80 else 0
        pp = merge(pp, ik('park', 'R', (120, -420 + wave), -1), {'handR': {'var': 'open'}},
                   ik('park', 'L', (-60, -110), 1), {'handL': {'var': 'rest'}})
        items += park_items(cam, PARK_DAY[0], PARK_DAY[1], pp, flip=True)
        items += alley_day_front(cam, f, pigeons_fly=34)
        return items, cam, {}


# ================================================================== S21 the sign flutters down to Park
class S21(Shot):
    name = '팔지 않는다'
    dur = 66
    chunks = ch('팔지', '않는다.')
    trans = 'soft'
    sfx = [(0, 'morning', 0.4), (2, 'flutter', 0.45), (26, 'paper', 0.5), (44, 'chuckle', 0.3), (63, 'whoosh', 0.6)]
    CATCH = 26

    def frame(self, f):
        Mp = root(PARK_DAY[0], PARK_DAY[1], CS, flip=True)
        ph = apply(Mp, (8, -318 - 150))
        cx, cy, Z = camk(f, [(0, ph[0], ph[1] - 10, 2.3), (26, ph[0], ph[1] + 70, 2.5), (66, ph[0] - 10, ph[1] + 80, 2.6)],
                         drift=(2, 2))
        cam = clampcam(Cam(cx, cy, Z), LOC('alley', True)[1])
        items = alley_day_back(cam, f, blur=5)
        keys = [(0, 'normal', {'px': -0.3, 'py': -0.8, 'brow': -10}), (26, 'normal', {'py': 0.7, 'lid': 0.5}),
                (40, 'gentle', {'py': 0.5}), (52, 'gentle', {'px': -0.9, 'smile': 10})]
        pp = park_base(f, keys, seed=46, loupe=0.0)
        pp['head']['var'] = face(f, keys, seed=46, micro=0)
        pp['head']['rot'] = snap([(0, -8), (26, 6), (52, -4)], f)
        hold = (0, -150)
        if f < self.CATCH:
            t = f / self.CATCH
            sx = ph[0] + 120 * math.sin(f * 0.28) * (1 - t)
            sy = ph[1] - 420 * (1 - t) + 70 * t
            rot = 28 * math.sin(f * 0.28) * (1 - t)
            pp = merge(pp, ik('park', 'R', (90, -240 - 60 * t), -1), ik('park', 'L', (-90, -240 - 60 * t), 1),
                       {'handR': {'var': 'open'}, 'handL': {'var': 'open'}})
            items += park_items(cam, PARK_DAY[0], PARK_DAY[1], pp, flip=True)
            items.append(prop(P(P2.sale_sign, sc=2.0), cam, sx, sy, 0.34, rot=rot))
        else:
            pp = merge(pp, ik('park', 'R', (70, -190), -1), ik('park', 'L', (-70, -190), 1),
                       {'handR': {'var': 'grip'}, 'handL': {'var': 'grip'}})
            mm = world_mats(PARK, PARK_DAY[0], PARK_DAY[1], pp, flip=True)
            a = apply(mm['handR'], (0, 40))
            b = apply(mm['handL'], (0, 40))
            c = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - 10 + 3 * snap([(self.CATCH, 1), (self.CATCH + 1, 0)], f, over=0.8))
            items += park_items(cam, PARK_DAY[0], PARK_DAY[1], pp, flip=True)
            items.append(prop(P(P2.sale_sign, sc=2.0), cam, c[0], c[1] - 10, 0.34, rot=E.wob(f, 40, 2)))
            items += [i for i in park_items(cam, PARK_DAY[0], PARK_DAY[1], pp, flip=True)
                      if i[0] is PARK.parts['handR']['fn']('grip') or i[0] is PARK.parts['handL']['fn']('grip')]
        items += alley_day_front(cam, f, blur=5)
        return items, cam, {}


# ================================================================== S22 Park's lunchbox
class S22(Shot):
    name = '도시락의 자국'
    dur = 129
    chunks = [('영감의 도시락에도', 43), ('펴지 않은', 43), ('자국이 하나 있다.', 43)]
    trans = 'soft'
    sfx = [(0, 'dawn', 0.4), (0, 'ticks_slow', 0.35), (22, 'paper', 0.3), (40, 'tap', 0.35), (58, 'shimmer', 0.45),
           (110, 'glint', 0.4)]

    def frame(self, f):
        LB = (0, -60, 1.6)
        dent = (LB[0] + 120 * LB[2], LB[1] - 40 * LB[2])
        cx, cy, Z = camk(f, [(0, -20, -60, 0.74), (60, 40, -90, 0.86), (129, dent[0] - 30, dent[1] - 10, 1.18)],
                         drift=(4, 3))
        sp, b = E.CU('bench_cu')
        cam = clampcam(Cam(cx, cy, Z), b)
        items = [It(sp, cam.M())]
        items.append(prop(P(P2.sale_sign, sc=2.0), cam, -520, -560, 0.9, rot=-14))
        items.append(prop(P(P2.chopsticks, sc=2.0), cam, -60, 380, 1.15, rot=6))
        items.append(prop(P(P2.lunchbox, True, 0, sc=2.0), cam, LB[0], LB[1], LB[2]))
        if f >= 50:
            k = min(1, (f - 50) / 30) * (1 if f < 116 else max(0.4, 1 - (f - 116) / 20))
            Mw = cam.M() @ T(-200, -150 + 6 * math.sin(f * 0.07)) @ S(0.42)
            items += [It(MEMS('wife_mem')[0], Mw @ S(1.05), 0.35 * k, 10), It(MEMS('wife_mem')[0], Mw, 0.28 * k, 0)]
        sheen = -700 + 1400 * ((f % 90) / 90)
        items.append(prop(P(P2.glow, 160, WHITE, sc=0.5), cam, sheen, -140, 1.2, op=0.2))
        if f >= 18:
            t = ease_out(min(1, (f - 18) / 18))
            hx = dent[0] + 150 + 300 * (1 - t)
            hy = dent[1] + 130 + 300 * (1 - t)
            stroke = 10 * math.sin((f - 50) * 0.2) if f >= 50 else 0
            M = cam.M() @ T(hx, hy) @ R(150 + stroke) @ S(4.4)
            items += [It(P(PR.sleeve, 700, True, sc=4.0), M), It(HAND_HI('parkR', 'rest', True, 0.95, 0.85, False, 8.0), M)]
        if f >= 108:
            t = f - 108
            items.append(prop(P(PR.sparkle, 40), cam, dent[0] - 30, dent[1] - 30, 1.6 * math.sin(math.pi * min(1, t / 16)) + 0.01,
                              rot=t * 4))
        items += motes(cam, f, 16, seed=22)
        return items, cam, {}


SHOTS = [S01(), S02(), S03(), S04(), S05(), S06(), S07(), S08(), S09(), S10(), S11(), S12(), S13(), S14(), S15(),
         S16(), S17(), S18(), S19(), S20(), S21(), S22()]
