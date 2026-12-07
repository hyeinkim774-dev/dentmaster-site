"""Render: shots -> per-shot MP4 (with transition frames) -> concat -> mux audio.

usage:
  python3 render.py stills [shot ...]     # one representative still per shot + contact sheet
  python3 render.py frames SH f0 f1 step  # debug frames of one shot
  python3 render.py shots [idx ...]       # encode shot clips (parallel)
  python3 render.py final                 # concat + audio
"""
import math
import os
import subprocess
import sys
import time
from multiprocessing import Pool

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

import _ep1
from _ep1 import ROOT2 as ROOT
from engine import W, H, FPS, Post, draw, subtitle
from shots import SHOTS

OUT = os.path.join(ROOT, 'out')
SHOT_DIR = os.path.join(OUT, 'shots')
STILL_DIR = os.path.join(OUT, 'stills')
for d in (OUT, SHOT_DIR, STILL_DIR):
    os.makedirs(d, exist_ok=True)

STARTS = []
_t = 0
for s in SHOTS:
    STARTS.append(_t)
    _t += s.dur
TOTAL = _t

SUBS = []
for s, g0 in zip(SHOTS, STARTS):
    t = g0
    for text, n in s.chunks:
        SUBS.append((t, t + n, text))
        t += n


def sub_at(g):
    for a, b, text in SUBS:
        if a <= g < b:
            return text, g - a
    return None, 0


OUT_T = {'zoom': ([1.05, 1.14, 1.3], [0.04, 0.1, 0.18], [0, 0, 0]),
         'soft': ([1.02, 1.06, 1.12], [0.03, 0.07, 0.12], [1, 3, 6]),
         'blur': ([1.02, 1.05, 1.1], [0.0, 0.03, 0.06], [4, 9, 16]),
         'none': ([1, 1, 1], [0, 0, 0], [0, 0, 0])}
IN_T = {'zoom': ([1.26, 1.1, 1.03], [0.16, 0.08, 0.03], [0, 0, 0]),
        'soft': ([1.1, 1.05, 1.02], [0.1, 0.05, 0.02], [5, 2.5, 1]),
        'blur': ([1.08, 1.04, 1.01], [0.05, 0.02, 0.0], [14, 7, 2.5]),
        'none': ([1, 1, 1], [0, 0, 0], [0, 0, 0])}


def trans_params(i, f):
    s = SHOTS[i]
    if f < 3 and i > 0:
        z, zb, gb = IN_T[s.trans]
        return z[f], zb[f], gb[f]
    k = f - (s.dur - 3)
    if k >= 0 and i < len(SHOTS) - 1:
        z, zb, gb = OUT_T[SHOTS[i + 1].trans]
        return z[k], zb[k], gb[k]
    return 1.0, 0.0, 0.0


def zoom_img(img, z):
    if abs(z - 1) < 1e-3:
        return img
    w, h = int(W * z), int(H * z)
    im = img.resize((w, h), Image.BILINEAR)
    l, t = (w - W) // 2, (h - H) // 2
    return im.crop((l, t, l + W, t + H))


_POST = None


def render_frame(i, f, with_sub=True, check=None):
    global _POST
    if _POST is None:
        _POST = Post()
    shot = SHOTS[i]
    items, cam, fx = shot.frame(f)
    canvas = Image.new('RGBA', (W, H), (255, 0, 255, 255))
    for sp, M, op, blur in items:
        draw(canvas, sp, M, op, blur)
    img = canvas.convert('RGB')
    if check is not None:
        a = np.asarray(img)
        bad = int(((a[..., 0] == 255) & (a[..., 1] == 0) & (a[..., 2] == 255)).sum())
        if bad > 50:
            check.append((i, f, bad))
    z, zb, gb = trans_params(i, f)
    img = zoom_img(img, z)
    if gb > 0:
        img = img.filter(ImageFilter.GaussianBlur(gb))
    g = STARTS[i] + f
    img = _POST(img, g, zoomblur=zb, flash=fx.get('flash', 0.0))
    if with_sub:
        text, age = sub_at(g)
        img = subtitle(img, text, age)
    return img


def encode_shot(i):
    t0 = time.time()
    s = SHOTS[i]
    path = os.path.join(SHOT_DIR, f'sh{i + 1:02d}.mp4')
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r',
           str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p',
           '-threads', '2', path + '.tmp.mp4']
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    check = []
    for f in range(s.dur):
        img = render_frame(i, f, check=check)
        p.stdin.write(img.tobytes())
    p.stdin.close()
    p.wait()
    os.replace(path + '.tmp.mp4', path)
    msg = f'shot {i + 1:02d} {s.dur}f in {time.time() - t0:.0f}s'
    if check:
        msg += f'  UNCOVERED: {check[:5]} (+{len(check)})'
    print(msg, flush=True)
    return msg


KEY = {0: 40, 1: 50, 2: 45, 3: 40, 4: 40, 5: 35, 6: 20, 7: 85, 8: 58, 9: 45, 10: 60, 11: 58, 12: 30, 13: 46,
       14: 80, 15: 60, 16: 20, 17: 30, 18: 56, 19: 60, 20: 40, 21: 100}


