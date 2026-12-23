/* 메뉴 · 상담 창 · 사례 필터 — 두 홈페이지가 같이 씀 */
(function () {
  var d = document, b = d.body, h = d.documentElement;
  var up = /\/stores\/[^\/]*$/.test(location.pathname) ? '../' : '';
  
  if (/shot/.test(location.hash)) h.classList.add('shot');

  /* 다른 페이지(매장 등)로 들어오면 맨 위부터 — 뒤로 가기는 원래 위치 유지.
     미리보기처럼 다른 화면 안에 들어 있을 때도 바깥 스크롤을 맨 위로 올림 */
  var nav = (window.performance && performance.getEntriesByType && performance.getEntriesByType('navigation')[0]) || {};
  if (!location.hash && nav.type !== 'back_forward') {
    try { window.scrollTo({ top: 0, left: 0, behavior: 'instant' }); } catch (e) { window.scrollTo(0, 0); }
    if (window.top !== window.self) { try { h.scrollIntoView({ block: 'start', behavior: 'instant' }); } catch (e) { /* 막힌 곳은 그대로 */ } }
  }

  var lastFocus = null;
  var TITLES = {
    photo: ['어느 매장으로 사진을 보낼까요?', '다친 곳 가까이 한 장, 차 전체 한 장이면 돼요.'],
    call: ['어느 매장에 전화할까요?', '평일 9–19시 · 토 9–17시 · 일요일 · 공휴일 휴무']
  };
  /* 홈페이지마다 상담 창 문구가 다름 (매장 하나 / 여러 매장) — 빌드가 data-titles에 넣어 둠 */
  try { var tt = JSON.parse((d.getElementById('sheet') || h).getAttribute('data-titles') || 'null'); if (tt && tt.photo && tt.call) TITLES = tt; } catch (e) { /* 기본 문구 */ }

  function openPanel(id, from) {
    var el = d.getElementById(id);
    if (!el) return;
    d.querySelectorAll('.mnav:not([hidden]),.sheet:not([hidden])').forEach(function (o) { o.hidden = true; });
    if (id === 'sheet') {
      var mode = (from && from.getAttribute('data-mode')) || 'photo';
      el.setAttribute('data-mode', mode);
      var t = TITLES[mode] || TITLES.photo;
      el.querySelector('#sheet-t').textContent = t[0];
      el.querySelector('#sheet-d').textContent = t[1];
    }
    el.hidden = false;
    b.classList.add('lock');
    lastFocus = from || d.activeElement;
    var f = el.querySelector('.sheet-panel') || el;
    f.setAttribute('tabindex', '-1');
    f.focus({ preventScroll: true });
  }

  function closePanel(el) {
    if (!el) return;
    el.hidden = true;
    if (!d.querySelector('.mnav:not([hidden]),.sheet:not([hidden])')) b.classList.remove('lock');
    if (lastFocus && lastFocus.focus && d.body.contains(lastFocus)) lastFocus.focus();
  }

  d.addEventListener('click', function (e) {
    var o = e.target.closest('[data-open]');
    if (o) { e.preventDefault(); openPanel(o.getAttribute('data-open'), o); return; }
    var c = e.target.closest('[data-close]');
    if (c) { e.preventDefault(); closePanel(c.closest('.sheet,.mnav')); return; }
    var a = e.target.closest('.mnav a[href]');
    if (a) { var m = a.closest('.mnav'); m.hidden = true; b.classList.remove('lock'); }
  });

  d.addEventListener('keydown', function (e) {
    if (e.key !== 'Escape') return;
    var el = d.querySelector('.sheet:not([hidden]),.mnav:not([hidden])');
    if (el) closePanel(el);
  });

  /* 수리 전후 비교 사진: 막대를 좌우로 밀어서 보기 (마우스는 누른 곳으로, 손가락은 옆으로 밀 때만 — 위아래 스크롤은 그대로) */
  d.querySelectorAll('.ba').forEach(function (box) {
    var r = box.querySelector('input');
    var on = false, moved = false;
    function set(v) { v = Math.max(0, Math.min(100, v)); box.style.setProperty('--p', v + '%'); if (r) r.value = Math.round(v); }
    function at(e) { var rc = box.getBoundingClientRect(); if (rc.width) set((e.clientX - rc.left) / rc.width * 100); }
    box.addEventListener('pointerdown', function (e) {
      on = true; moved = false;
      if (e.pointerType === 'mouse') { at(e); e.preventDefault(); try { box.setPointerCapture(e.pointerId); } catch (x) { /* 그대로 */ } }
    });
    box.addEventListener('pointermove', function (e) { if (on) { moved = true; at(e); } });
    box.addEventListener('pointerup', function (e) { if (on && !moved && e.pointerType !== 'mouse') at(e); on = false; });
    box.addEventListener('pointercancel', function () { on = false; });
    if (r) r.addEventListener('input', function () { set(+r.value); });
  });

  /* 사례 필터 (cases.html) */
  var list = d.getElementById('case-list');
  if (!list) return;
  var q = new URLSearchParams(location.search);
  var state = { store: q.get('store') || '', brand: q.get('brand') || '' };
  var empty = d.getElementById('case-empty');

  function apply(push) {
    var n = 0;
    list.querySelectorAll('[data-store]').forEach(function (c) {
      var ok = (!state.store || c.getAttribute('data-store') === state.store) &&
               (!state.brand || c.getAttribute('data-brand') === state.brand);
      c.hidden = !ok;
      if (ok) n++;
    });
    d.querySelectorAll('[data-f]').forEach(function (btn) {
      var on = state[btn.getAttribute('data-f')] === btn.getAttribute('data-v');
      btn.classList.toggle('on', on);
      btn.setAttribute('aria-pressed', on ? 'true' : 'false');
    });
    d.querySelectorAll('[data-for]').forEach(function (blk) {
      blk.hidden = !(n === 0 && !state.brand && blk.getAttribute('data-for') === state.store);
    });
    var storeBlock = state.store && !state.brand && d.querySelector('[data-for="' + state.store + '"]');
    empty.hidden = n > 0 || !!storeBlock;
    if (push) {
      try {
        var u = new URL(location.href);
        ['store', 'brand'].forEach(function (k) { if (state[k]) u.searchParams.set(k, state[k]); else u.searchParams.delete(k); });
        history.replaceState(null, '', u.toString());
      } catch (err) { /* file:// 등에서는 주소만 안 바뀜 */ }
    }
  }

  d.addEventListener('click', function (e) {
    var btn = e.target.closest('[data-f]');
    if (!btn) return;
    state[btn.getAttribute('data-f')] = btn.getAttribute('data-v');
    apply(true);
  });
  apply(false);
  window.dmCasesApply = function () { apply(false); };  /* 자동 사례가 들어온 뒤 다시 걸러요 */
})();

