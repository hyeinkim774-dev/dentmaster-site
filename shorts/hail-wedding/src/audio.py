"""Procedural sound for the short: every cue in each shot's `sfx` list is synthesised here
(no samples), plus continuous ambience beds and a quiet score. Writes out/audio.wav.

usage: python3 audio.py
"""
import math
import os
import wave

import numpy as np
from scipy.signal import butter, sosfilt, lfilter

from engine import FPS, ROOT
from shots import SHOTS

SR = 48000
BEDS = {'hailbed', 'fanhum', 'night', 'room', 'dawn', 'morning', 'ticks'}


# ------------------------------------------------------------------ dsp helpers
def rng(*key):
    h = 0
    for k in key:
        for ch in str(k):
            h = (h * 131 + ord(ch)) % (2 ** 31)
    return np.random.default_rng(h)


def tt(dur):
    return np.arange(int(dur * SR)) / SR


def noise(dur, seed=0):
    return rng('n', seed).standard_normal(int(dur * SR))


def filt(x, kind, f):
    nyq = SR / 2
    if kind == 'bp':
        lo, hi = max(20, f[0]), min(nyq * 0.98, f[1])
        sos = butter(2, [lo / nyq, hi / nyq], 'bandpass', output='sos')
    else:
        sos = butter(2, min(f, nyq * 0.98) / nyq, kind, output='sos')
    return sosfilt(sos, x)


def lp(x, f):
    return filt(x, 'lowpass', f)


def hp(x, f):
    return filt(x, 'highpass', f)


def bp(x, lo, hi):
    return filt(x, 'bp', (lo, hi))


def env(n, a=0.002, d=0.2, curve=1.0):
    t = np.arange(n) / SR
    e = np.minimum(1, t / max(a, 1e-4)) * np.exp(-np.maximum(0, t - a) / max(d, 1e-4))
    return e ** curve


def bell_env(n, peak=0.5):
    t = np.linspace(0, 1, n)
    return np.sin(np.pi * np.clip(t, 0, 1)) ** (1.5 if peak == 0.5 else 1.0)


def sweep(f0, f1, dur, shape='exp'):
    t = tt(dur)
    if shape == 'exp':
        f = f0 * (f1 / f0) ** (t / dur)
    else:
        f = f0 + (f1 - f0) * t / dur
    return np.cumsum(2 * np.pi * f / SR), f


def partials(freqs, amps, decs, dur, seed=0):
    t = tt(dur)
    r = rng('p', seed)
    out = np.zeros_like(t)
    for f, a, d in zip(freqs, amps, decs):
        out += a * np.sin(2 * np.pi * f * t + r.uniform(0, 6.28)) * np.exp(-t / d)
    return out


def norm(x, peak=1.0):
    m = np.abs(x).max()
    return x * (peak / m) if m > 0 else x


def pluck(freq, dur, bright=0.5, decay=0.996, seed=0):
    """Karplus-Strong string via a comb filter."""
    n = int(dur * SR)
    N = max(2, int(SR / freq))
    exc = rng('pl', seed, freq).uniform(-1, 1, N)
    exc = lp(np.r_[exc, np.zeros(8)], 1200 + 5000 * bright)[:N]
    x = np.zeros(n)
    x[:N] = exc
    a = np.zeros(N + 2)
    a[0] = 1
    a[N] = -0.5 * decay
    a[N + 1] = -0.5 * decay
    y = lfilter([1.0], a, x)
    return y * env(n, 0.001, dur * 0.6)


def mallet(freq, dur, seed=0):
    return partials([freq, freq * 2.0, freq * 3.01, freq * 4.2], [1, 0.35, 0.12, 0.06],
                    [dur * 0.45, dur * 0.25, dur * 0.12, dur * 0.08], dur, seed) * env(int(dur * SR), 0.003, 9)


def saw(freq, dur):
    ph = (tt(dur) * freq) % 1.0
    return 2 * ph - 1