def stills(which=None):
    idx = which if which else range(len(SHOTS))
    tiles = []
    for i in idx:
        t0 = time.time()
        f = KEY.get(i, SHOTS[i].dur // 2)
        check = []
        img = render_frame(i, f, check=check)
        img.save(os.path.join(STILL_DIR, f'sh{i + 1:02d}.png'))
        print(f'still {i + 1:02d} f{f} {time.time() - t0:.1f}s', 'UNCOVERED' if check else '', flush=True)
        tiles.append((i, img))
    if which is None:
        contact(tiles)


def contact(tiles):
    cols, tw, th = 5, 324, 576
    rows = math.ceil(len(tiles) / cols)
    pad, head = 14, 54
    sheet = Image.new('RGB', (cols * (tw + pad) + pad, rows * (th + pad + head) + pad + 60), (24, 16, 12))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('/usr/share/fonts/truetype/nanum/NanumSquareRoundEB.ttf', 30)
    small = ImageFont.truetype('/usr/share/fonts/truetype/nanum/NanumSquareRoundB.ttf', 22)
    d.text((pad, 14), '손바닥 자국 — 장면 모음판', font=font, fill=(255, 226, 26))
    for k, (i, img) in enumerate(tiles):
        r, c = divmod(k, cols)
        x = pad + c * (tw + pad)
        y = 60 + pad + r * (th + pad + head)
        d.text((x, y), f'{i + 1:02d}  {SHOTS[i].name}', font=small, fill=(240, 228, 200))
        sheet.paste(img.resize((tw, th), Image.LANCZOS), (x, y + head - 10))
    sheet.save(os.path.join(OUT, 'contact_sheet.png'))


def sheet():
    tiles = [(i, Image.open(os.path.join(STILL_DIR, f'sh{i + 1:02d}.png'))) for i in range(len(SHOTS))]
    contact(tiles)


def preview_shot(i):
    """Half-size, 15 fps preview of one shot (every 2nd frame), no audio."""
    t0 = time.time()
    s = SHOTS[i]
    path = os.path.join(SHOT_DIR, f'pv{i + 1:02d}.mp4')
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W // 2}x{H // 2}',
           '-r', str(FPS // 2), '-i', '-', '-c:v', 'libx264', '-crf', '22', '-preset', 'fast', '-pix_fmt', 'yuv420p',
           '-threads', '1', path]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in range(0, s.dur - (s.dur % 2), 2):
        img = render_frame(i, f).resize((W // 2, H // 2), Image.LANCZOS)
        p.stdin.write(img.tobytes())
    p.stdin.close()
    p.wait()
    print(f'preview {i + 1:02d} in {time.time() - t0:.0f}s', flush=True)


def preview():
    idx = sorted(range(len(SHOTS)), key=lambda i: -SHOTS[i].dur)
    with Pool(4) as pool:
        for _ in pool.imap_unordered(preview_shot, idx):
            pass
    lst = os.path.join(OUT, 'concat_pv.txt')
    with open(lst, 'w') as fh:
        for i in range(len(SHOTS)):
            fh.write(f"file '{os.path.join(SHOT_DIR, f'pv{i + 1:02d}.mp4')}'\n")
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy',
                    '-movflags', '+faststart', os.path.join(OUT, 'preview_nosound.mp4')], check=True)
    print('wrote preview')


def frames(i, f0, f1, step):
    for f in range(f0, f1, step):
        img = render_frame(i, f)
        img.save(os.path.join(STILL_DIR, f'dbg_sh{i + 1:02d}_{f:03d}.png'))
        print('frame', f, flush=True)


def final():
    lst = os.path.join(OUT, 'concat.txt')
    with open(lst, 'w') as fh:
        for i in range(len(SHOTS)):
            fh.write(f"file '{os.path.join(SHOT_DIR, f'sh{i + 1:02d}.mp4')}'\n")
    video = os.path.join(OUT, 'video_noaudio.mp4')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', video],
                   check=True)
    audio = os.path.join(OUT, 'audio.wav')
    final = os.path.join(OUT, 'handprint.mp4')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', video, '-i', audio, '-map', '0:v', '-map', '1:a',
                    '-c:v', 'copy', '-af', 'loudnorm=I=-15:TP=-1.5:LRA=11', '-ar', '48000', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', final],
                   check=True)
    print('wrote', final)


if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'stills':
        which = [int(x) - 1 for x in sys.argv[2:]] or None
        stills(which)
    elif mode == 'frames':
        frames(int(sys.argv[2]) - 1, int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]))
    elif mode == 'shots':
        idx = [int(x) - 1 for x in sys.argv[2:]] or list(range(len(SHOTS)))
        idx.sort(key=lambda i: -SHOTS[i].dur)
        with Pool(4) as pool:
            for m in pool.imap_unordered(encode_shot, idx):
                pass
    elif mode == 'final':
        final()
    elif mode == 'sheet':
        sheet()
    elif mode == 'preview':
        preview()
    print('total frames', TOTAL, f'({TOTAL / FPS:.1f}s)')
