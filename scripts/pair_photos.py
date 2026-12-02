"""네이버 블로그 수리 글에서 수리 전 · 수리 후 사진 한 쌍을 골라요.

확실한 짝을 못 찾으면 None 을 돌려줘요(그러면 대표 사진 1장으로 넣어요).
고르는 순서
 1. 'Before & After' · '전후' 칸에 나란히 붙은 두 장(사진 묶음) → 왼쪽 수리 전, 오른쪽 수리 후
    (파일 이름에 '_전' · '_후'가 있으면 그걸 따라요)
 2. 사진 설명이 '수리 전' / '수리 후' 로 달린 사진
 3. 입고 · 손상 사진과 완료 · 출고 사진 가운데 같은 자리를 찍은 짝
    (파일 이름이나 설명이 비슷한 사진끼리, 비슷한 게 없으면 짝 없음)
"""
import html as H
import re
import urllib.parse

BEFORE_W = r'수리\s*전|입고|손상|긁힘|긁힌|찌그러|눌림|눌린|찍힘|찢김|쓸림|쓸린|밀림|밀려|변형|자국|벗겨|스크래치|before'
AFTER_W = r'수리\s*후|마친|마무리|완료|출고|결과|복원된|복원을 마친|도색 후|도장 후|after'
WORK_W = r'서페이서|퍼티|마스킹|탈거|분리|부스|조색|연마|바탕|판금하는|작업하는|테이프|건조|장착하는|재장착'
STOP = set('jpg jpeg png type w800 w400 w966 수리 사진 모습 상태 the 전 후 완료 입고 출고 결과'.split())


def _name(url):
    p = urllib.parse.unquote(url.split('?')[0].rsplit('/', 1)[-1])
    return re.sub(r'\.(jpe?g|png|gif|webp)$', '', p, flags=re.I)


def components(page):
    """본문을 순서대로: ('T', 글) / ('G', [사진들], 설명) / ('I', 사진, 설명)"""
    a = page.find('se-main-container')
    s = page[a:] if a > 0 else page
    out = []
    parts = re.split(r'(?=<div class="se-component se-)', s)
    for body in parts:
        m = re.match(r'<div class="se-component (se-[a-zA-Z]+)', body)
        if not m:
            continue
        kind = m.group(1)
        if kind in ('se-image', 'se-imageGroup', 'se-imageStrip'):
            imgs = []
            for x in re.finditer(r'data-lazy-src="([^"]+)"|<img[^>]+src="(https://[^"]*pstatic[^"]+)"', body):
                u = H.unescape(x.group(1) or x.group(2))
                if u not in imgs and 'static' not in u.split('/')[2][:6]:
                    imgs.append(u)
            cap = ' '.join(re.sub(r'<[^>]+>', ' ', H.unescape(c)) for c in re.findall(r'se-caption[^>]*>(.*?)</div>', body, re.S))
            cap = re.sub(r'\s+', ' ', cap).strip()
            if not imgs:
                continue
            if kind == 'se-image' or len(imgs) == 1:
                out.append(('I', imgs[0], cap))
            else:
                out.append(('G', imgs, cap))
        else:
            t = re.sub(r'<[^>]+>', ' ', body[body.find('>') + 1:])
            t = re.sub(r'\s+', ' ', H.unescape(t)).strip()
            if t:
                out.append(('T', t, ''))
    return out


def _tokens(s):
    s = re.sub(r'[_\-().,·—/]+', ' ', s.lower())
    return {w for w in s.split() if len(w) >= 2 and w not in STOP and not w.isdigit()}


def _sim(a, b):
    na, nb = _name(a[1]), _name(b[1])
    score = 0.0
    # 파일 이름 끝부분이 같으면(예: '…도어_사선' / '…도어_사선') 강한 신호
    ta, tb = re.split(r'[_\s]', na), re.split(r'[_\s]', nb)
    if len(na) >= 3 and len(nb) >= 3 and not re.fullmatch(r'[0-9a-f\-]{20,}|\d{8}_\d{6}.*', na) and not re.fullmatch(r'[0-9a-f\-]{20,}|\d{8}_\d{6}.*', nb):
        if ta[-1] and ta[-1] == tb[-1] and len(ta[-1]) >= 2:
            score += 3
        score += len(_tokens(na) & _tokens(nb))
    score += 0.7 * len(_tokens(a[2]) & _tokens(b[2]))
    return score


def pick_pair(page):
    comp = components(page)
    if not comp:
        return None
    # 1) 나란히 붙은 두 장
    for i, c in enumerate(comp):
        if c[0] != 'G' or len(c[1]) < 2:
            continue
        near = ' '.join(x[1] if x[0] == 'T' else x[2] for x in comp[max(0, i - 2):i]) + ' ' + c[2]
        names = [_name(u) for u in c[1][:2]]
        by_name = re.search(r'(^|_)전$', names[0]) and re.search(r'(^|_)후$', names[1])
        swapped = re.search(r'(^|_)후$', names[0]) and re.search(r'(^|_)전$', names[1])
        if by_name or swapped or re.search(r'before|after|전\s*[·/&,]?\s*후|비교', near, re.I):
            a, b = c[1][0], c[1][1]
            if swapped:
                a, b = b, a
            return {'before': a, 'after': b, 'how': '나란히 붙은 전후 사진'}

    imgs = []  # (순서, 사진, 설명)
    for i, c in enumerate(comp):
        if c[0] == 'I':
            imgs.append((i, c[1], c[2]))
        elif c[0] == 'G':
            for u in c[1]:
                imgs.append((i, u, c[2]))
    if len(imgs) < 3:
        return None
    hero = imgs[0]

    # 2) 설명이 '수리 전' · '수리 후'
    bs = [x for x in imgs if re.fullmatch(r'\s*(수리\s*전|before)\s*', x[2], re.I)]
    as_ = [x for x in imgs if re.fullmatch(r'\s*(수리\s*후|after)\s*', x[2], re.I)]
    if bs and as_:
        best = None
        for b in bs:
            for a in as_:
                s = _sim(b, a) - 0.01 * abs(a[0] - b[0])
                if best is None or s > best[0]:
                    best = (s, b, a)
        return {'before': best[1][1], 'after': best[2][1], 'how': "설명이 '수리 전/후'인 사진"}

    # 3) 입고·손상 사진 ↔ 완료·출고 사진, 같은 자리끼리
    def label(x):
        t = x[2] + ' ' + _name(x[1])
        if re.search(WORK_W, t):
            return 'work'
        if re.search(AFTER_W, t, re.I):
            return 'after'
        if re.search(BEFORE_W, t, re.I):
            return 'before'
        return ''
    lab = [(x, label(x)) for x in imgs[1:]]
    first_work = next((k for k, (x, l) in enumerate(lab) if l == 'work'), None)
    befores = [x for k, (x, l) in enumerate(lab) if l == 'before' and (first_work is None or k < first_work)]
    afters = [x for k, (x, l) in enumerate(lab) if l == 'after' and (first_work is None or k > first_work)]
    if not afters and re.search(AFTER_W, hero[2]):
        afters = [hero]
    best = None
    for b in befores:
        for a in afters:
            s = _sim(b, a)
            if best is None or s > best[0]:
                best = (s, b, a)
    if best and best[0] >= 2:
        return {'before': best[1][1], 'after': best[2][1], 'how': '같은 자리 입고·완료 사진'}
    return None
