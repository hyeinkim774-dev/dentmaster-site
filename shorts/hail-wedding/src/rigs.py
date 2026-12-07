"""Rig definitions + cached sprite factories for the three leads."""
from functools import lru_cache

from bodies import *
from chars import boss_head, park_head, jang_head, loupe, expr
from engine import Rig
from face import hand

SC = 2.0  # parts are drawn at twice their on-screen size


def face_key(name, **kw):
    return (name, tuple(sorted(kw.items())))


EYE_KEYS = {'lid', 'wide', 'px', 'py', 'psize', 'squint', 'angry'}


def parse_face(var):
    if var is None:
        return expr('normal')
    if isinstance(var, str):
        return expr(var)
    name, kv = var
    eye = {k: v for k, v in kv if k in EYE_KEYS}
    top = {k: v for k, v in kv if k not in EYE_KEYS and k not in ('open', 'smile', 'kind')}
    mo = {k: v for k, v in kv if k in ('open', 'smile', 'kind')}
    e = expr(name)
    e['eye'].update(eye)
    e['mouth'].update(mo)
    e.update(top)
    return e


@lru_cache(maxsize=None)
def S_boss_head(var):
    return boss_head(parse_face(var)).render(SC)


@lru_cache(maxsize=None)
def S_park_head(var):
    return park_head(parse_face(var)).render(SC)


@lru_cache(maxsize=None)
def S_jang_head(var):
    return jang_head(parse_face(var)).render(SC)


@lru_cache(maxsize=None)
def S(fn, *args):
    return fn(*args).render(SC)


@lru_cache(maxsize=None)
def S_hand(who, pose, dark, ring, size, chubby, mirror):
    return hand(who, pose or 'rest', dark, ring, size, chubby, mirror).render(SC)


def boss_rig():
    P = {
        'body': dict(parent=None, at=(0, 0), fn=lambda v: S(boss_body, v or 'stand')),
        'head': dict(parent='body', at=(0, -706), fn=S_boss_head),
        'armL_up': dict(parent='body', at=(-192, -646), fn=lambda v: S(boss_arm_upper, -1, False)),
        'armL_lo': dict(parent='armL_up', at=(0, 166), fn=lambda v: S(boss_arm_lower, -1, False)),
        'handL': dict(parent='armL_lo', at=(0, 150),
                      fn=lambda v: S_hand('boss', v, False, True, 1.5, 1.25, True)),
        'armR_up': dict(parent='body', at=(192, -646), fn=lambda v: S(boss_arm_upper, 1, True)),
        'armR_lo': dict(parent='armR_up', at=(0, 166), fn=lambda v: S(boss_arm_lower, 1, True)),
        'handR': dict(parent='armR_lo', at=(0, 150),
                      fn=lambda v: S_hand('bossR', v, True, False, 1.5, 1.25, False)),
    }
    return Rig('boss', P, ['body', 'armR_up', 'armR_lo', 'handR', 'armL_up', 'armL_lo', 'handL', 'head'])


def park_rig():
    P = {
        'body': dict(parent=None, at=(0, 0), fn=lambda v: S(park_body, v or 'stand')),
        'head': dict(parent='body', at=(8, -318), fn=S_park_head),
        'loupe': dict(parent='head', at=(0, 0), fn=lambda v: S(loupe, v or 0.0)),
        'armL_up': dict(parent='body', at=(-74, -292), fn=lambda v: S(park_arm_upper, -1)),
        'armL_lo': dict(parent='armL_up', at=(0, 90), fn=lambda v: S(park_arm_lower, -1)),
        'handL': dict(parent='armL_lo', at=(0, 88),
                      fn=lambda v: S_hand('park', v, False, False, 0.95, 0.85, True)),
        'armR_up': dict(parent='body', at=(78, -292), fn=lambda v: S(park_arm_upper, 1)),
        'armR_lo': dict(parent='armR_up', at=(0, 90), fn=lambda v: S(park_arm_lower, 1)),
        'handR': dict(parent='armR_lo', at=(0, 88),
                      fn=lambda v: S_hand('parkR', v, True, False, 0.95, 0.85, False)),
    }
    return Rig('park', P, ['body', 'armR_up', 'armR_lo', 'handR', 'head', 'loupe', 'armL_up', 'armL_lo', 'handL'])


def jang_rig():
    P = {
        'body': dict(parent=None, at=(0, 0), fn=lambda v: S(jang_body, v or 'stand')),
        'head': dict(parent='body', at=(0, -868), fn=S_jang_head),
        'armL_up': dict(parent='body', at=(-102, -816), fn=lambda v: S(jang_arm_upper, -1)),
        'armL_lo': dict(parent='armL_up', at=(0, 200), fn=lambda v: S(jang_arm_lower, -1)),
        'handL': dict(parent='armL_lo', at=(0, 186),
                      fn=lambda v: S_hand('jang', v, False, False, 1.15, 0.85, True)),
        'armR_up': dict(parent='body', at=(102, -816), fn=lambda v: S(jang_arm_upper, 1)),
        'armR_lo': dict(parent='armR_up', at=(0, 200), fn=lambda v: S(jang_arm_lower, 1)),
        'handR': dict(parent='armR_lo', at=(0, 186),
                      fn=lambda v: S_hand('jangR', v, True, False, 1.15, 0.85, False)),
    }
    return Rig('jang', P, ['body', 'armR_up', 'armR_lo', 'handR', 'head', 'armL_up', 'armL_lo', 'handL'])


BOSS = boss_rig()
PARK = park_rig()
JANG = jang_rig()
