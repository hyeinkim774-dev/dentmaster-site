"""The 20 shots of "Hail Before the Wedding".

Each shot: duration, subtitle chunks (text, frames), transition type, sfx cues
(local frame, name, gain) and `frame(f)` -> (draw items, camera, fx).
World units per location; characters at CS scale.
"""
import math
from functools import lru_cache

import numpy as np

import props as PR
import sets as ST
from engine import *
from ink import rng_for
from rigs import BOSS, PARK, JANG, face_key, S_hand

CS = 0.55
CAR_S = 0.85


# ------------------------------------------------------------------ caches
@lru_cache(maxsize=None)
def P(fn, *args, sc=2.0):
    return fn(*args).render(sc)


@lru_cache(maxsize=None)
def LOC(name, *args):
    layers, bounds = getattr(ST, name)(*args)
    return {k: (cv.render(rs), p) for k, (cv, p, rs) in layers.items()}, bounds


@lru_cache(maxsize=None)
def CU(name, *args):
    cv, bounds = getattr(ST, name)(*args)
    return cv.render(1.0), bounds


@lru_cache(maxsize=None)
def HAND_HI(who, pose, dark, size, chubby, mirror, sc):
    from face import hand
    return hand(who, pose, dark, False, size, chubby, mirror).render(sc)


def q(x, n):
    return round(x * n) / n


# ------------------------------------------------------------------ helpers
def It(sp, M, op=1.0, blur=0.0):
    return (sp, M, op, blur)


def layer_items(loc, cam, names, blur=0.0, extra=None, args=()):
    L, _ = LOC(loc, *args)
    out = []
    for n in names:
        sp, p = L[n]
        M = cam.M(p)
        if extra and n in extra:
            M = M @ extra[n]
        b = blur if not isinstance(blur, dict) else blur.get(n, 0)
        out.append(It(sp, M, 1.0, b))
    return out


def prop(sp, cam, x, y, s=1.0, rot=0.0, op=1.0, blur=0.0, p=1.0, sx=1.0, sy=1.0):
    return It(sp, cam.M(p) @ T(x, y) @ R(rot) @ S(s * sx, s * sy), op, blur)


def rig_items(rig, cam, x, y, pose, s=CS, flip=False, rot=0.0, sx=1.0, sy=1.0, blur=0.0, p=1.0, attach=None):
    """attach: list of (before_part or None, item_fn(mats)) inserted into the draw order."""
    M = cam.M(p) @ root(x, y, s, flip, rot, sx, sy)
    raw = rig.ops(M, pose)
    mats = rig.last
    out = []
    pre = {}
    post = []
    for where, fn in (attach or []):
        if where is None:
            post.append(fn)
        else:
            pre.setdefault(where, []).append(fn)
    for n, sp, m, op in raw:
        for fn in pre.get(n, []):
            out += fn(mats)
        out.append(It(sp, m, op, blur))
    for fn in post:
        out += fn(mats)
    return out


def held(sp, mats, part, cam, s, local=(0, 0), rot=0.0, offset=(0, 0), op=1.0, blur=0.0):
    """Prop held by a hand but kept upright in the world."""
    p = apply(mats[part], local)
    return [It(sp, T(*p) @ R(rot) @ S(cam.Z * s) @ T(-offset[0], -offset[1]), op, blur)]


def world_mats(rig, x, y, pose, s=CS, flip=False, rot=0.0):
    rig.ops(root(x, y, s, flip, rot), pose)
    return rig.last


SHOULDER = {'boss': {'L': (-192, -646), 'R': (192, -646), 'a': 166, 'b': 150},
            'park': {'L': (-74, -292), 'R': (78, -292), 'a': 90, 'b': 88},
            'jang': {'L': (-102, -816), 'R': (102, -816), 'a': 200, 'b': 186}}


def ik(who, side, target, bend=1):
    sh = SHOULDER[who]
    Sx, Sy = sh[side]
    a, b = sh['a'], sh['b']
    dx, dy = target[0] - Sx, target[1] - Sy
    L = math.hypot(dx, dy)
    L = min(max(L, abs(a - b) + 1), a + b - 1)
    th = math.atan2(dy, dx)
    al = math.acos(max(-1, min(1, (a * a + L * L - b * b) / (2 * a * L))))
    p1 = th + bend * al
    ex, ey = Sx + a * math.cos(p1), Sy + a * math.sin(p1)
    p2 = math.atan2(target[1] - ey, target[0] - ex)
    r1 = math.degrees(p1) - 90
    r2 = math.degrees(p2) - math.degrees(p1)
    return {f'arm{side}_up': {'rot': r1}, f'arm{side}_lo': {'rot': r2}}


def merge(*ds):
    out = {}
    for d in ds:
        for k, v in d.items():
            out.setdefault(k, {}).update(v)
    return out


