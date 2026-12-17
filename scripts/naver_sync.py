#!/usr/bin/env python3
"""네이버 블로그 3곳의 새 수리 글을 data/auto.json 과 img/auto/ 에 넣어요.

GitHub Actions 가 하루 한 번(저녁 6시) 실행해요(.github/workflows/naver-sync.yml).
- 피드: rss.blog.naver.com/<블로그>.xml
- 수리 글만 넣어요. 정보성 글(제목에 차종이 없거나 '3가지'·'차이'·'방법' 같은 표현)은 빼요.
  다만 제목에 '사례'가 있으면 수리 글로 봐요.
- 사진은 글의 대표 사진(og:image)을 img/auto/<글번호>.jpg 로 받아 둬요(블로그 새 글 목록용).
- 수리 사례 카드용으로 수리 전 · 수리 후 사진 한 쌍을 찾아 <글번호>_b.jpg · _a.jpg 로 받아요
  (scripts/pair_photos.py). 확실한 짝이 없으면 대표 사진 1장으로 보여요.
- data/auto.json 의 since 날짜부터 올라온 글만 봐요. 관리자 '블로그 글'에 직접 넣은 글(site.json posts)은 빼요.
  '수리 사례'로만 넣은 글은 그대로 둬요. 메인 '대표 수리 사례' · '블로그 새 글'에 새 글로 계속 보여야 해서요.
"""
import email.utils
import json
import os
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET
from html import unescape

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AUTO = os.path.join(ROOT, 'data', 'auto.json')
IMG_DIR = os.path.join(ROOT, 'img', 'auto')

BLOGS = {  # 매장 키: (블로그 아이디, 매장 이름)
    'gangnam': ('dentmaster7', '강남점'),
    'seocho': ('dentseocho', '서초점'),
    'dongtan': ('dent_dt', '동탄점'),
}
UA = 'Mozilla/5.0 (Linux; Android 14) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126 Mobile Safari/537.36'

# 브랜드 이름(제목에 그대로 나오면 우선)
BRANDS = [
    ('벤츠', r'벤츠|메르세데스|마이바흐|mercedes|maybach|\bamg\b'),
    ('BMW', r'bmw|비엠더블유|비엠'),
    ('아우디', r'아우디|audi'),
    ('폭스바겐', r'폭스바겐|volkswagen|\bvw\b'),
    ('포르쉐', r'포르쉐|porsche'),
    ('마세라티', r'마세라티|maserati'),
    ('벤틀리', r'벤틀리|bentley'),
    ('롤스로이스', r'롤스로이스|rolls'),
    ('람보르기니', r'람보르기니|lamborghini'),
    ('페라리', r'페라리|ferrari'),
    ('맥라렌', r'맥라렌|mclaren'),
    ('볼보', r'볼보|volvo'),
    ('폴스타', r'폴스타|polestar'),
    ('테슬라', r'테슬라|tesla'),
    ('제네시스', r'제네시스|genesis'),
    ('현대', r'현대|hyundai'),
    ('기아', r'기아|\bkia\b'),
    ('렉서스', r'렉서스|lexus'),
    ('토요타', r'토요타|도요타|toyota'),
    ('혼다', r'혼다|honda'),
    ('닛산', r'닛산|nissan'),
    ('인피니티', r'인피니티|infiniti'),
    ('랜드로버', r'랜드로버|레인지로버|land ?rover|range ?rover'),
    ('재규어', r'재규어|jaguar'),
    ('미니', r'미니 ?(?:쿠퍼|컨트리맨|클럽맨)|\bmini\b'),
    ('포드', r'포드|ford'),
    ('링컨', r'링컨|lincoln'),
    ('지프', r'지프|jeep'),
    ('캐딜락', r'캐딜락|cadillac'),
    ('쉐보레', r'쉐보레|chevrolet'),
    ('푸조', r'푸조|peugeot'),
    ('KGM', r'쌍용|kgm|토레스'),
]
# 브랜드 이름 없이 모델명만 있을 때
MODELS = [
    ('벤츠', r'\b(?:gla|glb|glc|gle|gls|cla|cls|eqe|eqs|eqa|eqb|amg|[ces] ?\d{3}d?|[ces]클래스)\b|[ces]클래스|s580|e300|c200'),
    ('BMW', r'\b(?:x[1-7]|i[3-8x]|ix|m[2-8]|z4|[1-8]\d{2}[id])\b|[1-8]시리즈'),
    ('아우디', r'\b(?:a[3-8]|q[2-8]|rs ?\d|s[3-8]|e-?tron|tt)\b'),
    ('포르쉐', r'카이엔|마칸|파나메라|타이칸|박스터|카이맨|\b911\b|cayenne|macan|panamera|taycan|boxster'),
    ('마세라티', r'기블리|르반떼|콰트로포르테|그레칼레|ghibli|levante'),
    ('벤틀리', r'플라잉 ?스퍼|벤테이가|컨티넨탈|flying ?spur|bentayga'),
    ('테슬라', r'모델 ?[3sxy]\b|사이버트럭|model ?[3sxy]\b'),
    ('제네시스', r'\b(?:g70|g80|g90|gv60|gv70|gv80|eq900)\b'),
    ('볼보', r'\b(?:xc40|xc60|xc90|s60|s90|v60|v90|ex30|ex90|c40)\b'),
    ('랜드로버', r'디펜더|디스커버리|이보크|벨라|defender|discovery|evoque|velar'),
    ('지프', r'체로키|랭글러|그랜드 ?체로키|wrangler|cherokee'),
    ('포드', r'익스플로러|머스탱|브롱코|explorer|mustang|bronco'),
    ('폭스바겐', r'제타|골프|티구안|아테온|투아렉|jetta|golf|tiguan|arteon'),
    ('렉서스', r'\b(?:es|rx|nx|ux|ls|lx)\s?\d{3}h?\b'),
    ('닛산', r'알티마|맥시마|altima'),
    ('현대', r'그랜저|쏘나타|아반떼|팰리세이드|싼타페|투싼|아이오닉|캐스퍼|코나|스타리아'),
    ('기아', r'카니발|쏘렌토|스포티지|k[3589]\b|ev[369]\b|셀토스|모하비|레이'),
]
INFO_WORDS = r'\d\s*가지|차이|방법|이유와|정리|확인할|체크|비용|가격|견적|기준|고르는|팁|q&a|faq|총정리|알아보|란\?|이란'


