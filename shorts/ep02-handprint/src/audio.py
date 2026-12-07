"""Procedural sound for episode 2: every cue in each shot's `sfx` list is synthesised (no samples),
plus ambience beds and a quiet music-box score. Episode 1's effects and DSP helpers are reused.
Writes out/audio.wav.

usage: python3 audio.py
"""
import importlib.util
import math
import os
import sys
import wave

import numpy as np

import _ep1
from _ep1 import ROOT2, EP1_SRC
from engine import FPS
from shots import SHOTS

_spec = importlib.util.spec_from_file_location('ep1audio', os.path.join(EP1_SRC, 'audio.py'))
A = importlib.util.module_from_spec(_spec)
sys.modules['ep1audio'] = A
_spec.loader.exec_module(A)

SR = A.SR
rng, tt, noise, lp, hp, bp, env, bell_env, sweep, partials, norm, pluck, mallet, saw = (
    A.rng, A.tt, A.noise, A.lp, A.hp, A.bp, A.env, A.bell_env, A.sweep, A.partials, A.norm, A.pluck, A.mallet, A.saw)
note_hz = A.note_hz


# ------------------------------------------------------------------ new one-shots
def fx_hum_lo(s):
    t = tt(1.6)
    x = sum(np.sin(2 * np.pi * 60 * k * t) / k ** 1.4 for k in range(1, 5))
    return x * bell_env(len(t)) * 0.6


def fx_buzz(s):
    t = tt(0.7)
    sq = np.sign(np.sin(2 * np.pi * 120 * t))
    x = lp(sq, 1800) * 0.4 + 0.3 * bp(noise(0.7, s), 2000, 4500)
    gate = (np.sin(2 * np.pi * 11 * t) > -0.3).astype(float)
    return x * lp(gate, 80) * env(len(t), 0.005, 0.4)


def fx_idle(s):
    dur = 2.2
    t = tt(dur)
    pulses = (np.sin(2 * np.pi * 17 * t) > 0.6).astype(float)
    x = lp(pulses, 220) * 1.2 + 0.4 * lp(noise(dur, s), 160)
    x += 0.2 * bp(noise(dur, s + 1), 600, 1400) * pulses
    return x * np.clip(np.minimum(t / 0.2, (dur - t) / 0.4), 0, 1)


def fx_idle_off(s):
    dur = 1.3
    t = tt(dur)
    rate = 17 * (1 - 0.8 * t / dur)
    ph = np.cumsum(rate / SR)
    pulses = (np.sin(2 * np.pi * ph) > 0.6).astype(float)
    x = lp(pulses, 200) * 1.2 + 0.3 * lp(noise(dur, s), 150)
    return x * np.clip((dur - t) / dur, 0, 1) ** 1.5


def fx_slap(s):
    dur = 0.3
    x = np.zeros(int(dur * SR))
    b = bp(noise(0.05, s), 700, 4500) * env(int(0.05 * SR), 0.0005, 0.012)
    x[:len(b)] += b
    ph, _ = sweep(180, 70, 0.12)
    x[:len(ph)] += 0.8 * np.sin(ph) * env(len(ph), 0.001, 0.04)
    return x


def fx_tape(s):
    dur = 0.38
    t = tt(dur)
    cr = (rng('tp', s).random(len(t)) > 0.93).astype(float)
    x = bp(noise(dur, s), 1800, 7000) * (0.4 + lp(cr, 400) * 3)
    return x * bell_env(len(t))


def _voice(dur, f0, s, formants=((500, 900), (1300, 2000)), syll=5.0, glide=0.0):
    t = tt(dur)
    f = f0 * (1 + glide * t / dur) * (1 + 0.03 * np.sin(2 * np.pi * 5 * t))
    src = np.sin(np.cumsum(2 * np.pi * f / SR))
    src = np.sign(src) * np.abs(src) ** 0.3 + 0.15 * noise(dur, s)
    x = sum(bp(src, a, b) for a, b in formants)
    am = 0.35 + 0.65 * np.abs(np.sin(np.pi * syll * t + rng('sy', s).uniform(0, 3)))
    return x * am * bell_env(len(t))


def fx_murmur(s):
    return _voice(1.3, 210 + 20 * math.sin(s), s, syll=4.2) * 0.6


