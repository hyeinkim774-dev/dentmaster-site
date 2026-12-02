import sys, json, os, io, glob
sys.path.insert(0, 'scripts')
import pair_photos as P, naver_sync as N
from PIL import Image
os.makedirs('test/pairs', exist_ok=True)
for p in sorted(glob.glob('test/html/*.html')):
    no = p.split('/')[-1][:-5]
    r = P.pick_pair(open(p, encoding='utf-8', errors='replace').read())
    if not r: print(no, 'none'); continue
    for k in ('before', 'after'):
        try:
            N.save_image(r[k], 'test/pairs/%s_%s.jpg' % (no, k[0]))
            im = Image.open('test/pairs/%s_%s.jpg' % (no, k[0])); im.thumbnail((360, 360)); im.save('test/pairs/%s_%s.jpg' % (no, k[0]), quality=80)
            print(no, k, 'ok')
        except Exception as e:
            print(no, k, 'fail', e)