def http(url, binary=False):
    req = urllib.request.Request(url, headers={'User-Agent': UA, 'Accept-Language': 'ko-KR,ko;q=0.9', 'Referer': 'https://m.blog.naver.com/'})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = r.read()
    return data if binary else data.decode('utf-8', 'replace')


def brand_of(title):
    t = title.split('|')[0].lower()
    best, at = '', 10 ** 9
    for name, rx in BRANDS:  # 제목 안에서 가장 먼저 나오는 브랜드
        m = re.search(rx, t, re.I)
        if m and m.start() < at:
            best, at = name, m.start()
    if best:
        return best
    for name, rx in MODELS:
        if re.search(rx, t, re.I):
            return name
    return ''


def is_case(title, brand):
    if '사례' in title:
        return bool(brand)
    if not brand:
        return False
    head = title.split('|')[0]
    return not re.search(INFO_WORDS, head, re.I)


def work_of(title):
    t = title.split('|')[0]
    kinds = []
    if re.search(r'판금|도색', t):
        kinds.append('판금도색')
    elif '덴트' in t:
        kinds.append('덴트 복원')
    elif re.search(r'도장|칠', t):
        kinds.append('판금도색')
    if re.search(r'휠(?!아치|하우스)', t):
        kinds.insert(0, '휠 복원')
    if '광택' in t and not kinds:
        kinds.append('광택')
    return ' · '.join(kinds)


def short_title(title):
    t = title.split('|')[0].strip()
    t = re.sub(r'^(?:강남|서초|동탄)\s+', '', t)
    t = re.sub(r'^(?:덴트|판금도색|판금|휠복원|휠 복원)\s+', '', t)
    # 앞머리 검색어 한 덩어리(예: '도어 판금,' '덴트,' '도색 포르쉐…')는 카드 제목에서 빼요
    t = re.sub(r'^(?:도어|범퍼|휀더|휠)?\s*(?:덴트|판금도색|판금|도색|부분도색|외형복원)\s*,\s*', '', t)
    t = re.sub(r'^(?:도색|덴트|판금)\s+(?=[가-힣A-Z])', '', t)
    return t.strip(' ,')


