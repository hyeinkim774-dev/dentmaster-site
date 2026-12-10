/* 덴트마스터 홈페이지 페이지 틀.
   data/site.json(내용)으로 index.html · cases.html · stores/*.html 을 만든다.
   관리자 페이지(admin.html)가 저장할 때 이 틀로 페이지를 다시 만들어 올린다. */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) module.exports = factory();
  else root.DMGen = factory();
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';

  var LOGO = "<svg width=\"0\" height=\"0\" style=\"position:absolute\" aria-hidden=\"true\"><symbol id=\"logo\" viewBox=\"0 0 4653 1000\"><path fill=\"currentColor\" fill-rule=\"evenodd\" d=\"M847 255L840 252L816 254L802 265L769 300L624 519L619 524L611 524L493 477L478 469L488 440L489 413L483 396L473 385L472 340L490 315L490 291L475 265L472 265L469 269L469 294L465 300L444 302L438 298L435 265L427 268L415 288L414 312L431 335L432 364L429 369L420 373L415 387L409 392L338 392L295 314L274 284L273 285L283 315L290 352L290 374L286 381L156 382L150 397L142 443L137 446L93 452L89 456L85 468L85 584L103 603L102 653L96 666L85 673L66 677L63 681L49 965L51 997L54 999L158 999L162 995L164 978L161 965L156 957L147 952L146 946L174 715L177 709L181 715L177 965L180 994L185 999L310 999L320 992L997 992L999 989L999 959L995 955L298 955L277 948L273 944L275 884L281 877L634 877L661 907L681 921L708 933L745 936L771 933L799 920L816 908L844 877L935 874L965 869L977 862L985 854L991 838L999 763L998 753L990 736L991 653L985 641L975 630L952 615L919 602L673 542L667 538L670 527L842 266ZM733 715L752 715L769 721L790 735L812 764L820 793L819 819L813 840L801 860L790 871L773 883L744 891L727 890L708 884L688 870L670 848L664 835L659 810L659 795L664 771L678 746L706 723ZM294 474L301 470L308 480L380 477L427 490L431 498L415 519L414 540L430 567L436 565L436 538L442 531L461 531L469 536L469 565L476 567L490 544L491 523L499 521L573 554L582 564L583 574L577 581L570 584L439 581L294 575L290 572ZM251 406L256 402L273 402L277 408L277 419L273 422L256 422L250 416ZM172 407L177 402L195 402L199 408L199 416L195 421L178 422L171 415ZM131 234L160 267L179 297L193 335L195 356L200 363L263 362L264 340L256 309L244 278L229 256L208 261L189 258ZM85 234L69 240L42 263L33 275L20 304L8 365L0 462L8 644L19 656L62 662L81 660L87 652L90 609L75 599L71 593L71 469L89 377L95 373L102 377L94 430L97 432L123 429L127 423L137 368L144 364L168 364L172 360L165 327L146 287L119 257ZM258 121L255 112L98 129L94 134L105 170L124 193L156 211L181 215L202 212L219 204L243 183L251 169L256 144ZM84 98L86 111L97 115L316 90L323 86L328 73L323 65L268 64L259 52L249 27L236 13L227 7L199 0L165 1L139 7L122 15L99 35L90 49L85 65ZM4356 288L4349 298L4350 779L4359 786L4476 786L4483 782L4484 575L4497 562L4513 569L4523 587L4527 782L4534 786L4646 785L4652 776L4650 590L4632 554L4598 529L4636 500L4650 460L4650 388L4632 335L4605 306L4585 297L4559 291ZM4494 374L4513 380L4524 400L4523 461L4519 471L4502 482L4491 481L4484 469L4484 388ZM4078 288L4071 295L4072 781L4079 786L4296 786L4306 775L4303 689L4292 684L4216 685L4206 674L4208 586L4216 579L4282 579L4289 572L4289 489L4282 482L4216 482L4208 475L4206 398L4216 388L4294 385L4296 297L4285 287ZM3743 288L3736 298L3739 384L3744 388L3807 388L3818 400L3818 779L3826 786L3944 786L3952 778L3952 398L3963 388L4025 388L4031 384L4032 295L4022 287ZM3119 288L3111 306L3047 767L3049 782L3054 786L3176 786L3187 770L3194 702L3202 696L3231 696L3242 709L3247 774L3252 785L3377 786L3384 770L3309 294L3299 287ZM3218 440L3226 482L3237 598L3229 606L3200 606L3191 595L3205 467ZM2604 288L2598 295L2601 783L2710 786L2717 778L2717 552L2724 529L2731 541L2764 778L2772 786L2844 785L2852 768L2883 537L2890 529L2894 537L2895 778L2902 786L3009 785L3014 775L3011 291L3003 287L2843 288L2836 301L2815 471L2807 482L2797 465L2775 298L2768 288ZM2147 288L2142 295L2144 385L2211 388L2222 399L2222 779L2229 786L2348 786L2356 776L2356 398L2367 388L2429 388L2436 382L2438 297L2426 287ZM1808 288L1801 301L1804 781L1811 786L1908 786L1915 781L1916 597L1922 593L1933 611L1984 781L1992 786L2099 785L2104 776L2101 291L2093 287L2001 287L1992 291L1991 469L1984 482L1977 472L1918 292L1908 287ZM1530 288L1525 294L1525 778L1532 786L1750 786L1759 776L1757 691L1745 684L1671 685L1659 673L1662 584L1671 579L1736 579L1743 570L1743 490L1735 482L1670 482L1662 476L1659 399L1671 388L1734 389L1746 385L1749 295L1739 287ZM1156 290L1150 299L1153 781L1161 786L1359 786L1399 781L1424 771L1451 745L1464 698L1464 389L1453 345L1428 315L1410 304L1380 294L1273 287ZM1297 374L1319 380L1328 398L1328 666L1321 689L1305 700L1294 699L1288 688L1288 386ZM3516 281L3486 288L3454 302L3419 335L3410 360L3404 393L3407 458L3421 497L3442 525L3540 591L3572 619L3581 640L3581 691L3576 702L3563 711L3551 711L3538 700L3534 688L3534 619L3529 612L3413 613L3408 619L3410 684L3417 720L3426 741L3442 759L3466 776L3527 799L3596 799L3660 775L3677 764L3697 741L3711 692L3710 616L3700 576L3681 544L3646 514L3570 467L3538 439L3531 413L3533 386L3537 377L3551 366L3562 367L3570 375L3574 386L3574 434L3583 443L3689 445L3700 436L3699 374L3688 335L3674 317L3655 304L3623 290L3585 281Z\"/></symbol></svg>";
  /* 메인 화면 머리말. 예전엔 미리보기용 틀이 맨 앞에 붙어 <head>가 바로 닫히는 바람에
     제목 · 설명 · 대표 주소(canonical) 같은 검색용 정보가 본문 쪽으로 밀려나 있었어요.
     지금은 다른 페이지처럼 <head> 안에 두고, 그 틀의 기본 모양(style)만 그대로 남겨요. */
  var INDEX_TOP = '<!doctype html>\n<html lang="ko" class="b-dent">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n' +
    '<style>:root{color-scheme:light;box-sizing:border-box;padding-top:env(safe-area-inset-top,0px);padding-bottom:env(safe-area-inset-bottom,0px)}html{scroll-padding-top:env(safe-area-inset-top,0px)}body{margin:0;padding:0;font:14px -apple-system,BlinkMacSystemFont,sans-serif;background:#fff;color:#000}img{max-width:100%}[hidden]:not([hidden=until-found i]){display:none!important}</style>\n';
  var IC = { cam: "<svg class=\"ic\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"2\" stroke-linecap=\"round\" stroke-linejoin=\"round\" aria-hidden=\"true\"><path d=\"M23 19a2 2 0 0 1-2 2H3a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h4l2-3h6l2 3h4a2 2 0 0 1 2 2z\"/><circle cx=\"12\" cy=\"13\" r=\"4\"/></svg>", menu: "<svg class=\"ic\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"2\" stroke-linecap=\"round\" stroke-linejoin=\"round\" aria-hidden=\"true\"><path d=\"M3 6h18M3 12h18M3 18h18\"/></svg>", x: "<svg class=\"ic\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"2\" stroke-linecap=\"round\" stroke-linejoin=\"round\" aria-hidden=\"true\"><path d=\"M18 6 6 18M6 6l12 12\"/></svg>", tel: "<svg class=\"ic\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"2\" stroke-linecap=\"round\" stroke-linejoin=\"round\" aria-hidden=\"true\"><path d=\"M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1.9.4 1.8.7 2.7a2 2 0 0 1-.5 2.1L8.1 9.8a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.5c.9.3 1.8.6 2.7.7a2 2 0 0 1 1.8 2.2z\"/></svg>", pin: "<svg class=\"ic\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"2\" stroke-linecap=\"round\" stroke-linejoin=\"round\" aria-hidden=\"true\"><path d=\"M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0 1 18 0z\"/><circle cx=\"12\" cy=\"10\" r=\"3\"/></svg>" };
  var SMS_BODY = '안녕하세요, 홈페이지 보고 연락드려요.\n차종: \n다친 곳: \n(사진: 가까이 한 장, 전체 한 장)';
  var PHOTO_T = ['어느 매장으로 사진을 보낼까요?', '다친 곳 가까이 한 장, 차 전체 한 장이면 돼요.'];
  var REGION = { '서울': '서울특별시', '경기': '경기도', '인천': '인천광역시', '부산': '부산광역시', '대구': '대구광역시',
    '광주': '광주광역시', '대전': '대전광역시', '울산': '울산광역시', '세종': '세종특별자치시', '강원': '강원특별자치도',
    '충북': '충청북도', '충남': '충청남도', '전북': '전북특별자치도', '전남': '전라남도', '경북': '경상북도',
    '경남': '경상남도', '제주': '제주특별자치도' };

  /* ---------- 글자 다루기 ---------- */
  function str(s) { return s == null ? '' : String(s); }
  function esc(s) { return str(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
  function flat(s) { return str(s).replace(/\s*\n\s*/g, ' ').trim(); }            /* 한 줄로 */
  function lines(s) { return str(s).trim().split(/\s*\n\s*/).map(esc).join('<br>'); } /* 줄바꿈 → <br> */
  function em(s) { return esc(str(s).trim()).replace(/\*([^*]+)\*/g, '<em>$1</em>'); }   /* *강조* → <em> */
  function plain(s) { return flat(s).replace(/\*/g, ''); }
  function digits(s) { return str(s).replace(/\D/g, ''); }
  function pad2(n) { return (n < 10 ? '0' : '') + n; }
  function sms(mobile) { return 'sms:' + digits(mobile) + '?&body=' + encodeURIComponent(SMS_BODY); }
  function ro(word) { /* 으로 / 로 */
    var c = str(word).charCodeAt(str(word).length - 1);
    if (!(c >= 0xAC00 && c <= 0xD7A3)) return '로';
    var j = (c - 0xAC00) % 28;
    return j === 0 || j === 8 ? '로' : '으로';
  }
  function safeUrl(u) { /* http(s) 주소만 링크로 */
    u = str(u).trim();
    return /^https?:\/\//i.test(u) ? u : '';
  }
  function ldJson(o) { return JSON.stringify(o).replace(/</g, '\\u003c'); }

  /* ---------- 내용 정리 ---------- */
  function byDate(a, b) { return a.date < b.date ? 1 : a.date > b.date ? -1 : 0; }
  function prepare(data) {
    var site = data.site, stores = data.stores || [];
    var sidx = {}; stores.forEach(function (s, i) { sidx[s.id] = i; });
    var store = function (id) { return stores[sidx[id]] || { id: id, name: id }; };
    var cases = (data.cases || []).filter(function (c) { return c && c.id && sidx[c.store] !== undefined; });
    var cmap = {}; cases.forEach(function (c) { cmap[c.id] = c; });
    var allCases = cases.slice().sort(byDate);
    var posts = (data.posts || []).filter(function (p) { return p && sidx[p.store] !== undefined; })
      .map(function (p, i) { return { p: p, i: i }; })
      .sort(function (a, b) { return byDate(a.p, b.p) || sidx[a.p.store] - sidx[b.p.store] || a.i - b.i; })
      .map(function (x) { return x.p; });
    /* 차종: 사례 많은 순 → 한글 먼저 → 가나다 */
    var cnt = {}, brands = [];
    cases.forEach(function (c) { if (!(c.brand in cnt)) { cnt[c.brand] = 0; brands.push(c.brand); } cnt[c.brand]++; });
    var ko = function (b) { return /^[가-힣]/.test(b) ? 1 : 0; };
    brands.sort(function (a, b) { return cnt[b] - cnt[a] || ko(b) - ko(a) || (a < b ? -1 : a > b ? 1 : 0); });
    var pick = function (ids) { return (ids || []).map(function (id) { return cmap[id]; }).filter(Boolean); };
    var hero = cmap[data.home.heroCase] || pick(data.home.featured)[0] || allCases[0] || null;
    var h = site.hours || {};
    return { data: data, site: site, home: data.home, consult: data.consult || {}, b2b: data.b2b || {}, stores: stores, store: store,
      cases: allCases, cmap: cmap, posts: posts, brands: brands, pick: pick, hero: hero,
      hoursLine: [h.week, h.sat, h.off].filter(Boolean).join(' · '),
      hoursOpen: [h.week, h.sat].filter(Boolean).join(' · ') };
  }

  /* ---------- 조각 ---------- */
  function card(c, P, X, pre) {
    var s = X.store(c.store), url = safeUrl(c.url);
    var open = url ? '<a class="card" href="' + esc(url) + '" target="_blank" rel="noopener"' : '<div class="card"';
    return open + ' data-store="' + esc(c.store) + '" data-brand="' + esc(c.brand) + '">\n' +
      '  <div class="ph"><div><img src="' + esc(pre + c.before) + '" width="720" height="900" loading="lazy" alt="' + esc(c.alt) + ' 수리 전"><span class="tag">수리 전</span></div>' +
      '<div><img src="' + esc(pre + c.after) + '" width="720" height="900" loading="lazy" alt="' + esc(c.alt) + ' 수리 후"><span class="tag a">수리 후</span></div></div>\n' +
      '  <div class="bd"><div class="meta"><span class="st">' + esc(s.name) + '</span>' + esc(c.brand) + ' · ' + esc(c.date) + '</div>' +
      '<h3>' + esc(c.title) + '</h3><p>' + esc(c.work) + '</p></div>\n' + (url ? '</a>' : '</div>');
  }
  function cards(list, X, pre) { return list.map(function (c) { return card(c, null, X, pre); }).join(''); }
  function post(p, X, pre) {
    var url = safeUrl(p.url), s = X.store(p.store);
    var inner = '<div class="th"><img src="' + esc(pre + p.img) + '" width="640" height="480" loading="lazy" alt=""></div>' +
      '<div class="bd"><div class="meta"><span class="st">' + esc(s.name) + '</span>' + esc(p.date) + '</div><h3>' + esc(p.title) + '</h3></div>';
    return url ? '<a class="post" href="' + esc(url) + '" target="_blank" rel="noopener">' + inner + '</a>' : '<div class="post">' + inner + '</div>';
  }
  function posts(list, X, pre) { return list.map(function (p) { return post(p, X, pre); }).join(''); }
  function wm(X) { return '<svg class="lg" viewBox="0 0 4653 1000" role="img" aria-label="' + esc(X.site.name) + '"><use href="#logo"/></svg><span>' + esc(X.site.areas) + '</span>'; }
  function blogLink(s) { return safeUrl(s.blog); }
  function insta(s) { var h = str(s.insta).replace(/^@/, '').trim(); return h ? 'https://www.instagram.com/' + h + '/' : ''; }


  /* ---------- 글씨 설정 (관리자 「글씨」 탭) ---------- */
  var FONTS = {
    pretendard: { name: '프리텐다드 (기본)', css: '"Pretendard Variable",Pretendard,sans-serif' },
    gmarket: { name: 'G마켓 산스 (굵은 제목용)', css: 'DMDisp,"Pretendard Variable",sans-serif' },
    noto: { name: '본고딕 (Noto Sans KR)', css: '"Noto Sans KR",sans-serif', g: 'Noto+Sans+KR:wght@400;500;700;900' },
    nanum: { name: '나눔고딕', css: '"Nanum Gothic",sans-serif', g: 'Nanum+Gothic:wght@400;700;800' },
    myeongjo: { name: '나눔명조', css: '"Nanum Myeongjo",serif', g: 'Nanum+Myeongjo:wght@400;700;800' },
    plex: { name: 'IBM Plex Sans KR', css: '"IBM Plex Sans KR",sans-serif', g: 'IBM+Plex+Sans+KR:wght@400;500;700' },
    gowun: { name: '고운돋움', css: '"Gowun Dodum",sans-serif', g: 'Gowun+Dodum' },
    blackhan: { name: '검은고딕 (강한 제목)', css: '"Black Han Sans",sans-serif', g: 'Black+Han+Sans' }
  };
  var TY_SEL = {
    title: '.dhero h1,.sub h1,main h1',
    sub: 'main .h2,main h2,.consult h2',
    card: 'main h3,main h4',
    body: 'main p,main li,main dd,.lead',
    small: '.eyebrow,.chip,main .meta,main small'
  };
  var TY_KEYS = ['titleFont', 'bodyFont', 'title', 'sub', 'card', 'body', 'small'];
  function tyMerge(st, page, dev) {
    var o = {}, a = ((st.all || {})[dev]) || {}, b = ((st[page] || {})[dev]) || {};
    TY_KEYS.forEach(function (k) { var v = b[k] != null && b[k] !== '' ? b[k] : a[k]; if (v != null && v !== '') o[k] = v; });
    return o;
  }
  function tyRules(o) {
    var r = [], px = function (v) { var n = parseFloat(v); return n >= 8 && n <= 120 ? n + 'px' : ''; };
    if (o.bodyFont && FONTS[o.bodyFont]) r.push('body,' + TY_SEL.body + '{font-family:' + FONTS[o.bodyFont].css + '!important}');
    if (o.titleFont && FONTS[o.titleFont]) r.push(TY_SEL.title + ',' + TY_SEL.sub + ',' + TY_SEL.card + '{font-family:' + FONTS[o.titleFont].css + '!important}');
    ['title', 'sub', 'card', 'body', 'small'].forEach(function (k) { var v = px(o[k]); if (v) r.push(TY_SEL[k] + '{font-size:' + v + '!important}'); });
    return r.join('');
  }
  function typo(X, page) {
    var st = (X.data && X.data.style) || {}, pc = tyMerge(st, page, 'pc'), m = tyMerge(st, page, 'm'), g = {};
    [pc.titleFont, pc.bodyFont, m.titleFont, m.bodyFont].forEach(function (f) { if (f && FONTS[f] && FONTS[f].g) g[FONTS[f].g] = 1; });
    var fam = Object.keys(g), css = '', a = tyRules(pc), b = tyRules(m);
    if (a) css += '@media(min-width:761px){' + a + '}';
    if (b) css += '@media(max-width:760px){' + b + '}';
    return (fam.length ? '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=' + fam.join('&amp;family=') + '&amp;display=swap">\n' : '') +
      (css ? '<style id="ty">' + css + '</style>\n' : '');
  }

  function head(X, o) {
    var origin = X.site.origin, P = o.P;
    return '<title>' + esc(o.title) + '</title>\n' +
      '<meta name="description" content="' + esc(o.desc) + '">\n' +
      '<link rel="canonical" href="' + esc(o.canon) + '">\n' +
      '<meta property="og:type" content="website">\n' +
      '<meta property="og:site_name" content="' + esc(X.site.name) + '">\n' +
      '<meta property="og:locale" content="ko_KR">\n' +
      '<meta property="og:title" content="' + esc(o.ogTitle || o.title) + '">\n' +
      '<meta property="og:description" content="' + esc(o.desc) + '">\n' +
      '<meta property="og:url" content="' + esc(o.canon) + '">\n' +
      '<meta property="og:image" content="' + esc(origin) + '/img/og.jpg">\n' +
      '<meta property="og:image:width" content="1200">\n' +
      '<meta property="og:image:height" content="630">\n' +
      '<meta name="twitter:card" content="summary_large_image">\n' +
      '<meta name="theme-color" content="#0B0B0C">\n' +
      '<meta name="format-detection" content="telephone=no">\n' +
      '<link rel="icon" href="' + P + 'favicon.svg" type="image/svg+xml">\n' +
      '<link rel="stylesheet" href="' + P + 'dent.css">\n' +
      '<link rel="stylesheet" href="' + P + 'brand.css">\n' +
      '<link rel="stylesheet" href="' + P + 'c.css">\n' + typo(X, o.page || 'index') +
      (o.ld ? '<script type="application/ld+json">' + ldJson(o.ld) + '</script>\n' : '');
  }

  function top(X, P, cur) {
    var n = esc(X.site.name);
    return LOGO + '\n' +
      '<a class="skip" href="#main">본문으로 건너뛰기</a>\n' +
      '<div class="util"><div class="wrap">' + X.stores.map(function (s) {
        return '<a href="tel:' + digits(s.tel) + '"><b>' + esc(s.name) + '</b>' + esc(s.tel) + '</a>';
      }).join('') + '<span>' + esc(X.hoursLine) + '</span></div></div>\n' +
      '<header class="hd"><div class="wrap">\n' +
      '  <a class="wm" href="' + P + 'index.html" aria-label="' + n + ' 처음 화면">' + wm(X) + '</a>\n' +
      '  <nav class="nav" aria-label="주 메뉴"><a href="' + P + 'cases.html"' + (cur === 'cases' ? ' aria-current="page"' : '') + '>수리 사례</a>' +
      '<a href="' + P + 'index.html#services">서비스</a><a href="' + P + 'index.html#stores"' + (cur === 'stores' ? ' aria-current="page"' : '') + '>매장 안내</a>' +
      '<a href="' + P + 'index.html#guides">알아두기</a><a href="' + P + 'business.html"' + (cur === 'business' ? ' aria-current="page"' : '') + '>기업 제휴</a></nav>\n' +
      '  <button class="btn y" type="button" data-open="sheet" data-mode="photo">' + IC.cam + '사진으로 상담</button>\n' +
      '  <button class="menu" type="button" data-open="mnav" aria-label="메뉴 열기">' + IC.menu + '</button>\n' +
      '</div></header>\n';
  }

  function consult(X, button) {
    return '<div class="consult"><div class="wrap">\n' +
      '  <div><h2>' + lines(X.consult.title) + '</h2><p>' + esc(X.consult.text) + '</p></div>\n' +
      '  ' + button + '\n' +
      '</div></div>\n';
  }

  function bottom(X, P, mbar) {
    var n = esc(X.site.name);
    var blogs = X.stores.filter(blogLink).map(function (s) {
      return '<li><a href="' + esc(blogLink(s)) + '" target="_blank" rel="noopener">' + esc(s.name) + ' 블로그</a></li>';
    }).join('');
    var instas = X.stores.filter(insta).map(function (s) {
      return '<li><a href="' + esc(insta(s)) + '" target="_blank" rel="noopener">' + esc(s.name) + ' 인스타그램</a></li>';
    }).join('');
    var C = X.consult || {};
    var titles = { photo: [C.photoTitle || PHOTO_T[0], C.photoText || PHOTO_T[1]], call: [C.callTitle || '어느 매장에 전화할까요?', C.callText || X.hoursLine] };
    return '<footer><div class="wrap">\n' +
      '  <div><a class="wm" href="' + P + 'index.html">' + wm(X) + '</a>\n' +
      '    <p>' + X.stores.map(function (s) {
        return n + ' ' + esc(s.name) + ' <a href="tel:' + digits(s.tel) + '">' + esc(s.tel) + '</a>';
      }).join('<br>') + '</p></div>\n' +
      '  <div><h5>매장</h5><ul>' + X.stores.map(function (s) {
        return '<li><a href="' + P + 'stores/' + esc(s.id) + '.html">' + n + ' ' + esc(s.name) + '</a></li>';
      }).join('') + '</ul></div>\n' +
      '  <div><h5>안내</h5><ul><li><a href="' + P + 'cases.html">수리 사례</a></li><li><a href="' + P + 'business.html">기업 제휴</a></li></ul></div>\n' +
      '  <div><h5>블로그 · 인스타그램</h5><ul>' + blogs + instas + '</ul></div>\n' +
      '</div><div class="wrap f-bt">© ' + esc(X.site.year) + ' ' + n + '</div></footer>\n' +
      '<div class="sheet" id="sheet" hidden role="dialog" aria-modal="true" aria-labelledby="sheet-t" data-mode="photo" data-titles="' + esc(JSON.stringify(titles)) + '">\n' +
      '  <div class="sheet-bg" data-close></div>\n' +
      '  <div class="sheet-panel">\n' +
      '    <div class="sheet-hd"><div><h2 id="sheet-t">' + esc(titles.photo[0]) + '</h2><p id="sheet-d">' + esc(titles.photo[1]) + '</p></div>' +
      '<button class="x" type="button" data-close aria-label="닫기">' + IC.x + '</button></div>\n' +
      '    <ul>' + X.stores.map(function (s) {
        return '<li><div class="nm"><b>' + n + ' ' + esc(s.name) + '</b><span>전화 ' + esc(s.tel) + ' · 휴대폰 ' + esc(s.mobile) + '</span></div>' +
          '<div class="sa"><a class="c" href="tel:' + digits(s.tel) + '">' + IC.tel + '전화</a>' +
          '<a class="p" href="' + sms(s.mobile) + '">' + IC.cam + '문자로 사진</a></div></li>';
      }).join('') + '</ul>\n' +
      '  </div>\n' +
      '</div>\n' +
      '<div class="mnav" id="mnav" hidden role="dialog" aria-modal="true" aria-label="메뉴">\n' +
      '  <div class="mhd"><a class="wm" href="' + P + 'index.html">' + wm(X) + '</a><button class="x" type="button" data-close aria-label="메뉴 닫기">' + IC.x + '</button></div>\n' +
      '  <nav><a href="' + P + 'cases.html">수리 사례</a><a href="' + P + 'index.html#services">서비스</a><a href="' + P + 'index.html#stores">매장 안내</a><a href="' + P + 'index.html#guides">알아두기</a><a href="' + P + 'business.html">기업 제휴</a></nav>\n' +
      '  <h6>매장</h6>\n' +
      '  <div class="mst">' + X.stores.map(function (s) {
        return '<a href="' + P + 'stores/' + esc(s.id) + '.html">' + esc(s.name) + '<small>' + esc(s.near) + '</small></a>';
      }).join('') + '</div>\n' +
      '  <button class="btn pri" type="button" data-open="sheet" data-mode="photo">' + IC.cam + '사진으로 상담</button>\n' +
      '</div>\n' +
      '<div class="mbar">' + mbar + '</div>\n' +
      '<script src="' + P + 'site.js"></script>\n';
  }

  var MBAR_SHEET = '<button type="button" data-open="sheet" data-mode="call">__TEL__전화</button><button class="k" type="button" data-open="sheet" data-mode="photo">__CAM__사진으로 상담</button>';
  function mbarSheet() { return MBAR_SHEET.replace('__TEL__', IC.tel).replace('__CAM__', IC.cam); }
  var CONSULT_SHEET = '<button class="btn" type="button" data-open="sheet" data-mode="photo">가까운 매장 고르고 보내기 →</button>';
  var DOC_TOP = '<!doctype html>\n<html lang="ko" class="b-dent">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n';

  function blinks(X) {
    return X.stores.filter(blogLink).map(function (s) {
      return '<a href="' + esc(blogLink(s)) + '" target="_blank" rel="noopener">' + esc(s.name) + ' 블로그 ↗</a>';
    }).join('');
  }

  /* ---------- 처음 화면 ---------- */
  function pageIndex(X) {
    var site = X.site, home = X.home, hc = X.hero, n = esc(site.name), o = site.origin;
    var ld = { '@context': 'https://schema.org', '@type': 'Organization', name: site.name, url: o,
      subOrganization: X.stores.map(function (s) {
        return { '@type': 'AutoRepair', name: site.name + ' ' + s.name, url: o + '/stores/' + s.id, telephone: s.tel };
      }) };
    var hero = '';
    if (hc) {
      var hs = X.store(hc.store), hurl = safeUrl(hc.url);
      hero = '<section class="ba-sec"><div class="wrap ba-grid">\n' +
        '  <div class="ba-txt">\n' +
        '    <span class="eyebrow">수리 전 · 후</span>\n' +
        '    <h2 class="h2">' + esc(home.heroText) + '</h2>\n' +
        '    <p class="ba-hint">가운데 막대를 좌우로 밀어 보세요</p>\n' +
        '  </div>\n' +
        '  <div class="shot ba-col"><div class="ba" style="--p:70%">\n' +
        '    <img src="' + esc(hc.heroAfter || hc.after) + '" width="720" height="720" alt="' + esc(hc.alt) + ' 수리 후">\n' +
        '    <div class="ba-b"><img src="' + esc(hc.heroBefore || hc.before) + '" width="720" height="720" alt="' + esc(hc.alt) + ' 수리 전"></div>\n' +
        '    <span class="ba-line" aria-hidden="true"></span>\n' +
        '    <span class="t b">수리 전</span><span class="t a">수리 후</span>\n' +
        '    <input type="range" min="0" max="100" value="70" aria-label="수리 전후 비교 — 좌우로 밀어 보기">\n' +
        '  </div>\n' +
        '  <p class="cap">' + (hurl ? '<a href="' + esc(hurl) + '" target="_blank" rel="noopener">' : '<span>') +
        '<b>' + esc(hc.alt) + ' 복원</b>' + (hurl ? '</a>' : '</span>') +
        '<a class="pill" href="stores/' + esc(hs.id) + '.html">' + esc(hs.name) + '</a></p></div>\n' +
        '</div></section>\n\n';
    }
    var servicesSec = '<section id="services" class="sec-y"><div class="wrap">\n' +
      '  <span class="eyebrow">서비스</span><h2 class="h2">무엇을 하나요</h2>\n' +
      '  <div class="svc-list">' + (X.data.services || []).map(function (v, i) {
        return '<div class="svc-row"><i>' + pad2(i + 1) + '</i><h3>' + esc(v.title) + '</h3><p>' + esc(v.text) + '</p></div>';
      }).join('') + '</div>\n' +
      '</div></section>\n\n';
    var storesSec = '<section id="stores" class="sec-w"><div class="wrap">\n' +
      '  <span class="eyebrow">매장 안내</span><h2 class="h2">가까운 매장</h2>\n' +
      '  <div class="srows">' + X.stores.map(function (s) {
        var t = digits(s.tel), h = site.hours || {};
        return '<div class="srow">\n' +
          '  <div class="sn"><small>' + n + '</small><h3><a href="stores/' + esc(s.id) + '.html">' + esc(s.name) + '</a></h3><span class="near">' + esc(s.near) + '</span></div>\n' +
          '  <div class="si"><span>주소</span>' + lines(s.address) + '</div>\n' +
          '  <div class="si"><span>전화 · 휴대폰</span><a href="tel:' + t + '">' + esc(s.tel) + '</a><br><a href="tel:' + digits(s.mobile) + '">' + esc(s.mobile) + '</a></div>\n' +
          '  <div class="si"><span>영업시간</span>' + [h.week, h.sat, h.off].filter(Boolean).map(esc).join('<br>') + '</div>\n' +
          '  <div class="sa"><a href="tel:' + t + '">전화</a><a href="https://map.naver.com/p/entry/place/' + esc(s.place) + '" target="_blank" rel="noopener">길찾기</a>' +
          '<a class="k" href="https://m.place.naver.com/place/' + esc(s.place) + '/review/visitor" target="_blank" rel="noopener">리뷰</a></div>\n' +
          '</div>';
      }).join('') + '</div>\n' +
      '</div></section>\n\n';
    var casesSec = '<section id="cases" class="sec-k"><div class="wrap">\n' +
      '  <div class="sec-head">\n' +
      '    <div><span class="eyebrow">수리 사례</span><h2 class="h2">대표 수리 사례</h2><p class="lead">' + esc(home.casesLead) + '</p></div>\n' +
      '    <a class="btn line" href="cases.html">사례 전체 보기 →</a>\n' +
      '  </div>\n' +
      '  <div class="grid">' + cards(X.pick(home.featured), X, '') + '</div>\n' +
      '  <div class="more m-only"><a class="btn line" href="cases.html">사례 전체 보기 →</a></div>\n' +
      '</div></section>\n\n';
    return INDEX_TOP +
      head(X, { P: '', title: site.title, ogTitle: home.ogTitle, desc: home.description, canon: o + '/', ld: ld }) +
      '</head>\n<body>\n' + top(X, '', '') +
      '<main id="main">\n\n' +
      '<section class="chero"><div class="wrap">\n' +
      '  <div class="copy">\n' +
      '    <span class="eyebrow">' + esc(home.eyebrow) + '</span>\n' +
      '    <h1>' + lines(home.title).replace('교체', '<span class="w-swap">교체</span>').replace('복원', '<span class="w-fix">복원</span>') + '</h1>\n' +
      (home.lead ? '    <p class="lead">' + lines(home.lead) + '</p>\n' : '') +
      '    <div class="cta"><button class="btn y" type="button" data-open="sheet" data-mode="photo">사진으로 상담하기</button><a class="btn ghost" href="#stores">가까운 매장</a></div>\n' +
      '  </div>\n' +
      (hc ? '  <figure class="shot"><img src="' + esc(hc.after) + '" width="720" height="900" fetchpriority="high" alt="' + esc(hc.alt) + ' 수리 후">' +
        '<figcaption class="cap"><b>' + esc(hc.alt) + ' 복원</b><span class="pill">' + esc(X.store(hc.store).name) + '</span></figcaption></figure>\n'
        : '  <img src="img/hero-m.jpg" alt="">\n') +
      '</div></section>\n\n' +
      /* 검정 배너: 사진과 문구를 바꾸려면 여기를 고쳐요 */
      '<section class="promo"><div class="wrap">\n' +
      '  <h2 class="h2 quote"><i aria-hidden="true">“</i>사이버트럭도 교체 없이<i aria-hidden="true">”</i></h2>\n' +
      '  </div><p class="swipe-hint">가운데 막대를 좌우로 밀어 보세요</p><div class="shot"><div class="ba" style="--p:70%">' +
      '<img src="img/cases/cybertruck_bumper_a.jpg" width="720" height="720" loading="lazy" alt="뒷범퍼를 복원한 테슬라 사이버트럭">' +
      '<div class="ba-b"><img src="img/cases/cybertruck_bumper_b.jpg" width="720" height="720" loading="lazy" alt="찍히고 찢긴 테슬라 사이버트럭 뒷범퍼 수리 전"></div>' +
      '<span class="ba-line" aria-hidden="true"></span><span class="t b">수리 전</span><span class="t a">수리 후</span>' +
      '<input type="range" min="0" max="100" value="70" aria-label="사이버트럭 수리 전후 비교 — 좌우로 밀어 보기"></div>' +
      '<p class="cap"><span><b>테슬라 사이버트럭 뒷범퍼 복원</b></span><span class="pill">강남점</span></p></div>\n' +
      '</section>\n\n' +
      casesSec +
      hero +
      servicesSec +
      storesSec +
      '<section id="blog"><div class="wrap">\n' +
      '  <div class="cars"><em class="eyebrow">차종으로 수리 사례 찾기</em>' + X.brands.map(function (b) {
        return '<a href="cases.html?brand=' + encodeURIComponent(b) + '">' + esc(b) + '</a>';
      }).join('') + '</div>\n' +
      '  <span class="eyebrow">블로그</span><h2 class="h2">블로그 새 글</h2><p class="lead">' + esc(home.blogLead) + '</p>\n' +
      '  <div class="posts">' + posts(X.posts.slice(0, 8), X, '') + '</div>\n' +
      '  <div class="blinks">' + blinks(X) + '</div>\n' +
      '</div></section>\n\n' +
      '<section class="guides" id="guides"><div class="wrap">\n' +
      '  <span class="eyebrow">알아두기</span><h2 class="h2">고치기 전에 알아두기</h2>\n' +
      '  <div class="g-grid">' + (X.data.guides || []).map(function (g) {
        var u = safeUrl(g.url);
        var inner = '<i>' + esc(g.tag) + '</i><h3>' + esc(g.title) + '</h3><p>' + esc(g.text) + '</p>';
        return u ? '<a class="g" href="' + esc(u) + '" target="_blank" rel="noopener">' + inner + '<span class="go">블로그에서 읽기 ↗</span></a>'
          : '<div class="g">' + inner + '</div>';
      }).join('') + '</div>\n' +
      '</div></section>\n\n' +
      (X.b2b.title ? '<section class="b2b-band"><div class="wrap">\n' +
      '  <div><span class="eyebrow">기업 제휴</span><h2 class="h2">' + lines(X.b2b.title) + '</h2><p class="lead">' + esc(X.b2b.lead) + '</p></div>\n' +
      '  <div>' + who(X) + '<a class="btn line" href="business.html">기업 제휴 안내 →</a></div>\n' +
      '</div></section>\n\n' : '') +
      consult(X, CONSULT_SHEET) +
      '</main>\n' +
      bottom(X, '', mbarSheet()) +
      '\n</body></html>';
  }

  /* ---------- 수리 사례 ---------- */
  function pageCases(X) {
    var site = X.site, o = site.origin, n = site.name;
    var title = String(site.areas).replace(/ · /g, '·') + ' 덴트·판금도색 수리 전후 사례 | ' + n;
    var desc = n + ' ' + site.areas + ' 매장의 실제 수리 전후 사진. 문콕 · 찌그러짐 · 긁힘 복원 사례를 매장과 차종으로 골라 볼 수 있어요.';
    var has = {}; X.cases.forEach(function (c) { has[c.store] = 1; });
    var fallback = X.stores.filter(function (s) { return !has[s.id]; }).map(function (s) {
      var b = blogLink(s);
      return '  <div data-for="' + esc(s.id) + '" hidden><p class="lead" style="margin-top:30px">' + esc(s.name) + ' 사례는 블로그 새 글로 보여 드려요.</p>' +
        '<div class="posts">' + posts(X.posts.filter(function (p) { return p.store === s.id; }).slice(0, 8), X, '') + '</div>' +
        (b ? '<div class="more"><a class="btn line" href="' + esc(b) + '" target="_blank" rel="noopener">' + esc(s.name) + ' 블로그에서 더 보기 ↗</a></div>' : '') +
        '</div>\n';
    }).join('');
    return DOC_TOP + head(X, { P: '', title: title, desc: desc, canon: o + '/cases', page: 'cases' }) +
      '</head>\n<body>\n' + top(X, '', 'cases') +
      '<main id="main">\n\n' +
      '<div class="sub"><div class="wrap">\n' +
      '  <div class="eyebrow">수리 사례</div><h1>수리 사례</h1>\n' +
      '  <p>매장 블로그에 올린 수리 전후 사진이에요.<br>사진을 누르면 블로그 글로 이어져요.</p>\n' +
      '</div></div>\n' +
      '<section class="tight"><div class="wrap">\n' +
      '  <div class="frow"><em>매장</em><div class="filters" role="group" aria-label="매장"><button type="button" data-f="store" data-v="" aria-pressed="true" class="on">전체</button>' +
      X.stores.map(function (s) { return '<button type="button" data-f="store" data-v="' + esc(s.id) + '" aria-pressed="false">' + esc(s.name) + '</button>'; }).join('') + '</div></div>\n' +
      '  <div class="frow"><em>차종</em><div class="filters" role="group" aria-label="차종"><button type="button" data-f="brand" data-v="" aria-pressed="true" class="on">전체</button>' +
      X.brands.map(function (b) { return '<button type="button" data-f="brand" data-v="' + esc(b) + '" aria-pressed="false">' + esc(b) + '</button>'; }).join('') + '</div></div>\n' +
      '  <div class="grid" id="case-list">' + cards(X.cases, X, '') + '</div>\n' +
      '  <div class="empty" id="case-empty" hidden><b>이 조건의 사례는 아직 정리 중이에요</b><p>매장 블로그에서 더 많은 수리 기록을 볼 수 있어요.</p></div>\n' +
      fallback +
      '  <h2 class="h2" style="font-size:22px;margin-top:64px">블로그에서 더 보기</h2>\n' +
      '  <div class="blinks">' + blinks(X) + '</div>\n' +
      '</div></section>\n' +
      consult(X, CONSULT_SHEET) +
      '</main>\n' +
      bottom(X, '', mbarSheet()) +
      '</body>\n</html>\n';
  }

  /* ---------- 매장 ---------- */
  function hoursSpec(h) {
    var out = [];
    var rng = function (t) {
      var m = /(\d{1,2})(?::(\d{2}))?\s*[–~\-]\s*(\d{1,2})(?::(\d{2}))?/.exec(str(t));
      return m ? [pad2(+m[1]) + ':' + (m[2] || '00'), pad2(+m[3]) + ':' + (m[4] || '00')] : null;
    };
    var w = rng(h.week), s = rng(h.sat);
    if (w) out.push({ '@type': 'OpeningHoursSpecification', dayOfWeek: ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday'], opens: w[0], closes: w[1] });
    if (s) out.push({ '@type': 'OpeningHoursSpecification', dayOfWeek: 'Saturday', opens: s[0], closes: s[1] });
    return out;
  }
  function postal(address) {
    var t = flat(address).split(' ').filter(Boolean), region = '', loc = [];
    if (t.length > 1 && (REGION[t[0]] || /(특별시|광역시|특별자치시|특별자치도|도)$/.test(t[0]))) { var r = t.shift(); region = REGION[r] || r; }
    while (t.length > 1 && /(시|군|구)$/.test(t[0])) loc.push(t.shift());
    return { '@type': 'PostalAddress', streetAddress: t.join(' '), addressLocality: loc.join(' '), addressRegion: region, addressCountry: 'KR' };
  }
  function pageStore(X, s) {
    var site = X.site, o = site.origin, n = site.name, h = site.hours || {};
    var full = n + ' ' + s.name, t = digits(s.tel), m = sms(s.mobile), b = blogLink(s), ig = insta(s);
    var title = s.pageTitle || full + ' — ' + (s.seo ? s.seo + ' ' : '') + '덴트 · 판금도색';
    var desc = full + '. ' + plain(s.headline) + '. ' + flat(s.address) + ' · ' + s.tel + ' · ' + s.mobile + (X.hoursOpen ? ' · ' + X.hoursOpen : '') + '. 사진으로 먼저 상담하세요.';
    var same = ['https://m.place.naver.com/place/' + s.place + '/home'];
    if (b) same.push(b);
    if (ig) same.push(ig);
    var ld = { '@context': 'https://schema.org', '@type': 'AutoRepair', name: full, url: o + '/stores/' + s.id, telephone: s.tel,
      image: o + '/img/og.jpg', address: postal(s.address) };
    var spec = hoursSpec(h);
    if (spec.length) ld.openingHoursSpecification = spec;
    ld.sameAs = same;
    ld.parentOrganization = { '@type': 'Organization', name: n, url: o };
    if (s.about) ld.description = flat(s.about);
    /* 매장 소개 · 자주 묻는 질문 · 주차: site.json 매장 항목에 about · faq · parking 이 있을 때만 보여요 */
    var aboutSec = s.about ? '<section class="about-s"><div class="wrap">\n' +
      '  <div class="eyebrow">매장 소개</div><h2 class="h2">' + esc(full) + ' 소개</h2>\n' +
      '  <p class="lead">' + esc(flat(s.about)) + '</p>\n' +
      '</div></section>\n\n' : '';
    var faqs = (s.faq || []).filter(function (f) { return f && f.q && f.a; });
    var faqSec = faqs.length ? '<section class="faq-s"><div class="wrap">\n' +
      '  <div class="eyebrow">자주 묻는 질문</div><h2 class="h2">' + esc(s.name) + ' 자주 묻는 질문</h2>\n' +
      '  <dl class="faq">' + faqs.map(function (f) { return '<dt>' + esc(f.q) + '</dt><dd>' + esc(f.a) + '</dd>'; }).join('') + '</dl>\n' +
      '</div></section>\n\n' : '';
    var mine = X.pick(s.cases).filter(function (c) { return c.store === s.id; });
    /* 위 수리 사례 카드로 이미 보여 준 블로그 글은 아래 블로그 목록에서 빼요(같은 글이 두 번 안 보이게) */
    var shown = {}; mine.forEach(function (c) { var m = /\/(\d{9,})/.exec(str(c.url)); if (m) shown[m[1]] = 1; });
    var casesSec = mine.length ? '<section style="padding-top:24px"><div class="wrap">\n' +
      '  <div class="sec-head"><div><div class="eyebrow">수리 사례</div><h2 class="h2">' + esc(s.name) + ' 수리 사례</h2></div><a class="btn line" href="../cases.html?store=' + esc(s.id) + '">사례 더 보기 →</a></div>\n' +
      '  <div class="grid">' + cards(mine, X, '../') + '</div>\n' +
      '  <div class="more m-only"><a class="btn line" href="../cases.html?store=' + esc(s.id) + '">사례 더 보기 →</a></div>\n' +
      '</div></section>\n' : '';
    var others = X.stores.filter(function (x) { return x.id !== s.id; });
    var blogBtn = b ? '<a class="btn line" href="' + esc(b) + '" target="_blank" rel="noopener">블로그 전체 보기 ↗</a>' : '';
    return DOC_TOP + head(X, { P: '../', title: title, desc: desc, canon: o + '/stores/' + s.id, ld: ld, page: 'stores' }) +
      '</head>\n<body>\n' + top(X, '../', 'stores') +
      '<main id="main">\n\n' +
      '<div class="sub"><div class="wrap">\n' +
      '  <span class="chip">' + esc(n) + '</span>\n' +
      '  <h1>' + esc(full) + '</h1>\n' +
      '  <p class="hl">' + em(s.headline) + '</p><p class="hs">' + esc(s.intro) + '</p>\n' +
      '  <p>' + esc(s.address) + '<br>전화 ' + esc(s.tel) + ' · 휴대폰 ' + esc(s.mobile) + '</p>\n' +
      '  <div class="cta"><a class="btn pri" href="tel:' + t + '">' + IC.tel + esc(s.tel) + '</a><a class="btn ghost" href="' + m + '">' + IC.cam + '문자로 사진</a>' +
      '<a class="btn ghost" href="https://map.naver.com/p/entry/place/' + esc(s.place) + '" target="_blank" rel="noopener">' + IC.pin + '길찾기</a></div>\n' +
      '</div></div>\n\n' + aboutSec +
      '<section class="tight"><div class="wrap info">\n' +
      '  <div class="box"><h2>매장 정보</h2>\n' +
      '    <dl class="dl">\n' +
      '      <dt>주소</dt><dd>' + esc(s.address) + '</dd>\n' +
      '      <dt>전화</dt><dd><a href="tel:' + t + '">' + esc(s.tel) + '</a></dd>\n' +
      '      <dt>휴대폰</dt><dd><a href="tel:' + digits(s.mobile) + '">' + esc(s.mobile) + '</a> · <a class="sms" href="' + m + '">문자로 사진 상담</a></dd>\n' +
      '      <dt>영업시간</dt><dd>' + esc(X.hoursOpen) + '</dd>\n' +
      '      <dt>휴무</dt><dd>' + esc(h.off) + '</dd>\n' +
      (s.parking ? '      <dt>주차</dt><dd>' + esc(s.parking) + '</dd>\n' : '      \n') +
      '    </dl>\n' +
      '  </div>\n' +
      '  <div class="box"><h2>바로가기</h2>\n' +
      '    <ul class="links">\n' +
      '      \n' +
      '      <li><a href="https://m.place.naver.com/place/' + esc(s.place) + '/home" target="_blank" rel="noopener">네이버 플레이스<small>위치 · 사진</small></a></li>\n' +
      '      <li><a href="https://m.place.naver.com/place/' + esc(s.place) + '/review/visitor" target="_blank" rel="noopener">방문자 리뷰<small>네이버</small></a></li>\n' +
      (b ? '      <li><a href="' + esc(b) + '" target="_blank" rel="noopener">블로그<small>수리 기록</small></a></li>\n' : '') +
      '      ' + (ig ? '<li><a href="' + esc(ig) + '" target="_blank" rel="noopener">인스타그램<small>@' + esc(str(s.insta).replace(/^@/, '')) + '</small></a></li>' : '') + '\n' +
      '    </ul>\n' +
      '  </div>\n' +
      '</div></section>\n\n' +
      casesSec + '\n' +
      '<section class="blog"><div class="wrap">\n' +
      '  <div class="sec-head"><div><div class="eyebrow">블로그</div><h2 class="h2">' + esc(s.name) + (mine.length ? ' 최근 수리 기록' : ' 최근 수리 사례') + '</h2></div>' + blogBtn + '</div>\n' +
      '  <div class="posts">' + posts(X.posts.filter(function (p) { return p.store === s.id && !shown[p.id]; }).slice(0, 8), X, '../') + '</div>\n' +
      (blogBtn ? '  <div class="more m-only">' + blogBtn + '</div>\n' : '') +
      '</div></section>\n\n' +
      '<section><div class="wrap">\n' +
      '  <div class="eyebrow">매장 안내</div><h2 class="h2">다른 매장</h2>\n' +
      '  <div class="others' + (others.length <= 2 ? ' two' : '') + '">' + others.map(function (x) {
        return '<a href="' + esc(x.id) + '.html"><small>' + esc(n) + '</small><b>' + esc(x.name) + '</b><span>' + esc(x.near) + '</span></a>';
      }).join('') + '</div>\n' +
      '</div></section>\n\n' + faqSec +
      consult(X, '<a class="btn" href="' + m + '">' + esc(s.name) + ro(s.name) + ' 사진 보내기 →</a>') +
      '</main>\n' +
      bottom(X, '../', '<a href="tel:' + t + '">' + IC.tel + '전화</a><a class="k" href="' + m + '">' + IC.cam + '문자로 사진 보내기</a>') +
      '</body>\n</html>\n';
  }

  /* ---------- 기업 제휴 ---------- */
  function who(X) { return '<div class="who">' + (X.b2b.who || []).map(function (w) { return '<span>' + esc(w) + '</span>'; }).join('') + '</div>'; }
  function pageBusiness(X) {
    var site = X.site, o = site.origin, n = site.name, B = X.b2b;
    return DOC_TOP + head(X, { P: '', title: '법인·렌터카 차량 덴트·판금도색 제휴 | ' + n, desc: plain(B.pageDescription), canon: o + '/business', page: 'business' }) +
      '</head>\n<body>\n' + top(X, '', 'business') +
      '<main id="main">\n\n' +
      '<div class="sub biz"><picture class="biz-bg"><source media="(max-width:760px)" srcset="img/b2b-m.jpg"><img src="img/b2b.jpg" alt="여러 대의 수입차가 전시된 매장" width="1269" height="713" fetchpriority="high"></picture><div class="wrap">\n' +
      '  <div class="eyebrow">기업 제휴</div><h1>' + lines(B.title) + '</h1>\n' +
      '  <p>' + lines(B.pageLead) + '</p>\n' +
      '  <div class="cta"><button class="btn y" type="button" data-open="sheet" data-mode="call">' + IC.tel + esc(B.callBtn || '매장에 전화로 문의') + '</button><button class="btn ghost" type="button" data-open="sheet" data-mode="photo">' + IC.cam + esc(B.photoBtn || '사진 먼저 보내기') + '</button></div>\n' +
      '</div></div>\n\n' +
      '<section><div class="wrap">\n' +
      '  <span class="eyebrow">대상</span><h2 class="h2">이런 곳이라면 편해져요</h2>\n' +
      '  ' + who(X) + '\n' +
      '  <div class="pts">' + (B.points || []).map(function (v, i) {
        return '<div class="pt"><i>' + pad2(i + 1) + '</i><h3>' + esc(v.title) + '</h3><p>' + esc(v.text) + '</p></div>';
      }).join('') + '</div>\n' +
      '</div></section>\n\n' +
      '<section><div class="wrap">\n' +
      '  <span class="eyebrow">진행 순서</span><h2 class="h2">이렇게 진행해요</h2><p class="lead">' + esc(B.processLead) + '</p>\n' +
      '  <ol class="steps">' + (B.steps || []).map(function (v, i) {
        return '<li><b>' + (i + 1) + '</b><div><h4>' + esc(v.title) + '</h4><p>' + esc(v.text) + '</p></div></li>';
      }).join('') + '</ol>\n' +
      '</div></section>\n\n' +
      '<section><div class="wrap ask">\n' +
      '  <div><span class="eyebrow">문의</span><h2 class="h2">문의할 때 알려 주세요</h2>\n' +
      '    <ol class="asklist">' + (B.ask || []).map(function (a) { return '<li>' + esc(a) + '</li>'; }).join('') + '</ol></div>\n' +
      '  <div class="contact">' + X.stores.map(function (s) {
        return '<div class="ct"><b>' + esc(n) + ' ' + esc(s.name) + '</b><small>' + esc(s.near) + '</small>' +
          '<a href="tel:' + digits(s.tel) + '">' + IC.tel + esc(s.tel) + '</a>' +
          '<a href="' + sms(s.mobile) + '">' + IC.cam + esc(s.mobile) + ' · 문자로 사진</a></div>';
      }).join('') + '</div>\n' +
      '</div></section>\n' +
      '</main>\n' +
      bottom(X, '', mbarSheet()) +
      '</body>\n</html>\n';
  }

  /* ---------- 전체 ---------- */
  function build(data) {
    var X = prepare(data), out = {};
    out['index.html'] = pageIndex(X);
    out['cases.html'] = pageCases(X);
    if (X.b2b.title) out['business.html'] = pageBusiness(X);
    X.stores.forEach(function (s) { out['stores/' + s.id + '.html'] = pageStore(X, s); });
    Object.keys(out).forEach(function (k) { out[k] = brMarks(out[k]); });
    return out;
  }

  /* 모바일에서만 · PC에서만 줄바꿈: 글 속 {m} · {pc} 표시를 바꿔요 */
  var BR_RE = /[ \t]*\{(m|pc)\}[ \t]*/g;
  function brMarks(html) {
    var strip = function (t) { return t.replace(BR_RE, ' '); };
    html = html.replace(/<title>[\s\S]*?<\/title>|<script[\s\S]*?<\/script>|="[^"]*"/g, strip);
    return html.replace(BR_RE, function (m0, k) { return '<span class="sp-' + k + '"> </span><br class="br-' + k + '">'; });
  }

  /* 관리자가 저장 전에 확인하는 것들 */
  function check(data) {
    var errs = [], warn = [];
    var ids = {};
    (data.stores || []).forEach(function (s) {
      if (!/^[a-z0-9-]+$/.test(s.id || '')) errs.push('매장 주소 이름(' + s.id + ')은 영문 소문자·숫자만 돼요');
      if (ids[s.id]) errs.push('매장 이름이 겹쳐요: ' + s.id); ids[s.id] = 1;
      if (!s.name) errs.push('매장 이름이 비어 있어요');
      if (!digits(s.tel)) errs.push(s.name + ' 전화번호가 비어 있어요');
      if (!digits(s.mobile)) errs.push(s.name + ' 휴대폰 번호가 비어 있어요');
      if (!digits(s.place)) warn.push(s.name + ' 네이버 플레이스 번호가 비어 있어서 길찾기 · 리뷰 버튼이 안 열려요');
    });
    var cids = {};
    (data.cases || []).forEach(function (c) {
      var label = c.title || c.id;
      if (cids[c.id]) errs.push('사례 번호가 겹쳐요: ' + c.id); cids[c.id] = 1;
      if (!c.before || !c.after) errs.push('사진이 빠진 사례: ' + label);
      if (!c.title) errs.push('제목이 빠진 사례가 있어요');
      if (!/^\d{4}\.\d{2}\.\d{2}$/.test(c.date || '')) errs.push('날짜를 확인해 주세요: ' + label);
      if (!ids[c.store]) errs.push('매장이 없는 사례: ' + label);
      if (c.url && !safeUrl(c.url)) errs.push('블로그 주소는 https:// 로 시작해야 해요: ' + label);
    });
    var pids = {};
    (data.posts || []).forEach(function (p) {
      var label = p.title || p.url;
      if (pids[p.id]) errs.push('같은 블로그 글이 두 번 들어가 있어요: ' + label); pids[p.id] = 1;
      if (!p.img) errs.push('사진이 빠진 블로그 글: ' + label);
      if (!p.title) errs.push('제목이 빠진 블로그 글이 있어요');
      if (!/^\d{4}\.\d{2}\.\d{2}$/.test(p.date || '')) errs.push('날짜를 확인해 주세요: ' + label);
      if (!safeUrl(p.url)) errs.push('글 주소는 https:// 로 시작해야 해요: ' + label);
    });
    (data.guides || []).forEach(function (g) { if (g.url && !safeUrl(g.url)) errs.push('알아두기 링크는 https:// 로 시작해야 해요: ' + (g.title || '')); });
    var f = (data.home.featured || []).filter(function (id) { return cids[id]; }).length;
    if (f === 0) warn.push('메인 화면 대표 사례가 하나도 없어요');
    if (!cids[data.home.heroCase]) warn.push('메인 첫 화면 사진으로 고른 사례가 없어서, 대표 사례 첫 번째를 보여 줘요');
    return { errors: errs, warnings: warn };
  }

  return { build: build, check: check, FONTS: FONTS, esc: esc, flat: flat, digits: digits, safeUrl: safeUrl, ro: ro };
});