def face(f, keys, seed=0, blink=True, micro=12, talk=None, pupils=(-0.3, 0.0, 0.3)):
    """Face schedule: keys [(frame, name, extras)], micro glances every `micro` frames,
    blinks every ~2 s, optional mouth flaps in talk=(f0, f1)."""
    name, extra = keys[0][1], dict(keys[0][2]) if len(keys[0]) > 2 else {}
    for k in keys:
        if f >= k[0]:
            name, extra = k[1], dict(k[2]) if len(k) > 2 else {}
    kw = dict(extra)
    wide = name in ('shock', 'gape')
    if micro and name not in ('sleep',):
        r = rng_for('micro', seed, f // micro)
        kw.setdefault('px', float(pupils[int(r.integers(len(pupils)))]))
    if talk and talk[0] <= f < talk[1]:
        kw['open'] = [8, 20, 12, 24, 6, 16][(f // 3) % 6]
        kw['kind'] = 'open'
    if blink and not wide and name != 'sleep':
        period = 64 + (seed * 7) % 23
        if (f + seed * 13) % period < 3:
            kw['lid'] = 1.0
    return face_key(name, **kw)


def breathe(f, period=80, amp=0.012, seed=0):
    return 1 + amp * math.sin(2 * math.pi * f / period + seed)


def clampcam(cam, bounds, margin=8):
    x0, y0, x1, y1 = bounds
    hw = W / (2 * cam.Z) + margin
    hh = H / (2 * cam.Z) + margin
    if 2 * hw > x1 - x0 or 2 * hh > y1 - y0:
        cam.Z = max(W / (x1 - x0 - 2 * margin), H / (y1 - y0 - 2 * margin)) * 1.01
        hw, hh = W / (2 * cam.Z) + margin, H / (2 * cam.Z) + margin
    cam.cx = min(max(cam.cx, x0 + hw), x1 - hw)
    cam.cy = min(max(cam.cy, y0 + hh), y1 - hh)
    return cam


def camk(f, keys, fn=ease, drift=(5, 4), seed=0):
    """keys: [(frame, cx, cy, Z)] -> (cx, cy, Z) with a slow handheld drift."""
    cx = track([(k[0], k[1]) for k in keys], f, fn)
    cy = track([(k[0], k[2]) for k in keys], f, fn)
    Z = math.exp(track([(k[0], math.log(k[3])) for k in keys], f, fn))
    cx += wob(f, 150, drift[0], seed) + wob(f, 61, drift[0] * 0.3, seed + 1)
    cy += wob(f, 170, drift[1], seed + 2) + wob(f, 73, drift[1] * 0.3, seed + 3)
    return cx, cy, Z


def shake(f, hits, amp=10, dur=6):
    dx = dy = 0.0
    for h in hits:
        t = f - h
        if 0 <= t < dur:
            k = (1 - t / dur) ** 2
            r = rng_for('shake', h, t)
            dx += r.uniform(-1, 1) * amp * k
            dy += r.uniform(-1, 1) * amp * k
    return dx, dy


def car_items(cam, x, y, s=CAR_S, dents=0, wrot=0.0, night=False, ribbon_t=None, crumple_d=0.0,
              stripes=None, sy=1.0, p=1.0, blur=0.0, between=None):
    M = cam.M(p) @ T(x, y) @ S(s, s * sy)
    out = [It(P(PR.car_back), M, 1, blur)]
    for wx, wy in PR.WHEELS:
        out.append(It(P(PR.wheel), M @ T(wx, wy) @ R(wrot), 1, blur))
    if between:
        out += between(M)
    out.append(It(P(PR.car_body, night), M, 1, blur))
    if dents:
        out.append(It(P(PR.car_dents, int(dents)), M, 1, blur))
    if crumple_d > 0.01:
        out.append(It(P(PR.crumple, q(crumple_d, 20)), M, 1, blur))
    if stripes is not None:
        out.append(It(P(PR.car_stripes, int(stripes)), M, 0.95, blur))
    if ribbon_t is not None:
        out.append(It(P(PR.ribbon, q(ribbon_t % (2 * math.pi), 2)), M, 1, blur))
    return out, M


CAR_TOP = None


def car_top_y(x_local):
    global CAR_TOP
    if CAR_TOP is None:
        o = PR._car_outline()[:18]
        CAR_TOP = (o[:, 0], o[:, 1])
    xs, ys = CAR_TOP
    if x_local < xs.min() or x_local > xs.max():
        return None
    return float(np.interp(x_local, xs, ys))


def hail_items(cam, f, n, x0, x1, ytop, ground, seed=0, size=1.0, speed=70, op=1.0, blur=0.0, landed=None):
    """Falling streaks that hit `ground(x)` and bounce as balls.
    landed: list to collect (frame_offset_hit, x, y) of hits up to f."""
    out = []
    streak = P(PR.hail_streak, 70, 7)
    balls = [P(PR.hail, k, 9) for k in range(3)]
    spl = [P(PR.splash, k) for k in range(2)]
    for i in range(n):
        r = rng_for('hail', seed, i)
        x = r.uniform(x0, x1)
        g = ground(x)
        if g is None:
            continue
        sp = speed * r.uniform(0.8, 1.2)
        fall = max(4, (g - ytop) / sp)
        period = int(fall + 16 + r.integers(0, 20))
        phase = int(r.integers(0, period))
        t = (f + phase) % period
        sc = size * r.uniform(0.7, 1.3)
        if t < fall:
            y = ytop + sp * t
            out.append(It(streak, cam.M() @ T(x, y) @ S(sc * 1.1, sc * 1.3), op * 0.9, blur))
            out.append(It(balls[i % 3], cam.M() @ T(x, y) @ S(sc), op, blur))
        else:
            tb = t - fall
            vb = sp * 0.22
            yy = g - (vb * tb - 0.5 * 2.6 * tb * tb)
            xx = x + (r.uniform(-4, 4)) * tb
            if yy <= g + 2:
                out.append(It(balls[i % 3], cam.M() @ T(xx, yy) @ S(sc) @ R(tb * 30), op, blur))
            if tb < 4:
                out.append(It(spl[i % 2], cam.M() @ T(x, g) @ S(sc * (0.8 + tb * 0.25)), op * (1 - tb / 4), blur))
    return out


# ------------------------------------------------------------------ shot base
class Shot:
    dur = 66
    chunks = []
    trans = 'zoom'
    sfx = []
    name = ''

    def frame(self, f):
        raise NotImplementedError


def ch(*texts, short=()):
    out = []
    for t in texts:
        out.append((t, 18 if t in short else 33))
    return out


# ================================================================== SH01 street wide
class SH01(Shot):
    name = '거리 · 우박'
    dur = 66
    chunks = ch('결혼식 전날,', '우박이')
    sfx = [(0, 'hailbed', 0.5), (8, 'clank', 0.5), (21, 'clank', 0.45), (34, 'clank', 0.5), (47, 'clank', 0.4),
           (40, 'door', 0.4), (63, 'whoosh', 0.6)]
    CAR = (120, 170, 0.9)

    def frame(self, f):
        cx, cy, Z = camk(f, [(0, 0, -600, 0.6), (66, 80, -330, 0.76)])
        cam = clampcam(Cam(cx, cy, Z, ref=(0, -600, 0.6)), LOC('street_hail')[1])
        items = layer_items('street_hail', cam, ['sky', 'back', 'mid'],
                            extra={'sky': T(f * 1.2, 0)})
        # boss steps into the doorway, sees the car
        if f >= 34:
            t = (f - 34)
            bx = -150 + 150 * ease_out(t / 8)
            fc = face(f, [(34, 'normal'), (42, 'shock', {'hat': 20})], seed=1)
            pose = merge({'head': {'var': fc, 'rot': snap([(34, 0), (42, -6)], f)},
                          'body': {'sy': breathe(f)}},
                         {'armL_up': {'rot': snap([(34, 12), (42, 60)], f)}, 'armL_lo': {'rot': snap([(34, -8), (42, -70)], f)},
                          'armR_up': {'rot': snap([(34, -12), (42, -60)], f)}, 'armR_lo': {'rot': snap([(34, 8), (42, 70)], f)},
                          'handL': {'var': snap([(34, 0), (42, 1)], f) > 0.5 and 'open' or 'rest'},
                          'handR': {'var': snap([(34, 0), (42, 1)], f) > 0.5 and 'open' or 'rest'}})
            items += rig_items(BOSS, cam, bx, -60, pose)
        x, y, s = self.CAR
        n = int(min(45, 45 * ease_out(f / 58)) // 3 * 3)
        ci, _ = car_items(cam, x, y, s, dents=n)
        items += ci

        def ground(xw):
            lx = (xw - x) / s
            ty = car_top_y(lx)
            if ty is not None:
                return y + ty * s
            return 260.0 + (xw * 0.05)
        v0, v1 = cam.view_rect()
        items += hail_items(cam, f, 90, v0[0], v1[0], v0[1] - 40, ground, seed=1, size=1.3, speed=80)
        items += layer_items('street_hail', cam, ['front'])
        return items, cam, {}


# ================================================================== SH02 hood close-up
HITS2 = [(4, -300, -500, 62), (12, 250, -300, 70), (19, -80, -120, 80), (27, 420, -650, 56), (34, -450, 60, 92),
         (41, 160, 200, 96), (48, -260, -780, 52), (55, 380, -10, 88), (61, -560, 330, 100)]


class SH02(Shot):
    name = '보닛 · 우박'
    dur = 66
    chunks = ch('새 차를', '두들긴다.')
    sfx = [(0, 'hailbed', 0.55)] + [(h[0], 'clank', 0.75) for h in HITS2] + [(63, 'whoosh', 0.6)]

    def frame(self, f):
        sx, sy = shake(f, [h[0] for h in HITS2], 9, 5)
        cx, cy, Z = camk(f, [(0, -40, -560, 0.74), (66, 20, -420, 0.86)])
        cam = clampcam(Cam(cx + sx, cy + sy, Z), CU('hood_cu', 'storm')[1])
        sp, _ = CU('hood_cu', 'storm')
        items = [It(sp, cam.M(), 1, 0)]
        # background hail falling onto the hood
        v0, v1 = cam.view_rect()
        items += hail_items(cam, f, 40, v0[0], v1[0], v0[1] - 60, lambda xw: 900.0, seed=2, size=2.2, speed=110,
                            op=0.9)
        for k, (hf, x, y, r) in enumerate(HITS2):
            t = f - hf
            if t >= 0:
                sc = 1 + 0.35 * math.exp(-t / 2.5) * math.cos(t * 1.4)
                items.append(It(P(ST.hood_dent, k, r), cam.M() @ T(x, y) @ S(sc), 1, 0))
                if t < 4:
                    items.append(It(P(PR.impact_lines, 50, 140, 9, k), cam.M() @ T(x, y) @ S(1 + t * 0.2), 1 - t / 4))
                if t < 14:
                    bx = x + t * 9 * (1 if k % 2 else -1)
                    by = y - (22 * t - 1.6 * t * t) * 2.2
                    items.append(It(P(PR.hail, k % 3, 9), cam.M() @ T(bx, by) @ S(3.2) @ R(t * 40), 1))
            elif t > -6:
                # the falling ball, fast streak
                yy = y - (-t) * 200
                items.append(It(P(PR.hail_streak, 70, 7), cam.M() @ T(x, yy) @ S(2.6, 3.2), 0.9))
                items.append(It(P(PR.hail, k % 3, 9), cam.M() @ T(x, yy) @ S(3.2), 1))
        g = 0
        for h in HITS2:
            if 0 <= f - h[0] < 2:
                g = 1
        if g:
            items.append(It(P(PR.sparkle, 40), cam.M() @ T(-560, -1000), 0.9))
        return items, cam, {}


# ================================================================== SH03 boss in the doorway
class SH03(Shot):
    name = '마 사장 · 문간'
    dur = 66
    chunks = ch('차 주인', '마 사장.')
    sfx = [(0, 'hailbed', 0.45), (20, 'bonk', 0.9), (21, 'sting', 0.5), (38, 'clink', 0.6), (44, 'huff', 0.5),
           (63, 'whoosh', 0.6)]
    HIT = 20

    def frame(self, f):
        sx, sy = shake(f, [self.HIT], 12, 6)
        cx, cy, Z = camk(f, [(0, -10, -430, 2.5), (66, 10, -450, 2.8)])
        cam = clampcam(Cam(cx + sx, cy + sy, Z), LOC('street_hail')[1])
        items = layer_items('street_hail', cam, ['sky', 'back', 'mid'], blur={'sky': 4, 'back': 4, 'mid': 4})
        H = self.HIT
        fc = face(f, [(0, 'normal', {'lid': 0.6}), (H, 'shock', {'hat': 30}), (H + 4, 'shock', {'hat': 18}),
                      (44, 'angry', {'flare': 1.0}), (54, 'angry', {'open': 26, 'flare': 1.0}),
                      (60, 'angry', {'open': 10, 'flare': 1.0})], seed=3)
        back = snap([(0, 0), (H, -9), (44, 6)], f)
        pose = {'body': {'sy': breathe(f, 60 if f < 44 else 16, 0.012 if f < 44 else 0.025)},
                'head': {'var': fc, 'rot': back + wob(f, 40, 1.5), 'dy': snap([(0, 0), (H, -8), (44, 10)], f)}}
        if f < H:
            pose = merge(pose, ik('boss', 'L', (-60, -470), 1), ik('boss', 'R', (150, -340), -1),
                         {'handL': {'var': 'grip'}, 'handR': {'var': 'rest'}})
        elif f < 44:
            up = snap([(H, 0), (H + 1, 1)], f)
            pose = merge(pose, ik('boss', 'L', (-60 - 215 * up, -470 - 470 * up + wob(f, 8, 14)), -1),
                         ik('boss', 'R', (150 + 125 * up, -340 - 600 * up + wob(f, 8, 14, 1)), 1),
                         {'handL': {'var': 'open'}, 'handR': {'var': 'open'}})
        else:
            shakefist = wob(f, 6, 7)
            pose = merge(pose, {'armR_up': {'rot': snap([(43, -70), (44, -165)], f) + shakefist},
                                'armR_lo': {'rot': snap([(43, 80), (44, -30)], f)},
                                'handR': {'var': 'fist'}},
                         ik('boss', 'L', (-170, -330), 1), {'handL': {'var': 'fist'}})
        att = []
        if f < H:
            att.append(('handL', lambda m: held(P(PR.teacup), m, 'handL', cam, 1.6 * CS, (0, 60), offset=(0, -20))))
        items += rig_items(BOSS, cam, 0, -60, pose, attach=att)
        if f >= H:
            # the cup flies and falls
            t = f - H
            M0 = cam.M() @ root(0, -60, CS)
            hx, hy = apply(M0 @ T(-60, -470), (0, 0))
            inv = np.linalg.inv(cam.M())
            wx, wy = apply(inv, (hx, hy))
            items.append(It(P(PR.teacup), cam.M() @ T(wx - 6 * t, wy - 14 * t + 1.6 * t * t) @ R(-t * 22) @ S(1.6 * CS)))
        # the hailstone that bonks the hat
        if H - 6 <= f < H:
            t = f - (H - 6)
            items.append(It(P(PR.hail, 1, 9), cam.M() @ T(20, -760 + t * 60 - 360) @ S(2.0)))
        elif H <= f < H + 16:
            t = f - H
            items.append(It(P(PR.hail, 1, 9), cam.M() @ T(20 + t * 12, -700 - (16 * t - 1.4 * t * t)) @ S(2.0) @ R(t * 40)))
            if t < 5:
                items.append(It(P(PR.impact_lines, 30, 90, 9, 3), cam.M() @ T(10, -700) @ S(1 + t * 0.15), 1 - t / 5))
        v0, v1 = cam.view_rect()
        items += hail_items(cam, f, 30, v0[0], v1[0], v0[1] - 40, lambda xw: 60.0, seed=3, size=1.0, speed=46,
                            op=0.9)
        return items, cam, {}


# ================================================================== SH04 the photo, then pull back
class SH04(Shot):
    name = '딸의 사진'
    dur = 99
    chunks = ch('내일 아침,', '이 차로', '딸을 태운다.')
    sfx = [(0, 'hailbed', 0.35), (14, 'chime', 0.45), (50, 'whoosh_s', 0.45), (70, 'bonk', 0.4), (84, 'sniff', 0.5),
           (96, 'whoosh', 0.6)]
    PH = (0, -520)
    PS = 1.32

    def frame(self, f):
        # photo held at chest; camera starts tight on it, then pulls back hard
        Mb = root(0, -60, CS)
        pc = apply(Mb, self.PH)
        head = apply(Mb, (0, -900))
        cx, cy, Z = camk(f, [(0, pc[0], pc[1] - 10, 4.6), (46, pc[0] + 6, pc[1] - 20, 5.0),
                             (58, head[0], head[1] + 250, 2.45), (99, head[0], head[1] + 245, 2.62)],
                         fn=ease, drift=(3, 3))
        cam = clampcam(Cam(cx, cy, Z), LOC('street_hail')[1])
        items = layer_items('street_hail', cam, ['sky', 'back', 'mid'], blur={'sky': 5, 'back': 5, 'mid': 5})
        hy = self.PH[1] + 140 * self.PS - 18
        sad = [(0, 'sad', {'py': 0.7, 'px': 0.0}), (70, 'sad', {'py': 0.7, 'hat': 10}), (73, 'sad', {'py': 0.7}),
               (84, 'sad', {'py': 0.4, 'sweat': 1})]
        fc = face(f, sad, seed=4, pupils=(-0.15, 0.0, 0.15))
        pose = merge({'body': {'sy': breathe(f, 70)},
                      'head': {'var': fc, 'rot': 4 + wob(f, 50, 1.5), 'dy': 6 + snap([(0, 0), (70, 8), (74, 0)], f)}},
                     ik('boss', 'L', (-118 * self.PS, hy), 1), ik('boss', 'R', (118 * self.PS, hy), -1),
                     {'handL': {'var': 'pinch'}, 'handR': {'var': 'pinch'}})
        thumb = wob(f, 30, 2)
        att = [('armR_up', lambda m: [It(P(PR.photo, sc=3.0), cam.M() @ Mb @ T(self.PH[0], self.PH[1] + thumb)
                                         @ R(-2 + wob(f, 45, 1.0)) @ S(self.PS))])]
        items += rig_items(BOSS, cam, 0, -60, pose, attach=att)
        if 66 <= f < 80:
            t = f - 70
            if t < 0:
                items.append(It(P(PR.hail, 2, 9), cam.M() @ T(30, -760 + t * 50) @ S(2.0)))
            else:
                items.append(It(P(PR.hail, 2, 9), cam.M() @ T(30 + t * 10, -700 - (12 * t - 1.3 * t * t)) @ S(2.0)))
        v0, v1 = cam.view_rect()
        items += hail_items(cam, f, 26, v0[0], v1[0], v0[1] - 40, lambda xw: 60.0, seed=4,
                            size=1.0 if f > 50 else 0.5, speed=50 if f > 50 else 18, op=0.85)
        return items, cam, {}


# ================================================================== SH05 body shop wide
BS_CANS = [(-1330, -980, PR.BRICK, 1.2), (-1220, -980, PR.OCHRE, 1.0), (-1100, -980, PR.COBALT, 1.3),
           (-960, -980, PR.BRICK_L, 1.1), (-820, -980, PR.CREAM, 1.2), (-700, -980, PR.BRICK, 0.9),
           (-1300, -720, PR.OCHRE, 1.3), (-1150, -720, PR.COBALT_L, 1.2), (-1000, -720, PR.BRICK, 1.4),
           (-840, -720, PR.LILAC, 1.1), (-700, -720, PR.OCHRE, 1.0)]
JANG_POS = (-250, 300)
BOSS_BS = (240, 330)


def bodyshop_dressing(cam, f, blur=0.0):
    out = []
    for i, (x, y, c, s) in enumerate(BS_CANS):
        out.append(prop(P(PR.paint_can, c, 60, 74, True, False, i), cam, x, y, s, p=0.8, blur=blur))
    out.append(prop(P(PR.calendar, 7), cam, -200, -1500, 1.3, rot=-2, p=0.8, blur=blur))
    out.append(prop(P(PR.fan, (f * 37) % 120), cam, 150, -1700, 1.4, p=0.8, blur=blur))
    for k in range(7):
        r = rng_for('mist', k)
        t = (f + r.integers(0, 80)) % 80
        out.append(prop(P(PR.mist, k % 3), cam, r.uniform(600, 1300) - t * 1.5, r.uniform(-1500, -400) - t * 2.4,
                        1.6, op=0.9 * math.sin(math.pi * t / 80), p=0.8, blur=blur))
    return out


def jang_pose(f, shake_on=(10, 60), talk=None, seed=5, paper=False, keys=None):
    fc = face(f, keys or [(0, 'smug', {'lid': 0.55})], seed=seed, talk=talk)
    hs = 0
    if shake_on[0] <= f < shake_on[1]:
        hs = 10 * math.sin(2 * math.pi * (f - shake_on[0]) / 9)
    pose = {'body': {'sy': breathe(f, 75, 0.01)}, 'head': {'var': fc, 'rot': hs}}
    pose = merge(pose, ik('jang', 'R', (150, -560), -1), {'handR': {'var': 'grip'}})
    if paper:
        pose = merge(pose, ik('jang', 'L', (-210, -870), 1), {'handL': {'var': 'pinch'}})
    else:
        pose = merge(pose, ik('jang', 'L', (-120, -520), 1), {'handL': {'var': 'fist'}})
    return pose


PAPER_OFF = (112, 146)


def jang_attach(cam, paper=False):
    att = [('handR', lambda m: held(P(PR.spraygun), m, 'handR', cam, 1.5 * CS, (0, 50), offset=(30, 0)))]
    if paper:
        att.append(('armL_up', lambda m: held(P(PR.estimate, sc=3.0), m, 'handL', cam, 1.2 * CS, (0, 40), rot=-6,
                                              offset=PAPER_OFF)))
    return att


class SH05(Shot):
    name = '판금 공장 · 와이드'
    dur = 66
    chunks = ch('판금 공장장이', '고개를 젓는다.')
    trans = 'zoom'
    sfx = [(0, 'fanhum', 0.35), (12, 'tsk', 0.5), (40, 'tsk', 0.45), (63, 'whoosh', 0.6)]

    def frame(self, f):
        cx, cy, Z = camk(f, [(0, 10, -70, 1.2), (66, -10, -40, 1.32)])
        cam = clampcam(Cam(cx, cy, Z, ref=(10, -70, 1.2)), LOC('bodyshop')[1])
        items = layer_items('bodyshop', cam, ['back'])
        items += bodyshop_dressing(cam, f)
        ci, _ = car_items(cam, 420, 160, CAR_S, dents=45, p=0.95)
        items += ci
        bfc = face(f, [(0, 'worry', {'sweat': 1})], seed=6)
        bpose = merge({'body': {'sy': breathe(f, 50)}, 'head': {'var': bfc, 'rot': wob(f, 30, 2)}},
                      ik('boss', 'L', (-50, -570 + wob(f, 14, 8)), 1), ik('boss', 'R', (50, -570 + wob(f, 14, 8, 1)), -1),
                      {'handL': {'var': 'fist'}, 'handR': {'var': 'fist'}})
        items += rig_items(BOSS, cam, BOSS_BS[0], BOSS_BS[1], bpose, flip=True)
        items += rig_items(JANG, cam, JANG_POS[0], JANG_POS[1], jang_pose(f), attach=jang_attach(cam))
        items += layer_items('bodyshop', cam, ['light'])
        return items, cam, {}


class SH06(Shot):
    name = '장 공장장 · 견적서'
    dur = 66
    chunks = ch('"도색까지', '일주일."')
    trans = 'soft'
    sfx = [(0, 'fanhum', 0.3), (4, 'paper', 0.6), (33, 'whoosh_s', 0.5), (36, 'stamp', 0.8), (63, 'whoosh', 0.6)]

    def frame(self, f):
        Mj = root(JANG_POS[0], JANG_POS[1], CS)
        head = apply(Mj, (0, -868 - 190))
        pose = jang_pose(f, shake_on=(0, 0), talk=(2, 30), seed=7, paper=True,
                         keys=[(0, 'talk'), (30, 'smug', {'lid': 0.5})])
        pose['head']['rot'] = -4 + wob(f, 40, 2)
        mats = world_mats(JANG, JANG_POS[0], JANG_POS[1], pose)
        paper_c = apply(mats['handL'], (0, 40))
        paper_c = (paper_c[0] - PAPER_OFF[0] * 1.2 * CS, paper_c[1] - PAPER_OFF[1] * 1.2 * CS)
        cx, cy, Z = camk(f, [(0, (head[0] + paper_c[0]) / 2 + 10, head[1] + 70, 2.15),
                             (31, (head[0] + paper_c[0]) / 2, head[1] + 60, 2.35),
                             (36, paper_c[0], paper_c[1] + 14, 4.2), (66, paper_c[0] + 4, paper_c[1] + 12, 4.5)],
                         drift=(3, 3))
        cam = clampcam(Cam(cx, cy, Z), LOC('bodyshop')[1])
        items = layer_items('bodyshop', cam, ['back'], blur=5)
        items += bodyshop_dressing(cam, f, blur=5)
        items.append(prop(P(PR.calendar, 7), cam, JANG_POS[0] + 260, -620, 1.0, rot=3, p=0.9, blur=2))
        items += rig_items(JANG, cam, JANG_POS[0], JANG_POS[1], pose, attach=jang_attach(cam, paper=True))
        items += layer_items('bodyshop', cam, ['light'])
        if f >= 36:
            t = f - 36
            items.append(It(P(PR.impact_lines, 120, 220, 12, 6), cam.M() @ T(paper_c[0], paper_c[1]) @ S(0.5 + 0.05 * t),
                            max(0, 1 - t / 8)))
        return items, cam, {}


class SH07(Shot):
    name = '마 사장 · 턱이 떨어진다'
    dur = 99
    chunks = ch('사장의', '턱이', '떨어진다.')
    trans = 'soft'
    sfx = [(0, 'fanhum', 0.25), (33, 'sting', 0.8), (34, 'thud', 0.6), (66, 'boing', 0.8), (67, 'thud', 0.8),
           (96, 'whoosh', 0.7)]

    def frame(self, f):
        Mb = root(BOSS_BS[0], BOSS_BS[1], CS, flip=True)
        head = apply(Mb, (0, -706 - 220))
        sx, sy = shake(f, [33, 66], 14, 7)
        cx, cy, Z = camk(f, [(0, head[0], head[1] + 90, 2.4), (32, head[0], head[1] + 80, 2.6),
                             (34, head[0], head[1] + 95, 2.35), (65, head[0], head[1] + 90, 2.45),
                             (69, head[0], head[1] + 110, 3.1), (99, head[0], head[1] + 110, 3.25)],
                         fn=ease, drift=(3, 3))
        cam = clampcam(Cam(cx + sx, cy + sy, Z), LOC('bodyshop')[1])
        items = layer_items('bodyshop', cam, ['back'], blur=6)
        items += bodyshop_dressing(cam, f, blur=6)
        fc = face(f, [(0, 'worry', {'sweat': 1}), (33, 'shock', {'sweat': 1}), (66, 'gape', {'hat': 70})], seed=8)
        jolt = snap([(0, 0), (33, -10), (66, -16)], f)
        pose = merge({'body': {'sy': breathe(f, 40), 'rot': jolt * 0.3},
                      'head': {'var': fc, 'rot': jolt, 'dy': snap([(0, 0), (33, -10), (66, -18)], f)}})
        if f < 33:
            pose = merge(pose, ik('boss', 'L', (-40, -420), 1), ik('boss', 'R', (40, -420), -1),
                         {'handL': {'var': 'fist'}, 'handR': {'var': 'fist'}})
        else:
            up = snap([(33, 0), (34, 1)], f)
            pose = merge(pose, ik('boss', 'L', (-330, -820), 1), ik('boss', 'R', (330, -820), -1),
                         {'handL': {'var': 'open'}, 'handR': {'var': 'open'}})
        items += rig_items(BOSS, cam, BOSS_BS[0], BOSS_BS[1], pose, flip=True)
        for hf in (33, 66):
            t = f - hf
            if 0 <= t < 7:
                items.append(It(P(PR.impact_lines, 160, 300, 14, hf), cam.M() @ T(head[0], head[1] + 40) @ S(1 + t * 0.08),
                                1 - t / 7))
        items += layer_items('bodyshop', cam, ['light'])
        return items, cam, {}


# ================================================================== SH08 alley at night
class SH08(Shot):
    name = '밤 · 골목 덴트집'
    dur = 99
    chunks = ch('밤,', '골목 끝', '작은 덴트집.')
    trans = 'blur'
    sfx = [(0, 'night', 0.5), (2, 'engine', 0.45), (38, 'brake', 0.55), (52, 'door', 0.45), (60, 'meow', 0.4),
           (66, 'whoosh_s', 0.45), (96, 'whoosh', 0.6)]

    def frame(self, f):
        cx, cy, Z = camk(f, [(0, 0, -760, 0.62), (60, -20, -640, 0.68), (99, 0, -900, 1.02)])
        cam = clampcam(Cam(cx, cy, Z, ref=(0, -760, 0.62)), LOC('alley', False)[1])
        items = layer_items('alley', cam, ['sky', 'back'], args=(False,), extra={'sky': T(f * 0.6, 0)})
        # moth circling the wall lamp
        a = f * 0.5
        items.append(prop(P(PR.moth, int(f / 2) % 2), cam, 60 * math.cos(a), -1400 + 30 * math.sin(a * 1.7), 1.4,
                          p=0.85))
        # car rolls in and stops with a bounce
        x = 60 + 1700 * (1 - ease_out(min(1, f / 40)))
        bounce = snap([(0, 0), (40, 1)], f, over=0.5, tau=5, period=10) - 1 if f >= 40 else 0
        wrot = -(x - 60) / (PR.WR * CAR_S) * 57.3
        ci, _ = car_items(cam, x, 170, CAR_S, dents=45, wrot=wrot, night=True, sy=1 + 0.04 * bounce)
        # boss climbs out on the far side
        if f >= 48:
            bp = merge({'body': {'sy': breathe(f)}, 'head': {'var': face(f, [(48, 'worry')], seed=9),
                                                             'rot': wob(f, 40, 3)}},
                       ik('boss', 'L', (-120, -500), 1), ik('boss', 'R', (230, -700), -1),
                       {'handL': {'var': 'rest'}, 'handR': {'var': 'open'}})
            by = 140 + 300 * (1 - ease_out(min(1, (f - 48) / 10)))
            items += rig_items(BOSS, cam, 380, by, bp)
        items += ci
        items += layer_items('alley', cam, ['sides'], args=(False,))
        items.append(prop(P(ST.laundry, q((f * 0.18) % (2 * math.pi), 2), False), cam, 0, 0, 1.0, p=1.0))
        tail = q((f * 0.15) % (2 * math.pi), 2.5)
        blink = (f % 70) < 3
        items.append(prop(P(PR.cat, tail, blink), cam, 175, -1402, 1.35, p=1.0))
        return items, cam, {}


def sub_band(cam, pad=90):
    """World-space y range covered by the subtitle band (screen y 1370..1530) plus padding."""
    return cam.cy + (1370 - pad - H / 2) / cam.Z, cam.cy + (1530 + pad - H / 2) / cam.Z


def chalk_hand(cam, tip, s=4.2, ang=30, write=0.0):
    """Park's hand pinching chalk, arm entering from the upper right; chalk tip at `tip`."""
    a = math.radians(ang)
    d = np.array([-math.sin(a), math.cos(a)])
    tip = np.array(tip, float)
    pinch = tip - d * 30 * s / 1.0
    wrist = pinch - d * 50 * s
    M = cam.M() @ T(*wrist) @ R(ang + write) @ S(s)
    return [It(P(PR.chalk_stick), cam.M() @ T(*(tip - d * 13 * s)) @ R(ang) @ S(s * 0.75)),
            It(P(PR.sleeve, 700, True, sc=4.0), M),
            It(HAND_HI('parkR', 'pinch', True, 0.95, 0.85, False, 9.0), M)]


# ================================================================== shop interior helpers
SHOP_CAR = (180, 200)
PARK_SHOP = (-620, 320)
BOARD = (-430, 300)
BOSS_SHOP = (760, 170)


def shop_dressing(cam, f, dawn=False, blur=0.0):
    out = []
    sw = wob(f, 90, 3)
    out.append(prop(P(PR.lamp, True), cam, 0, -1500, 1.6, rot=sw, p=0.95, blur=blur))
    out.append(prop(P(PR.clock_face), cam, -100, -1900, 1.2, p=0.85, blur=blur))
    out.append(prop(P(PR.clock_hand, 40, 6), cam, -100, -1900, 1.2, rot=200 + f * 0.5, p=0.85, blur=blur))
    out.append(prop(P(PR.clock_hand, 58, 4), cam, -100, -1900, 1.2, rot=f * 6, p=0.85, blur=blur))
    out.append(prop(P(PR.paint_can, PR.BRICK, 60, 74, True, True, 9), cam, 150, -2050, 1.3, p=0.85, blur=blur))
    out.append(prop(P(PR.cobweb), cam, -300, -2050, 1.2, p=0.85, blur=blur))
    a = f * 0.43
    out.append(prop(P(PR.moth, int(f / 2) % 2), cam, 70 * math.cos(a), -1440 + 40 * math.sin(a * 1.3), 1.5, p=0.95,
                    blur=blur))
    return out


def park_items(cam, x, y, pose, flip=False, s=CS, blur=0.0, attach=None):
    return rig_items(PARK, cam, x, y, pose, s=s, flip=flip, blur=blur, attach=attach)


def park_base(f, keys, seed=10, loupe=0.0, talk=None):
    fc = face(f, keys, seed=seed, talk=talk)
    return {'body': {'sy': breathe(f, 90, 0.015)}, 'head': {'var': fc, 'rot': wob(f, 110, 2)},
            'loupe': {'var': loupe}}


class SH09(Shot):
    name = '박 영감 · 줄무늬 등'
    dur = 99
    chunks = ch('박 영감이', '줄무늬 등을', '비춘다.')
    trans = 'zoom'
    sfx = [(0, 'room', 0.4), (20, 'click', 0.6), (40, 'scrape', 0.5), (66, 'switch', 0.8), (67, 'hum', 0.5),
           (96, 'whoosh', 0.6)]

    def frame(self, f):
        cx, cy, Z = camk(f, [(0, -590, -120, 1.45), (30, -560, -120, 1.52), (40, -470, -130, 1.2),
                             (64, -430, -130, 1.15), (70, -200, -150, 0.97), (99, -180, -160, 1.02)])
        cam = clampcam(Cam(cx, cy, Z), LOC('shop', False)[1])
        items = layer_items('shop', cam, ['back'], args=(False,))
        items += shop_dressing(cam, f)
        on = f >= 66
        bx = BOARD[0] + (-60 + 60 * ease(min(1, max(0, (f - 36) / 26))))
        # boss behind the car
        bfc = face(f, [(0, 'normal', {'lid': 0.55}), (66, 'shock'), (70, 'normal', {'lid': 0.7, 'squint': 0.6})],
                   seed=11)
        bpose = merge({'body': {'sy': breathe(f)}, 'head': {'var': bfc, 'rot': wob(f, 50, 2)}},
                      ik('boss', 'L', (-60, -400), 1),
                      ik('boss', 'R', (120, -900), -1) if f >= 67 else ik('boss', 'R', (60, -400), -1),
                      {'handL': {'var': 'rest'}, 'handR': {'var': 'open' if f >= 67 else 'rest'}})
        items += rig_items(BOSS, cam, BOSS_SHOP[0], BOSS_SHOP[1], bpose)
        ci, _ = car_items(cam, SHOP_CAR[0], SHOP_CAR[1], CAR_S, dents=60, night=True,
                          stripes=60 if on else None)
        items += ci
        items.append(prop(P(PR.light_board, on), cam, bx, BOARD[1], 0.8))
        loupe = 1.0 if f >= 20 else 0.0
        pp = park_base(f, [(0, 'normal'), (20, 'normal', {'lid': 0.55}), (66, 'smug', {'lid': 0.5})], seed=12,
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


# ================================================================== SH10 panel close-up: chalk count
ALL_DENTS = tuple([1.0] * len(ST.PANEL_DENTS))


class SH10(Shot):
    name = '자국 이백 개'
    dur = 66
    chunks = ch('자국이', '이백 개.')
    trans = 'zoom'
    sfx = [(0, 'room', 0.35)] + [(2 + int(i * 2.4), 'chalk', 0.35) for i in range(0, 22, 2)] + \
          [(33, 'whoosh_s', 0.5), (42, 'chalk_long', 0.6), (63, 'whoosh', 0.6)]

    def frame(self, f):
        cx, cy, Z = camk(f, [(0, -40, -500, 0.95), (30, 0, -200, 0.8), (36, 0, -60, 0.64), (66, 10, -40, 0.66)])
        sp, b = P(ST.panel_cu, ALL_DENTS, sc=1.0), (-900, -1700, 900, 1500)
        cam = clampcam(Cam(cx, cy, Z), b)
        items = [It(sp, cam.M(), 1, 0)]
        D = ST.PANEL_DENTS
        order = sorted(range(len(D)), key=lambda i: (D[i][1] // 500, D[i][0]))
        b0, b1 = sub_band(cam, 120)
        hand_pos = None
        for j, i in enumerate(order):
            t0 = 2 + j * 2.4
            px, py, r = D[i]
            if f >= t0:
                t = f - t0
                sc = r / 14 * 1.1 * (1 + 0.3 * math.exp(-t / 2) * math.cos(t))
                items.append(It(P(PR.chalk_ring, 14, i), cam.M() @ T(px, py) @ S(sc), 1))
                cand = (px + r * 0.7, py - r * 0.5)
                if not (b0 - 60 < cand[1] < b1):
                    hand_pos = cand
        if f >= 42:
            t = min(1, (f - 42) / 8)
            items.append(It(P(PR.chalk_text, '200'), cam.M() @ T(-60, -1040) @ S(2.6 * ease_out(t) + 0.01), t))
            hand_pos = (-380 + 640 * t, -980 + 40 * math.sin(t * 9))
        if hand_pos and f < 58:
            hx, hy = hand_pos
            hx += wob(f, 6, 6)
            items += chalk_hand(cam, (hx, hy), 4.2, 30, write=wob(f, 5, 5))
        return items, cam, {}


# ================================================================== SH11 tool roll
class SH11(Shot):
    name = '쇠막대 꺼내기'
    dur = 99
    chunks = ch('영감이', '가느다란', '쇠막대를 꺼낸다.')
    trans = 'soft'
    sfx = [(4, 'leather', 0.6), (36, 'tap', 0.4), (42, 'tap', 0.4), (48, 'tap', 0.4), (54, 'tap', 0.4),
           (66, 'slide', 0.6), (78, 'shing', 0.85), (96, 'whoosh', 0.6)]

    def frame(self, f):
        RS = 1.4
        ox, oy = -60, 160
        cx, cy, Z = camk(f, [(0, 0, 60, 0.82), (33, -120, 40, 1.05), (64, -220, 20, 1.12), (80, -300, -260, 0.95),
                             (99, -300, -300, 0.98)])
        sp, b = CU('bench_cu')
        cam = clampcam(Cam(cx, cy, Z), b)
        items = [It(sp, cam.M(), 1, 0)]
        ot = q(0.15 + 0.85 * ease_out(min(1, max(0, (f - 2) / 26))), 10)
        taken = 1 if f >= 66 else 0
        items.append(It(P(PR.tool_roll, ot, taken, sc=1.5), cam.M() @ T(ox, oy) @ S(RS)))
        big = lambda pose, dark, mirror: HAND_HI('park', pose, dark, 0.95, 0.85, mirror, 6.0)
        # right hand drags the roll open
        rx = ox + (-280 + 560 * ot) * RS + 20
        slv = lambda dark: P(PR.sleeve, 700, dark, sc=4.0)
        if f < 33:
            Mh = cam.M() @ T(rx + 40, oy - 40) @ R(-90) @ S(3.6)
            items += [It(slv(True), Mh), It(big('grip', True, False), Mh)]
        elif f < 66:
            k = int((f - 33) / 6)
            tx = ox + (-250 + 66 * min(k, 7)) * RS + 10
            tap = 10 * abs(math.sin((f - 33) * math.pi / 6))
            Mh = cam.M() @ T(tx + 40, oy - 360 - tap) @ R(10) @ S(3.6)
            items += [It(slv(False), Mh), It(big('point', False, True), Mh)]
        else:
            t = f - 66
            lift = 700 * ease_in(min(1, t / 14)) if t < 14 else 700 + 30 * (t - 14)
            rxr = ox + (-250 + 8) * RS
            ry = oy + (-190 * RS) - lift
            items.append(It(P(PR.rod, 420, True, sc=2.5), cam.M() @ T(rxr, ry) @ R(90) @ S(RS * 1.05)))
            Mh = cam.M() @ T(rxr + 10, ry - 70) @ R(-90 - 10) @ S(3.6)
            items += [It(slv(False), Mh), It(big('grip', False, True), Mh)]
            if t >= 10:
                tt = t - 10
                items.append(It(P(PR.sparkle, 40), cam.M() @ T(rxr, ry + 420 * RS * 1.05 + 20) @ S(1.6 + 0.4 * math.sin(tt)),
                                max(0, 1 - tt / 14)))
        return items, cam, {}


# ================================================================== SH12 boss sneers / park deadpan
class SH12(Shot):
    name = '코웃음'
    dur = 99
    chunks = ch('사장이', '코웃음 친다.', '"그 꼬챙이로?"')
    trans = 'soft'
    sfx = [(0, 'room', 0.35), (6, 'snort', 0.6), (22, 'chuckle', 0.5), (40, 'chuckle', 0.5), (64, 'whoosh_s', 0.6),
           (84, 'glint', 0.5), (96, 'whoosh', 0.6)]

    def frame(self, f):
        Mb = root(BOSS_SHOP[0], BOSS_SHOP[1], CS)
        bh = apply(Mb, (0, -706 - 200))
        Mp = root(PARK_SHOP[0], PARK_SHOP[1], CS)
        ph = apply(Mp, (8, -318 - 150))
        cx, cy, Z = camk(f, [(0, bh[0], bh[1] + 150, 1.85), (62, bh[0] - 10, bh[1] + 140, 2.05),
                             (68, ph[0], ph[1] + 70, 3.0), (99, ph[0], ph[1] + 66, 3.15)], drift=(3, 3))
        cam = clampcam(Cam(cx, cy, Z), LOC('shop', False)[1])
        items = layer_items('shop', cam, ['back'], args=(False,), blur=5)
        items += shop_dressing(cam, f, blur=5)
        # boss: chin up, tilt, silent chuckle, belly bounce
        chuck = (f // 5) % 2
        nm = 'laugh' if (chuck and 8 <= f < 60) else 'smug'
        fc = face(f, [(0, nm), (66, 'talk')], seed=13, talk=(66, 92), micro=10)
        tilt = 6 if (f // 12) % 2 else -3
        bb = 0.02 * abs(math.sin(f * math.pi / 5)) if 8 <= f < 60 else 0
        bpose = merge({'body': {'sy': 1 - bb + 0.01, 'sx': 1 + bb * 0.5},
                       'head': {'var': fc, 'rot': snap([(0, 0), (6, -8 + tilt), (18, -6 - tilt), (30, -8 + tilt),
                                                        (42, -6 - tilt), (54, -8)], f), 'dy': -8 - 6 * bb / 0.02}})
        if f < 33:
            bpose = merge(bpose, ik('boss', 'L', (-150, -360), 1), ik('boss', 'R', (150, -360), -1),
                          {'handL': {'var': 'rest'}, 'handR': {'var': 'rest'}})
        else:
            bpose = merge(bpose, ik('boss', 'L', (-340, -770 + wob(f, 10, 12)), 1), ik('boss', 'R', (150, -360), -1),
                          {'handL': {'var': 'point'}, 'handR': {'var': 'rest'}})
        items += rig_items(BOSS, cam, BOSS_SHOP[0], BOSS_SHOP[1], bpose)
        ci, _ = car_items(cam, SHOP_CAR[0], SHOP_CAR[1], CAR_S, dents=60, night=True, stripes=60)
        items += ci
        items.append(prop(P(PR.light_board, True), cam, BOARD[0], BOARD[1], 0.8))
        # park holds the rod upright, deadpan
        pp = park_base(f, [(0, 'normal', {'lid': 0.62}), (80, 'normal', {'lid': 0.62, 'brow': 6})], seed=14,
                       loupe=1.0)
        pp = merge(pp, ik('park', 'R', (60, -260), -1), {'handR': {'var': 'grip'}},
                   ik('park', 'L', (-40, -100), 1), {'handL': {'var': 'rest'}})
        att = [('handR', lambda m: held(P(PR.rod, 420, True, sc=2.5), m, 'handR', cam, 0.6, (0, 40), rot=-90,
                                        offset=(-60, 0)))]
        items += park_items(cam, PARK_SHOP[0], PARK_SHOP[1], pp, attach=att)
        if f >= 84:
            t = f - 84
            mm = world_mats(PARK, PARK_SHOP[0], PARK_SHOP[1], pp)
            rt = apply(mm['handR'], (0, 40))
            rt = (rt[0], rt[1] - 0.6 * 480)
            items.append(It(P(PR.sparkle, 30), cam.M() @ T(rt[0], rt[1]) @ S(1.4), max(0, 1 - t / 10)))
        items += layer_items('shop', cam, ['light'], args=(False,))
        return items, cam, {}


# ================================================================== SH13 rod into the door
CRATE_H = 130 * 0.9
ROD_S = 0.62
ROD_ANG = 68
STACK = (1.23, 1.12)
PARK_ROD_X = 37


def crate_stack(cam, x, floor, blur=0.0):
    h0 = 130 * STACK[0]
    return [prop(P(PR.crate), cam, x - 8, floor, STACK[0], blur=blur),
            prop(P(PR.crate), cam, x + 6, floor - h0, STACK[1], rot=-1.5, blur=blur)], floor - h0 - 130 * STACK[1]


def door_rod(cam, e, Mc, night, dents, stripes, pp, lean, after_lower=()):
    """Rod slid into the door slot with `e` world units of shaft showing; Park on two crates holds its handle."""
    u = np.array([math.cos(math.radians(ROD_ANG)), math.sin(math.radians(ROD_ANG))])
    slot = np.array([SHOP_CAR[0] - 150 * CAR_S + 120, SHOP_CAR[1] - 330 * CAR_S])
    origin = slot - u * e
    grip = origin - u * 58 * ROD_S
    items = [It(P(PR.rod, 420, True, sc=2.5), cam.M() @ T(*origin) @ R(ROD_ANG) @ S(ROD_S))]
    items.append(It(P(PR.car_lower, night), Mc, 1, 0))
    if dents:
        items.append(It(P(PR.car_dents, dents), Mc, 1, 0))
    if stripes is not None:
        items.append(It(P(PR.car_stripes, stripes), Mc, 0.95, 0))
    items += list(after_lower)
    ci, top = crate_stack(cam, PARK_ROD_X, SHOP_CAR[1] + 130)
    items += ci
    Mp = root(PARK_ROD_X, top, CS, rot=6 * lean)
    g = np.linalg.inv(Mp) @ np.array([grip[0], grip[1], 1.0])
    sh = np.array(SHOULDER['park']['R'], float)
    d = g[:2] - sh
    d /= np.linalg.norm(d)
    tgt = g[:2] - d * 34
    pp = merge(pp, ik('park', 'R', (tgt[0], tgt[1]), -1), {'handR': {'var': 'grip'}},
               ik('park', 'L', (-74, -178), 1), {'handL': {'var': 'rest'}}, {'body': {'var': 'reach'}})
    items += rig_items(PARK, cam, PARK_ROD_X, top, pp, rot=6 * lean)
    return items, grip


class SH13(Shot):
    name = '막대를 넣는다'
    dur = 99
    chunks = ch('영감은', '차 속으로', '막대를 넣는다.')
    trans = 'soft'
    sfx = [(0, 'room', 0.35), (10, 'creak', 0.4), (40, 'slide', 0.6), (66, 'whoosh_s', 0.5), (70, 'scrape', 0.5),
           (96, 'whoosh', 0.6)]
    PX = 60

    def frame(self, f):
        sx_ = SHOP_CAR[0] + (-150) * CAR_S
        slot_y = SHOP_CAR[1] - 330 * CAR_S
        cx, cy, Z = camk(f, [(0, 200, -60, 1.2), (60, 170, -110, 1.35), (68, 125, -135, 2.25), (99, 130, -135, 2.4)])
        cam = clampcam(Cam(cx, cy, Z), LOC('shop', False)[1])
        items = layer_items('shop', cam, ['back'], args=(False,), blur=2)
        items += shop_dressing(cam, f, blur=2)
        bfc = face(f, [(0, 'smug'), (50, 'normal', {'py': 0.5})], seed=15)
        bpose = merge({'body': {'sy': breathe(f)}, 'head': {'var': bfc}},
                      ik('boss', 'L', (-150, -360), 1), ik('boss', 'R', (150, -360), -1))
        items += rig_items(BOSS, cam, BOSS_SHOP[0], BOSS_SHOP[1], bpose, blur=1.5)
        e = 100 - 55 * ease(min(1, max(0, (f - 30) / 50))) + (3 * math.sin(f * 0.9) if f >= 80 else 0)
        ci, Mc = car_items(cam, SHOP_CAR[0], SHOP_CAR[1], CAR_S, dents=60, night=True, stripes=60)
        items += ci
        lean = snap([(0, 0), (30, 1)], f)
        pp = park_base(f, [(0, 'normal', {'lid': 0.55}), (30, 'angry', {'open': 0, 'kind': 'closed', 'lid': 0.6})],
                       seed=16, loupe=1.0)
        ri, _ = door_rod(cam, e, Mc, True, 60, 60, pp, lean)
        items += ri
        items += layer_items('shop', cam, ['light'], args=(False,))
        return items, cam, {}


# ================================================================== SH14 dents pop
POPS = [(10, 0), (22, 1), (34, 2), (46, 3), (56, 4), (66, 5), (84, 6), (102, 7)]


def panel_state(f, pops):
    st = list(ALL_DENTS)
    order = sorted(range(len(ST.PANEL_DENTS)), key=lambda i: abs(ST.PANEL_DENTS[i][0]) + abs(ST.PANEL_DENTS[i][1] + 100))
    for pf, k in pops:
        i = order[k]
        t = f - pf
        if t >= 0:
            st[i] = [0.55, -0.15, 0.05, 0.0][min(t, 3)]
    return tuple(round(s, 2) for s in st), order


class SH14(Shot):
    name = '톡 톡 톡'
    dur = 120
    chunks = ch('하나씩', '밀어 올린다.', '톡.', '톡.', '톡.', short=('톡.',))
    trans = 'zoom'
    sfx = [(0, 'room', 0.3)] + [(pf, 'tok', 0.9 if pf >= 66 else 0.65) for pf, _ in POPS] + \
          [(pf, 'glint', 0.35) for pf, _ in POPS[5:]] + [(117, 'whoosh', 0.6)]

    def frame(self, f):
        st, order = panel_state(f, POPS)
        punch = 0
        for pf, _ in POPS:
            t = f - pf
            if 0 <= t < 10:
                punch += (0.14 if pf >= 66 else 0.05) * math.exp(-t / 3)
        cx, cy, Z = camk(f, [(0, -60, -120, 0.82), (66, 0, -80, 0.9), (120, 20, -60, 1.0)])
        cam = clampcam(Cam(cx, cy, Z * (1 + punch)), (-900, -1700, 900, 1500))
        items = [It(P(ST.panel_cu, st, sc=1.0), cam.M(), 1, 0)]
        D = ST.PANEL_DENTS
        popped = {order[k]: pf for pf, k in POPS if f >= pf}
        for i, (px, py, r) in enumerate(D):
            op = 1.0
            if i in popped:
                op = max(0, 1 - (f - popped[i]) / 4)
            if op > 0:
                items.append(It(P(PR.chalk_ring, 14, i), cam.M() @ T(px, py) @ S(r / 14 * 1.1), op))
        for pf, k in POPS:
            t = f - pf
            px, py, r = D[order[k]]
            if -4 <= t < 0:
                # rod tip bulge pushing from behind
                items.append(It(P(PR.sparkle, 20), cam.M() @ T(px, py) @ S(1 + (t + 4) * 0.2), 0.35))
            if 0 <= t < 12:
                big = 2.6 if pf >= 66 else 1.6
                items.append(It(P(PR.sparkle, 40), cam.M() @ T(px + 20, py - 30) @ S(big * (1 + 0.15 * math.sin(t))) @ R(t * 6),
                                max(0, 1 - t / 12)))
        return items, cam, {}


# ================================================================== SH15 shelf: paint can, cobweb, clock
class SH15(Shot):
    name = '먼지 쌓인 페인트'
    dur = 66
    chunks = ch('페인트는', '건드리지 않는다.')
    trans = 'soft'
    sfx = [(0, 'ticks', 0.5), (40, 'boing', 0.45), (63, 'whoosh', 0.6)]

    def frame(self, f):
        cx, cy, Z = camk(f, [(0, -270, -490, 1.75), (36, -260, -505, 1.85), (66, -240, -530, 1.95)], drift=(3, 3))
        sp, b = CU('shelf_cu', False)
        cam = clampcam(Cam(cx, cy, Z), b)
        items = [It(sp, cam.M(), 1, 0)]
        items.append(prop(P(PR.clock_face, sc=3.0), cam, -430, -880, 1.3))
        items.append(prop(P(PR.clock_hand, 40, 6), cam, -430, -880, 1.3, rot=f * 6))
        items.append(prop(P(PR.clock_hand, 58, 4), cam, -430, -880, 1.3, rot=f * 60))
        items.append(prop(P(PR.paint_can, PR.BRICK, 60, 74, True, True, 9, sc=3.0), cam, -300, -300, 3.0))
        items.append(prop(P(PR.cobweb, sc=3.0), cam, -470, -470, 2.2, rot=-8))
        # spider drops on its thread toward the lid
        drop = 60 if f < 38 else 60 + 330 * ease_out(min(1, (f - 38) / 8)) + 20 * math.sin((f - 38) * 0.5) * math.exp(-(f - 38) / 12)
        items.append(prop(P(PR.thread, 100), cam, -170, -1080, 1.0, sy=drop / 100))
        items.append(prop(P(PR.spider, (f // 4) % 2, sc=3.0), cam, -170, -1080 + drop, 2.6, rot=wob(f, 20, 8)))
        return items, cam, {}


# ================================================================== SH16 dawn: last dent
class SH16(Shot):
    name = '새벽 · 마지막 자국'
    dur = 99
    chunks = ch('새벽,', '마지막 자국이', '펴진다.')
    trans = 'blur'
    sfx = [(0, 'dawn', 0.45), (4, 'snore', 0.5), (40, 'snore', 0.45), (66, 'tok', 0.9), (67, 'bell', 0.7),
           (96, 'whoosh', 0.6)]

    def frame(self, f):
        sx_ = SHOP_CAR[0] + (-150) * CAR_S
        slot_y = SHOP_CAR[1] - 330 * CAR_S
        cx, cy, Z = camk(f, [(0, 340, -200, 0.86), (30, 330, -200, 0.9), (40, 140, -140, 1.45), (64, 150, -140, 1.55),
                             (68, 150, -150, 1.9), (99, 150, -150, 2.0)])
        cam = clampcam(Cam(cx, cy, Z), LOC('shop', True)[1])
        items = layer_items('shop', cam, ['back'], args=(True,))
        items += shop_dressing(cam, f, dawn=True)
        # boss asleep on his feet against the wall
        snore = 10 + 8 * math.sin(f * 2 * math.pi / 40)
        bfc = face(f, [(0, 'sleep', {'open': q(snore, 0.25)})], seed=17, micro=0, blink=False)
        bpose = merge({'body': {'sy': breathe(f, 40, 0.02)}, 'head': {'var': bfc, 'rot': 16, 'dy': 10}},
                      ik('boss', 'L', (-120, -320), 1), ik('boss', 'R', (120, -320), -1))
        items += rig_items(BOSS, cam, 980, 160, bpose, rot=-7)
        zt = (f % 40) / 40
        items.append(prop(P(PR.zzz), cam, 980 + 40 + zt * 60, -330 - zt * 140, 1.3, op=math.sin(math.pi * zt)))
        dents = 0
        LD = (-60, -250)
        e = 52 + (7 * math.sin(f * 0.6) if f < 66 else -8 * math.exp(-(f - 66) / 5))
        ci, Mc = car_items(cam, SHOP_CAR[0], SHOP_CAR[1], CAR_S, dents=dents, night=False)
        items += ci
        pp = park_base(f, [(0, 'normal', {'lid': 0.6, 'brow': 8}), (66, 'joy'), (80, 'joy', {'lid': 0.85})],
                       seed=18, loupe=1.0)
        bump = []
        if f < 66:
            bump.append(It(P(PR.one_dent, LD[0], LD[1], 13), Mc, 1, 0))
        if 58 <= f < 66:
            bump.append(It(P(PR.sparkle, 20), Mc @ T(*LD) @ S(1 + (f - 58) * 0.12), 0.35))
        ri, _ = door_rod(cam, e, Mc, False, dents, None, pp, 1.0, after_lower=bump)
        items += ri
        if f >= 66:
            t = f - 66
            w = apply(Mc, LD)
            inv = np.linalg.inv(cam.M())
            wx, wy = apply(inv, w)
            items.append(It(P(PR.sparkle, 40), cam.M() @ T(wx, wy) @ S(2.4 * (1 + 0.2 * math.sin(t * 0.8))) @ R(t * 4),
                            max(0, 1 - t / 24)))
        items += layer_items('shop', cam, ['light'], args=(True,))
        fx = {'flash': 0.18 * max(0, 1 - (f - 66) / 5) if f >= 66 else 0}
        return items, cam, fx


# ================================================================== morning alley
MCAR = (60, 170)
BOSS_HUG = (-380, 40)
PARK_DAY = (430, 330)


def alley_day_back(cam, f, blur=0.0, pigeons_fly=None):
    items = layer_items('alley', cam, ['sky', 'back'], args=(True,), extra={'sky': T(f * 0.5, 0)}, blur=blur)
    return items


def alley_day_front(cam, f, blur=0.0, pigeons_fly=None):
    items = layer_items('alley', cam, ['sides'], args=(True,), blur=blur)
    items.append(prop(P(ST.laundry, q((f * 0.16) % (2 * math.pi), 2), True), cam, 0, 0, 1.0, blur=blur))
    for k, (x, y) in enumerate(((-620, -1880), (-470, -1840), (380, -1850), (560, -1880))):
        r = rng_for('pig', k)
        if pigeons_fly is not None and f >= pigeons_fly + k * 2:
            t = f - pigeons_fly - k * 2
            items.append(prop(P(PR.pigeon, int(t / 2) % 2, k), cam, x - 18 * t, y - 26 * t + 0.3 * t * t, 1.4,
                              blur=blur))
        else:
            fl = 1 if ((f + k * 17) % 60) < 4 else 0
            bob = 3 * abs(math.sin((f + k * 9) * 0.3)) if (f + k * 31) % 50 < 10 else 0
            items.append(prop(P(PR.pigeon, fl, k), cam, x, y - 10 - bob, 1.4, blur=blur))
    return items


def boss_hug_pose(f, keys, hug_from, seed=19, sink=0.0):
    fc = face(f, keys, seed=seed)
    h = snap([(0, 0), (hug_from, 1)], f, over=0.18) if f >= hug_from else 0
    pose = {'body': {'sy': breathe(f, 40, 0.02) * (1 - 0.05 * h), 'sx': 1 + 0.04 * h},
            'head': {'var': fc, 'rot': -10 * h + wob(f, 30, 2)}}
    if f < hug_from:
        pose = merge(pose, ik('boss', 'L', (-360, -980), 1), ik('boss', 'R', (360, -980), -1),
                     {'handL': {'var': 'open'}, 'handR': {'var': 'open'}})
    else:
        pose = merge(pose, ik('boss', 'L', (-420, -380), 1), ik('boss', 'R', (300, -420), -1),
                     {'handL': {'var': 'open'}, 'handR': {'var': 'open'}})
    return pose, h


class SH17(Shot):
    name = '아침 · 끌어안기'
    dur = 99
    chunks = ch('사장이', '감격해', '차를 끌어안는다.')
    trans = 'zoom'
    sfx = [(0, 'morning', 0.5), (4, 'bell', 0.5), (8, 'yay', 0.5), (40, 'sparkle', 0.5), (66, 'whoomp', 0.7),
           (96, 'whoosh', 0.6)]

    def frame(self, f):
        cx, cy, Z = camk(f, [(0, -20, -420, 0.92), (60, -120, -360, 1.12), (68, -240, -330, 1.25), (99, -250, -330, 1.3)])
        cam = clampcam(Cam(cx, cy, Z, ref=(-20, -420, 0.92)), LOC('alley', True)[1])
        items = alley_day_back(cam, f)
        jump = abs(math.sin(f * math.pi / 10)) * 40 if f < 33 else 0
        keys = [(0, 'joy'), (33, 'joy', {'lid': 0.8, 'sweat': 0}), (66, 'joy', {'lid': 1.0})]
        pose, h = boss_hug_pose(f, keys, 66)
        if 33 <= f < 66:
            pose = merge(pose, ik('boss', 'L', (-60, -520), 1), ik('boss', 'R', (60, -520), -1),
                         {'handL': {'var': 'fist'}, 'handR': {'var': 'fist'}})
            pose['head']['rot'] = 8 + wob(f, 16, 4)
        items += rig_items(BOSS, cam, BOSS_HUG[0], BOSS_HUG[1] - jump + 20 * h, pose, rot=10 * h)
        ci, Mc = car_items(cam, MCAR[0], MCAR[1], CAR_S, ribbon_t=f * 0.25, sy=1 - 0.015 * h)
        items += ci
        if 33 <= f < 66:
            for k in range(5):
                r = rng_for('spk', k)
                t = (f - 33 + k * 5) % 16
                items.append(prop(P(PR.sparkle, 30), cam, BOSS_HUG[0] + r.uniform(-260, 260),
                                  -520 + r.uniform(-200, 120) - t * 4, 1.0, op=math.sin(math.pi * t / 16)))
            for s in (-1, 1):
                t = (f - 33) % 14
                hd = apply(root(BOSS_HUG[0], BOSS_HUG[1], CS), (s * 46, -706 - 180))
                items.append(prop(P(PR.tear), cam, hd[0] + s * 4 * t, hd[1] + t * 7, 1.3, op=1 - t / 14))
        pp = park_base(f, [(0, 'smug', {'lid': 0.55}), (66, 'joy', {'lid': 0.8})], seed=20, loupe=0.0)
        pp = merge(pp, ik('park', 'R', (60, -110), -1), ik('park', 'L', (-60, -110), 1),
                   {'handR': {'var': 'rest'}, 'handL': {'var': 'rest'}})
        items += park_items(cam, PARK_DAY[0], PARK_DAY[1], pp, flip=True)
        items += alley_day_front(cam, f)
        return items, cam, {}


class SH18(Shot):
    name = '보닛이 쑥'
    dur = 99
    chunks = ch('보닛이', '쑥', '들어간다.')
    trans = 'soft'
    sfx = [(0, 'morning', 0.4), (10, 'squeak', 0.4), (33, 'crunch', 1.0), (34, 'thud', 0.8), (36, 'sting', 0.5),
           (66, 'whoosh_s', 0.45), (75, 'creak', 0.5), (96, 'whoosh', 0.6)]
    HIT = 33

    def frame(self, f):
        H = self.HIT
        sx, sy = shake(f, [H], 18, 8)
        hood = apply(root(MCAR[0], MCAR[1], CAR_S), (-470, -330))
        cx, cy, Z = camk(f, [(0, hood[0] + 40, hood[1] - 120, 2.0), (32, hood[0] + 30, hood[1] - 110, 2.15),
                             (36, hood[0] + 20, hood[1] - 90, 2.5), (64, hood[0] + 20, hood[1] - 100, 2.6),
                             (74, hood[0] + 120, hood[1] - 220, 1.45), (99, hood[0] + 120, hood[1] - 230, 1.5)],
                         drift=(3, 3))
        cam = clampcam(Cam(cx + sx, cy + sy, Z), LOC('alley', True)[1])
        items = alley_day_back(cam, f, blur=4)
        cr = 0 if f < H else 1.0 + 0.3 * math.exp(-(f - H) / 3) * math.cos((f - H) * 1.2)
        rub = wob(f, 14, 2) if f < H else 0
        keys = [(0, 'joy', {'lid': 1.0}), (H, 'shock', {'hat': 24}), (H + 5, 'shock'), (70, 'worry', {'sweat': 1})]
        pose, _ = boss_hug_pose(f, keys, -1)
        lift = 0 if f < 70 else ease(min(1, (f - 70) / 14))
        sink = (22 if f >= H else 0) * (1 - lift)
        rot = 10 * (1 - lift * 0.8) + rub
        if f >= 70:
            pose = merge(pose, ik('boss', 'L', (-120, -760), 1), ik('boss', 'R', (120, -760), -1),
                         {'handL': {'var': 'open'}, 'handR': {'var': 'open'}})
        items += rig_items(BOSS, cam, BOSS_HUG[0], BOSS_HUG[1] + 20 + sink - 60 * lift, pose, rot=rot)
        sq = 1 - (0.03 * math.exp(-(f - H) / 4) if f >= H else 0)
        ci, Mc = car_items(cam, MCAR[0], MCAR[1], CAR_S, ribbon_t=f * 0.25, crumple_d=cr, sy=sq)
        items += ci
        if H <= f < H + 8:
            t = f - H
            items.append(It(P(PR.impact_lines, 160, 320, 14, 18), cam.M() @ T(hood[0], hood[1] + 20) @ S(1 + t * 0.06),
                            1 - t / 8))
        items += alley_day_front(cam, f, blur=4)
        return items, cam, {}


class SH19(Shot):
    name = '영감 · 어이없음'
    dur = 66
    chunks = ch('영감은', '말을 잃는다.')
    trans = 'soft'
    sfx = [(0, 'morning', 0.35), (10, 'boing', 0.28), (30, 'sigh', 0.65), (46, 'tsk', 0.6), (53, 'tsk', 0.45)]

    def frame(self, f):
        Mp = root(PARK_DAY[0], PARK_DAY[1], CS, flip=True)
        ph = apply(Mp, (8, -318 - 150))
        cx, cy, Z = camk(f, [(0, ph[0] - 4, ph[1] + 46, 4.5), (9, ph[0] - 4, ph[1] + 44, 4.7),
                             (12, ph[0] - 4, ph[1] + 38, 5.4), (66, ph[0] - 4, ph[1] + 34, 5.9)], drift=(1.2, 1.2))
        cam = clampcam(Cam(cx, cy, Z), LOC('alley', True)[1])
        items = alley_day_back(cam, f, blur=6)
        # boss behind, sheepish, out of focus, rubbing the dent
        bfc = face(f, [(0, 'sad', {'sweat': 1})], seed=21)
        bpose = merge({'body': {'sy': breathe(f, 50)}, 'head': {'var': bfc, 'rot': 6 + wob(f, 22, 3)}},
                      ik('boss', 'L', (-40, -420 + wob(f, 9, 10)), 1), ik('boss', 'R', (40, -420), -1),
                      {'handL': {'var': 'open'}, 'handR': {'var': 'fist'}})
        items += rig_items(BOSS, cam, PARK_DAY[0] - 470, PARK_DAY[1] - 120, bpose, blur=5)
        # dumbfounded: blank stare -> brows shoot up -> lids sag -> long sigh -> deadpan head shake
        keys = [(0, 'normal', {'lid': 0.5, 'brow': -4, 'px': 0.0}),
                (10, 'normal', {'lid': 0.15, 'psize': 0.42, 'brow': -20, 'px': 0.0, 'kind': 'frown', 'smile': 3}),
                (22, 'normal', {'lid': 0.68, 'psize': 0.6, 'brow': -13, 'px': 0.0, 'kind': 'frown', 'smile': 4}),
                (30, 'normal', {'lid': 0.86, 'brow': -6, 'px': 0.0, 'flare': 1.0, 'kind': 'closed', 'smile': -3}),
                (44, 'normal', {'lid': 0.66, 'psize': 0.6, 'brow': -15, 'px': 0.0, 'kind': 'frown', 'smile': 5})]
        pp = park_base(f, keys, seed=22, loupe=0.0)
        pp['head']['var'] = face(f, keys, seed=22, micro=0)
        sigh = snap([(0, 0), (30, 1), (42, 0)], f)
        pp['body']['sy'] = breathe(f, 90, 0.012) + 0.035 * sigh
        shakeh = 5 * math.sin((f - 44) * 2 * math.pi / 12) * math.exp(-(f - 44) / 14) if f >= 44 else 0
        pp['head']['rot'] = snap([(0, 0), (10, -4), (30, 3), (44, 0)], f) + shakeh
        pp['head']['dy'] = snap([(0, 0), (10, -6), (30, 4), (44, 0)], f)
        pp = merge(pp, ik('park', 'R', (60, -110), -1), ik('park', 'L', (-60, -110), 1),
                   {'handR': {'var': 'rest'}, 'handL': {'var': 'rest'}})
        items += park_items(cam, PARK_DAY[0], PARK_DAY[1], pp, flip=True)
        items += alley_day_front(cam, f, blur=6)
        return items, cam, {}


class SH20(Shot):
    name = '하룻밤, 1초'
    dur = 177
    chunks = ch('펴는 데', '하룻밤.', '찌그러지는 데', '1초.')
    trans = 'none'
    sfx = [(0, 'morning', 0.5), (12, 'tok', 0.6), (30, 'tok', 0.55), (44, 'flutter', 0.6), (99, 'thud', 0.4),
           (140, 'tok', 0.8), (141, 'bell', 0.8)]

    def frame(self, f):
        cx, cy, Z = camk(f, [(0, -420, -220, 1.65), (16, -400, -240, 1.6), (64, -40, -390, 0.88), (177, -30, -400, 0.92)])
        cam = clampcam(Cam(cx, cy, Z, ref=(-420, -220, 1.65)), LOC('alley', True)[1])
        items = alley_day_back(cam, f)
        # boss stands aside, sheepish
        bfc = face(f, [(0, 'sad', {'sweat': 1}), (110, 'sad')], seed=23)
        slump = min(1, f / 120)
        bpose = merge({'body': {'sy': breathe(f, 70) - 0.02 * slump},
                       'head': {'var': bfc, 'rot': 6 + 4 * slump, 'dy': 6 * slump}},
                      ik('boss', 'L', (-40, -400 + 20 * slump), 1), ik('boss', 'R', (40, -400 + 20 * slump), -1),
                      {'handL': {'var': 'fist'}, 'handR': {'var': 'fist'}})
        items += rig_items(BOSS, cam, 370, 120, bpose, flip=True)
        ci, Mc = car_items(cam, MCAR[0], MCAR[1], CAR_S, ribbon_t=f * 0.25,
                           crumple_d=1.0 if f < 140 else max(0, 1 - (f - 140) / 3))
        items += ci
        # park on his crate at the nose, rod under the hood
        cxr = MCAR[0] - 560 * CAR_S
        items.append(prop(P(PR.crate), cam, cxr - 60, MCAR[1] + 140, 0.9))
        tap = abs(math.sin(f * math.pi / 18)) * 10
        pp = park_base(f, [(0, 'normal', {'lid': 0.62, 'brow': 6}), (140, 'joy')], seed=24, loupe=1.0)
        pp = merge(pp, ik('park', 'R', (-150, -240 + tap), -1), ik('park', 'L', (-110, -220 + tap), 1),
                   {'handR': {'var': 'grip'}, 'handL': {'var': 'grip'}}, {'body': {'var': 'reach'}})
        Mp = root(cxr - 60, MCAR[1] + 140 - CRATE_H, CS, flip=True, rot=-6)
        hv = apply(Mp @ T(-150, -240 + tap), (0, 0))
        items.append(It(P(PR.rod, 420, True, sc=2.5), cam.M() @ T(hv[0] - 30, hv[1] - 20) @ R(28) @ S(0.7)))
        items += rig_items(PARK, cam, cxr - 60, MCAR[1] + 140 - CRATE_H, pp, flip=True, rot=-6)
        if f >= 140:
            t = f - 140
            hood = apply(Mc, (-470, -330))
            inv = np.linalg.inv(cam.M())
            wx, wy = apply(inv, hood)
            items.append(It(P(PR.sparkle, 40), cam.M() @ T(wx, wy - 10) @ S(2.2 * (1 + 0.2 * math.sin(t))),
                            max(0, 1 - t / 30)))
        items += alley_day_front(cam, f, pigeons_fly=44)
        return items, cam, {}


SHOTS = [SH01(), SH02(), SH03(), SH04(), SH05(), SH06(), SH07(), SH08(), SH09(), SH10(), SH11(), SH12(), SH13(),
         SH14(), SH15(), SH16(), SH17(), SH18(), SH19()]
# SH20 (the 'one night / one second' tag) is kept in this file but cut from the edit: the short now ends on
# Park's dumbfounded face.