/* 네이버 블로그 새 수리 글 자동 반영
   GitHub 가 매일 저녁 6시에 data/auto.json 과 img/auto/ 를 고쳐 둬요(scripts/naver_sync.py).
   - 수리 사례(/cases): 날짜 순서에 맞춰 넣어요. 전·후 사진 짝이 있으면 두 장, 없으면 대표 사진 1장. 새 차종이면 필터 버튼도 생겨요.
   - 블로그 새 글 목록(메인 · 매장 페이지 · 서초점 사례 안내): 날짜순으로 끼워 넣고 원래 개수만큼만 보여요.
   - 관리자에서 같은 글을 넣으면(같은 글 번호) 자동 카드는 빠져요. */
(function () {
  var d = document;
  var up = /\/stores\/[^\/]*$/.test(location.pathname) ? '../' : '';
  var STORE = { gangnam: '강남점', seocho: '서초점', dongtan: '동탄점' };
  var here = (location.pathname.match(/\/stores\/([a-z]+)/) || [])[1] || '';
  var list = d.getElementById('case-list');
  var boxes = d.querySelectorAll('.posts');
  if (!list && !boxes.length) return;

  function esc(s) { return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
  function idOf(a) { var m = (a.getAttribute('href') || '').match(/\/(\d{9,})/); return m ? m[1] : ''; }
  function dateIn(el) { var m = (el.textContent || '').match(/(\d{4})\.(\d{2})\.(\d{2})/); return m ? m[0] : ''; }
  function later(a, b) { return a.date !== b.date ? (a.date > b.date ? -1 : 1) : (a.i - b.i); }  /* 같은 날이면 새 글 먼저, 나머지는 원래 순서 */

  var st = d.createElement('style');
  st.textContent = '.card .ph.one{grid-template-columns:1fr}.card .ph.one img{object-position:center}';
  d.head.appendChild(st);

  /* 카드 제목은 쉼표에서 먼저 줄이 바뀌게 덩어리로 묶어요 */
  function clauses(t) { var a = String(t || '').split(/,\s+/); return a.length < 2 ? esc(t) : a.map(function (x, i) { return '<span class="cl">' + esc(x) + (i < a.length - 1 ? ',' : '') + '</span>'; }).join(' '); }
  function caseCard(it) {
    return '<a class="card auto" href="' + esc(it.url) + '" target="_blank" rel="noopener" data-store="' + esc(it.store) + '" data-brand="' + esc(it.brand) + '">\n' +
      (it.before && it.after
        ? '  <div class="ph"><div><img src="' + up + esc(it.before) + '" width="720" height="900" loading="lazy" alt="' + esc(it.short) + ' 수리 전"><span class="tag">수리 전</span></div>' +
          '<div><img src="' + up + esc(it.after) + '" width="720" height="900" loading="lazy" alt="' + esc(it.short) + ' 수리 후"><span class="tag a">수리 후</span></div></div>\n'
        : '  <div class="ph one"><div><img src="' + up + esc(it.img) + '" width="720" height="450" loading="lazy" alt="' + esc(it.short) + '"></div></div>\n') +
      '  <div class="bd"><div class="meta"><span class="st">' + esc(STORE[it.store] || '') + '</span>' + esc(it.date) + '</div><h3>' + clauses(it.short) + '</h3>' +
      (it.work ? '<p>' + esc(it.work) + '</p>' : '') + '</div>\n</a>';
  }
  function postCard(it) {
    return '<a class="post auto" href="' + esc(it.url) + '" target="_blank" rel="noopener"><div class="th"><img src="' + up + esc(it.img) + '" width="640" height="480" loading="lazy" alt=""></div>' +
      '<div class="bd"><div class="meta"><span class="st">' + esc(STORE[it.store] || '') + '</span>' + esc(it.date) + '</div><h3>' + esc(it.title) + '</h3></div></a>';
  }

  function doCases(items) {
    if (!list) return;
    var have = {};
    list.querySelectorAll('a[href]').forEach(function (a) { var i = idOf(a); if (i) have[i] = 1; });
    var all0 = 0;
    var all = Array.prototype.map.call(list.querySelectorAll(':scope > a'), function (a) { return { date: dateIn(a.querySelector('.meta') || a), id: idOf(a), el: a, i: all0++ }; });
    var add = items.filter(function (it) { return !have[it.id]; });
    if (!add.length) return;
    add.forEach(function (it) {
      var tmp = d.createElement('div'); tmp.innerHTML = caseCard(it);
      all.push({ date: it.date, id: it.id, el: tmp.firstElementChild, i: -1 });
    });
    all.sort(later);
    all.forEach(function (x) { list.appendChild(x.el); });
    /* 필터에 없는 차종이면 버튼 추가 */
    var grp = d.querySelector('[data-f="brand"]') && d.querySelector('[data-f="brand"]').parentNode;
    if (grp) {
      var known = {};
      grp.querySelectorAll('[data-f="brand"]').forEach(function (b) { known[b.getAttribute('data-v')] = 1; });
      add.forEach(function (it) {
        if (!it.brand || known[it.brand]) return;
        known[it.brand] = 1;
        var b = d.createElement('button');
        b.type = 'button'; b.setAttribute('data-f', 'brand'); b.setAttribute('data-v', it.brand); b.setAttribute('aria-pressed', 'false');
        b.textContent = it.brand;
        grp.appendChild(b);
      });
    }
    if (window.dmCasesApply) window.dmCasesApply();
  }

  function doPosts(items) {
    /* 매장 페이지: 위 수리 사례 카드로 이미 보여 준 글은 블로그 목록에 다시 넣지 않아요 */
    var shown = {};
    if (here) d.querySelectorAll('a.card[href]').forEach(function (a) { var i = idOf(a); if (i) shown[i] = 1; });
    boxes.forEach(function (box) {
      var only = here || (box.closest('[data-for]') ? box.closest('[data-for]').getAttribute('data-for') : '');
      var mine = items.filter(function (it) { return !only || it.store === only; });
      var k = 0, cur = Array.prototype.map.call(box.querySelectorAll(':scope > a.post'), function (a) { return { date: dateIn(a.querySelector('.meta') || a), id: idOf(a), el: a, i: k++ }; });
      var have = {}; cur.forEach(function (x) { have[x.id] = 1; });
      var add = mine.filter(function (it) { return !have[it.id] && !shown[it.id]; });
      if (!add.length) return;
      var max = cur.length || 8;
      add.forEach(function (it) { var t = d.createElement('div'); t.innerHTML = postCard(it); cur.push({ date: it.date, id: it.id, el: t.firstElementChild, i: -1 }); });
      cur.sort(later);
      cur.forEach(function (x, i) { if (i < max) box.appendChild(x.el); else if (x.el.parentNode) x.el.parentNode.removeChild(x.el); });
    });
  }

  /* 메인 '대표 수리 사례': 고정 글(auto.json featuredPin) 먼저, 그다음 전·후 사진이 있는 새 수리 글을 날짜순으로. 원래 개수(6개)만 보여요 */
  function doFeatured(items, pins) {
    var grid = d.querySelector('#cases .grid');
    if (!grid) return;
    var k = 0, cur = Array.prototype.map.call(grid.querySelectorAll(':scope > a.card'), function (a) { return { date: dateIn(a.querySelector('.meta') || a), id: idOf(a), el: a, i: k++ }; });
    var max = cur.length || 6;
    var have = {}; cur.forEach(function (x) { have[x.id] = 1; });
    items.filter(function (it) { return it.before && it.after && !have[it.id]; }).forEach(function (it) {
      var t = d.createElement('div'); t.innerHTML = caseCard(it);
      cur.push({ date: it.date, id: it.id, el: t.firstElementChild, i: -1 });
    });
    /* 고정 글(featuredPin)은 맨 앞. 자동 글이면 카드로 만들고, 관리자 사례면 cases 목록에 있는 것만 */
    pins.forEach(function (pid) {
      if (have[pid] || cur.some(function (x) { return x.id === pid; })) return;
      var it = items.filter(function (x) { return x.id === pid; })[0];
      if (!it) return;
      var t = d.createElement('div'); t.innerHTML = caseCard(it);
      cur.push({ date: it.date, id: it.id, el: t.firstElementChild, i: -1 });
    });
    cur.sort(function (a, b) {
      var pa = pins.indexOf(a.id), pb = pins.indexOf(b.id);
      if (pa !== pb) return (pa < 0 ? 1e9 : pa) - (pb < 0 ? 1e9 : pb);
      return later(a, b);
    });
    cur.forEach(function (x, i) { if (i < max) grid.appendChild(x.el); else if (x.el.parentNode) x.el.parentNode.removeChild(x.el); });
  }

  /* 메인 '차종으로 찾기'에 자동 사례의 새 차종도 붙여요 */
  function doCars(items) {
    var box = d.querySelector('.cars');
    if (!box) return;
    var known = {};
    box.querySelectorAll('a').forEach(function (a) { known[a.textContent.trim()] = 1; });
    items.forEach(function (it) {
      if (!it.brand || known[it.brand]) return;
      known[it.brand] = 1;
      var a = d.createElement('a');
      a.href = up + 'cases.html?brand=' + encodeURIComponent(it.brand);
      a.textContent = it.brand;
      box.appendChild(a);
    });
  }

  fetch(up + 'data/auto.json', { cache: 'no-cache' })
    .then(function (r) { return r.ok ? r.json() : null; })
    .then(function (j) {
      var items = (j && j.items) || [];
      if (!items.length) return;
      doCases(items);
      doPosts(items);
      doCars(items);
      doFeatured(items, (j && j.featuredPin) || []);
    })
    .catch(function () { /* 못 읽으면 지금 목록 그대로 */ });
})();

/* 옆으로 넘기는 목록에는 화살표를 붙여요 (넘길 것이 있을 때만) */
(function () {
  var d = document;
  var st = d.createElement('style');
  st.textContent = '.swipe{position:relative;min-width:0}' +
    '.swipe>.sw-btn{position:absolute;top:var(--sw-top,50%);z-index:5;width:46px;height:46px;margin-top:-23px;border-radius:50%;background:rgba(17,17,19,.82);color:#fff;border:2px solid #fff;box-shadow:0 2px 10px rgba(0,0,0,.28);font-size:28px;line-height:1;display:grid;place-items:center;padding:0 0 4px;cursor:pointer}' +
    '.swipe>.sw-prev{left:-10px}.swipe>.sw-next{right:-10px}.swipe>.sw-btn[hidden]{display:none}' +
    '.sw-tip{margin:24px 0 10px;text-align:right;font-size:15px;font-weight:700;color:#55555B}.sw-tip+.swipe>.grid,.sw-tip+.swipe>.srows{margin-top:0}';
  d.head.appendChild(st);

  d.querySelectorAll('#cases .grid,#stores .srows,.filters').forEach(function (list) {
    var box = d.createElement('div');
    box.className = 'swipe';
    list.parentNode.insertBefore(box, list);
    box.appendChild(list);
    var isFilter = list.classList.contains('filters');
    if (list.matches('#cases .grid')) box.style.setProperty('--sw-top', '34%');
    function btn(cls, mark, label, dir) {
      var b = d.createElement('button');
      b.type = 'button'; b.className = 'sw-btn ' + cls; b.textContent = mark; b.setAttribute('aria-label', label);
      b.addEventListener('click', function () { list.scrollBy({ left: dir * list.clientWidth * 0.84, behavior: 'smooth' }); });
      box.appendChild(b);
      return b;
    }
    var prev = btn('sw-prev', '‹', '이전 보기', -1), next = btn('sw-next', '›', '다음 보기', 1);
    var tip = null;
    if (!isFilter) {
      tip = d.createElement('p'); tip.className = 'sw-tip'; tip.textContent = '옆으로 밀어서 더 보기 →';
      box.parentNode.insertBefore(tip, box);
    }
    function update() {
      var max = list.scrollWidth - list.clientWidth;
      prev.hidden = max < 8 || list.scrollLeft < 8;
      next.hidden = max < 8 || list.scrollLeft > max - 8;
      if (tip) tip.hidden = max < 8;
    }
    list.addEventListener('scroll', update, { passive: true });
    window.addEventListener('resize', update);
    window.addEventListener('load', update);
    if (window.MutationObserver) new MutationObserver(update).observe(list, { childList: true, subtree: true, attributes: true, attributeFilter: ['hidden'] });
    update();
  });
})();

/* 처음 화면: 부위 고르기 · 매장 탭 · 글 더 보기 */
(function () {
  var d = document;
  if (!d.querySelector('.pick')) return;
  d.documentElement.classList.add('js');
  function choose(sel, attr, val, prefix) {
    d.querySelectorAll(sel).forEach(function (a) { a.classList.toggle('on', a.getAttribute(attr) === val); });
    d.querySelectorAll('[id^="' + prefix + '"]').forEach(function (p) { p.classList.toggle('on', p.id === prefix + val); });
  }
  function part(k) {
    var chip = d.querySelector('.pchips [data-part="' + k + '"]');
    if (!chip) return;
    choose('.pchips a', 'data-part', k, 'p-');
  }
  function openInfo() {
    var el = location.hash.length > 1 && d.getElementById(location.hash.slice(1));
    if (el && el.tagName === 'DETAILS') { el.open = true; el.scrollIntoView(); }
  }
  d.addEventListener('click', function (e) {
    var p = e.target.closest('[data-part]');
    if (p) {
      e.preventDefault();
      part(p.getAttribute('data-part'));
      if (p.classList.contains('ptile')) d.getElementById('parts').scrollIntoView({ behavior: 'smooth' });
      return;
    }
    var s = e.target.closest('[data-st]');
    if (s) { e.preventDefault(); choose('.stabs a', 'data-st', s.getAttribute('data-st'), 'st-'); return; }
    var m = e.target.closest('[data-more]');
    if (m) {
      var sec = m.closest('.home-blog'), on = sec.classList.toggle('open');
      m.setAttribute('aria-expanded', on ? 'true' : 'false');
      m.textContent = on ? '접기' : '블로그 글 더 보기';
      if (!on) sec.scrollIntoView({ block: 'start' });
    }
  });
  part('bumper');
  /* 같은 '서비스' 메뉴를 다시 눌러도 칸이 열리게 */
  d.addEventListener('click', function (e) {
    if (e.target.closest('a[href$="#services"]')) { var el = d.getElementById('services'); if (el) el.open = true; }
  });
  window.addEventListener('hashchange', openInfo);
  openInfo();
})();

/* 수리 전후 비교: 가운데 막대를 손가락 · 마우스로 밀거나, 좌우 화살표로 움직여요 */
(function () {
  document.querySelectorAll('[data-ba]').forEach(function (el) {
    var v = 50, on = false;
    function set(p) { v = Math.max(0, Math.min(100, p)); el.style.setProperty('--p', v + '%'); el.setAttribute('aria-valuenow', Math.round(v)); }
    function at(x) { var r = el.getBoundingClientRect(); set((x - r.left) / r.width * 100); }
    el.addEventListener('pointerdown', function (e) { on = true; try { el.setPointerCapture(e.pointerId); } catch (_) {} at(e.clientX); });
    el.addEventListener('pointermove', function (e) { if (on) at(e.clientX); });
    el.addEventListener('pointerup', function () { on = false; });
    el.addEventListener('pointercancel', function () { on = false; });
    el.addEventListener('keydown', function (e) {
      if (e.key === 'ArrowLeft') { e.preventDefault(); set(v - 5); }
      if (e.key === 'ArrowRight') { e.preventDefault(); set(v + 5); }
    });
  });
})();

/* 스크롤하면 섹션 제목 · 사진 묶음이 한 번만 살짝 올라와요 (동작 줄이기 설정이면 안 해요) */
(function () {
  if (!('IntersectionObserver' in window)) return;
  if (window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  var sel = 'main > section:not(.bhero) h2, main .pgrid, main .scards, main .posts, main .g-grid, main .grid, main .pts, main .steps, main .giant .grow';
  var els = [].slice.call(document.querySelectorAll(sel)).filter(function (e) { return e.getBoundingClientRect().top > window.innerHeight; });
  if (!els.length) return;
  var io = new IntersectionObserver(function (es) {
    es.forEach(function (en) { if (en.isIntersecting) { en.target.classList.add('in'); io.unobserve(en.target); } });
  }, { rootMargin: '0px 0px -8% 0px' });
  els.forEach(function (e, i) { e.classList.add('rv'); if (e.classList.contains('grow')) e.style.transitionDelay = (i % 3) * 60 + 'ms'; io.observe(e); });
})();

/* 처음 화면: 차종 고르기 · 부위 타일을 누르면 부위 사례 칸 열기 */
(function () {
  var d = document, sec = d.getElementById('cars');
  if (sec) sec.addEventListener('click', function (e) {
    var b = e.target.closest('[data-car]');
    if (!b) return;
    var v = b.getAttribute('data-car');
    sec.querySelectorAll('[data-car]').forEach(function (x) { var on = x === b; x.classList.toggle('on', on); x.setAttribute('aria-pressed', on ? 'true' : 'false'); });
    sec.querySelectorAll('[data-carp]').forEach(function (p) {
      var on = p.getAttribute('data-carp') === v;
      p.classList.toggle('on', on);
      if (on) p.querySelectorAll('img[loading="lazy"]').forEach(function (i) { i.loading = 'eager'; });
    });
  });
  d.addEventListener('click', function (e) {
    var t = e.target.closest('.ptile');
    var parts = d.getElementById('parts');
    if (t && parts && parts.hidden) parts.hidden = false;
  }, true);
})();

/* 수리 가이드(알아두기) 목록: 주제 버튼을 누르면 그 주제 글만 보여요 */
(function () {
  var d = document, box = d.querySelector('.g-chips'), grid = d.querySelector('.ga-grid');
  if (!box || !grid) return;
  box.addEventListener('click', function (e) {
    var btn = e.target.closest('button[data-g]');
    if (!btn) return;
    var g = btn.getAttribute('data-g');
    box.querySelectorAll('button[data-g]').forEach(function (x) { var on = x === btn; x.classList.toggle('on', on); x.setAttribute('aria-pressed', on ? 'true' : 'false'); });
    grid.querySelectorAll('li').forEach(function (li) { li.hidden = !!g && li.getAttribute('data-g') !== g; });
  });
})();


/* 기업 제휴 첫 화면: 스크롤을 부드럽게 따라 층마다 다른 속도로 움직임 */
/* 시안: 스크롤을 부드럽게 따라가며(관성) 층마다 다른 속도로 움직여요 (data-depth). 동작 줄이기 설정이면 멈춰요. */
(function(){
  var root=document.querySelector('[data-pxh]'); if(!root) return;
  if(matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  var layers=[].slice.call(root.querySelectorAll('[data-depth]')), strip=root.querySelector('[data-strip]'), stage=root.querySelector('.pxh-stage');
  var cur=0, raf=0, hint=root.querySelector('.pxh-hint');
  function target(){ var r=root.getBoundingClientRect(), run=Math.max(1,root.offsetHeight-innerHeight); return Math.min(1,Math.max(0,-r.top/run)); }
  function ease(t){ return t<.5?4*t*t*t:1-Math.pow(-2*t+2,3)/2; }
  function paint(p){
    var H=innerHeight;
    layers.forEach(function(el){
      var d=parseFloat(el.dataset.depth)||0, z=parseFloat(el.dataset.zoom)||0, y=-p*H*d;
      var t='translate3d(0,'+y.toFixed(2)+'px,0)'+(z?' scale('+(1+z*p).toFixed(4)+')':'');
      (el.tagName==='PICTURE'?el.querySelector('img'):el).style.transform=t;
      if(el.dataset.fade) el.style.opacity=(1-ease(Math.min(1,p*1.6))).toFixed(3);
    });
    var q=ease(Math.min(1,Math.max(0,(p-.3)/.45)));
    stage.style.setProperty('--low',q.toFixed(3));
    if(hint) hint.style.opacity=Math.max(0,1-p*4).toFixed(3);
    if(strip){ strip.style.opacity=q.toFixed(3); strip.style.transform='translate3d(0,'+((1-q)*40).toFixed(2)+'px,0)'; }
  }
  function loop(){
    var t=target(); cur+=(t-cur)*0.09;
    if(Math.abs(t-cur)<0.0005) cur=t;
    paint(cur);
    raf=(cur!==t)?requestAnimationFrame(loop):0;
  }
  function kick(){ if(!raf) raf=requestAnimationFrame(loop); }
  addEventListener('scroll',kick,{passive:true}); addEventListener('resize',kick);
  cur=target(); paint(cur);
})();