# ------------------------------------------------------------------ one-shot effects
def fx_clank(s):
    r = rng('clank', s)
    base = r.uniform(1500, 2600)
    x = partials([base, base * 1.51, base * 2.23, base * 3.07], [1, 0.6, 0.4, 0.25],
                 [0.09, 0.06, 0.05, 0.03], 0.35, s)
    x += 0.6 * hp(noise(0.35, s), 3000) * env(int(0.35 * SR), 0.0005, 0.008)
    x += 0.5 * np.sin(2 * np.pi * r.uniform(140, 200) * tt(0.35)) * env(int(0.35 * SR), 0.001, 0.05)
    return x


def fx_bonk(s):
    ph, _ = sweep(360, 150, 0.25)
    x = np.sin(ph) * env(len(ph), 0.001, 0.07)
    x += 0.5 * bp(noise(0.25, s), 800, 2500) * env(len(ph), 0.0005, 0.01)
    return x


def fx_sting(s):
    dur = 0.9
    n = int(dur * SR)
    x = np.zeros(n)
    root = [146.8, 155.6, 138.6][s % 3]
    for k, m in enumerate((1, 1.189, 1.498, 2.0)):
        x += saw(root * m * (1 + 0.003 * k), dur)
    x = lp(x, 2400) * env(n, 0.01, 0.28)
    x += 0.4 * lp(noise(dur, s), 400) * env(n, 0.001, 0.05)
    return x


def fx_clink(s):
    x = partials([3150, 4820, 6900], [1, 0.6, 0.3], [0.25, 0.15, 0.08], 0.6, s)
    return x + 0.3 * hp(noise(0.6, s), 5000) * env(int(0.6 * SR), 0.0003, 0.006)


def fx_huff(s):
    n = int(0.35 * SR)
    return bp(noise(0.35, s), 400, 1600) * env(n, 0.03, 0.09)


def fx_whoosh(s, dur=0.32, soft=False):
    n = int(dur * SR)
    x = noise(dur, s)
    t = np.linspace(0, 1, n)
    fc = 400 + 2600 * np.sin(np.pi * t) ** 2
    # time-varying band via block filtering
    out = np.zeros(n)
    B = 512
    for i in range(0, n, B):
        c = fc[i]
        out[i:i + B] = bp(x[max(0, i - 2048):i + B], c * 0.6, c * 1.6)[-len(x[i:i + B]):]
    out *= np.sin(np.pi * t) ** 2
    return out * (0.6 if soft else 1.0)


def fx_chime(s):
    x = partials([1046, 1568, 2093, 2637], [1, 0.5, 0.35, 0.2], [0.9, 0.6, 0.45, 0.3], 1.6, s)
    return x * env(len(x), 0.004, 9)


def fx_sniff(s):
    n = int(0.45 * SR)
    x = np.zeros(n)
    for k, st in enumerate((0.0, 0.18)):
        i = int(st * SR)
        m = int(0.12 * SR)
        x[i:i + m] += hp(noise(0.12, s + k), 1800) * bell_env(m)
    return x


def fx_tsk(s):
    n = int(0.06 * SR)
    return bp(noise(0.06, s), 2500, 7000) * env(n, 0.0005, 0.008)


