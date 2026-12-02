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
})();