def read_feed(store):
    blog, name = BLOGS[store]
    xml = http('https://rss.blog.naver.com/%s.xml' % blog)
    root = ET.fromstring(xml.encode('utf-8'))
    out = []
    for it in root.iter('item'):
        def g(tag):
            e = it.find(tag)
            return (e.text or '').strip() if e is not None and e.text else ''
        link = g('link').split('?')[0]
        m = re.search(r'/(\d{9,})$', link)
        if not m:
            continue
        title = unescape(g('title'))
        try:
            dt = email.utils.parsedate_to_datetime(g('pubDate'))
            date = dt.strftime('%Y.%m.%d')
        except Exception:
            date = ''
        desc = g('description')
        im = re.search(r'<img[^>]+src=["\']([^"\']+)', desc, re.I)
        out.append({'id': m.group(1), 'store': store, 'blog': blog, 'title': title, 'date': date,
                    'url': 'https://blog.naver.com/%s/%s' % (blog, m.group(1)),
                    'thumb': im.group(1) if im else '', 'category': g('category')})
    return out


def cover_url(item):
    """글의 대표 사진 주소(og:image). 못 찾으면 피드 썸네일."""
    try:
        html = http('https://m.blog.naver.com/%s/%s' % (item['blog'], item['id']))
        m = re.search(r'<meta[^>]+property=["\']og:image["\'][^>]+content=["\']([^"\']+)', html, re.I) \
            or re.search(r'<meta[^>]+content=["\']([^"\']+)["\'][^>]+property=["\']og:image', html, re.I)
        if m:
            return unescape(m.group(1))
    except Exception as e:
        print('  og:image 실패', item['id'], e)
    return item['thumb']


def image_candidates(url):
    url = url.replace('http://', 'https://')
    out = []
    if 'pstatic.net' in url:
        base = url.split('?')[0]
        for t in ('w966', 'w800', 'w773'):
            out.append(base + '?type=' + t)
        out += [url, base]
        if '//blogthumb.pstatic.net' in base:  # 썸네일 서버 대신 원본 서버
            out.append(base.replace('//blogthumb.pstatic.net', '//postfiles.pstatic.net') + '?type=w966')
    else:
        out.append(url)
    seen, res = set(), []
    for u in out:
        if u not in seen:
            seen.add(u)
            res.append(u)
    return res


def post_page(item):
    return http('https://m.blog.naver.com/PostView.naver?blogId=%s&logNo=%s' % (item['blog'], item['id']))


def add_pair(entry, blog):
    """수리 전·후 사진 한 쌍을 찾아 img/auto/<번호>_b.jpg · _a.jpg 로 받아요. 못 찾으면 그대로(대표 사진 1장)."""
    entry['pairTried'] = True
    try:
        from pair_photos import pick_pair
        r = pick_pair(post_page({'blog': blog, 'id': entry['id']}))
    except Exception as e:
        note('전후 사진 찾기 실패: %s (%s)' % (entry['title'], e))
        entry.pop('pairTried', None)  # 다음 시간에 다시
        return
    if not r:
        note('전후 짝이 확실하지 않아 대표 사진 1장으로: ' + entry['title'])
        return
    try:
        b, a = 'img/auto/%s_b.jpg' % entry['id'], 'img/auto/%s_a.jpg' % entry['id']
        save_image(r['before'], os.path.join(ROOT, b))
        save_image(r['after'], os.path.join(ROOT, a))
    except Exception as e:
        note('전후 사진 받기 실패(다음 시간에 다시): %s (%s)' % (entry['title'], e))
        entry.pop('pairTried', None)
        return
    entry['before'], entry['after'] = b, a
    note('전후 사진 넣음(%s): %s' % (r['how'], entry['title']))


def save_image(url, path):
    data, last = None, None
    for u in image_candidates(url):
        try:
            data = http(u, binary=True)
            if len(data) >= 1000:
                break
        except Exception as e:
            last = e
            data = None
    if data is None:
        raise ValueError('%s → %s' % (url[:100], last or '사진 없음'))
    if len(data) < 1000:
        raise ValueError('사진이 너무 작아요')
    try:  # 너무 크면 줄여요(Pillow 가 있을 때만)
        from PIL import Image
        import io
        im = Image.open(io.BytesIO(data)).convert('RGB')
        if im.width > 960:
            im = im.resize((960, round(im.height * 960 / im.width)))
        buf = io.BytesIO()
        im.save(buf, 'JPEG', quality=84, optimize=True, progressive=True)
        data = buf.getvalue()
    except ImportError:
        pass
    with open(path, 'wb') as f:
        f.write(data)