def fx_paper(s):
    dur = 0.5
    n = int(dur * SR)
    am = np.repeat(rng('pa', s).uniform(0, 1, n // 400 + 1) ** 3, 400)[:n]
    return hp(noise(dur, s), 1500) * am * bell_env(n)


def fx_stamp(s):
    ph, _ = sweep(140, 60, 0.3)
    x = np.sin(ph) * env(len(ph), 0.001, 0.07)
    return x + 0.7 * lp(noise(0.3, s), 1800) * env(len(ph), 0.0005, 0.02)


def fx_thud(s):
    ph, _ = sweep(110, 45, 0.4)
    x = np.sin(ph) * env(len(ph), 0.002, 0.1)
    return x + 0.4 * lp(noise(0.4, s), 600) * env(len(ph), 0.001, 0.04)


def fx_boing(s):
    dur = 0.8
    t = tt(dur)
    f = 260 * (1 + 0.35 * np.sin(2 * np.pi * 11 * t) * np.exp(-t / 0.35)) * (1 + 0.6 * np.exp(-t / 0.08))
    x = np.sin(np.cumsum(2 * np.pi * f / SR)) + 0.3 * np.sin(2 * np.cumsum(2 * np.pi * f / SR))
    return x * env(len(t), 0.002, 0.3)


def fx_engine(s):
    dur = 1.6
    t = tt(dur)
    f = 42 + 10 * np.exp(-t / 0.6)
    ph = np.cumsum(2 * np.pi * f / SR)
    x = sum(np.sin(ph * k) / k for k in range(1, 9))
    x = lp(x * (1 + 0.3 * np.sin(ph * 0.5)), 500) + 0.2 * lp(noise(dur, s), 300)
    return x * np.minimum(1, t / 0.1) * np.clip((dur - t) / 0.6, 0, 1)


def fx_brake(s):
    dur = 0.7
    t = tt(dur)
    f = 2300 * (1 + 0.01 * np.sin(2 * np.pi * 9 * t))
    x = np.sin(np.cumsum(2 * np.pi * f / SR)) * 0.6 + 0.4 * bp(noise(dur, s), 1500, 4000)
    return x * bell_env(len(t)) * np.clip((dur - t) / 0.2, 0, 1)


def fx_door(s):
    x = fx_thud(s) * 0.8
    n = len(x)
    x[:int(0.25 * SR)] += 0.5 * partials([900, 1700], [1, 0.5], [0.04, 0.03], 0.25, s)
    return x[:n]


def fx_meow(s):
    dur = 0.6
    t = tt(dur)
    f = 480 + 360 * np.sin(np.pi * t / dur) ** 0.6 - 80 * t / dur
    ph = np.cumsum(2 * np.pi * f / SR)
    src = sum(np.sin(ph * k) / k for k in range(1, 12))
    x = bp(src, 700, 1900) + 0.5 * bp(src, 2400, 3400)
    return x * bell_env(len(t))


def fx_click(s):
    n = int(0.05 * SR)
    return bp(noise(0.05, s), 1500, 6000) * env(n, 0.0003, 0.004) + \
        0.4 * np.sin(2 * np.pi * 1800 * tt(0.05)) * env(n, 0.0003, 0.01)


def fx_scrape(s):
    dur = 0.7
    n = int(dur * SR)
    am = 0.6 + 0.4 * np.repeat(rng('sc', s).uniform(0, 1, n // 300 + 1), 300)[:n]
    return bp(noise(dur, s), 250, 1100) * am * bell_env(n)


def fx_switch(s):
    x = np.zeros(int(0.3 * SR))
    c = fx_click(s)
    x[:len(c)] += c
    x[int(0.04 * SR):int(0.04 * SR) + len(c)] += 0.8 * fx_click(s + 1)
    x += 0.3 * np.sin(2 * np.pi * 120 * tt(0.3)) * env(len(x), 0.001, 0.05)
    return x


def fx_hum(s):
    dur = 2.4
    t = tt(dur)
    x = sum(np.sin(2 * np.pi * 120 * k * t) / k ** 1.3 for k in range(1, 7))
    x += 0.2 * bp(noise(dur, s), 3000, 6000)
    return x * np.minimum(1, t / 0.15) * np.clip((dur - t) / 1.2, 0, 1) * 0.4


def fx_chalk(s, dur=0.13):
    n = int(dur * SR)
    am = (np.repeat(rng('ch', s).uniform(0.2, 1, n // 120 + 1), 120)[:n]) ** 2
    x = bp(noise(dur, s), 2000, 6500) * am
    x += 0.25 * np.sin(2 * np.pi * rng('chf', s).uniform(2400, 3200) * tt(dur)) * am
    return x * bell_env(n)


def fx_chalk_long(s):
    return fx_chalk(s, 0.8)


def fx_leather(s):
    dur = 0.6
    n = int(dur * SR)
    x = lp(noise(dur, s), 1400) * bell_env(n)
    x[:int(0.15 * SR)] += 0.8 * fx_thud(s)[:int(0.15 * SR)] * 0.5
    return x


def fx_tap(s):
    x = partials([2600, 3900], [1, 0.4], [0.03, 0.02], 0.12, s)
    return x + 0.3 * hp(noise(0.12, s), 4000) * env(int(0.12 * SR), 0.0003, 0.004)


def fx_slide(s):
    dur = 0.5
    n = int(dur * SR)
    x = bp(noise(dur, s), 3000, 8000) * bell_env(n)
    ph, _ = sweep(3000, 4200, dur)
    return x + 0.12 * np.sin(ph) * bell_env(n)


def fx_shing(s):
    dur = 1.2
    x = partials([3520, 4710, 6250, 8100], [1, 0.7, 0.5, 0.3], [0.5, 0.35, 0.25, 0.18], dur, s)
    x += 0.6 * hp(noise(dur, s), 5000) * env(int(dur * SR), 0.0005, 0.04)
    return x


def fx_snort(s):
    n = int(0.25 * SR)
    t = tt(0.25)
    src = saw(90, 0.25) * 0.5 + noise(0.25, s)
    return bp(src, 200, 900) * env(n, 0.01, 0.06) * (1 + 0.5 * np.sin(2 * np.pi * 30 * t))


def fx_chuckle(s):
    dur = 0.7
    n = int(dur * SR)
    x = np.zeros(n)
    for k in range(4):
        i = int(k * 0.15 * SR)
        m = int(0.1 * SR)
        f = 150 - k * 8
        src = saw(f, 0.1) * 0.6 + 0.4 * noise(0.1, s + k)
        seg = (bp(src, 400, 1200) + 0.5 * bp(src, 1600, 2600)) * bell_env(m)
        x[i:i + m] += seg[:len(x[i:i + m])] * (1 - k * 0.15)
    return x


def fx_glint(s):
    x = partials([4186, 6272], [1, 0.6], [0.25, 0.15], 0.6, s)
    return x * env(len(x), 0.002, 9)


def fx_creak(s):
    dur = 0.6
    n = int(dur * SR)
    t = tt(dur)
    rate = 55 + 30 * np.sin(np.pi * t / dur)
    ph = np.cumsum(rate / SR)
    pulses = (np.diff(np.floor(ph), prepend=0) > 0).astype(float)
    x = bp(lfilter([1], [1, -0.97], pulses), 500, 1600)
    return x * bell_env(n)


def fx_tok(s):
    dur = 0.22
    ph, _ = sweep(980, 520, 0.06)
    x = np.zeros(int(dur * SR))
    x[:len(ph)] += np.sin(ph) * env(len(ph), 0.0005, 0.025)
    x += 0.5 * partials([1700, 2600], [1, 0.5], [0.05, 0.03], dur, s)
    x[:int(0.01 * SR)] += 0.6 * hp(noise(0.01, s), 2000)
    return x


def fx_snore(s):
    dur = 1.3
    n = int(dur * SR)
    t = tt(dur)
    src = noise(dur, s) + 0.8 * saw(45 + 10 * math.sin(s), dur)
    x = bp(src, 120, 700) * (1 + 0.6 * np.sin(2 * np.pi * 28 * t))
    return x * bell_env(n) * 0.8


def fx_bell(s):
    f = 1318
    x = partials([f, f * 2.76, f * 5.4, f * 8.9], [1, 0.5, 0.25, 0.1], [1.1, 0.5, 0.25, 0.12], 2.0, s)
    return x * env(len(x), 0.002, 9)


def fx_yay(s):
    ph, _ = sweep(520, 1500, 0.4)
    x = np.sin(ph) + 0.2 * np.sin(2 * ph)
    return x * bell_env(len(ph))


def fx_sparkle(s):
    dur = 0.9
    x = np.zeros(int(dur * SR))
    for k, f in enumerate((2637, 3136, 3951, 4699, 5274)):
        i = int(k * 0.07 * SR)
        m = mallet(f, 0.5, s + k) * 0.5
        x[i:i + len(m)] += m[:len(x[i:i + len(m)])]
    return x


def fx_whoomp(s):
    ph, _ = sweep(120, 55, 0.5)
    x = np.sin(ph) * env(len(ph), 0.01, 0.12)
    return x + 0.5 * lp(noise(0.5, s), 900) * env(len(ph), 0.01, 0.08)


def fx_squeak(s):
    dur = 0.3
    t = tt(dur)
    f = 1150 + 200 * np.sin(2 * np.pi * 23 * t) + 300 * t / dur
    return np.sin(np.cumsum(2 * np.pi * f / SR)) * bell_env(len(t)) * 0.7


def fx_crunch(s):
    dur = 0.7
    n = int(dur * SR)
    x = np.zeros(n)
    r = rng('cr', s)
    for k in range(26):
        i = int(abs(r.normal(0, 0.12)) * SR)
        m = int(r.uniform(0.004, 0.02) * SR)
        if i + m < n:
            seg = bp(noise((m + 2) / SR, s * 100 + k), 800, 5000)[:m]
            x[i:i + len(seg)] += r.uniform(0.3, 1) * seg
    x = x * env(n, 0.001, 0.2)
    ph, _ = sweep(90, 40, dur)
    x += 0.9 * np.sin(ph) * env(n, 0.002, 0.12)
    x += 0.5 * partials([620, 930, 1410], [1, 0.6, 0.4], [0.2, 0.15, 0.1], dur, s)
    return x


def fx_sigh(s):
    dur = 1.1
    n = int(dur * SR)
    t = np.linspace(0, 1, n)
    x = bp(noise(dur, s), 300, 1300) * (np.sin(np.pi * t ** 0.6) ** 2)
    return x * 0.8


def fx_flutter(s):
    dur = 0.9
    n = int(dur * SR)
    t = tt(dur)
    am = (0.5 + 0.5 * np.sin(2 * np.pi * 16 * t)) ** 3
    return lp(noise(dur, s), 2200) * am * np.clip((dur - t) / 0.5, 0, 1)


FX = {k[3:]: v for k, v in globals().items() if k.startswith('fx_')}
FX['whoosh_s'] = lambda s: fx_whoosh(s, 0.22, soft=True)


# ------------------------------------------------------------------ beds (full-length, gated later)
def bed_hail(dur):
    n = int(dur * SR)
    x = 0.35 * lp(noise(dur, 'hb'), 900)            # roar
    x += 0.25 * bp(noise(dur, 'hb2'), 2000, 7000) * 0.6  # hiss
    r = rng('hailpings')
    for k in range(int(dur * 22)):
        i = int(r.uniform(0, dur - 0.2) * SR)
        f = r.uniform(1800, 5200)
        m = int(0.08 * SR)
        p = np.sin(2 * np.pi * f * np.arange(m) / SR) * np.exp(-np.arange(m) / (0.012 * SR))
        x[i:i + m] += r.uniform(0.1, 0.45) * p
    return x


def bed_fan(dur):
    t = tt(dur)
    x = 0.5 * sum(np.sin(2 * np.pi * 50 * k * t) / k ** 1.5 for k in range(1, 5))
    x += 0.5 * lp(noise(dur, 'fan'), 700) * (1 + 0.3 * np.sin(2 * np.pi * 9 * t))
    return x * 0.6


def bed_night(dur):
    t = tt(dur)
    x = 0.3 * lp(noise(dur, 'nt'), 400)
    r = rng('crickets')
    chirp = np.sin(2 * np.pi * 4600 * t) * ((np.sin(2 * np.pi * 30 * t) > 0.2).astype(float))
    gate = np.zeros_like(t)
    tt0 = 0.0
    while tt0 < dur:
        a = int(tt0 * SR)
        b = int((tt0 + r.uniform(0.25, 0.5)) * SR)
        gate[a:b] = 1
        tt0 += r.uniform(0.7, 1.4)
    gate = lp(gate, 60)
    return x + 0.25 * chirp * gate


def bed_room(dur):
    t = tt(dur)
    return 0.35 * lp(noise(dur, 'rm'), 300) + 0.06 * np.sin(2 * np.pi * 60 * t)


def birds(dur, seed, density):
    n = int(dur * SR)
    x = np.zeros(n)
    r = rng('birds', seed)
    for k in range(int(dur * density)):
        st = r.uniform(0, dur - 0.5)
        for j in range(r.integers(2, 5)):
            d = r.uniform(0.05, 0.12)
            f0 = r.uniform(2800, 4200)
            ph, _ = sweep(f0, f0 * r.uniform(1.1, 1.5), d)
            i = int((st + j * 0.13) * SR)
            seg = np.sin(ph) * bell_env(len(ph))
            x[i:i + len(seg)] += r.uniform(0.2, 0.5) * seg[:len(x[i:i + len(seg)])]
    return x


def bed_dawn(dur):
    return 0.3 * lp(noise(dur, 'dw'), 500) + 0.6 * birds(dur, 1, 1.2)


def bed_morning(dur):
    return 0.3 * bp(noise(dur, 'mo'), 200, 1500) + 0.8 * birds(dur, 2, 2.0)


def bed_ticks(dur):
    n = int(dur * SR)
    x = np.zeros(n)
    k = 0
    tt0 = 0.0
    while tt0 < dur - 0.1:
        c = fx_tap(k) * (0.7 if k % 2 else 1.0)
        i = int(tt0 * SR)
        x[i:i + len(c)] += c[:len(x[i:i + len(c)])]
        tt0 += max(0.07, 0.35 - k * 0.012)    # clock running faster and faster
        k += 1
    return x


BED_FN = {'hailbed': bed_hail, 'fanhum': bed_fan, 'night': bed_night, 'room': bed_room, 'dawn': bed_dawn,
          'morning': bed_morning, 'ticks': bed_ticks}
BED_LEVEL = {'hailbed': 0.30, 'fanhum': 0.12, 'night': 0.22, 'room': 0.10, 'dawn': 0.2, 'morning': 0.2, 'ticks': 0.35}


# ------------------------------------------------------------------ score
def note_hz(n):
    return 440.0 * 2 ** ((n - 69) / 12)


def score(total, starts):
    """Quiet score: tense pizzicato (hail/body shop), music-box night, oom-pah morning that
    cuts out at the belly crunch and limps back for the ending."""
    n = int(total * SR)
    x = np.zeros((n, 2))

    def put(sig, t0, pan=0.0, g=1.0):
        i = int(t0 * SR)
        if i >= n:
            return
        m = min(len(sig), n - i)
        x[i:i + m, 0] += sig[:m] * g * (1 - pan) * 0.5
        x[i:i + m, 1] += sig[:m] * g * (1 + pan) * 0.5

    s_night = starts[8] / FPS
    s_morn = starts[16] / FPS
    crunch = (starts[17] + 33) / FPS
    end_bell = (starts[19] + 141) / FPS
    # A: D minor pizzicato ostinato, 132 bpm eighths
    beat = 60 / 132 / 2
    line = [50, 57, 53, 57, 50, 57, 52, 57, 50, 57, 53, 57, 49, 57, 52, 57]
    k = 0
    t = 0.0
    while t < s_night - 0.4:
        nn = line[k % len(line)]
        put(pluck(note_hz(nn), 0.45, 0.3, 0.994, k), t, -0.2, 0.55 if k % 2 == 0 else 0.35)
        if k % 8 == 4:
            put(pluck(note_hz(nn + 12 + (3 if (k // 16) % 2 else 0)), 0.4, 0.6, 0.993, k + 999), t, 0.3, 0.25)
        t += beat
        k += 1
    # B: night music box in F, slow arpeggios
    beat = 60 / 84 / 2
    arps = [[65, 69, 72, 77], [62, 65, 69, 74], [58, 62, 65, 70], [60, 64, 67, 72]]
    k = 0
    t = s_night + 0.2
    while t < s_morn - 0.5:
        ch = arps[(k // 8) % 4]
        nn = ch[[0, 1, 2, 3, 2, 1, 2, 3][k % 8]] + 12
        put(mallet(note_hz(nn), 0.9, k), t, 0.25 * math.sin(k), 0.22)
        if k % 8 == 0:
            put(pluck(note_hz(ch[0] - 24), 1.2, 0.2, 0.997, k), t, -0.2, 0.4)
        t += beat
        k += 1
    # C: morning oom-pah in C until the crunch
    beat = 60 / 120
    prog = [(48, [64, 67, 72]), (43, [62, 65, 71]), (45, [64, 69, 72]), (41, [65, 69, 72])]
    k = 0
    t = s_morn + 0.1
    while t < crunch - 0.05:
        b, ch = prog[(k // 4) % 4]
        if k % 2 == 0:
            put(pluck(note_hz(b if k % 4 == 0 else b + 7), 0.5, 0.35, 0.994, k), t, -0.2, 0.6)
        else:
            for j, c in enumerate(ch):
                put(pluck(note_hz(c), 0.3, 0.7, 0.99, k * 10 + j), t, 0.25, 0.18)
        t += beat
        k += 1
    # record scratch at the crunch
    ph, _ = sweep(900, 120, 0.35)
    put(np.sin(ph) * bell_env(len(ph)) * 0.5 + 0.3 * bp(noise(0.35, 'scr'), 400, 3000) * bell_env(len(ph)),
        crunch - 0.02, 0, 0.35)
    # D: sheepish, slower minor oom-pah after the dent, resolves on the final bell
    beat = 60 / 96
    prog = [(45, [60, 64, 69]), (40, [59, 64, 67]), (41, [60, 65, 69]), (40, [59, 62, 68])]
    k = 0
    t = crunch + 1.6
    while t < end_bell - 0.1:
        b, ch = prog[(k // 4) % 4]
        if k % 2 == 0:
            put(pluck(note_hz(b), 0.6, 0.25, 0.995, k + 500), t, -0.2, 0.5)
        else:
            for j, c in enumerate(ch):
                put(pluck(note_hz(c), 0.35, 0.5, 0.99, k * 10 + j + 500), t, 0.25, 0.14)
        t += beat
        k += 1
    # final: bright major chord tag with the bell
    for j, c in enumerate((48, 60, 64, 67, 72, 76)):
        put(pluck(note_hz(c), 2.4, 0.6, 0.998, 900 + j), end_bell + j * 0.03, -0.3 + j * 0.12, 0.35)
    return x


# ------------------------------------------------------------------ mix
def main():
    starts = []
    g = 0
    for s in SHOTS:
        starts.append(g)
        g += s.dur
    total_f = g
    total = total_f / FPS
    n = int(round(total * SR))
    mix = np.zeros((n, 2))

    # beds: continuous per name, gated by the shots that ask for them
    gates = {}
    for i, s in enumerate(SHOTS):
        for f, name, vol in s.sfx:
            if name in BEDS:
                a = (starts[i] + f) / FPS
                b = (starts[i] + s.dur) / FPS
                gates.setdefault(name, []).append((a, b, vol))
    for name, spans in gates.items():
        sig = norm(BED_FN[name](total + 0.5)[:n])
        e = np.zeros(n)
        for a, b, vol in spans:
            ia, ib = int(a * SR), int(b * SR)
            e[ia:ib] = np.maximum(e[ia:ib], vol)
        e = lp(np.r_[np.zeros(4800), e, np.zeros(4800)], 4.0)[4800:4800 + n]   # ~0.2 s fades
        g_ = BED_LEVEL[name] * e
        mix[:, 0] += sig * g_
        mix[:, 1] += np.roll(sig, 240) * g_    # slight width

    # one-shots
    count = 0
    for i, s in enumerate(SHOTS):
        for k, (f, name, vol) in enumerate(s.sfx):
            if name in BEDS:
                continue
            fn = FX[name]
            seed = i * 100 + k
            sig = norm(fn(seed)) * vol * 0.55
            t0 = (starts[i] + f) / FPS
            # hits land on the frame: shift so the transient peak sits at t0 (whooshes peak mid-way)
            if name in ('whoosh', 'whoosh_s'):
                t0 -= len(sig) / SR * 0.5
            ia = max(0, int(t0 * SR))
            m = min(len(sig), n - ia)
            pan = rng('pan', seed).uniform(-0.35, 0.35)
            mix[ia:ia + m, 0] += sig[:m] * (1 - pan)
            mix[ia:ia + m, 1] += sig[:m] * (1 + pan)
            count += 1

    mix += score(total, starts) * 0.32

    # master: gentle tape-ish warmth + soft limit
    mix = lp(mix.T, 14000).T
    mix = np.tanh(mix * 1.3) / np.tanh(1.3)
    mix = mix / np.abs(mix).max() * 0.89
    rms = 20 * np.log10(np.sqrt((mix ** 2).mean()) + 1e-9)
    path = os.path.join(ROOT, 'out', 'audio.wav')
    pcm = (mix * 32767).astype('<i2')
    with wave.open(path, 'wb') as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    print(f'wrote {path}: {total:.2f}s, {count} one-shots, {len(gates)} beds, rms {rms:.1f} dBFS')


if __name__ == '__main__':
    main()