def fx_hmm(s):
    return _voice(0.7, 118, s, ((250, 600),), syll=0.6, glide=0.12)


def fx_gasp(s):
    dur = 0.45
    t = np.linspace(0, 1, int(dur * SR))
    x = bp(noise(dur, s), 900, 3500) * np.sin(np.pi * t ** 0.5) ** 2
    return x


def fit(x, n):
    return np.r_[x, np.zeros(max(0, n - len(x)))][:n]


def fx_press(s):
    ph, _ = sweep(260, 420, 0.25)
    return np.sin(ph) * bell_env(len(ph)) * 0.6 + 0.2 * fit(A.fx_creak(s), len(ph))


def fx_shimmer(s):
    dur = 1.8
    x = np.zeros(int(dur * SR))
    notes = [77, 81, 84, 89, 88, 84, 81, 89]
    r = rng('sh', s)
    for k, n_ in enumerate(notes):
        i = int((k * 0.11 + r.uniform(0, 0.03)) * SR)
        m = mallet(note_hz(n_), 0.9, s + k) * (0.7 - k * 0.05)
        x[i:i + len(m)] += m[:len(x[i:i + len(m)])]
    return x + 0.15 * bp(noise(dur, s), 5000, 9000) * env(len(x), 0.2, 0.5)


def fx_bikebell(s):
    dur = 0.9
    x = np.zeros(int(dur * SR))
    for k in range(2):
        b = partials([2730, 4100, 6120], [1, 0.5, 0.25], [0.35, 0.2, 0.1], 0.6, s + k)
        b *= env(len(b), 0.001, 9) * (1 + 0.4 * np.sin(2 * np.pi * 28 * tt(0.6)))
        i = int(k * 0.16 * SR)
        x[i:i + len(b)] += b[:len(x[i:i + len(b)])] * (1 - 0.3 * k)
    return x


def fx_freewheel(s):
    dur = 1.0
    x = np.zeros(int(dur * SR))
    tc = 0.0
    k = 0
    while tc < dur - 0.02:
        c = hp(noise(0.006, s * 10 + k), 3000) * env(int(0.006 * SR), 0.0002, 0.002)
        i = int(tc * SR)
        x[i:i + len(c)] += c[:len(x[i:i + len(c)])]
        tc += 0.03 + 0.04 * tc
        k += 1
    return x


def fx_giggle(s):
    dur = 0.9
    t = tt(dur)
    f = 330 * (1 - 0.25 * t / dur)
    src = np.sin(np.cumsum(2 * np.pi * f / SR)) + 0.3 * noise(dur, s)
    pulses = np.clip(np.sin(2 * np.pi * 7 * t), 0, 1) ** 2
    x = (bp(src, 600, 1400) + 0.5 * bp(src, 2000, 3000)) * pulses
    return x * env(len(t), 0.01, 0.5)


def fx_step(s):
    dur = 0.2
    x = lp(noise(dur, s), 500) * env(int(dur * SR), 0.002, 0.05)
    return x + 0.4 * np.sin(2 * np.pi * 70 * tt(dur)) * env(int(dur * SR), 0.002, 0.04)


def fx_kick(s):
    x = fx_slap(s) * 0.7
    return x + 0.5 * fit(A.fx_thud(s), len(x))


def fx_sob(s):
    dur = 0.9
    t = tt(dur)
    f = 300 * (1 - 0.18 * t / dur) * (1 + 0.04 * np.sin(2 * np.pi * 9 * t))
    src = np.sin(np.cumsum(2 * np.pi * f / SR)) * 0.5 + noise(dur, s) * 0.7
    x = bp(src, 400, 1600) * (0.4 + 0.6 * np.clip(np.sin(2 * np.pi * 3 * t), 0, 1))
    return x * bell_env(len(t))


def fx_grab(s):
    n = int(0.35 * SR)
    return fit(A.fx_leather(s), n) * env(n, 0.003, 0.12)


def fx_drip(s):
    ph, _ = sweep(1100, 2400, 0.05)
    x = np.zeros(int(0.5 * SR))
    x[:len(ph)] += np.sin(ph) * env(len(ph), 0.001, 0.03)
    x += 0.3 * partials([2400, 3600], [1, 0.4], [0.12, 0.06], 0.5, s)
    return x