SUMMARY = []


def note(line):
    print(line)
    SUMMARY.append(line)


def write_summary():
    if os.environ.get('GITHUB_ACTIONS'):  # 실행 화면 'Annotations' 에 한 줄로 보여요(로그인 없이도)
        print('::notice title=네이버 새 글 확인::' + ' ／ '.join(SUMMARY).replace('%', '%25').replace('\n', ' '))
    path = os.environ.get('GITHUB_STEP_SUMMARY')
    if path:
        with open(path, 'a', encoding='utf-8') as f:
            f.write('\n'.join(['### 네이버 블로그 새 글 확인', ''] + ['- ' + x for x in SUMMARY]) + '\n')


def main():
    try:
        return run()
    finally:
        write_summary()


def run():
    with open(AUTO, encoding='utf-8') as f:
        state = json.load(f)
    since = state.get('since') or '0000.00.00'
    have = {x['id']: x for x in state.get('items', [])}
    skipped = set(state.get('skipped', []))
    with open(os.path.join(ROOT, 'data', 'site.json'), encoding='utf-8') as f:
        site = json.load(f)
    manual = set()  # 관리자 '블로그 글'에 직접 넣은 글
    for p in site.get('posts', []):
        manual.add(str(p.get('id', '')))
    # 관리자 '수리 사례'로만 넣은 글은 자동 목록에 남겨 둬요. 빼면 메인 '대표 수리 사례' · '블로그 새 글'에서
    # 새 글이 사라져요. 수리 사례 페이지 · 매장 페이지에서는 같은 글이 사례 카드로 이미 있으면
    # site.js 가 글 번호로 걸러서 두 번 안 보여요.

    os.makedirs(IMG_DIR, exist_ok=True)
    changed = False
    for store in BLOGS:
        try:
            items = read_feed(store)
        except Exception as e:
            note('%s: 피드를 읽지 못했어요 (%s)' % (BLOGS[store][1], e))
            continue
        note('%s: 피드 글 %d개, 최신 %s %s' % (BLOGS[store][1], len(items), items[0]['date'] if items else '-', items[0]['title'][:40] if items else ''))
        for it in items:
            if it['date'] < since or it['id'] in manual or it['id'] in have or it['id'] in skipped:
                continue
            brand = brand_of(it['title'])
            if not is_case(it['title'], brand):
                note('정보성 글이라 뺌: ' + it['title'])
                skipped.add(it['id'])
                changed = True
                continue
            img = 'img/auto/%s.jpg' % it['id']
            try:
                save_image(cover_url(it), os.path.join(ROOT, img))
            except Exception as e:
                note('사진을 못 받아서 다음 시간에 다시: %s (%s)' % (it['title'], e))
                continue
            have[it['id']] = {
                'id': it['id'], 'store': store, 'date': it['date'], 'brand': brand,
                'title': it['title'], 'short': short_title(it['title']), 'work': work_of(it['title']),
                'url': it['url'], 'img': img,
            }
            note('새 수리 글 넣음: [%s] %s' % (brand, it['title']))
            add_pair(have[it['id']], it['blog'])
            changed = True

    # 전후 짝을 아직 안 찾아본 자동 글은 찾아봐요(한 번에 최대 20개)
    blog_of = {k: v[0] for k, v in BLOGS.items()}
    for x in [x for x in have.values() if not x.get('pairTried')][:20]:
        add_pair(x, blog_of[x['store']])
        changed = True

    # 관리자 '블로그 글'에 직접 넣은 글은 자동 목록에서 빼요(사진 파일은 그대로 둬요)
    for i in list(have):
        if i in manual:
            del have[i]
            changed = True

    if not changed:
        note('새로 넣을 글 없음 (자동 글 %d개 유지)' % len(have))
        return
    items = sorted(have.values(), key=lambda x: (x['date'], x['id']), reverse=True)
    state['items'] = items
    state['skipped'] = sorted(skipped)[-300:]
    with open(AUTO, 'w', encoding='utf-8') as f:
        json.dump(state, f, ensure_ascii=False, indent=1)
        f.write('\n')
    note('저장: 자동 글 %d개' % len(items))


if __name__ == '__main__':
    sys.exit(main())
