/* 덴트마스터 홈페이지 페이지 틀.
   data/site.json(내용)으로 index.html · cases.html · stores/*.html 을 만든다.
   data/auto.json(네이버 블로그 새 수리 글)도 함께 받으면 사례 · 블로그 목록에 페이지 글자로 넣는다.
   관리자 페이지(admin.html)가 저장할 때, 그리고 매일 저녁 6시 블로그 반영 때(scripts/build.js) 이 틀로 페이지를 다시 만든다. */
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
  var IC = { cam: "<svg class=\"ic\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"2\" stroke-linecap=\"round\" stroke-linejoin=\"round\" aria-hidden=\"true\"><path d=\"M23 19a2 2 0 0 1-2 2H3a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h4l2-3h6l2 3h4a2 2 0 0 1 2 2z\"/><circle cx=\"12\" cy=\"13\" r=\"4\"/></svg>", menu: "<svg class=\"ic\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"2\" stroke-linecap=\"round\" stroke-linejoin=\"round\" aria-hidden=\"true\"><path d=\"M3 6h18M3 12h18M3 18h18\"/></svg>", x: "<svg class=\"ic\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"2\" stroke-linecap=\"round\" stroke-linejoin=\"round\" aria-hidden=\"true\"><path d=\"M18 6 6 18M6 6l12 12\"/></svg>", tel: "<svg class=\"ic\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"2\" stroke-linecap=\"round\" stroke-linejoin=\"round\" aria-hidden=\"true\"><path d=\"M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1.9.4 1.8.7 2.7a2 2 0 0 1-.5 2.1L8.1 9.8a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.5c.9.3 1.8.6 2.7.7a2 2 0 0 1 1.8 2.2z\"/></svg>", sms: "<svg class=\"ic\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"2\" stroke-linecap=\"round\" stroke-linejoin=\"round\" aria-hidden=\"true\"><path d=\"M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z\"/></svg>", pin: "<svg class=\"ic\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"2\" stroke-linecap=\"round\" stroke-linejoin=\"round\" aria-hidden=\"true\"><path d=\"M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0 1 18 0z\"/><circle cx=\"12\" cy=\"10\" r=\"3\"/></svg>" };
  var SMS_BODY = '안녕하세요, 홈페이지 보고 연락드려요.\n차종: \n다친 곳: \n(사진: 가까이 한 장, 전체 한 장)';
  var PHOTO_T = ['어느 매장으로 사진을 보낼까요?', ''];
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
  function postNo(u) { var m = /\/(\d{9,})/.exec(str(u)); return m ? m[1] : ''; }  /* 블로그 글 번호 (site.js idOf 와 같은 규칙) */

  /* ---------- 블로그 자동 사례(data/auto.json) ----------
     GitHub 가 매일 저녁 6시에 네이버 블로그 새 수리 글을 data/auto.json 에 넣어요(scripts/naver_sync.py).
     예전엔 방문자 화면에서만(site.js) 끼워 넣어서, 구글이 먼저 읽는 페이지 글자에는 없었어요.
     이제 페이지를 만들 때 같이 넣어요. 자리 · 순서 · 개수는 site.js 가 화면에서 하던 것과 똑같이 맞춰요.
     (site.js 는 페이지에 이미 있는 글 번호는 다시 넣지 않아서, 두 번 보이지 않아요) */
  function autoList(auto, sidx) {
    var items = auto && Array.isArray(auto.items) ? auto.items : [], seen = {};
    return items.filter(function (it) {
      if (!it || typeof it !== 'object') return false;
      var id = str(it.id);
      if (seen[id] || sidx[it.store] === undefined || !/^\d{9,}$/.test(id) || postNo(safeUrl(it.url)) !== id) return false;
      if (!/^\d{4}\.\d{2}\.\d{2}$/.test(str(it.date)) || !it.img) return false;
      seen[id] = 1;
      return true;
    });
  }
  /* site.js later() 와 같은 순서: 최신 날짜 먼저, 같은 날이면 자동 글 먼저, 나머지는 원래 순서 */
  function mergeLater(cur, add) {
    if (!add.length) return cur;
    var all = cur.map(function (x, i) { return { x: x, i: i }; }).concat(add.map(function (x) { return { x: x, i: -1 }; }));
    all.forEach(function (o, k) { o.k = k; });
    all.sort(function (a, b) { return a.x.date !== b.x.date ? (a.x.date > b.x.date ? -1 : 1) : (a.i - b.i) || (a.k - b.k); });
    return all.map(function (o) { return o.x; });
  }

  /* ---------- 내용 정리 ---------- */
  function byDate(a, b) { return a.date < b.date ? 1 : a.date > b.date ? -1 : 0; }
  function prepare(data, auto) {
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
    var FIRST = ['테슬라', '벤츠', 'BMW'];  /* 맨 앞에 보일 차종 순서 */
    var rank = function (b) { var i = FIRST.indexOf(b); return i < 0 ? FIRST.length : i; };
    brands.sort(function (a, b) { return rank(a) - rank(b) || cnt[b] - cnt[a] || ko(b) - ko(a) || (a < b ? -1 : a > b ? 1 : 0); });
    var pick = function (ids) { return (ids || []).map(function (id) { return cmap[id]; }).filter(Boolean); };
    var hero = cmap[data.home.heroCase] || pick(data.home.featured)[0] || allCases[0] || null;
    var h = site.hours || {};
    return { data: data, site: site, home: data.home, consult: data.consult || {}, b2b: data.b2b || {}, stores: stores, store: store,
      cases: allCases, cmap: cmap, posts: posts, brands: brands, pick: pick, hero: hero, auto: autoList(auto, sidx),
      hoursLine: [h.week, h.sat, h.off].filter(Boolean).join(' · '),
      hoursOpen: [h.week, h.sat].filter(Boolean).join(' · ') };
  }

  /* ---------- 조각 ---------- */
  /* 카드 제목은 쉼표에서 먼저 줄이 바뀌게 덩어리로 묶어요 */
  function clauses(t) { var a = str(t).split(/,\s+/); return a.length < 2 ? esc(t) : a.map(function (x, i) { return '<span class="cl">' + esc(x) + (i < a.length - 1 ? ',' : '') + '</span>'; }).join(' '); }
  function card(c, P, X, pre) {
    var s = X.store(c.store), url = safeUrl(c.url);
    var open = url ? '<a class="card" href="' + esc(url) + '" target="_blank" rel="noopener"' : '<div class="card"';
    return open + ' data-store="' + esc(c.store) + '" data-brand="' + esc(c.brand) + '">\n' +
      '  <div class="ph"><div><img src="' + esc(pre + c.before) + '" width="720" height="900" loading="lazy" alt="' + esc(c.alt) + ' 수리 전"><span class="tag">수리 전</span></div>' +
      '<div><img src="' + esc(pre + c.after) + '" width="720" height="900" loading="lazy" alt="' + esc(c.alt) + ' 수리 후"><span class="tag a">수리 후</span></div></div>\n' +
      '  <div class="bd"><div class="meta"><span class="st">' + esc(s.name) + '</span>' + esc(c.date) + '</div>' +
      '<h3>' + clauses(c.title) + '</h3><p>' + esc(c.work) + '</p></div>\n' + (url ? '</a>' : '</div>');
  }
  function cards(list, X, pre) { return list.map(function (c) { return card(c, null, X, pre); }).join(''); }
  function post(p, X, pre) {
    var url = safeUrl(p.url), s = X.store(p.store);
    var inner = '<div class="th"><img src="' + esc(pre + p.img) + '" width="640" height="480" loading="lazy" alt=""></div>' +
      '<div class="bd"><div class="meta"><span class="st">' + esc(s.name) + '</span>' + esc(p.date) + '</div><h3>' + esc(p.title) + '</h3></div>';
    return url ? '<a class="post" href="' + esc(url) + '" target="_blank" rel="noopener">' + inner + '</a>' : '<div class="post">' + inner + '</div>';
  }
  function posts(list, X, pre) { return list.map(function (p) { return post(p, X, pre); }).join(''); }
  /* 블로그 자동 글 카드 — site.js caseCard · postCard 와 같은 모양 */
  function autoCard(it, X, pre) {
    return '<a class="card auto" href="' + esc(it.url) + '" target="_blank" rel="noopener" data-store="' + esc(it.store) + '" data-brand="' + esc(it.brand) + '">\n' +
      (it.before && it.after
        ? '  <div class="ph"><div><img src="' + esc(pre + it.before) + '" width="720" height="900" loading="lazy" alt="' + esc(it.short) + ' 수리 전"><span class="tag">수리 전</span></div>' +
          '<div><img src="' + esc(pre + it.after) + '" width="720" height="900" loading="lazy" alt="' + esc(it.short) + ' 수리 후"><span class="tag a">수리 후</span></div></div>\n'
        : '  <div class="ph one"><div><img src="' + esc(pre + it.img) + '" width="720" height="450" loading="lazy" alt="' + esc(it.short) + '"></div></div>\n') +
      '  <div class="bd"><div class="meta"><span class="st">' + esc(X.store(it.store).name) + '</span>' + esc(it.date) + '</div><h3>' + clauses(it.short) + '</h3>' +
      (it.work ? '<p>' + esc(it.work) + '</p>' : '') + '</div>\n</a>';
  }
  function autoPost(it, X, pre) {
    return '<a class="post auto" href="' + esc(it.url) + '" target="_blank" rel="noopener"><div class="th"><img src="' + esc(pre + it.img) + '" width="640" height="480" loading="lazy" alt=""></div>' +
      '<div class="bd"><div class="meta"><span class="st">' + esc(X.store(it.store).name) + '</span>' + esc(it.date) + '</div><h3>' + esc(it.title) + '</h3></div></a>';
  }
  /* 블로그 새 글 목록: 자동 글을 날짜순으로 끼워 넣고 원래 개수만큼만 남겨요(site.js doPosts 와 같은 규칙).
     store: 그 매장 글만('' 이면 전체) · skip: 같은 페이지에 사례 카드로 이미 보여 준 글 번호 */
  function postList(list, X, pre, store, skip) {
    var have = {}; list.forEach(function (p) { var k = postNo(safeUrl(p.url)); if (k) have[k] = 1; });
    var add = X.auto.filter(function (it) { return (!store || it.store === store) && !have[it.id] && !(skip && skip[it.id]); });
    if (!add.length) return posts(list, X, pre);
    var cur = list.map(function (p) { return { date: p.date, html: post(p, X, pre) }; });
    return mergeLater(cur, add.map(function (it) { return { date: it.date, html: autoPost(it, X, pre) }; }))
      .slice(0, cur.length || 8).map(function (x) { return x.html; }).join('');
  }
  function wm(X) { return '<svg class="lg" viewBox="0 0 4653 1000" role="img" aria-label="' + esc(X.site.name) + '"><use href="#logo"/></svg><span>' + esc(X.site.areas) + '</span>'; }
  function blogLink(s) { return safeUrl(s.blog); }
  function insta(s) { var h = str(s.insta).replace(/^@/, '').trim(); return h ? 'https://www.instagram.com/' + h + '/' : ''; }
  /* 매장의 다른 공식 주소(네이버 플레이스 · 블로그 · 인스타그램). 구조화 데이터에 넣어 구글이 '이 매장 = 이 사이트'로 묶어 보게 해요 */
  function sameAs(s) {
    var a = [];
    if (digits(s.place)) a.push('https://m.place.naver.com/place/' + digits(s.place) + '/home');
    if (digits(s.gcid)) a.push('https://www.google.com/maps?cid=' + digits(s.gcid));  /* 구글 지도(비즈니스 프로필) CID */
    if (blogLink(s)) a.push(blogLink(s));
    if (insta(s)) a.push(insta(s));
    return a;
  }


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
      '<meta property="og:image" content="' + esc(origin) + '/img/og2.jpg">\n' +
      '<meta property="og:image:width" content="1200">\n' +
      '<meta property="og:image:height" content="630">\n' +
      '<meta name="twitter:card" content="summary_large_image">\n' +
      '<meta name="theme-color" content="#102A43">\n' +
      '<meta name="format-detection" content="telephone=no">\n' +
      '<link rel="icon" href="' + P + 'favicon.svg" type="image/svg+xml">\n' +
      '<link rel="stylesheet" href="' + P + 'dent.css">\n' +
      '<link rel="stylesheet" href="' + P + 'brand.css">\n' +
      '<link rel="stylesheet" href="' + P + 'c.css?v=83">\n' +
      '<link rel="stylesheet" href="' + P + 'b.css?v=12">\n' + typo(X, o.page || 'index') +
      (o.ld ? '<script type="application/ld+json">' + ldJson(o.ld) + '</script>\n' : '');
  }

  function storeLinks(X, P, withArea) {
    return X.stores.map(function (s) { return '<a href="' + P + 'stores/' + esc(s.id) + '.html">' + esc(s.name) + (withArea ? '<span class="area">' + esc(s.near) + '</span>' : '') + '</a>'; }).join('');
  }

  function top(X, P, cur) {
    var n = esc(X.site.name);
    return LOGO + '\n' +
      '<a class="skip" href="#main">본문으로 건너뛰기</a>\n' +
      '<div class="util"><div class="wrap">' + '<span>' + esc(X.hoursLine) + '</span></div></div>\n' +
      '<header class="hd"><div class="wrap">\n' +
      '  <a class="wm" href="' + P + 'index.html" aria-label="' + n + ' 처음 화면">' + wm(X) + '</a>\n' +
      '  <nav class="nav" aria-label="주 메뉴">' +
      '<div class="dd"><a href="' + P + 'index.html#stores"' + (cur === 'stores' ? ' aria-current="page"' : '') + '>매장 안내</a><div class="dd-m">' + storeLinks(X, P) + '</div></div>' +
      '<a href="' + P + 'cases.html"' + (cur === 'cases' ? ' aria-current="page"' : '') + '>수리 사례</a>' +
      '<a href="' + P + 'business.html"' + (cur === 'business' ? ' aria-current="page"' : '') + '>기업 제휴</a><a href="' + P + guideHref(X) + '">수리 가이드</a></nav>\n' +
      '  <button class="btn y" type="button" data-open="sheet" data-mode="photo">' + IC.sms + '문자 문의</button>\n' +
      '  <button class="menu" type="button" data-open="mnav" aria-label="메뉴 열기">' + IC.menu + '</button>\n' +
      '</div></header>\n';
  }

  function guideHref(X) { return (X.data.articles || []).length ? 'guides/index.html' : 'index.html#guides'; }
  function consult(X, button) {
    return '<div class="consult"><div class="wrap">\n' +
      '  <div><h2>' + lines(X.consult.title) + '</h2><p>' + esc(X.consult.text) + '</p></div>\n' +
      '  ' + button + '\n' +
      '</div></div>\n';
  }

  function bottom(X, P, mbar, footNums) {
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
      (footNums ? '    <p>' + X.stores.map(function (s) {
        return n + ' ' + esc(s.name) + ' <a href="tel:' + digits(s.tel) + '">' + esc(s.tel) + '</a>';
      }).join('<br>') + '</p>' : '') + '</div>\n' +
      '  <div><h5>안내</h5><ul><li><a href="' + P + 'cases.html">수리 사례</a></li><li><a href="' + P + 'business.html">기업 제휴</a></li></ul></div>\n' +
      '  <div><h5>매장</h5><ul>' + X.stores.map(function (s) {
        return '<li><a href="' + P + 'stores/' + esc(s.id) + '.html">' + n + ' ' + esc(s.name) + '</a></li>';
      }).join('') + '</ul></div>\n' +
      '  <div class="f-blog"><h5>블로그</h5><ul>' + blogs + '</ul></div>\n' +
      '  <div class="f-insta"><h5>인스타그램</h5><ul>' + instas + '</ul></div>\n' +
      '</div><div class="wrap f-bt">© ' + esc(X.site.year) + ' ' + n + '</div></footer>\n' +
      '<div class="sheet" id="sheet" hidden role="dialog" aria-modal="true" aria-labelledby="sheet-t" data-mode="photo" data-titles="' + esc(JSON.stringify(titles)) + '">\n' +
      '  <div class="sheet-bg" data-close></div>\n' +
      '  <div class="sheet-panel">\n' +
      '    <div class="sheet-hd"><div><h2 id="sheet-t">' + esc(titles.photo[0]) + '</h2><p id="sheet-d">' + esc(titles.photo[1]) + '</p></div>' +
      '<button class="x" type="button" data-close aria-label="닫기">' + IC.x + '</button></div>\n' +
      '    <ul>' + X.stores.map(function (s) {
        return '<li><div class="nm"><b>' + n + ' ' + esc(s.name) + '</b><span>전화 ' + esc(s.tel) + ' · 휴대폰 ' + esc(s.mobile) + '</span></div>' +
          '<div class="sa"><a class="c" href="tel:' + digits(s.tel) + '">' + IC.tel + '전화 문의</a>' +
          '<a class="p" href="' + sms(s.mobile) + '">' + IC.sms + '문자 문의</a></div></li>';
      }).join('') + '</ul>\n' +
      '  </div>\n' +
      '</div>\n' +
      '<div class="mnav" id="mnav" hidden role="dialog" aria-modal="true" aria-label="메뉴">\n' +
      '  <div class="mhd"><a class="wm" href="' + P + 'index.html">' + wm(X) + '</a><button class="x" type="button" data-close aria-label="메뉴 닫기">' + IC.x + '</button></div>\n' +
      '  <nav><details class="msub"><summary>매장 안내</summary>' + storeLinks(X, P) + '</details><a href="' + P + 'cases.html">수리 사례</a><a href="' + P + 'business.html">기업 제휴</a><a href="' + P + guideHref(X) + '">수리 가이드</a></nav>\n' +
      '</div>\n' +
      '<script src="' + P + 'site.js?v=13"></script>\n';
  }

  var MBAR_SHEET = '<button type="button" data-open="sheet" data-mode="call">__TEL__전화 문의</button><button class="k" type="button" data-open="sheet" data-mode="photo">__CAM__문자 문의</button>';
  function mbarSheet() { return MBAR_SHEET.replace('__TEL__', IC.tel).replace('__CAM__', IC.sms); }
  var CONSULT_SHEET = '<button class="btn" type="button" data-open="sheet" data-mode="photo">' + IC.sms + '문자 문의</button>';
  var DOC_TOP = '<!doctype html>\n<html lang="ko" class="b-dent">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n';

  function blinks(X) {
    return X.stores.filter(blogLink).map(function (s) {
      return '<a href="' + esc(blogLink(s)) + '" target="_blank" rel="noopener"><span class="go-t">' + esc(X.site.name) + '&nbsp;</span>' + esc(s.name) + ' 블로그</a>';
    }).join('');
  }

  /* ---------- 처음 화면 ---------- */
  /* 부위 고르기: [열쇠, 이름, 짧은 이름, 설명, 첫 화면 사진, [[사례 번호, 사진 설명], ...]] */
  var PARTS = [
    ['bumper', '범퍼', '범퍼', '긁힘 · 찢김', 'cybertruck_bumper', [['cybertruck_bumper', '테슬라 사이버트럭 뒷범퍼', 'cybertruck'], ['x5f', 'BMW X5 앞범퍼']]],
    ['door', '문짝', '문짝', '꺾임 · 찌그러짐', 'gla', [['gla', '벤츠 GLA 운전석 문'], ['glb', '벤츠 GLB 조수석 문']]],
    ['fender', '휀더', '휀더', '긁힘 · 밀림', 'model3dt', [['model3dt', '테슬라 모델3 뒤휀더'], ['spur', '벤틀리 앞 휀더']]],
    ['dent', '눌림 · 문콕', '눌림', '칠 없이 펴기', 'macan_hood', [['macan_hood', '포르쉐 마칸 앞바퀴 위', 'macan'], ['jetta', '폭스바겐 제타 뒷문']]],
    ['wheel', '휠', '휠', '테두리 긁힘', 'wheel', [['wheel', '포르쉐 파나메라 휠']]],
    ['etc', '석회수 · 보험', '석회수', '얼룩 · 사고 접수', 'lime', [['lime', '제네시스 GV80 지붕']]]
  ];

  function baSlider(c, cls, lazy) { /* 수리 전후 비교: 가운데 막대를 밀어서 봐요 (site.js 가 움직여요) */
    if (!c) return '';
    var lz = lazy ? ' loading="lazy"' : '';
    return '<div class="ba' + (cls ? ' ' + cls : '') + '" data-ba tabindex="0" role="slider" aria-label="수리 전후 비교 — 좌우 화살표로 움직여요" aria-valuemin="0" aria-valuemax="100" aria-valuenow="50">' +
      '<img src="' + esc(c.before) + '" width="720" height="900"' + lz + ' alt="' + esc(c.alt || c.title) + ' 수리 전">' +
      '<div class="af"><img src="' + esc(c.after) + '" width="720" height="900"' + lz + ' alt="' + esc(c.alt || c.title) + ' 수리 후"></div>' +
      '<span class="hd" aria-hidden="true"></span><span class="lb b">수리 전</span><span class="lb a">수리 후</span></div>';
  }

  function pickSec(X) {
    var home = X.home, c = X.hero;
    var title = str(home.title || '교체하기 전에, 복원할 수 있는지\n먼저 봅니다.').trim().split(/\s*\n\s*/).map(em).join('<br>');
    var tiles = PARTS.map(function (p) {
      return '<a class="ptile" href="#p-' + p[0] + '" data-part="' + p[0] + '"><img src="img/cases/' + p[4] + '_b.jpg" width="720" height="900" alt="' + esc(p[1] + ' ' + p[3]) + ' 수리 전"><span><b>' + esc(p[1]) + '</b><small>' + esc(p[3]) + '</small></span></a>';
    }).join('');
    var cap = c ? '<p class="bcap"><span>' + esc(home.heroModel || c.title) + ' · ' + esc(X.store(c.store).name) + '</span><span>가운데 막대를 밀어 보세요</span></p>' : '';
    return '<section class="pick bhero"><div class="wrap">\n' +
      '  <div class="bh-l"><h1>' + title + '</h1>\n' +
      '  <p class="lede">' + esc(X.site.areas) + ' 세 매장<br>' + esc(home.eyebrow || '덴트 · 판금도색 · 휠 복원') + '</p>\n' +
      '  <div class="bh-act">' + CONSULT_SHEET.replace('class="btn"', 'class="btn solid"') + '<a class="ln" href="#stores">가까운 매장 찾기</a></div></div>\n' +
      '  <div class="bh-r">' + baSlider(c) + cap + '</div>\n' +
      '</div>\n' +
      '<div class="wrap bpick"><h2>어디가 다쳤나요?<small>부위를 누르면 고친 사진부터 보여 드려요</small></h2>\n' +
      '  <div class="ptiles">' + tiles + '</div></div>\n' +
      '</section>\n\n';
  }

  function partsSec(X) {
    function chips(cur) { /* 부위 버튼은 칸마다 제목 바로 아래에 */
      return PARTS.map(function (p, i) {
        return '<a href="#p-' + p[0] + '" data-part="' + p[0] + '"' + (i === cur ? ' class="on"' : '') + '>' + esc(p[2]) + '</a>';
      }).join('');
    }
    var panels = PARTS.map(function (p, i) {
      var pairs = p[5].map(function (q) {
        var c = X.cmap[q[2] || q[0]];
        if (!c) return '';
        var url = safeUrl(c.url), s = X.store(c.store), name = esc(q[1]);
        var cap = url ? '<a href="' + esc(url) + '" target="_blank" rel="noopener">' + name + ' ↗</a>' : '<b>' + name + '</b>';
        return '<figure class="pair"><div class="two">' +
          '<div><img src="img/cases/' + q[0] + '_b.jpg" width="720" height="900" loading="lazy" alt="' + name + ' 수리 전"><span>수리 전</span></div>' +
          '<div><img src="img/cases/' + q[0] + '_a.jpg" width="720" height="900" loading="lazy" alt="' + name + ' 수리 후"><span class="a">수리 후</span></div></div>' +
          '<figcaption>' + cap + '<small>' + esc(s.name) + '</small></figcaption></figure>';
      }).join('');
      return '<div class="panel' + (i ? '' : ' on') + '" id="p-' + p[0] + '">\n' +
        '    <h2>' + esc(p[1]) + ', 이렇게 고쳤어요</h2>\n' +
        '    <nav class="pchips" aria-label="부위">' + chips(i) + '</nav>\n' +
        '    <div class="pairs">' + pairs + '</div>\n' +
        '  </div>';
    }).join('\n  ');
    return '<section id="parts" class="parts" hidden><div class="wrap">\n' +
      '  ' + panels + '\n' +
      '  <a class="more-line" href="cases.html">수리 사례 전체 보기</a>\n' +
      '</div></section>\n\n';
  }

  function nums(s) {
    return '<div class="nums"><a class="num tel" href="tel:' + digits(s.tel) + '">' + '<svg class="ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 9l2-5h14l2 5"/><path d="M3 9a3 3 0 0 0 6 0 3 3 0 0 0 6 0 3 3 0 0 0 6 0"/><path d="M5 12v8h14v-8"/><path d="M10 20v-5h4v5"/></svg><span class="sr">매장</span><b>' + esc(s.tel) + '</b></a><a class="num mob" href="tel:' + digits(s.mobile) + '">' + '<svg class="ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="6" y="2" width="12" height="20" rx="2.5"/><path d="M11 18h2"/></svg><span class="sr">휴대폰</span><b>' + esc(s.mobile) + '</b></a></div>';
  }

  function nearSec(X) {
    var h = X.site.hours || {}, n = esc(X.site.name);
    return '<section id="stores" class="near-s"><div class="wrap">\n' +
      '  <h2>어느 매장이 가까우세요?</h2>\n' +
      '  <div class="stabs">' + X.stores.map(function (s, i) {
        return '<a href="#st-' + esc(s.id) + '" data-st="' + esc(s.id) + '"' + (i ? '' : ' class="on"') + '>' + esc(s.name.replace(/점$/, '')) + '</a>';
      }).join('') + '</div>\n' +
      '  <div class="scards">' + X.stores.map(function (s, i) {
        return '<div class="scard' + (i ? '' : ' on') + '" id="st-' + esc(s.id) + '">\n' +
          '    <h3><a href="stores/' + esc(s.id) + '.html"><span>' + n + ' ' + esc(s.name) + '</span></a></h3>\n' +
          '    <p><span class="ln"><span class="addr">' + IC.pin + esc(flat(s.address)) + '</span><span class="area">' + esc(s.near) + '</span></span></p>\n' +
          '    ' + nums(s) + '\n' +
          '    <div class="acts">' +
          '<a href="https://map.naver.com/p/entry/place/' + esc(s.place) + '" target="_blank" rel="noopener">' + IC.pin + '길찾기</a></div>\n' +
          '  </div>';
      }).join('\n  ') + '</div>\n' +
      '</div></section>\n\n';
  }

  /* ---------- 처음 화면 (시안 C) ---------- */
  /* 덴트마스터가 먼저 보는 것: 칠 상태로 방법을 정해요 */
  function judgeSec() {
    /* 아래 줄에서 *별표* 사이 글자는 노란색으로 눈에 띄게 */
    var J = [['칠이 멀쩡하면', '덴트', '원래 도장 그대로 · *보통 당일*'], ['칠이 갈라졌으면', '도색', '펴고 칠해요 · *1~2일*'], ['찢어지거나 접혔으면', '교체 상담', '*꼭 필요한지* 먼저 말씀드려요']];
    return '<section class="cjudge" aria-label="수리 방법 고르는 기준"><div class="wrap">\n' +
      '  <p class="ey">덴트마스터가 먼저 보는 것</p>\n' +
      '  <ol>' + J.map(function (j) { return '<li><em>' + esc(j[0]) + '</em><b>' + esc(j[1]) + '</b><span>' + esc(j[2]).replace(/\*([^*]+)\*/g, '<strong>$1</strong>') + '</span></li>'; }).join('') + '</ol>\n' +
      '</div></section>\n\n';
  }
  /* 수리 전후 사진이 있는 사례(직접 넣은 사례 + 블로그 자동 사례)를 최신 순으로 */
  function pairPool(X) {
    var seen = {}, out = [];
    function workTag(w) { var a = str(w).split(/\s*·\s*/).filter(Boolean); return a.filter(function (x) { return /덴트|도색|판금|복원|교정/.test(x); })[0] || a[0] || '외형복원'; }
    function first(t) { return str(t).split(/,\s+|\s*\|\s*/)[0].trim(); }
    var man = X.cases.filter(function (c) { return c.before && c.after && c.brand; }).map(function (c) {
      return { brand: c.brand, store: c.store, date: c.date, title: first(c.title), work: workTag(c.work), before: c.before, after: c.after, img: c.before, url: safeUrl(c.url), alt: c.alt || c.title, k: 1 };
    });
    var au = X.auto.filter(function (it) { return it.before && it.after && it.brand; }).map(function (it) {
      return { brand: it.brand, store: it.store, date: it.date, title: first(it.short), work: workTag(it.work), before: it.before, after: it.after, img: it.img, url: safeUrl(it.url), alt: it.short, k: 0 };
    });
    au.concat(man).sort(function (a, b) { return a.date !== b.date ? (a.date > b.date ? -1 : 1) : a.k - b.k; }).forEach(function (c) {
      var key = c.before; if (seen[key]) return; seen[key] = 1; out.push(c);
    });
    return out;
  }
  function carSec(X) {
    var pool = pairPool(X);
    if (!pool.length) return '';
    var cnt = {}; pool.forEach(function (c) { cnt[c.brand] = (cnt[c.brand] || 0) + 1; });
    var FIRST = ['테슬라', '벤츠', 'BMW', '포르쉐'];
    var rank = function (b) { var i = FIRST.indexOf(b); return i < 0 ? FIRST.length : i; };
    var brands = Object.keys(cnt).sort(function (a, b) { return rank(a) - rank(b) || cnt[b] - cnt[a] || (a < b ? -1 : 1); });
    function cap(c) { return '<span><b>' + esc(c.brand) + '</b> · ' + esc(X.store(c.store).name) + ' · ' + esc(c.work) + '</span>'; }
    function link(c, inner) { return c.url ? '<a href="' + esc(c.url) + '" target="_blank" rel="noopener">' + inner + ' ↗</a>' : inner; }
    function panel(key, list, on) {
      var f = list[0], side = list.slice(1, 3);
      return '<div class="cpanel' + (on ? ' on' : '') + '" data-carp="' + esc(key) + '">' +
        '<p class="ccap">' + cap(f) + '</p>' + baSlider(f, 'big', !on) + '<h3>' + link(f, esc(f.title)) + '</h3>' +
        (side.length ? '<div class="cside">' + side.map(function (c) { return '<div>' + baSlider(c, 'sm', true) + '<p><small>' + esc(c.brand) + ' · ' + esc(X.store(c.store).name) + '</small>' + link(c, esc(c.title)) + '</p></div>'; }).join('') + '</div>' : '') +
        '<a class="more-line" href="cases.html' + (key ? '?brand=' + encodeURIComponent(key) : '') + '">' + (key ? esc(key) + ' 사례 전체 보기' : '수리 사례 전체 보기') + '</a></div>';
    }
    var mix = [pool[0]];
    pool.slice(1).forEach(function (c) { if (mix.length < 3 && mix.every(function (m) { return m.brand !== c.brand; })) mix.push(c); });
    return '<section id="cars" class="ccars"><div class="wrap">\n' +
      '  <div class="ctop"><h2>내 차로<br>찾아보세요</h2><p>같은 차 사례가 제일 정확한 답이에요.</p></div>\n' +
      '  <div class="cgrid"><div class="cbr" role="group" aria-label="차종">' +
      ['전체'].concat(brands).map(function (b, i) { return '<button type="button" data-car="' + (i ? esc(b) : '') + '" aria-pressed="' + (i ? 'false' : 'true') + '"' + (i ? '' : ' class="on"') + '>' + esc(b) + '</button>'; }).join('') + '</div>\n' +
      '  <div class="cpanels">' + panel('', mix, true) + brands.map(function (b) { return panel(b, pool.filter(function (c) { return c.brand === b; }), false); }).join('') + '</div></div>\n' +
      '</div></section>\n\n';
  }
  /* 사진 두 장, 문자 한 번: 단계 + 문자 대화 예시 */
  function msgSec(X) {
    var ex = pairPool(X).filter(function (c) { return c.img && c.img !== c.before; })[0] || X.hero;
    var phone = ex ? '<div class="phone" aria-hidden="true"><div class="pt">' + esc(X.site.name) + '</div>' +
      '<div class="bub me ph2"><img src="' + esc(ex.img || ex.after) + '" width="320" height="320" loading="lazy" alt=""><img src="' + esc(ex.before) + '" width="320" height="320" loading="lazy" alt=""></div>' +
      '<div class="bub me">앞범퍼 긁혔어요. 교체해야 하나요?</div><div class="bub you">교체 없이 도색으로 될 것 같아요.</div>' +
      '<div class="bub me">수리 금액이랑 기간은 얼마나 돼요?</div><div class="bub you">가견적 000원, 기간은 1~2일 예상돼요.</div><p class="pex">답장 예시</p></div>' : '';
    return '<section class="cmsg"><div class="wrap">\n' +
      '  <div class="cml"><h2>사진 두 장,<br>문자 한 번이면 돼요</h2>\n' +
      '  <ol class="csteps"><li><em>1</em><b>사진 두 장 보내기</b><span>차 전체 한 장, 가까이 한 장</span></li><li><em>2</em><b>방법 · 가견적 답장</b><span>덴트인지 도색인지 먼저 알려 드려요</span></li><li><em>3</em><b>가까운 매장 방문</b><span>' + esc(X.site.areas) + ' 중 편한 곳</span></li></ol>\n' +
      '  <button class="btn solid" type="button" data-open="sheet" data-mode="photo">' + IC.sms + '문자로 사진 보내기</button></div>\n' +
      '  ' + phone + '\n' +
      '</div></section>\n\n';
  }
  function storeSec(X) {
    var n = esc(X.site.name);
    return '<section id="stores" class="cstores"><div class="wrap">\n' +
      '  <h2>어느 매장이 가까우세요?</h2>\n' +
      '  <div class="crows">' + X.stores.map(function (s) {
        return '<div class="crow"><a class="cph" href="stores/' + esc(s.id) + '.html"><img src="' + esc(s.photo || 'img/og2.jpg') + '" width="400" height="250" loading="lazy" alt="' + n + ' ' + esc(s.name) + ' 매장 앞모습"></a>' +
          '<a class="cnm" href="stores/' + esc(s.id) + '.html"><b>' + esc(s.name) + '</b><span>' + esc(s.near) + '</span></a>' +
          (s.tagline ? '<p class="cft">' + esc(s.tagline) + '</p>' : '<p class="cft"></p>') +
          '<a class="ctel" href="tel:' + digits(s.tel) + '">' + esc(s.tel) + '</a>' +
          '<a class="cgo" href="stores/' + esc(s.id) + '.html" aria-label="' + n + ' ' + esc(s.name) + ' 안내">→</a></div>';
      }).join('') + '</div>\n' +
      '</div></section>\n\n';
  }
  function shortFaqSec(X) {
    var Q = (X.home.faq && X.home.faq.length ? X.home.faq : [
      { q: '사진만 보내도 되나요?', a: '네, 두 장이면 먼저 알려 드려요.' },
      { q: '얼마나 걸려요?', a: '덴트는 당일, 도색은 1~2일이에요.' },
      { q: '보험 수리도 되나요?', a: '네, 처리 순서부터 안내해요.' },
      { q: '주차되나요?', a: '세 매장 모두 앞에 주차돼요.' }]).filter(function (f) { return f && f.q && f.a; });
    var s0 = X.stores[0];
    return '<section class="cfaq"><div class="wrap">\n' +
      '  <h2>짧게 답해 드려요</h2>\n' +
      '  <dl class="cq">' + Q.map(function (f) { return '<div><dt>' + esc(f.q) + '</dt><dd>' + esc(f.a) + '</dd></div>'; }).join('') + '</dl>\n' +
      (s0 ? '  <a class="call" href="#stores">매장별 자주 묻는 질문은 각 매장 페이지에 있어요 →</a>\n' : '') +
      '</div></section>\n\n';
  }

  function giantSec(X) { /* 맨 아래 큰 글씨 줄: 기업 제휴 · 수리 가이드 · 문자 문의 */
    var rows = [];
    if (X.b2b.title) rows.push('<a class="grow" href="business.html"><b>기업 제휴</b><span>' + esc(flat(X.b2b.title)) + '</span><i aria-hidden="true">→</i></a>');
    rows.push('<a class="grow" href="' + ((X.data.articles || []).length ? 'guides/index.html' : '#guides') + '"><b>수리 가이드</b><span>덴트와 판금도색 차이, 감가, 보험 수리 순서</span><i aria-hidden="true">→</i></a>');
    rows.push('<button class="grow" type="button" data-open="sheet" data-mode="photo"><b>문자 문의</b><span>' + esc(X.consult.text || '다친 곳 가까이 한 장 · 차 전체 한 장') + '</span><i aria-hidden="true">→</i></button>');
    return '<section class="giant" aria-label="더 알아보기"><div class="wrap">' + rows.join('') + '</div></section>\n\n';
  }

  function pageIndex(X) {
    var site = X.site, home = X.home, o = site.origin;
    /* 매장마다 매장 페이지와 같은 @id 를 달고 플레이스 · 블로그 · 인스타 주소를 이어 둬요 */
    var ld = { '@context': 'https://schema.org', '@type': 'Organization', '@id': o + '/#org', name: site.name, url: o,
      subOrganization: X.stores.map(function (s) {
        return { '@type': 'AutoRepair', '@id': o + '/stores/' + s.id + '#store', name: site.name + ' ' + s.name, url: o + '/stores/' + s.id, telephone: s.tel, sameAs: sameAs(s) };
      }) };
    var blogSec = '<section id="blog" class="home-blog"><div class="wrap">\n' +
      '  <h2>최근 수리 글</h2>\n' +
      '  <div class="posts">' + postList(X.posts.slice(0, 8), X, '', '', null) + '</div>\n' +
      '  <button class="more-btn" type="button" data-more aria-expanded="false">블로그 글 더 보기</button>\n' +
      '  <div class="more-box">\n' +
      '    <div class="blinks">' + blinks(X) + '</div>\n' +
      '  </div>\n' +
      '</div></section>\n\n';
    var bizSec = X.b2b.title ? '<section class="home-biz"><div class="wrap">\n' +
      '  <h2>기업 제휴</h2>\n' +
      '  <a href="business.html"><b>' + String(X.b2b.title).split('\n').map(function (t) { return esc(t.trim()); }).join(' <br class="mb">') + '</b><span class="go">바로가기</span></a>\n' +
      '</div></section>\n\n' : '';
    var infoSec = '<section class="home-info"><div class="wrap">\n' +
      '  <div id="guides"><h2>고치기 전에 알아두기</h2>\n' +
      '    <div class="g-grid">' + homeGuides(X).map(function (g) {
        var u = safeUrl(g.url);
        var inner = '<i>' + esc(g.tag) + '</i><h3>' + esc(g.title) + '</h3><p>' + esc(g.text) + '</p>';
        var own = u && u.indexOf(X.site.origin + '/') === 0;
        return u ? '<a class="g" href="' + esc(u) + '"' + (own ? '' : ' target="_blank" rel="noopener"') + '>' + inner + '</a>'
          : '<div class="g">' + inner + '</div>';
      }).join('') + '</div>' + ((X.data.articles || []).length ? '<p class="g-more"><a href="guides/index.html">알아두기 글 전체 보기</a></p>' : '') + '</div>\n' +
      '</div></section>\n\n';
    return INDEX_TOP +
      head(X, { P: '', title: site.title, ogTitle: home.ogTitle, desc: home.description, canon: o + '/', ld: ld }) +
      '</head>\n<body class="home">\n' + top(X, '', '') +
      '<main id="main">\n\n' +
      pickSec(X) + judgeSec() + carSec(X) + partsSec(X) + msgSec(X) + storeSec(X) + blogSec + shortFaqSec(X) + giantSec(X) +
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
        '<div class="posts">' + postList(X.posts.filter(function (p) { return p.store === s.id; }).slice(0, 8), X, '', s.id, null) + '</div>' +
        (b ? '<div class="more"><a class="btn line" href="' + esc(b) + '" target="_blank" rel="noopener">' + esc(s.name) + ' 블로그에서 더 보기</a></div>' : '') +
        '</div>\n';
    }).join('');
    /* 블로그 자동 사례: 목록에 없는 글 번호만 날짜순으로 끼우고, 처음 보는 차종은 차종 버튼 끝에 붙여요(site.js doCases 와 같은 규칙) */
    var have = {}; X.cases.forEach(function (c) { var k = postNo(safeUrl(c.url)); if (k) have[k] = 1; });
    var add = X.auto.filter(function (it) { return !have[it.id]; });
    var list = mergeLater(X.cases.map(function (c) { return { date: c.date, html: card(c, null, X, '') }; }),
      add.map(function (it) { return { date: it.date, html: autoCard(it, X, '') }; }));
    var known = {}; X.brands.forEach(function (b) { known[b] = 1; });
    var newBrands = [];
    add.forEach(function (it) { if (it.brand && !known[it.brand]) { known[it.brand] = 1; newBrands.push(it.brand); } });
    return DOC_TOP + head(X, { P: '', title: title, desc: desc, canon: o + '/cases', page: 'cases' }) +
      '</head>\n<body>\n' + top(X, '', 'cases') +
      '<main id="main">\n\n' +
      '<div class="sub"><div class="wrap">\n' +
      '  <h1>수리 사례</h1>\n' +
      '  <p>매장 블로그의 차종별 대표 사례와 최근 수리 사례를 올려요.{m}사진을 누르면 블로그 글로 이어져요.</p>\n' +
      '</div></div>\n' +
      '<section class="tight"><div class="wrap">\n' +
      '  <div class="frow"><em>매장</em><div class="filters" role="group" aria-label="매장"><button type="button" data-f="store" data-v="" aria-pressed="true" class="on">전체</button>' +
      X.stores.map(function (s) { return '<button type="button" data-f="store" data-v="' + esc(s.id) + '" aria-pressed="false">' + esc(s.name) + '</button>'; }).join('') + '</div></div>\n' +
      '  <div class="frow"><em>차종</em><div class="filters" role="group" aria-label="차종"><button type="button" data-f="brand" data-v="" aria-pressed="true" class="on">전체</button>' +
      /* 앞의 세 칸은 글자 수가 매장 이름과 같은 차종이라 위 줄과 세로로 맞아요 */
      ['테슬라', '포르쉐', '아우디'].filter(function (b) { return X.brands.indexOf(b) >= 0; }).concat(X.brands.filter(function (b) { return ['테슬라', '포르쉐', '아우디'].indexOf(b) < 0; })).concat(newBrands).map(function (b) { return '<button type="button" data-f="brand" data-v="' + esc(b) + '" aria-pressed="false">' + esc(b) + '</button>'; }).join('') + '</div></div>\n' +
      '  <div class="grid" id="case-list">' + list.map(function (x) { return x.html; }).join('') + '</div>\n' +
      '  <div class="empty" id="case-empty" hidden><b>이 조건의 사례는 아직 정리 중이에요</b><p>매장 블로그에서 더 많은 수리 기록을 볼 수 있어요.</p></div>\n' +
      fallback +
      '  <h2 class="h2" style="font-size:22px;margin-top:64px">네이버 블로그에서 더 보기</h2>\n' +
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
    var desc = full + ' — ' + (s.seo ? s.seo + ' ' : '') + '덴트 · 판금도색 · 외형복원. ' + plain(s.headline) + '. ' + flat(s.address) + ' · ' + s.tel + ' · ' + s.mobile + (X.hoursOpen ? ' · ' + X.hoursOpen : '') + '. 사진으로 먼저 상담하세요.';
    var ld = { '@context': 'https://schema.org', '@type': 'AutoRepair', '@id': o + '/stores/' + s.id + '#store', name: full, url: o + '/stores/' + s.id, telephone: s.tel,
      image: o + '/img/og2.jpg', address: postal(s.address) };
    var spec = hoursSpec(h);
    if (spec.length) ld.openingHoursSpecification = spec;
    if (str(s.about).trim()) ld.description = flat(s.about);
    ld.sameAs = sameAs(s);
    ld.parentOrganization = { '@type': 'Organization', '@id': o + '/#org', name: n, url: o };
    /* 자주 묻는 질문: 첫 질문(운영 시간)은 영업시간 설정에서 자동으로 만들어요 */
    var faqs = (s.faq || []).filter(function (f) { return f && f.q && f.a; });
    if (X.hoursOpen) faqs.unshift({ q: '운영 시간은 어떻게 되나요?', a: [h.week, str(h.sat).replace(/^토 /, '토요일 ')].filter(Boolean).join(', ') + '예요.' + (h.off ? '{m}' + h.off + '예요.' : '') });
    var faqSec = faqs.length ? '<section class="faq-s"><div class="wrap">\n' +
      '  <h2 class="h2">' + esc(s.name) + ' 자주 묻는 질문</h2>\n' +
      '  <dl class="faq">' + faqs.map(function (f) { return '<div class="qa"><dt>' + esc(f.q) + '</dt><dd>' + lines(f.a).replace(/ (?=[^ <>]{1,6}[.?](?: |<|$))/g, '&nbsp;').replace(/ · /g, '&nbsp;· ').replace(/\d{2,4}-\d{3,4}-\d{4}|\d{1,2}–\d{1,2}시[가-힣]*\.?/g, '<span class="nw">$&</span>') + '</dd></div>'; }).join('') + '</dl>\n' +
      '</div></section>\n\n' : '';
    var mine = X.pick(s.cases).filter(function (c) { return c.store === s.id; });
    /* 위 수리 사례 카드로 이미 보여 준 블로그 글은 아래 블로그 목록에서 빼요(같은 글이 두 번 안 보이게) */
    var shown = {}; mine.forEach(function (c) { var m = /\/(\d{9,})/.exec(str(c.url)); if (m) shown[m[1]] = 1; });
    var casesSec = mine.length ? '<section style="padding-top:24px"><div class="wrap">\n' +
      '  <div class="sec-head"><div><h2 class="h2">' + esc(s.name) + ' 수리 사례</h2></div><a class="btn line" href="../cases.html?store=' + esc(s.id) + '">수리 사례 전체 보기</a></div>\n' +
      '  <div class="grid">' + cards(mine, X, '../') + '</div>\n' +
      '  <div class="more m-only"><a class="btn line" href="../cases.html?store=' + esc(s.id) + '">수리 사례 전체 보기</a></div>\n' +
      '</div></section>\n' : '';
    var aboutSec = str(s.about).trim() ? '<section class="store-about"><div class="wrap">\n  <h2 class="h2">' + esc(s.name) + ' 소개</h2>\n  <p>' + esc(flat(s.about)) + '</p>\n</div></section>\n\n' : '';
    var others = X.stores.filter(function (x) { return x.id !== s.id; });
    var blogBtn = b ? '<a class="btn line" href="' + esc(b) + '" target="_blank" rel="noopener">블로그 전체 보기</a>' : '';
    /* 알아두기 글: 매장마다 고른 글(s.articles)을 카드로 보여 줘요. 아직 공개 전인 글은 저절로 빠져요 */
    var arts = (s.articles || []).map(function (id) { return (X.data.articles || []).filter(function (a) { return a.id === id; })[0]; }).filter(Boolean);
    var guideBtn = '<a class="btn line" href="../' + guideHref(X) + '">알아두기 글 전체 보기</a>';
    var guideSec = arts.length ? '<section class="store-guides"><div class="wrap">\n' +
      '  <div class="sec-head"><div><h2 class="h2">수리 전에 알아두기</h2></div>' + guideBtn + '</div>\n' +
      '  <ul class="art-list">' + arts.map(function (a) {
        return '<li><a href="../guides/' + esc(a.id) + '.html"><i>' + esc(a.tag) + '</i><b>' + esc(a.title) + '</b><span>' + esc(a.lead) + '</span></a></li>';
      }).join('') + '</ul>\n' +
      '  <div class="more m-only">' + guideBtn + '</div>\n' +
      '</div></section>\n\n' : '';
    return DOC_TOP + head(X, { P: '../', title: title, desc: desc, canon: o + '/stores/' + s.id, ld: ld, page: 'stores' }) +
      '</head>\n<body>\n' + top(X, '../', 'stores') +
      '<main id="main" class="store-page">\n\n' +
      '<div class="sub"><div class="wrap' + (s.photo ? ' has-ph' : '') + '">\n' +
      '  <h1>' + esc(full) + '</h1>\n' +
      '  <p class="hl">' + em(s.headline).replace(/,\s+/g, ',<br>') + '</p><p class="hs">' + lines(s.intro) + '</p>\n' +
      (s.photo ? '  <figure class="store-ph"><img src="../' + esc(s.photo) + '"' + (s.photoSize ? ' width="' + s.photoSize[0] + '" height="' + s.photoSize[1] + '"' : '') + ' alt="' + esc(full) + ' 매장 앞모습"></figure>\n' : '') +
      '  <p class="addr">' + IC.pin + esc(flat(s.address)) + (s.near ? '<span class="area">' + esc(s.near) + '</span>' : '') + '</p>\n' +
      '  ' + nums(s) + '\n' +
      '  <div class="cta">' +
      '<a class="btn ghost" href="https://map.naver.com/p/entry/place/' + esc(s.place) + '" target="_blank" rel="noopener">' + IC.pin + '길찾기</a></div>\n' +
      '</div></div>\n\n' + aboutSec + casesSec + '\n' +
      '<section class="tight"><div class="wrap info">\n' +
      '  <div class="box"><h2>매장 정보</h2>\n' +
      '    <dl class="dl">\n' +
      '      <dt class="ad">주소</dt><dd class="addr">' + esc(flat(s.address)) + '</dd>\n' +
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
      '<section class="blog"><div class="wrap">\n' +
      '  <div class="sec-head"><div><h2 class="h2">' + esc(s.name) + (mine.length ? ' 최근 수리 기록' : ' 최근 수리 사례') + '</h2></div>' + blogBtn + '</div>\n' +
      '  <div class="posts">' + postList(X.posts.filter(function (p) { return p.store === s.id && !shown[p.id]; }).slice(0, 8), X, '../', s.id, shown) + '</div>\n' +
      (blogBtn ? '  <div class="more m-only">' + blogBtn + '</div>\n' : '') +
      '</div></section>\n\n' +
      faqSec + guideSec +
      '<section><div class="wrap">\n' +
      '  <h2 class="h2">다른 매장</h2>\n' +
      '  <div class="others' + (others.length <= 2 ? ' two' : '') + '">' + others.map(function (x) {
        return '<a href="' + esc(x.id) + '.html"><b>' + esc(n) + ' ' + esc(x.name) + '</b><span class="area">' + esc(x.near) + '</span><em class="go">바로가기</em></a>';
      }).join('') + '</div>\n' +
      '</div></section>\n\n' +
      consult(X, '<a class="btn" href="' + m + '">' + IC.sms + esc(s.name) + ' 문자 문의</a>') +
      '</main>\n' +
      bottom(X, '../', '<a href="tel:' + t + '">' + IC.tel + '전화 문의</a><a class="k" href="' + m + '">' + IC.sms + '문자 문의</a>') +
      '</body>\n</html>\n';
  }

  /* ---------- 기업 제휴 ---------- */
  function who(X) { return '<div class="who">' + (X.b2b.who || []).map(function (w) { return '<span>' + esc(w) + '</span>'; }).join('') + '</div>'; }
  /* 알려 주실 항목을 한 문장으로 풀어 써요 */
  function askText(list) {
    var t = (list || []).map(function (a) { return String(a).trim().replace(/\s+\(/g, '('); }).filter(Boolean).join(', ');
    if (!t) return '';
    var c = t.replace(/\([^()]*\)$/, '').trim().slice(-1).charCodeAt(0);
    var p = c >= 0xAC00 && c <= 0xD7A3 && (c - 0xAC00) % 28 ? '을' : '를';
    return t + p + ' 알려 주세요.';
  }

  function homeGuides(X) {
    var all = X.data.guides || [], pre = X.site.origin + '/';
    var own = all.filter(function (g) { return String(g.url || '').indexOf(pre) === 0; });
    var ext = all.filter(function (g) { return String(g.url || '').indexOf(pre) !== 0; });
    return own.slice(0, 6).concat(ext);
  }

  function pageBusiness(X) {
    var site = X.site, o = site.origin, n = site.name, B = X.b2b;
    return DOC_TOP + head(X, { P: '', title: '법인·렌터카 차량 덴트·판금도색 제휴 | ' + n, desc: plain(B.pageDescription), canon: o + '/business', page: 'business' }) +
      '</head>\n<body>\n' + top(X, '', 'business') +
      '<main id="main" class="biz-page">\n\n' +
      '<div class="pxh" data-pxh data-intro="zoom">\n  <div class="pxh-stage">\n' +
      '    <picture class="pxh-l pxh-photo" data-depth=".18" data-zoom=".12"><source media="(max-width:760px)" srcset="img/b2b-m.jpg"><img src="img/b2b.jpg" alt="여러 대의 수입차가 전시된 매장" width="1269" height="713" fetchpriority="high"></picture>\n' +
      '    <div class="pxh-l pxh-sweep" aria-hidden="true"></div><div class="pxh-l pxh-shade" aria-hidden="true"></div><div class="pxh-l pxh-low" aria-hidden="true"></div><div class="pxh-l pxh-word" data-depth="-.10" aria-hidden="true">BUSINESS</div>\n  </div>\n' +
      '  <div class="pxh-copy" data-depth="-.32" data-fade="1"><div class="wrap">\n' +
      '  <div class="eyebrow">기업 제휴</div><h1>' + lines(B.title) + '</h1>\n' +
      (B.pageLeadMobile ? '  <p class="lead-pc">' + lines(B.pageLead) + '</p>\n  <p class="lead-m">' + lines(B.pageLeadMobile) + '</p>\n' : '  <p>' + lines(B.pageLead) + '</p>\n') +
      '  <div class="cta"><button class="btn y" type="button" data-open="sheet" data-mode="call">' + IC.tel + esc(B.callBtn || '매장에 전화로 문의') + '</button><button class="btn ghost" type="button" data-open="sheet" data-mode="photo">' + IC.sms + esc(B.photoBtn || '문자 문의') + '</button></div>\n' +
      '  </div></div>\n' +
      '  <div class="pxh-strip" data-strip>' + (B.points || []).slice(0, 3).map(function (v) { return '<div><b>' + esc(v.title) + '</b><span>' + esc(str(v.text).split("\n")[0]) + '</span></div>'; }).join('') + '</div>\n' +
      '  <p class="pxh-hint" aria-hidden="true">아래로 내려 보세요</p>\n' +
      '</div>\n\n' +
      '<section><div class="wrap">\n' +
      '  <h2 class="h2">업체별 맞춤 관리</h2>\n' +
      '  <div class="pts">' + (B.points || []).map(function (v, i) {
        return '<div class="pt"><h3>' + esc(v.title) + '</h3><p>' + lines(v.text) + '</p></div>';
      }).join('') + '</div>\n' +
      '</div></section>\n\n' +
      '<section><div class="wrap">\n' +
      '  <h2 class="h2">이렇게 진행해요</h2><p class="lead">' + lines(B.processLead) + '</p>\n' +
      '  <ol class="steps">' + (B.steps || []).map(function (v, i) {
        return '<li><b>' + (i + 1) + '</b><div><h4>' + esc(v.title) + '</h4><p>' + lines(v.text) + '</p></div></li>';
      }).join('') + '</ol>\n' +
      '</div></section>\n\n' +
      '<section><div class="wrap ask">\n' +
      '  <div><h2 class="h2">문의할 때 알려 주세요</h2>\n' +
      '    <p class="asktext">' + esc(askText(B.ask)) + '</p></div>\n' +
      '  <div class="contact">' + X.stores.map(function (s) {
        return '<div class="ct"><div class="ct-hd"><b>' + esc(n) + ' ' + esc(s.name) + '</b><small class="area">' + esc(s.near) + '</small></div>' +
          nums(s) + '</div>';
      }).join('') + '</div>\n' +
      '</div></section>\n' +
      '</main>\n' +
      bottom(X, '', mbarSheet()) +
      '</body>\n</html>\n';
  }

  /* ---------- 예약 공개: publishAt(한국 날짜)이 오늘이거나 지난 글만 보여요 ---------- */
  function todayKST() {
    var t = (typeof process !== 'undefined' && process.env && process.env.BUILD_TODAY) || '';
    if (/^\d{4}-\d{2}-\d{2}$/.test(t)) return t;
    return new Date(Date.now() + 9 * 3600e3).toISOString().slice(0, 10);
  }
  function gate(data) {
    var today = todayKST(), hidden = {}, d = {};
    Object.keys(data).forEach(function (k) { d[k] = data[k]; });
    var arts = (data.articles || []).map(function (a, i) { return { a: a, i: i }; }).filter(function (x) {
      if (!x.a.publishAt || x.a.publishAt <= today) return true;
      hidden[x.a.id] = 1; return false;
    });
    arts.sort(function (p, q) {
      var dp = p.a.publishAt || p.a.date || '', dq = q.a.publishAt || q.a.date || '';
      return dp === dq ? p.i - q.i : (dp < dq ? 1 : -1);
    });
    d.articles = arts.map(function (x) { return x.a; });
    d.guides = (data.guides || []).filter(function (g) {
      var m = /\/guides\/([a-z0-9-]+)\/?$/.exec(String(g.url || ''));
      return !(m && hidden[m[1]]);
    });
    return d;
  }

  /* ---------- 알아두기 글 (guides/<id>.html) ---------- */
  function artItem(it) {
    if (it && typeof it === 'object') return '<li><b>' + esc(it.t) + '</b> ' + esc(it.x) + '</li>';
    return '<li>' + esc(it) + '</li>';
  }
  function artSection(sec, i) {
    var h = '<h2 id="s' + (i + 1) + '">' + esc(sec.h) + '</h2>\n';
    (sec.p || []).forEach(function (t) { h += '<p>' + esc(t) + '</p>\n'; });
    if (sec.table) {
      h += '<div class="tbl"><table><thead><tr>' + (sec.table.head || []).map(function (c) { return '<th scope="col">' + esc(c) + '</th>'; }).join('') + '</tr></thead><tbody>' +
        (sec.table.rows || []).map(function (r) { return '<tr>' + r.map(function (c, i) { return i === 0 ? '<th scope="row">' + esc(c) + '</th>' : '<td>' + esc(c) + '</td>'; }).join('') + '</tr>'; }).join('') + '</tbody></table></div>\n';
    }
    if (sec.ul && sec.ul.length) h += '<ul>' + sec.ul.map(artItem).join('') + '</ul>\n';
    if (sec.ol && sec.ol.length) h += '<ol>' + sec.ol.map(artItem).join('') + '</ol>\n';
    if (sec.note) h += '<p class="note">' + esc(sec.note) + '</p>\n';
    return h;
  }

  function pageArticle(X, a) {
    var site = X.site, o = site.origin, n = site.name, canon = o + '/guides/' + a.id;
    var title = a.title + ' | ' + n;
    var ld = { '@context': 'https://schema.org', '@type': 'Article', headline: a.title, description: a.desc, inLanguage: 'ko',
      datePublished: a.publishAt || a.date, dateModified: a.publishAt || a.date, mainEntityOfPage: canon, image: o + '/img/og2.jpg',
      author: { '@type': 'Organization', '@id': o + '/#org', name: n, url: o },
      publisher: { '@type': 'Organization', '@id': o + '/#org', name: n, url: o } };
    var live = (X.data.articles || []).filter(function (x) { return x.id !== a.id; }), more = [];
    (a.related || []).forEach(function (id) { live.forEach(function (x) { if (x.id === id && more.length < 3) more.push(x); }); });
    live.forEach(function (x) { if (more.length < 3 && more.indexOf(x) < 0) more.push(x); });
    /* 옆 칸: 이 글의 순서(소제목으로 바로 가기) + 사진 상담 — PC에서만 보이고, 읽는 동안 따라와요 */
    var secs = a.sections || [];
    var toc = secs.length > 1 ? '<nav class="as-box as-toc" aria-label="이 글에서"><b>이 글에서</b><ol>' +
      secs.map(function (sec, i) { return '<li><a href="#s' + (i + 1) + '">' + esc(sec.h) + '</a></li>'; }).join('') + '</ol></nav>' : '';
    var side = '<aside class="art-side">' + toc +
      '<div class="as-box as-cta"><b>사진 두 장이면 돼요</b><p>다친 곳 가까이 한 장, 차 전체 한 장을 보내 주시면 수리 방법부터 알려 드려요.</p>' +
      '<button class="btn" type="button" data-open="sheet" data-mode="photo">' + IC.sms + '문자 문의</button></div></aside>';
    var allBtn = '<a class="btn line" href="index.html">알아두기 글 전체 보기</a>';
    return DOC_TOP + head(X, { P: '../', title: title, ogTitle: a.title, desc: a.desc, canon: canon, ld: ld, page: 'guides' }) +
      '</head>\n<body>\n' + top(X, '../', 'guides') +
      '<main id="main" class="guide-page">\n\n' +
      '<div class="sub"><div class="wrap">\n' +
      '  <div class="eyebrow">' + esc(a.tag) + '</div><h1>' + esc(a.title) + '</h1>\n' +
      '  <p>' + lines(a.lead) + '</p>\n' +
      '</div></div>\n\n' +
      '<section class="art-sec"><div class="wrap art-wrap"><article class="art">\n' + secs.map(artSection).join('') + '</article>' + side + '</div></section>\n' +
      (more.length ? '<section class="art-more-s"><div class="wrap">\n' +
        '  <div class="sec-head"><div><h2 class="h2">함께 보면 좋은 글</h2></div>' + allBtn + '</div>\n' +
        '  <ul class="ga-grid">' + more.map(function (x) { return '<li><a href="' + esc(x.id) + '.html"><span class="tg">' + esc(x.tag) + '</span><b>' + esc(x.title) + '</b><span class="ld">' + esc(x.lead) + '</span></a></li>'; }).join('') + '</ul>\n' +
        '  <div class="more m-only">' + allBtn + '</div>\n' +
        '</div></section>\n' : '') +
      consult(X, CONSULT_SHEET) +
      '</main>\n' +
      bottom(X, '../', mbarSheet()) +
      '</body>\n</html>\n';
  }

  /* 알아두기 목록: 주제 버튼(site.json guideGroups · 글마다 group, site.js 가 걸러요) + 세 칸 목록 */
  function daysBefore(ymd, n) { var t = Date.parse(ymd + 'T00:00:00Z'); return isNaN(t) ? '' : new Date(t - n * 864e5).toISOString().slice(0, 10); }
  function pageGuidesIndex(X) {
    var site = X.site, o = site.origin, n = site.name, arts = X.data.articles || [], faq = X.data.faq || [];
    var newFrom = daysBefore(todayKST(), 2);  /* 오늘 포함 최근 3일 안에 올라온 글은 '새 글' */
    var groups = (X.data.guideGroups || []).map(function (g) {
      return { id: str(g.id), name: str(g.name), n: arts.filter(function (a) { return a.group === g.id; }).length };
    }).filter(function (g) { return g.id && g.name && g.n; });
    var ld = [{ '@context': 'https://schema.org', '@type': 'CollectionPage', name: '수리 전에 알아두기', url: o + '/guides', inLanguage: 'ko',
      isPartOf: { '@id': o + '/#org' },
      hasPart: arts.map(function (a) { return { '@type': 'Article', headline: a.title, url: o + '/guides/' + a.id }; }) }];
    if (faq.length) ld.push({ '@context': 'https://schema.org', '@type': 'FAQPage', mainEntity: faq.map(function (f) {
      return { '@type': 'Question', name: f.q, acceptedAnswer: { '@type': 'Answer', text: f.a } }; }) });
    return DOC_TOP + head(X, { P: '../', title: '수리 전에 알아두기 | ' + n, ogTitle: '수리 전에 알아두기', canon: o + '/guides', page: 'guides', ld: ld,
      desc: '덴트 · 판금도색 · 외형복원을 맡기기 전에 알아두면 좋은 내용을 모았어요. 보험, 감가, 문콕, 범퍼, 휠, 우박까지 쉽게 정리했어요.' }) +
      '</head>\n<body>\n' + top(X, '../', 'guides') +
      '<main id="main" class="guide-page">\n\n' +
      '<div class="sub"><div class="wrap">\n  <div class="eyebrow">수리 가이드</div><h1>수리 전에 알아두기</h1>\n  <p>맡기기 전에 궁금한 내용을 쉽게 정리했어요.</p>\n</div></div>\n\n' +
      '<section class="g-sec"><div class="wrap">\n' +
      (groups.length ? '<div class="g-chips" role="group" aria-label="주제로 골라 보기"><button type="button" class="on" aria-pressed="true" data-g="">전체 <b>' + arts.length + '</b></button>' +
        groups.map(function (g) { return '<button type="button" aria-pressed="false" data-g="' + esc(g.id) + '">' + esc(g.name) + ' <b>' + g.n + '</b></button>'; }).join('') + '</div>\n' : '') +
      '<ul class="ga-grid">' + arts.map(function (a) {
        var fresh = newFrom && (a.publishAt || a.date || '') >= newFrom;
        return '<li' + (a.group ? ' data-g="' + esc(a.group) + '"' : '') + '><a href="' + esc(a.id) + '.html"><span class="tg">' + esc(a.tag) + (fresh ? '<i class="g-new">새 글</i>' : '') + '</span>' +
          '<b>' + esc(a.title) + '</b><span class="ld">' + esc(a.lead) + '</span></a></li>';
      }).join('') + '</ul>\n' +
      '</div></section>\n' +
      (faq.length ? '<section class="g-faq"><div class="wrap">\n<h2 class="h2">자주 묻는 질문</h2>\n<dl class="g-qa">' +
        faq.map(function (f) { return '<div><dt>' + esc(f.q) + '</dt><dd>' + esc(f.a) + '</dd></div>'; }).join('') + '</dl>\n</div></section>\n' : '') +
      consult(X, CONSULT_SHEET) +
      '</main>\n' +
      bottom(X, '../', mbarSheet()) +
      '</body>\n</html>\n';
  }

  /* ---------- 전체 ---------- */
  function build(data, auto) {  /* auto: data/auto.json 내용(없어도 돼요 — 그땐 예전처럼 site.json 만으로 만들어요) */
    data = gate(data);
    var X = prepare(data, auto), out = {};
    out['index.html'] = pageIndex(X);
    out['cases.html'] = pageCases(X);
    if (X.b2b.title) out['business.html'] = pageBusiness(X);
    X.stores.forEach(function (s) { out['stores/' + s.id + '.html'] = pageStore(X, s); });
    (data.articles || []).forEach(function (a) { out['guides/' + a.id + '.html'] = pageArticle(X, a); });
    if ((data.articles || []).length) out['guides/index.html'] = pageGuidesIndex(X);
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
    var aids = {};
    (data.articles || []).forEach(function (a) {
      if (!/^[a-z0-9-]+$/.test(a.id || '')) errs.push('알아두기 글 주소 이름(' + a.id + ')은 영문 소문자·숫자만 돼요');
      if (aids[a.id]) errs.push('알아두기 글 주소가 겹쳐요: ' + a.id); aids[a.id] = 1;
      if (!a.title || !a.desc) errs.push('제목이나 설명이 빠진 알아두기 글: ' + a.id);
      if (a.publishAt && !/^\d{4}-\d{2}-\d{2}$/.test(a.publishAt)) errs.push('공개 예정일 형식(2026-12-20)을 확인해 주세요: ' + a.id);
    });
    (data.stores || []).forEach(function (s) {
      (s.articles || []).forEach(function (id) { if (!aids[id]) warn.push(s.name + ' 페이지에 넣을 알아두기 글을 찾을 수 없어요: ' + id); });
    });
    var gids = {};
    (data.guideGroups || []).forEach(function (g) { if (g && g.id) gids[g.id] = 1; });
    (data.articles || []).forEach(function (a) { if (a.group && !gids[a.group]) warn.push('알아두기 글의 주제(' + a.group + ')를 찾을 수 없어요: ' + a.id); });
    var f = (data.home.featured || []).filter(function (id) { return cids[id]; }).length;
    if (f === 0) warn.push('메인 화면 대표 사례가 하나도 없어요');
    if (!cids[data.home.heroCase]) warn.push('메인 첫 화면 사진으로 고른 사례가 없어서, 대표 사례 첫 번째를 보여 줘요');
    return { errors: errs, warnings: warn };
  }

  /* AI 검색(ChatGPT 등)이 사이트를 한 번에 파악하게 돕는 요약 파일(llms.txt) */
  function llms(data) {
    data = gate(data);
    var site = data.site, o = site.origin, L = [];
    L.push('# ' + site.name, '');
    L.push('> 자동차 덴트 · 판금도색 · 외형복원 전문점. 강남 · 서초 · 동탄 3개 매장을 운영해요. 칠이 멀쩡한 찍힘은 펴서 고치고, 칠이 갈라진 곳만 판금도색을 해요. 수리 금액은 홈페이지에 적지 않고, 사진 두 장(가까이 한 장, 차 전체 한 장)을 받아 수리 방법부터 안내해요.', '');
    L.push('## 매장');
    (data.stores || []).forEach(function (s) {
      L.push('- [' + site.name + ' ' + s.name + '](' + o + '/stores/' + s.id + '): ' + flat(s.address) + ' · ' + flat(s.near) + (s.tel ? ' · 전화 ' + s.tel : ''));
    });
    L.push('', '## 수리 가이드');
    L.push('- [수리 전에 알아두기 (전체 목록과 자주 묻는 질문)](' + o + '/guides)');
    (data.articles || []).forEach(function (a) { L.push('- [' + a.title + '](' + o + '/guides/' + a.id + '): ' + a.desc); });
    L.push('', '## 기타');
    L.push('- [수리 사례](' + o + '/cases): 수리 전 · 후 사진으로 보는 실제 사례');
    if (data.b2b && data.b2b.title) L.push('- [기업 제휴](' + o + '/business): 법인 · 렌터카 차량 관리 제휴');
    return L.join('\n') + '\n';
  }

  return { build: build, llms: llms, check: check, FONTS: FONTS, esc: esc, flat: flat, digits: digits, safeUrl: safeUrl, ro: ro };
});