def fx_clack(s):
    dur = 0.35
    x = partials([820, 1310, 2200], [1, 0.6, 0.3], [0.08, 0.05, 0.03], dur, s)
    x[:int(0.01 * SR)] += hp(noise(0.01, s), 1500)
    return x + 0.4 * fit(A.fx_thud(s), len(x))


def fx_honk(s):
    dur = 0.5
    t = tt(dur)
    x = np.zeros(len(t))
    for k, (a, b) in enumerate(((0, 0.18), (0.24, 0.5))):
        m = (t >= a) & (t < b)
        seg = np.sign(np.sin(2 * np.pi * 410 * t)) + np.sign(np.sin(2 * np.pi * 516 * t))
        x += seg * m
    return lp(x, 2200) * 0.5


def fx_drive(s):
    dur = 2.4
    t = tt(dur)
    rate = 17 + 22 * (t / dur) ** 0.7
    ph = np.cumsum(rate / SR)
    pulses = (np.sin(2 * np.pi * ph) > 0.5).astype(float)
    x = lp(pulses, 260) + 0.4 * lp(noise(dur, s), 220)
    return x * np.clip(np.minimum(t / 0.1, 1) * (1 - t / dur) ** 1.2, 0, 1)


def fx_spin(s):
    dur = 1.3
    t = tt(dur)
    f = 260 + 380 * np.sin(np.pi * t / dur * 0.5)
    src = 2 * ((np.cumsum(f / SR)) % 1.0) - 1
    x = lp(src, 1400) * 0.5 + 0.4 * bp(noise(dur, s), 2000, 6000)
    return x * bell_env(len(t))


FX = dict(A.FX)
FX.update({k[3:]: v for k, v in globals().items() if k.startswith('fx_')})


# ------------------------------------------------------------------ beds
def bed_snow(dur):
    t = tt(dur)
    x = lp(noise(dur, 'wind'), 500) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.15 * t))
    x += 0.15 * bp(noise(dur, 'wh'), 1800, 2400) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.31 * t))
    return x


def bed_ticks_slow(dur):
    n = int(dur * SR)
    x = np.zeros(n)
    k = 0
    tc = 0.1
    while tc < dur - 0.1:
        c = A.fx_tap(k) * (0.6 if k % 2 else 1.0)
        i = int(tc * SR)
        x[i:i + len(c)] += c[:len(x[i:i + len(c)])]
        tc += 0.5
        k += 1
    return x


BEDS = set(A.BEDS) | {'snowbed', 'ticks_slow'}
BED_FN = dict(A.BED_FN, snowbed=bed_snow, ticks_slow=bed_ticks_slow)
BED_LEVEL = dict(A.BED_LEVEL, snowbed=0.3, ticks_slow=0.25)


# ------------------------------------------------------------------ score
def pad(midis, dur, seed=0):
    t = tt(dur)
    x = np.zeros(len(t))
    for k, m in enumerate(midis):
        f = note_hz(m)
        for d in (-0.15, 0.0, 0.16):
            x += np.sin(2 * np.pi * f * (1 + d / 100) * t + k) * (1.0 if d == 0 else 0.5)
            x += 0.25 * np.sin(4 * np.pi * f * (1 + d / 100) * t)
    e = np.clip(np.minimum(t / 0.9, (dur - t) / 1.0), 0, 1)
    return lp(x, 1800) * e / len(midis)


def score(total, starts):
    """Night music box and plucks; the memories get a bright music-box tune, the tears a slow pad,
    and the morning a small waltz that ends on a soft F chord."""
    n = int(total * SR)
    x = np.zeros((n, 2))

    def put(sig, t0, pan=0.0, g=1.0):
        i = int(t0 * SR)
        if i >= n or i < 0:
            return
        m = min(len(sig), n - i)
        x[i:i + m, 0] += sig[:m] * g * (1 - pan) * 0.5
        x[i:i + m, 1] += sig[:m] * g * (1 + pan) * 0.5

    T_ = [s / FPS for s in starts]
    s_night, s_work, s_mem, s_emo, s_end, s_last = T_[2], T_[7], T_[10], T_[13], T_[18], T_[21]
    # 1. the smooth panel: a held low drone, a bright ding when the stripes snap on
    put(pad([41, 48, 53], s_night + 0.6, 1), 0.0, 0, 0.5)
    lamp = T_[1] + 18 / FPS
    for k, m in enumerate((77, 84, 89)):
        put(mallet(note_hz(m), 1.4, 50 + k), lamp + k * 0.05, 0.2 * (k - 1), 0.5)
    # 2. night arrival: slow mallet arpeggios, D minor -> Bb -> F -> C
    beat = 60 / 76 / 2
    arps = [[62, 65, 69, 74], [58, 62, 65, 70], [53, 57, 60, 65], [55, 60, 64, 67]]
    k = 0
    t = s_night + 0.3
    while t < s_work - 0.3:
        ch_ = arps[(k // 8) % 4]
        put(mallet(note_hz(ch_[[0, 1, 2, 3, 2, 1, 2, 3][k % 8]] + 12), 0.9, k), t, 0.3 * math.sin(k), 0.22)
        if k % 8 == 0:
            put(pluck(note_hz(ch_[0] - 24), 1.4, 0.2, 0.997, k), t, -0.2, 0.45)
        t += beat
        k += 1
    # 3. the lamp and the chalk: light pizzicato, curious
    beat = 60 / 104 / 2
    line = [50, 57, 53, 57, 50, 57, 55, 57, 50, 57, 53, 57, 49, 57, 52, 57]
    k = 0
    t = s_work + 0.1
    while t < s_mem - 0.2:
        put(pluck(note_hz(line[k % 16]), 0.4, 0.3, 0.994, 300 + k), t, -0.2, 0.45 if k % 2 == 0 else 0.28)
        t += beat
        k += 1
    # 4. memories: music-box tune in F over soft arps
    q_ = 60 / 92
    mel = [(77, 1), (76, .5), (74, .5), (72, 1), (69, 1), (70, 1), (72, .5), (74, .5), (72, 2),
           (74, 1), (72, .5), (70, .5), (69, 1), (65, 1), (67, 1), (69, .5), (70, .5), (69, 2)]
    t = s_mem + 0.05
    for j, (m, d) in enumerate(mel):
        if t > s_emo - 0.3:
            break
        put(mallet(note_hz(m + 12), 1.1, 400 + j), t, 0.25, 0.42)
        put(mallet(note_hz(m), 0.8, 450 + j), t, -0.25, 0.12)
        t += d * q_
    bass = [41, 38, 46, 48]
    t = s_mem + 0.05
    k = 0
    while t < s_emo - 0.4:
        put(pluck(note_hz(bass[(k // 4) % 4]), 1.3, 0.25, 0.997, 500 + k), t, -0.2, 0.32 if k % 4 == 0 else 0.0)
        ch_ = [bass[(k // 4) % 4] + 24 + i for i in (0, 4, 7)] if bass[(k // 4) % 4] not in (38,) else [62, 65, 69]
        put(mallet(note_hz(ch_[k % 3] + 12), 0.6, 520 + k), t + q_ / 2, 0.4, 0.1)
        t += q_
        k += 1
    # 5. tears and the snow: slow pad chords, the tune an octave down, sparse
    chords = [[50, 57, 62, 65], [46, 53, 58, 62], [41, 48, 53, 57], [48, 55, 60, 64]]
    seg = (s_end - s_emo) / 4
    for i, c_ in enumerate(chords):
        put(pad(c_, seg + 1.2, 600 + i), s_emo + i * seg - 0.3, 0.1 * (i % 2 * 2 - 1), 0.55)
    q2 = 60 / 66
    t = s_emo + 0.4
    for j, (m, d) in enumerate(mel[:9]):
        if t > s_end - 0.5:
            break
        put(mallet(note_hz(m), 1.6, 700 + j), t, 0.2, 0.3)
        t += d * q2 * 1.2
    # 6. morning waltz in F, then the last chord on the lunchbox
    q3 = 60 / 132
    bars = [(41, [65, 69, 72]), (36, [64, 67, 70]), (38, [65, 69, 74]), (36, [64, 67, 72])]
    t = s_end + 0.1
    k = 0
    while t < s_last + 1.0:
        b_, ch_ = bars[(k // 3) % 4]
        if k % 3 == 0:
            put(pluck(note_hz(b_), 0.8, 0.3, 0.995, 800 + k), t, -0.2, 0.42)
        else:
            for j, c_ in enumerate(ch_):
                put(pluck(note_hz(c_), 0.3, 0.6, 0.99, 900 + k * 10 + j), t, 0.25, 0.12)
        t += q3
        k += 1
    t = s_last + 0.6
    for j, (m, d) in enumerate(mel[:9]):
        if t > total - 2.6:
            break
        put(mallet(note_hz(m + 12), 1.3, 1000 + j), t, 0.25, 0.34)
        t += d * 60 / 80
    end = total - 2.3
    for k, m in enumerate((53, 57, 60, 65, 69, 72, 77)):
        put(mallet(note_hz(m + 12 if m > 60 else m + 12), 2.4, 1100 + k), end + k * 0.09, 0.3 * math.sin(k), 0.3)
    put(pluck(note_hz(29), 2.2, 0.2, 0.997, 1200), end, -0.1, 0.55)
    put(pad([41, 48, 57, 65], 2.4, 1201), end - 0.2, 0, 0.35)
    return x


# ------------------------------------------------------------------ mix
def main():
    starts = []
    g = 0
    for s in SHOTS:
        starts.append(g)
        g += s.dur
    total = g / FPS
    n = int(round(total * SR))
    mix = np.zeros((n, 2))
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
        e = lp(np.r_[np.zeros(4800), e, np.zeros(4800)], 4.0)[4800:4800 + n]
        g_ = BED_LEVEL[name] * e
        mix[:, 0] += sig * g_
        mix[:, 1] += np.roll(sig, 240) * g_
    # keep the effects sparse (about 8-10 per 10 s): the transition whoosh plus the loudest one or two cues per shot
    keep = set()
    for i, s in enumerate(SHOTS):
        cues = [(vol, k) for k, (f, name, vol) in enumerate(s.sfx) if name not in BEDS and name != 'whoosh']
        budget = 1 if s.dur < 90 else 2
        keep |= {(i, k) for _, k in sorted(cues, reverse=True)[:budget]}
        keep |= {(i, k) for k, (f, name, vol) in enumerate(s.sfx) if name == 'whoosh'}
    sfx_bus = np.zeros((n, 2))
    count = 0
    for i, s in enumerate(SHOTS):
        for k, (f, name, vol) in enumerate(s.sfx):
            if name in BEDS or (i, k) not in keep:
                continue
            seed = 2000 + i * 100 + k
            sig = norm(FX[name](seed)) * vol * 0.55
            t0 = (starts[i] + f) / FPS
            if name in ('whoosh', 'whoosh_s'):
                t0 -= len(sig) / SR * 0.5
            ia = max(0, int(t0 * SR))
            m = min(len(sig), n - ia)
            pan = rng('pan', seed).uniform(-0.35, 0.35)
            g = 0.8 if name == 'whoosh' else 1.0
            sfx_bus[ia:ia + m, 0] += sig[:m] * (1 - pan) * g
            sfx_bus[ia:ia + m, 1] += sig[:m] * (1 + pan) * g
            count += 1
    mus = score(total, starts) * 0.34
    # a small room: short decaying-noise reverb so the synthetic sounds sit in a space instead of in a vacuum
    from scipy.signal import fftconvolve
    ir_t = tt(0.7)
    for ch_ in range(2):
        ir = lp(noise(0.7, 'ir%d' % ch_), 5000) * np.exp(-ir_t / 0.16)
        ir /= np.sqrt((ir ** 2).sum())
        wet = fftconvolve(sfx_bus[:, ch_] + 0.6 * mus[:, ch_], ir)[:n]
        mix[:, ch_] += sfx_bus[:, ch_] * 0.9 + mus[:, ch_] + 0.22 * wet
    # faint tape hiss and wow, like an old print
    mix += 0.004 * lp(hp(noise(total, 'hiss'), 2000), 9000)[:n, None]
    mix = lp(mix.T, 14000).T
    mix = np.tanh(mix * 1.3) / np.tanh(1.3)
    mix = mix / np.abs(mix).max() * 0.89
    rms = 20 * np.log10(np.sqrt((mix ** 2).mean()) + 1e-9)
    path = os.path.join(ROOT2, 'out', 'audio.wav')
    pcm = (mix * 32767).astype('<i2')
    with wave.open(path, 'wb') as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    print(f'wrote {path}: {total:.2f}s, {count} one-shots, {len(gates)} beds, rms {rms:.1f} dBFS')


if __name__ == '__main__':
    main()
