/* 덴트마스터 홈페이지 관리자.
   수리 사례 · 블로그 글 · 매장 정보 · 메인 화면 문구를 고치고 '저장'을 누르면
   gen.js 틀로 페이지를 다시 만들어 이 홈페이지(artifact)에 새 판으로 올린다.
   내용의 원본은 data/site.json 하나. 사진은 img/cases · img/blog 에 파일로 올라간다. */
(function () {
  'use strict';
  var G = window.DMGen, app = document.getElementById('app');
  if (!G) { app.innerHTML = '<div class="fatal"><b>관리자 화면을 열지 못했어요</b><p>새로 고침해 주세요.</p></div>'; return; }
  var esc = G.esc;

  var S = {
    data: null, savedJson: '', saved: null, baseline: null,
    pending: {},   /* 새로 고른 사진: 경로 → {blob, url} (저장 전) */
    local: {},     /* 이번에 저장한 사진: 경로 → url. 이 화면은 저장 전 판을 보고 있어서 직접 보여 줌 */
    tab: 'cases', filter: '', q: '', openStore: '', openSec: {},
    edit: null, art: null, cap: 'wait', readOnly: false, saving: false, savedAt: 0, focusBack: null
  };
  var SIZE = { case: [720, 900], post: [640, 480] };
  var TABS = [['cases', '수리 사례'], ['posts', '블로그 글'], ['stores', '매장'], ['home', '메인 화면'], ['b2b', '기업 제휴'], ['style', '글씨']];
  var ICON = {
    plus: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" aria-hidden="true"><path d="M12 5v14M5 12h14"/></svg>',
    cam: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M23 19a2 2 0 0 1-2 2H3a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h4l2-3h6l2 3h4a2 2 0 0 1 2 2z"/><circle cx="12" cy="13" r="4"/></svg>',
    eye: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M1 12s4-7 11-7 11 7 11 7-4 7-11 7S1 12 1 12z"/><circle cx="12" cy="12" r="3"/></svg>'
  };
  var ERR = {
    not_writer: '이 계정은 홈페이지를 고칠 권한이 없어서 저장할 수 없어요.',
    not_granted: '이 화면은 보기 전용이라 저장할 수 없어요.',
    consent_required: '이 화면은 보기 전용이라 저장할 수 없어요.',
    not_declared: '저장 기능이 꺼져 있어요. Claude에게 “관리자 저장 기능 다시 켜 줘”라고 말해 주세요.',
    capability_disabled: '지금은 여기서 저장할 수 없어요. 홈페이지를 ‘링크가 있는 누구나 보기’로 공개해 두면 저장이 막혀요. 공개를 잠시 끄고 다시 저장해 주세요.',
    capability_removed: '이 화면에서는 저장 기능을 쓸 수 없어요. claude.ai에서 새로 고침한 뒤 다시 해 주세요.',
    conflict: '다른 곳에서 먼저 저장된 판이 있어서 화면을 새로 불러와요. 고치던 내용은 임시 저장돼 있으니 다시 열면 이어서 할 수 있어요.',
    too_large: '한 번에 올리는 양이 너무 커요. 사진을 몇 개씩 나눠서 저장해 주세요.',
    rate_limited: '저장을 너무 자주 했어요. 1분쯤 뒤에 다시 눌러 주세요.',
    upstream_error: '잠깐 연결이 안 됐어요. 다시 저장해 주세요.',
    bad_token: 'GitHub 접속 키가 더 이상 맞지 않아요(기한이 끝났을 수 있어요). 로그아웃한 뒤 「아이디 · 비밀번호 새로 정하기」에서 새 키를 넣어 주세요.',
    no_site: 'GitHub 저장소(dentmaster-site)에 저장할 권한이 없어요. 접속 키에 이 저장소의 Contents 쓰기 권한이 있는지 확인해 주세요.',
    transform_error: '올릴 파일을 준비하지 못했어요. 새로 고침한 뒤 다시 해 주세요.'
  };

  /* ---------- 작은 도구 ---------- */
  function clone(o) { return JSON.parse(JSON.stringify(o)); }
  function pad(n) { return (n < 10 ? '0' : '') + n; }
  function today() { var d = new Date(); return d.getFullYear() + '.' + pad(d.getMonth() + 1) + '.' + pad(d.getDate()); }
  function toInput(s) { return /^\d{4}\.\d{2}\.\d{2}$/.test(s || '') ? s.replace(/\./g, '-') : ''; }
  function rnd() { return Math.random().toString(36).slice(2, 6); }
  function uid(p) { return p + Date.now().toString(36) + rnd().slice(0, 2); }
  function hash(s) { var h = 2166136261; for (var i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); } return (h >>> 0).toString(16); }
  function hhmm(t) { var d = new Date(t); return pad(d.getHours()) + ':' + pad(d.getMinutes()); }
  function when(t) { var d = new Date(t); return (d.getMonth() + 1) + '월 ' + d.getDate() + '일 ' + hhmm(t); }
  function byDate(a, b) { return a.date < b.date ? 1 : a.date > b.date ? -1 : 0; }
  function store(id) { return S.data.stores.filter(function (s) { return s.id === id; })[0]; }
  function storeName(id) { var s = store(id); return s ? s.name : '(매장 없음)'; }
  function caseById(id) { return S.data.cases.filter(function (c) { return c.id === id; })[0]; }
  function storeHas(sid, cid) { var s = store(sid); return !!s && (s.cases || []).indexOf(cid) >= 0; }
  function img(p) { return !p ? '' : S.pending[p] ? S.pending[p].url : S.local[p] ? S.local[p] : p; }
  function autoAlt(t) { return String(t || '').split(',')[0].trim(); }
  function isDirty() { return JSON.stringify(S.data) !== S.savedJson; }
  function brands() { var o = {}; S.data.cases.forEach(function (c) { if (c.brand) o[c.brand] = 1; }); return Object.keys(o).sort(); }
  function refImages(d) {
    var r = {};
    d.cases.forEach(function (c) { if (c.before) r[c.before] = 1; if (c.after) r[c.after] = 1; });
    d.posts.forEach(function (p) { if (p.img) r[p.img] = 1; });
    return r;
  }
  function getPath(o, path) { return path.split('.').reduce(function (x, k) { return x == null ? x : x[k]; }, o); }
  function setPath(o, path, v) { var ks = path.split('.'); for (var i = 0; i < ks.length - 1; i++) o = o[ks[i]]; o[ks[ks.length - 1]] = v; }
  /* 네이버 블로그 주소를 https://blog.naver.com/아이디/글번호 꼴로 */
  function blogPost(u) {
    u = String(u || '').trim();
    var m = /blog\.naver\.com\/([A-Za-z0-9_-]+)\/(\d+)/.exec(u) || /blogId=([A-Za-z0-9_-]+).*?logNo=(\d+)/.exec(u) || /logNo=(\d+).*?blogId=([A-Za-z0-9_-]+)/.exec(u);
    if (!m) return { url: u };
    var id = m[1], no = m[2];
    if (/^\d+$/.test(id) && !/^\d+$/.test(no)) { var t = id; id = no; no = t; }
    return { url: 'https://blog.naver.com/' + id + '/' + no, blog: id, no: no };
  }
  function blogHome(u) {
    u = String(u || '').trim();
    var m = /blog\.naver\.com\/([A-Za-z0-9_-]+)/.exec(u) || /blogId=([A-Za-z0-9_-]+)/.exec(u);
    if (m) return 'https://blog.naver.com/' + m[1];
    if (/^[A-Za-z0-9_-]+$/.test(u)) return 'https://blog.naver.com/' + u;
    return u;
  }
  function blogId(u) { var m = /blog\.naver\.com\/([A-Za-z0-9_-]+)/.exec(u || ''); return m ? m[1].toLowerCase() : ''; }
  var FMT = {
    date: function (v) { return /^\d{4}-\d{2}-\d{2}$/.test(v) ? v.replace(/-/g, '.') : ''; },
    place: function (v) { var m = /place\/(\d+)/.exec(v) || /(\d{5,})/.exec(v); return m ? m[1] : String(v || '').replace(/\D/g, ''); },
    insta: function (v) { var m = /instagram\.com\/([A-Za-z0-9_.]+)/.exec(v); return (m ? m[1] : String(v || '')).replace(/^@/, '').trim(); },
    blog: blogHome,
    url: function (v) { return blogPost(v).url; }
  };

  /* ---------- 처음 불러오기 ---------- */
  boot();
  /* 네이버 블로그 자동 사례(data/auto.json). 페이지를 만들 때 같이 넣어야, 저장한 페이지에서 블로그 사례가 빠지지 않아요.
     못 읽으면 null — 그땐 예전처럼 site.json 만으로 만들고, 방문자 화면에서는 site.js 가 채워요 */
  async function loadAuto() {
    try {
      var res = await Promise.race([fetch('data/auto.json', { cache: 'no-store' }),
        new Promise(function (ok, no) { setTimeout(function () { no(new Error('timeout')); }, 8000); })]);
      if (!res.ok) return null;
      var j = JSON.parse(await res.text());
      return j && Array.isArray(j.items) ? j : null;
    } catch (e) { return null; }
  }

  async function boot() {
    var autoP = loadAuto();  /* 내용과 같이 읽기 시작해서 기다리는 시간이 늘지 않게 */
    try {
      var res = await fetch('data/site.json', { cache: 'no-store' });
      if (!res.ok) throw new Error(res.status);
      S.data = JSON.parse(await res.text());
    } catch (e) {
      app.className = 'fatal';
      app.innerHTML = '<div><b>홈페이지 내용을 불러오지 못했어요</b><p>잠시 뒤 새로 고침해 주세요.</p></div>';
      return;
    }
    S.data.stores.forEach(function (s) { if (!Array.isArray(s.cases)) s.cases = []; });
    S.savedJson = JSON.stringify(S.data);
    S.saved = JSON.parse(S.savedJson);
    S.auto = await autoP;
    S.baseline = G.build(S.data, S.auto);
    render();
    S.capReady = initCaps();
    checkDraft();
  }

  async function initCaps() {
    var c = window.claude;
    if (!c || typeof c.use !== 'function') { S.cap = 'none'; updateStatus(); return; }
    try { S.art = await c.use('artifact'); } catch (e) { S.art = null; }
    S.cap = S.art ? 'ok' : 'none';
    try {
      var u = await c.use('user');
      if (u && typeof u.canEdit === 'function') { var ok = await u.canEdit(); if (ok === false) S.readOnly = true; }
    } catch (e) { /* 모르면 저장할 때 알게 된다 */ }
    updateStatus();
  }

  /* ---------- 그리기 ---------- */
  function settle(root) { /* 고치던 칸의 change가 화면을 바꾸기 전에 먼저 끝나게 */
    var a = document.activeElement;
    if (a && a !== document.body && root.contains(a) && a.blur) a.blur();
  }
  function hideToast() { var t = document.querySelector('.toast'); if (t) t.remove(); }
  function render() {
    settle(app);
    var y = window.scrollY;
    app.className = '';
    app.innerHTML = '<div class="top">' +
      '<div class="top-in"><a class="brand" href="index.html" title="홈페이지 보기"><img src="img/logo.svg" alt="' + esc(S.data.site.name) + '" width="121" height="26"><span>관리자</span></a>' +
      '<button class="b ghost" type="button" data-act="preview">' + ICON.eye + '미리보기</button>' +
      '<button class="b pri" type="button" data-act="save" id="saveBtn">저장</button></div>' +
      '<div class="status" id="status" role="status" aria-live="polite"></div>' +
      '<nav class="tabs" aria-label="고칠 곳"><div class="tabs-in" role="tablist">' + TABS.map(function (t) {
        var n = t[0] === 'cases' ? S.data.cases.length : t[0] === 'posts' ? S.data.posts.length : 0;
        return '<button class="tab" type="button" role="tab" data-act="tab" data-v="' + t[0] + '" aria-selected="' + (S.tab === t[0]) + '">' + t[1] + (n ? '<span class="n">' + n + '</span>' : '') + '</button>';
      }).join('') + '</div></nav></div>' +
      '<main class="view" id="view">' + viewHtml() + '</main>';
    updateStatus();
    window.scrollTo(0, y);
  }
  function viewHtml() {
    return S.tab === 'posts' ? postsView() : S.tab === 'stores' ? storesView() : S.tab === 'home' ? homeView() : S.tab === 'b2b' ? b2bView() : S.tab === 'style' ? styleView() : casesView();
  }

  function changes() {
    var a = S.data, b = S.saved, out = [];
    function count(la, lb, key) {
      var mb = {}, ma = {}, n = 0;
      lb.forEach(function (x) { mb[x[key]] = JSON.stringify(x); });
      la.forEach(function (x) { ma[x[key]] = 1; if (mb[x[key]] !== JSON.stringify(x)) n++; });
      lb.forEach(function (x) { if (!ma[x[key]]) n++; });
      return n;
    }
    var n = count(a.cases, b.cases, 'id'); if (n) out.push('사례 ' + n + '개');
    n = count(a.posts, b.posts, 'id'); if (n) out.push('블로그 글 ' + n + '개');
    n = count(a.stores, b.stores, 'id') + (JSON.stringify(a.site) !== JSON.stringify(b.site) ? 1 : 0); if (n) out.push('매장 정보');
    if (JSON.stringify(a.home) !== JSON.stringify(b.home) || JSON.stringify(a.consult) !== JSON.stringify(b.consult)) out.push('메인 화면');
    if (JSON.stringify(a.services) !== JSON.stringify(b.services)) out.push('서비스');
    if (JSON.stringify(a.guides) !== JSON.stringify(b.guides)) out.push('알아두기');
    if (JSON.stringify(a.b2b) !== JSON.stringify(b.b2b)) out.push('기업 제휴');
    if (JSON.stringify(a.style) !== JSON.stringify(b.style)) out.push('글씨');
    return out;
  }
  function updateStatus() {
    var el = document.getElementById('status'), btn = document.getElementById('saveBtn');
    if (!el) return;
    var dirty = isDirty(), t, cls = '', revert = false;
    if (S.saving) t = '저장하는 중이에요… 창을 닫지 말아 주세요';
    else if (S.readOnly) { t = '보기 전용 — 이 계정은 저장 권한이 없어요'; cls = 'warn'; }
    else if (S.cap === 'none') { t = '저장 기능을 불러오지 못했어요. claude.ai에서 홈페이지를 열고 들어와 주세요'; cls = 'warn'; }
    else if (dirty) { t = '저장 안 한 변경: ' + (changes().join(' · ') || '조금'); cls = 'dirty'; revert = true; }
    else if (S.savedAt) { t = hhmm(S.savedAt) + ' 저장 완료 · 1분쯤 뒤 홈페이지를 새로 고침하면 바뀐 모습이 보여요'; cls = 'ok'; }
    else t = '고친 다음 ‘저장’을 누르면 홈페이지에 올라가요';
    el.className = 'status ' + cls;
    el.innerHTML = '<span class="st-t">' + esc(t) + '</span>' + (revert && !S.saving ? '<button class="link" type="button" data-act="revert">전부 되돌리기</button>' : '');
    if (btn) { btn.disabled = S.saving || !dirty || S.readOnly || S.cap === 'none'; btn.textContent = S.saving ? '저장 중…' : '저장'; }
  }
  function markDirty() { updateStatus(); saveDraftSoon(); }

  /* 입력칸 하나 */
  var fid = 0;
  function field(o) {
    var id = 'f' + (++fid), v = o.value == null ? '' : o.value;
    var a = ' id="' + id + '" data-bind="' + o.bind + '"' + (o.fmt ? ' data-fmt="' + o.fmt + '"' : '') +
      (o.ph ? ' placeholder="' + esc(o.ph) + '"' : '') + (o.list ? ' list="' + o.list + '"' : '') +
      (o.mode ? ' inputmode="' + o.mode + '"' : '') + (o.auto ? ' autocomplete="' + o.auto + '"' : ' autocomplete="off"');
    var one = !o.rows && !o.type && !o.fmt && !o.options && !o.list && !o.mode && !o.single;
    var input = one ? '<textarea class="one" rows="1"' + a + '>' + esc(v) + '</textarea>'
      : o.rows ? '<textarea rows="' + o.rows + '"' + a + '>' + esc(v) + '</textarea>'
      : o.options ? '<select' + a + '>' + o.options.map(function (x) {
        return '<option value="' + esc(x[0]) + '"' + (String(x[0]) === String(v) ? ' selected' : '') + '>' + esc(x[1]) + '</option>';
      }).join('') + '</select>'
      : '<input type="' + (o.type || 'text') + '"' + a + ' value="' + esc(v) + '">';
    return '<div class="f"><label for="' + id + '">' + esc(o.label) + (o.opt ? '<em>안 넣어도 돼요</em>' : '') + '</label>' + input +
      (o.hint ? '<p class="fh">' + o.hint + '</p>' : '') + '</div>';
  }
  function chips() {
    return '<div class="chips" role="group" aria-label="매장으로 거르기">' +
      [['', '전체']].concat(S.data.stores.map(function (s) { return [s.id, s.name]; })).map(function (x) {
        return '<button class="chip" type="button" data-act="filter" data-v="' + esc(x[0]) + '" aria-pressed="' + (S.filter === x[0]) + '">' + esc(x[1]) + '</button>';
      }).join('') + '</div>';
  }
  function moveBtns(list, i, n) {
    return '<button class="ib" type="button" data-act="move" data-list="' + list + '" data-i="' + i + '" data-d="-1" aria-label="위로"' + (i === 0 ? ' disabled' : '') + '>↑</button>' +
      '<button class="ib" type="button" data-act="move" data-list="' + list + '" data-i="' + i + '" data-d="1" aria-label="아래로"' + (i === n - 1 ? ' disabled' : '') + '>↓</button>' +
      '<button class="ib x" type="button" data-act="unlist" data-list="' + list + '" data-i="' + i + '" aria-label="빼기">✕</button>';
  }
  function orderList(key, ids) {
    var items = ids.map(function (id) { return caseById(id); });
    var shown = items.filter(Boolean);
    if (!shown.length) return '<ol class="order"><li class="empty">아직 없어요 — 아래에서 골라 넣어 주세요</li></ol>';
    return '<ol class="order">' + items.map(function (c, i) {
      if (!c) return '';
      return '<li><span class="no">' + (i + 1) + '</span><span class="th2"><img src="' + esc(img(c.before)) + '" alt="" loading="lazy"><img src="' + esc(img(c.after)) + '" alt="" loading="lazy"></span>' +
        '<span class="tx"><b>' + esc(c.title) + '</b><small>' + esc(storeName(c.store)) + ' · ' + esc(c.date) + '</small></span>' + moveBtns(key, i, items.length) + '</li>';
    }).join('') + '</ol>';
  }
  function addSelect(key, list, label) {
    if (!list.length) return '';
    return '<div class="add"><select data-add="' + key + '" aria-label="' + esc(label) + '"><option value="">＋ ' + esc(label) + '</option>' + list.map(function (c) {
      return '<option value="' + esc(c.id) + '">' + esc(c.title) + ' (' + esc(storeName(c.store)) + ' · ' + esc(c.date) + ')</option>';
    }).join('') + '</select></div>';
  }
  function savedState(list, item) {
    var o = S.saved[list].filter(function (x) { return x.id === item.id; })[0];
    if (!o) return '<i class="t-new">새로 넣음 · 저장 전</i>';
    if (JSON.stringify(o) !== JSON.stringify(item)) return '<i class="t-new">고침 · 저장 전</i>';
    return '';
  }

  /* ---------- 탭: 수리 사례 ---------- */
  function casesView() {
    var d = S.data;
    return '<div class="lead-row"><button class="b pri big" type="button" data-act="new-case">' + ICON.plus + '새 수리 사례 넣기</button></div>' + chips() +
      '<div class="search"><input type="search" data-q value="' + esc(S.q) + '" placeholder="제목 · 차 브랜드로 찾기" aria-label="사례 찾기"></div>' +
      '<p class="meta-line">전체 ' + d.cases.length + '개 · ' + d.stores.map(function (s) {
        return s.name + ' ' + d.cases.filter(function (c) { return c.store === s.id; }).length;
      }).join(' · ') + '</p>' +
      '<ul class="rows" id="list">' + caseRows() + '</ul>';
  }
  function caseRows() {
    var d = S.data, f = S.filter, q = S.q.trim().toLowerCase();
    var list = d.cases.slice().sort(byDate).filter(function (c) {
      return (!f || c.store === f) && (!q || (c.title + ' ' + c.brand + ' ' + c.work).toLowerCase().indexOf(q) >= 0);
    });
    if (!list.length) return '<li class="empty">' + (q || f ? '맞는 사례가 없어요' : '아직 사례가 없어요. 위 단추로 넣어 보세요.') + '</li>';
    return list.map(function (c) {
      var tags = [];
      if (d.home.heroCase === c.id) tags.push('<i class="t-k">첫 화면 사진</i>');
      if (d.home.featured.indexOf(c.id) >= 0) tags.push('<i class="t-y">메인 대표</i>');
      if (storeHas(c.store, c.id)) tags.push('<i>매장 페이지</i>');
      var st = savedState('cases', c); if (st) tags.push(st);
      return '<li><button type="button" class="row" data-act="edit-case" data-id="' + esc(c.id) + '">' +
        '<span class="th2"><img src="' + esc(img(c.before)) + '" alt="" loading="lazy"><img src="' + esc(img(c.after)) + '" alt="" loading="lazy"></span>' +
        '<span class="tx"><b>' + esc(c.title) + '</b><small>' + esc(storeName(c.store)) + ' · ' + esc(c.brand) + ' · ' + esc(c.date) + '</small>' +
        (tags.length ? '<span class="tags">' + tags.join('') + '</span>' : '') + '</span><span class="chev" aria-hidden="true">›</span></button></li>';
    }).join('');
  }

  /* ---------- 탭: 블로그 글 ---------- */
  function postsView() {
    var d = S.data;
    return '<div class="lead-row"><button class="b pri big" type="button" data-act="new-post">' + ICON.plus + '새 블로그 글 넣기</button></div>' + chips() +
      '<div class="search"><input type="search" data-q value="' + esc(S.q) + '" placeholder="제목으로 찾기" aria-label="글 찾기"></div>' +
      '<p class="meta-line">메인 화면엔 세 매장 합쳐 최근 8개, 매장 페이지엔 매장마다 최근 8개가 보여요.</p>' +
      '<ul class="rows" id="list">' + postRows() + '</ul>';
  }
  function postRows() {
    var d = S.data, f = S.filter, q = S.q.trim().toLowerCase();
    var so = {}; d.stores.forEach(function (s, i) { so[s.id] = i; });
    var all = d.posts.slice().sort(function (a, b) { return byDate(a, b) || so[a.store] - so[b.store]; });
    var rank = {}, per = {};
    all.forEach(function (p, i) { rank[p.id] = i; per[p.store] = per[p.store] || []; per[p.store].push(p.id); });
    var list = all.filter(function (p) { return (!f || p.store === f) && (!q || p.title.toLowerCase().indexOf(q) >= 0); });
    if (!list.length) return '<li class="empty">' + (q || f ? '맞는 글이 없어요' : '아직 글이 없어요.') + '</li>';
    return list.map(function (p) {
      var tags = [];
      if (rank[p.id] < 8) tags.push('<i class="t-y">메인 화면</i>');
      if (per[p.store].indexOf(p.id) < 8) tags.push('<i>매장 페이지</i>');
      var st = savedState('posts', p); if (st) tags.push(st);
      return '<li><button type="button" class="row" data-act="edit-post" data-id="' + esc(p.id) + '">' +
        '<span class="th1"><img src="' + esc(img(p.img)) + '" alt="" loading="lazy"></span>' +
        '<span class="tx"><b>' + esc(p.title) + '</b><small>' + esc(storeName(p.store)) + ' · ' + esc(p.date) + '</small>' +
        (tags.length ? '<span class="tags">' + tags.join('') + '</span>' : '') + '</span><span class="chev" aria-hidden="true">›</span></button></li>';
    }).join('');
  }

  /* ---------- 탭: 매장 ---------- */
  function storesView() {
    var d = S.data, h = d.site.hours;
    return '<section class="card"><h2>영업시간<small>모든 매장 같이 써요 · 맨 위 노란 줄, 매장 안내, 매장 페이지에 보여요</small></h2><div class="grid3">' +
      field({ label: '평일', bind: 'site.hours.week', value: h.week, ph: '평일 9–19시' }) +
      field({ label: '토요일', bind: 'site.hours.sat', value: h.sat, ph: '토 9–17시' }) +
      field({ label: '휴무', bind: 'site.hours.off', value: h.off, ph: '일요일 · 공휴일 휴무' }) + '</div></section>' +
      d.stores.map(storeCard).join('') +
      '<button class="b wide" type="button" data-act="new-store">' + ICON.plus + '매장 추가</button>';
  }
  function storeCard(s, i) {
    var d = S.data, b = 'stores.' + i + '.', n = d.site.name;
    var mine = d.cases.slice().sort(byDate).filter(function (c) { return c.store === s.id && s.cases.indexOf(c.id) < 0; });
    var used = d.cases.some(function (c) { return c.store === s.id; }) || d.posts.some(function (p) { return p.store === s.id; });
    return '<details class="card"' + (S.openStore === s.id ? ' open' : '') + ' data-store="' + esc(s.id) + '"><summary><span><b>' + esc(n + ' ' + s.name) + '</b><small>' + esc(s.near || '가까운 곳을 적어 주세요') + '</small></span><span class="chev" aria-hidden="true">›</span></summary>' +
      '<div class="grid2">' + field({ label: '매장 이름', bind: b + 'name', value: s.name, hint: '“' + esc(n) + '” 뒤에 붙어요 (예: 강남점)' }) +
      field({ label: '가까운 곳', bind: b + 'near', value: s.near, ph: '예: 강남 · 역삼 · 선릉 인근' }) + '</div>' +
      field({ label: '처음 화면 매장 특징 한 줄', bind: b + 'tagline', value: s.tagline, ph: '예: 수입차 · 테슬라가 많아요' }) +
      field({ label: '주소', bind: b + 'address', value: s.address, rows: 2, hint: '줄을 바꾸면 메인 화면 매장 안내에서만 그 자리에서 줄이 바뀌어요' }) +
      '<div class="grid2">' + field({ label: '전화', bind: b + 'tel', value: s.tel, type: 'tel', mode: 'tel' }) +
      field({ label: '휴대폰 (사진 문자 받는 번호)', bind: b + 'mobile', value: s.mobile, type: 'tel', mode: 'tel' }) + '</div>' +
      field({ label: '한 줄 소개', bind: b + 'headline', value: s.headline, rows: 2, hint: '매장 페이지 맨 위 큰 글씨예요. 강조할 곳을 *별표*로 감싸면 <em>노란 글씨</em>가 돼요' }) +
      field({ label: '소개 문장', bind: b + 'intro', value: s.intro, rows: 3 }) +
      field({ label: '매장 소개 글', bind: b + 'about', value: s.about, rows: 4, opt: true, hint: '매장 페이지의 「매장 소개」 칸에 들어가요. 비워 두면 그 칸이 안 보여요' }) +
      field({ label: '주차 안내', bind: b + 'parking', value: s.parking, opt: true, ph: '예: 매장 앞 주차 가능', hint: '매장 페이지 「매장 정보」에 주차 줄로 들어가요' }) +
      '<div class="grid2">' + field({ label: '네이버 플레이스 번호', bind: b + 'place', fmt: 'place', value: s.place, mode: 'numeric', hint: '플레이스 주소를 통째로 붙여 넣어도 번호만 남겨요' }) +
      field({ label: '블로그 주소', bind: b + 'blog', fmt: 'blog', value: s.blog, type: 'url', ph: 'https://blog.naver.com/…' }) + '</div>' +
      '<div class="grid2">' + field({ label: '인스타그램 아이디', bind: b + 'insta', fmt: 'insta', value: s.insta, opt: true, ph: '예: dentmaster_gangnam' }) +
      field({ label: '검색에 쓰는 지역 이름', bind: b + 'seo', value: s.seo, opt: true, hint: '검색 결과 제목: “' + esc(n + ' ' + s.name) + ' — <b>여기</b> 덴트 · 판금도색”' }) + '</div>' +
      '<h3 class="sub-h">매장 페이지 수리 사례<small>위에서부터 이 순서로 보여요 · 6개가 보기 좋아요</small></h3>' +
      orderList('store:' + s.id, s.cases) + addSelect('store:' + s.id, mine, '이 매장 사례 골라 넣기') +
      (used ? '' : '<p class="fh" style="margin-top:14px"><button class="b danger" type="button" data-act="del-store" data-id="' + esc(s.id) + '">이 매장 지우기</button></p>') +
      '</details>';
  }

  /* ---------- 탭: 메인 화면 ---------- */
  function sec(key, title, small, body) {
    return '<details class="card" data-sec="' + key + '"' + (S.openSec[key] ? ' open' : '') + '><summary><span><b>' + esc(title) + '</b><small>' + esc(small) + '</small></span>' +
      '<span class="chev" aria-hidden="true">›</span></summary><div class="sec-bd">' + body + '</div></details>';
  }
  function flatLine(t) { return String(t || '').replace(/\s*\n\s*/g, ' '); }
  function homeView() {
    var d = S.data, h = d.home, hc = caseById(h.heroCase), nf = h.featured.filter(caseById).length;
    var opts = d.cases.slice().sort(byDate).map(function (c) { return [c.id, c.title + ' (' + storeName(c.store) + ')']; });
    if (!hc) opts.unshift(['', '— 사례를 골라 주세요 —']);
    return '<p class="meta-line" style="margin-top:0">메인 화면(처음 화면)에 보이는 것들이에요. 눌러서 펼친 뒤 고쳐요.</p>' +
      sec('top', '첫 화면 문구', flatLine(h.title), field({ label: '작은 글씨 (맨 위 검정 띠)', bind: 'home.eyebrow', value: h.eyebrow }) +
        field({ label: '큰 제목', bind: 'home.title', value: h.title, rows: 2, hint: '줄을 바꾸면 화면에서도 그 자리에서 줄이 바뀌어요' }) +
        field({ label: '설명', bind: 'home.lead', value: h.lead, rows: 3 })) +
      sec('hero', '첫 화면 전후 비교 사진', hc ? hc.title : '고른 사례가 없어요',
        (hc ? '<div class="hero-pv"><img src="' + esc(img(hc.before)) + '" alt="수리 전"><img src="' + esc(img(hc.after)) + '" alt="수리 후"></div>' : '<p class="warn-box">고른 사례가 없어서 지금은 대표 사례 첫 번째를 보여 줘요.</p>') +
        field({ label: '어느 사례 사진을 쓸까요', bind: 'home.heroCase', value: h.heroCase, options: opts, hint: '바꾸면 아래 두 칸을 그 사례 제목으로 채워 둘게요' }) +
        '<div class="grid2">' + field({ label: '사진 아래 굵은 글씨', bind: 'home.heroModel', value: h.heroModel, ph: '예: 포르쉐 마칸' }) +
        field({ label: '그 옆 설명', bind: 'home.heroText', value: h.heroText }) + '</div>') +
      sec('featured', '대표 수리 사례', '지금 ' + nf + '개 · 이 순서로 보여요 (6개가 보기 좋아요)', orderList('featured', h.featured) +
        addSelect('featured', d.cases.slice().sort(byDate).filter(function (c) { return h.featured.indexOf(c.id) < 0; }), '사례 골라 넣기')) +
      sec('services', '서비스 “무엇을 하나요”', d.services.length + '개 · 번호는 순서대로 자동', '<ol class="items" id="items-services">' +
        d.services.map(function (v, i) {
          return '<li class="item"><div class="item-hd"><b>' + pad(i + 1) + '</b>' + moveBtns('services', i, d.services.length) + '</div>' +
            field({ label: '이름', bind: 'services.' + i + '.title', value: v.title }) +
            field({ label: '설명', bind: 'services.' + i + '.text', value: v.text, rows: 2 }) + '</li>';
        }).join('') + '</ol><p style="margin:12px 0 0"><button class="b wide" type="button" data-act="add-item" data-list="services">' + ICON.plus + '서비스 추가</button></p>') +
      sec('guides', '고치기 전에 알아두기', d.guides.length + '개 · 누르면 블로그 글로 이어지는 카드', '<ol class="items" id="items-guides">' +
        d.guides.map(function (g, i) {
          return '<li class="item"><div class="item-hd"><b>' + pad(i + 1) + '</b>' + moveBtns('guides', i, d.guides.length) + '</div>' +
            field({ label: '작은 표시', bind: 'guides.' + i + '.tag', value: g.tag, ph: '예: 배상 사고' }) +
            field({ label: '제목', bind: 'guides.' + i + '.title', value: g.title }) +
            field({ label: '설명', bind: 'guides.' + i + '.text', value: g.text, rows: 2 }) +
            field({ label: '블로그 글 주소', bind: 'guides.' + i + '.url', fmt: 'url', value: g.url, type: 'url', ph: 'https://blog.naver.com/…' }) + '</li>';
        }).join('') + '</ol><p style="margin:12px 0 0"><button class="b wide" type="button" data-act="add-item" data-list="guides">' + ICON.plus + '글 카드 추가</button></p>') +
      sec('leads', '제목 아래 설명', '대표 수리 사례 · 블로그 새 글', field({ label: '대표 수리 사례', bind: 'home.casesLead', value: h.casesLead }) +
        field({ label: '블로그 새 글', bind: 'home.blogLead', value: h.blogLead })) +
      sec('consult', '아래쪽 상담 띠', d.consult.title + ' · 모든 페이지 맨 아래', field({ label: '제목', bind: 'consult.title', value: d.consult.title }) +
        field({ label: '설명', bind: 'consult.text', value: d.consult.text })) +
      sec('sheet', '매장 고르기 창 문구', '사진 보내기 · 전화 버튼을 누르면 뜨는 창 · 모든 페이지 공통',
        '<p class="fh" style="margin-top:0"><b>사진 보낼 때</b></p>' + field({ label: '제목', bind: 'consult.photoTitle', value: d.consult.photoTitle, ph: '어느 매장으로 사진을 보낼까요?' }) +
        field({ label: '설명', bind: 'consult.photoText', value: d.consult.photoText, ph: '다친 곳 가까이 한 장, 차 전체 한 장이면 돼요.' }) +
        '<p class="fh"><b>전화할 때</b></p>' + field({ label: '제목', bind: 'consult.callTitle', value: d.consult.callTitle, ph: '어느 매장에 전화할까요?' }) +
        field({ label: '설명', bind: 'consult.callText', value: d.consult.callText, hint: '비워 두면 영업시간이 보여요' })) +
      sec('seo', '검색 · 공유할 때 보이는 글', '네이버 검색, 카카오톡으로 링크 보낼 때', field({ label: '설명', bind: 'home.description', value: h.description, rows: 3 }) +
        field({ label: '공유 제목', bind: 'home.ogTitle', value: h.ogTitle }));
  }

  /* ---------- 고치기 시트 (사례 · 글) ---------- */
  function openCase(id) {
    var c = id ? caseById(id) : null, isNew = !c;
    var item = c ? clone(c) : { id: uid('c'), store: S.filter || S.data.stores[0].id, brand: '', date: today(), title: '', work: '', alt: '', url: '', before: '', after: '' };
    var flags = { featured: !isNew && S.data.home.featured.indexOf(item.id) >= 0, inStore: isNew ? true : storeHas(item.store, item.id) };
    S.edit = { kind: 'case', isNew: isNew, item: item, flags: flags, orig: JSON.stringify([item, flags]) };
    renderSheet(true);
  }
  function openPost(id) {
    var p = id ? S.data.posts.filter(function (x) { return x.id === id; })[0] : null, isNew = !p;
    var item = p ? clone(p) : { id: uid('p'), store: S.filter || S.data.stores[0].id, date: today(), title: '', url: '', img: '' };
    S.edit = { kind: 'post', isNew: isNew, item: item, flags: {}, orig: JSON.stringify([item, {}]), autoId: isNew, origId: isNew ? null : item.id };
    renderSheet(true);
  }
  function sheetEl() {
    var el = document.getElementById('sheet');
    if (!el) { el = document.createElement('div'); el.id = 'sheet'; el.hidden = true; document.body.appendChild(el); }
    return el;
  }
  function renderSheet(first) {
    var el = sheetEl(), old = el.querySelector('.sheet'), top = old && !first ? old.scrollTop : 0;
    settle(el);
    if (first) hideToast();
    if (!S.edit) { el.innerHTML = ''; el.hidden = true; document.body.classList.remove('lock'); if (S.focusBack) { try { S.focusBack.focus(); } catch (e) { } } return; }
    el.hidden = false; document.body.classList.add('lock');
    el.innerHTML = S.edit.kind === 'case' ? caseSheet() : postSheet();
    var sh = el.querySelector('.sheet'); sh.scrollTop = top;
    if (first) sh.focus({ preventScroll: true });
  }
  function sheetHead(title) {
    return '<div class="sheet-hd"><div class="sheet-hd-in"><button class="b ghost" type="button" data-act="sheet-cancel">‹ 목록</button><h2 id="sh-t">' + title + '</h2>' +
      '<button class="b pri" type="button" data-act="sheet-done">완료</button></div></div>';
  }
  function photoBox(slot, label, path, kind) {
    return '<div class="pbox"><span class="lab' + (slot === 'after' ? ' a' : '') + '">' + label + '</span>' +
      '<button type="button" class="ph ' + kind + (path ? '' : ' empty') + '" data-act="pick" data-slot="' + slot + '" aria-label="' + label + ' 사진 ' + (path ? '바꾸기' : '고르기') + '">' +
      (path ? '<img src="' + esc(img(path)) + '" alt="">' : '<span class="ph-empty">' + ICON.cam + '<b>사진 고르기</b></span>') + '</button></div>';
  }
  function toggle(k, label, hint, on) {
    return '<label class="tg"><input type="checkbox" data-flag="' + k + '"' + (on ? ' checked' : '') + '><span class="tg-ui" aria-hidden="true"></span>' +
      '<span class="tg-tx"><b>' + esc(label) + '</b><small>' + esc(hint) + '</small></span></label>';
  }
  function storeOpts() { return S.data.stores.map(function (s) { return [s.id, s.name]; }); }
  function caseSheet() {
    var e = S.edit, c = e.item, f = S.data.home.featured.filter(caseById).length;
    var n = store(c.store) ? store(c.store).cases.filter(caseById).length : 0;
    return '<div class="sheet" role="dialog" aria-modal="true" aria-labelledby="sh-t" tabindex="-1">' + sheetHead(e.isNew ? '새 수리 사례' : '수리 사례 고치기') +
      '<div class="sheet-bd"><div class="pair">' + photoBox('before', '수리 전', c.before, 'case') + photoBox('after', '수리 후', c.after, 'case') + '</div>' +
      '<p class="fh" style="margin:8px 0 18px">칸을 눌러 사진을 고르면, 손가락으로 끌어서 보일 곳을 맞출 수 있어요.</p>' +
      field({ label: '매장', bind: '@.store', value: c.store, options: storeOpts() }) +
      '<div class="grid2">' + field({ label: '차 브랜드', bind: '@.brand', value: c.brand, list: 'brand-list', ph: '예: 포르쉐' }) +
      field({ label: '날짜', bind: '@.date', type: 'date', fmt: 'date', value: toInput(c.date) }) + '</div>' +
      field({ label: '제목', bind: '@.title', value: c.title, ph: '예: 포르쉐 마칸 본넷 눌림, 교체 없이 폈어요' }) +
      field({ label: '작업 내용', bind: '@.work', value: c.work, ph: '예: 알루미늄 본넷 · 판금도색', hint: '제목 아래 작은 글씨로 보여요' }) +
      field({ label: '블로그 글 주소', bind: '@.url', fmt: 'url', type: 'url', value: c.url, opt: true, ph: 'https://blog.naver.com/…', hint: '카드를 누르면 이 글로 이어져요' }) +
      field({ label: '사진 설명', bind: '@.alt', value: c.alt, opt: true, ph: autoAlt(c.title) || '비워 두면 제목 앞부분을 써요', hint: '화면 읽어 주기와 검색에 쓰여요. “수리 전 · 수리 후”는 알아서 붙어요' }) +
      '<div class="toggles">' + toggle('featured', '메인 화면 ‘대표 수리 사례’에 보이기', '지금 ' + f + '개 보이는 중 · 켜면 맨 앞에 들어가요', e.flags.featured) +
      toggle('inStore', storeName(c.store) + ' 페이지에 보이기', '지금 ' + n + '개 보이는 중 · 켜면 맨 앞에 들어가요', e.flags.inStore) + '</div>' +
      '<p class="pv-lab">홈페이지에서는 이렇게 보여요</p>' + cardPreview(c) +
      (e.isNew ? '' : '<button class="b danger wide" type="button" data-act="del-case">이 사례 지우기</button>') +
      '<datalist id="brand-list">' + brands().map(function (b) { return '<option value="' + esc(b) + '">'; }).join('') + '</datalist></div></div>';
  }
  function cardPreview(c) {
    return '<div class="cardpv" aria-hidden="true"><div class="p2"><span>' + (c.before ? '<img src="' + esc(img(c.before)) + '" alt="">' : '') + '<i>BEFORE</i></span>' +
      '<span>' + (c.after ? '<img src="' + esc(img(c.after)) + '" alt="">' : '') + '<i>AFTER</i></span></div>' +
      '<div class="bd"><div class="mt"><b>' + esc(storeName(c.store)) + '</b>' + esc(c.brand || '브랜드') + ' · ' + esc(c.date) + '</div>' +
      '<h4>' + esc(c.title || '제목') + '</h4><p>' + esc(c.work || '작업 내용') + '</p></div></div>';
  }
  function postSheet() {
    var e = S.edit, p = e.item;
    return '<div class="sheet" role="dialog" aria-modal="true" aria-labelledby="sh-t" tabindex="-1">' + sheetHead(e.isNew ? '새 블로그 글' : '블로그 글 고치기') +
      '<div class="sheet-bd">' +
      field({ label: '블로그 글 주소', bind: '@.url', fmt: 'url', type: 'url', value: p.url, ph: 'https://blog.naver.com/…', hint: '붙여 넣으면 어느 매장 블로그인지 알아서 골라요' }) +
      '<div class="pone">' + photoBox('img', '대표 사진', p.img, 'post') + '</div>' +
      '<p class="fh" style="margin:8px 0 18px">블로그 글의 첫 사진을 휴대폰에 저장해 두었다가 골라 주세요.</p>' +
      '<div class="grid2">' + field({ label: '매장', bind: '@.store', value: p.store, options: storeOpts() }) +
      field({ label: '날짜', bind: '@.date', type: 'date', fmt: 'date', value: toInput(p.date) }) + '</div>' +
      field({ label: '제목', bind: '@.title', value: p.title, rows: 2, hint: '블로그 글 제목을 그대로 붙여 넣으면 돼요' }) +
      (e.isNew ? '' : '<button class="b danger wide" type="button" data-act="del-post">이 글 지우기</button>') + '</div></div>';
  }

  function sheetChanged() { return JSON.stringify([S.edit.item, S.edit.flags]) !== S.edit.orig; }
  async function cancelEdit() {
    if (sheetChanged() && !(await ask({ title: '고친 내용을 버릴까요?', ok: '버리기', cancel: '계속 고치기', danger: true }))) return;
    S.edit = null; renderSheet();
  }
  function commitEdit() {
    var e = S.edit, it = e.item, miss = [];
    Object.keys(it).forEach(function (k) { if (typeof it[k] === 'string') it[k] = it[k].trim(); });
    if (e.kind === 'case') {
      if (!it.before) miss.push('수리 전 사진'); if (!it.after) miss.push('수리 후 사진');
      if (!it.brand) miss.push('차 브랜드'); if (!it.title) miss.push('제목'); if (!it.date) miss.push('날짜');
      if (it.url && !G.safeUrl(it.url)) miss.push('블로그 글 주소 (https:// 로 시작)');
    } else {
      if (!G.safeUrl(it.url)) miss.push('블로그 글 주소'); if (!it.img) miss.push('대표 사진');
      if (!it.title) miss.push('제목'); if (!it.date) miss.push('날짜');
      if (S.data.posts.some(function (p) { return p.id !== it.id && p.url === it.url; })) { toast('이미 넣은 블로그 글이에요'); return; }
    }
    if (miss.length) { toast('채워 주세요: ' + miss.join(', ')); return; }
    if (!sheetChanged() && !e.isNew) { S.edit = null; renderSheet(); return; }
    var d = S.data;
    if (e.kind === 'case') {
      if (!it.alt) it.alt = autoAlt(it.title);
      var i = d.cases.map(function (c) { return c.id; }).indexOf(it.id);
      if (i >= 0) d.cases[i] = it; else d.cases.unshift(it);
      var fi = d.home.featured.indexOf(it.id);
      if (e.flags.featured && fi < 0) d.home.featured.unshift(it.id);
      if (!e.flags.featured && fi >= 0) d.home.featured.splice(fi, 1);
      d.stores.forEach(function (s) { var k = s.cases.indexOf(it.id); if (k >= 0 && (s.id !== it.store || !e.flags.inStore)) s.cases.splice(k, 1); });
      var st = store(it.store); if (e.flags.inStore && st.cases.indexOf(it.id) < 0) st.cases.unshift(it.id);
      if (!d.home.heroCase) d.home.heroCase = it.id;
    } else {
      var j = d.posts.map(function (p) { return p.id; }).indexOf(e.origId);
      if (j >= 0) d.posts[j] = it; else d.posts.unshift(it);
    }
    S.edit = null; renderSheet(); render(); markDirty();
    toast((e.isNew ? '넣었어요' : '고쳤어요') + ' · 위의 ‘저장’을 눌러야 홈페이지에 올라가요');
  }
  async function deleteEdit() {
    var e = S.edit, it = e.item, d = S.data, isCase = e.kind === 'case';
    if (!(await ask({ title: isCase ? '이 사례를 지울까요?' : '이 글을 지울까요?', text: '‘저장’을 누르기 전까지는 되돌릴 수 있어요.', ok: '지우기', danger: true }))) return;
    var snap = JSON.stringify(d);
    if (isCase) {
      d.cases = d.cases.filter(function (c) { return c.id !== it.id; });
      d.home.featured = d.home.featured.filter(function (x) { return x !== it.id; });
      d.stores.forEach(function (s) { s.cases = s.cases.filter(function (x) { return x !== it.id; }); });
    } else d.posts = d.posts.filter(function (p) { return p.id !== it.id; });
    S.edit = null; renderSheet(); render(); markDirty();
    toast('지웠어요', { label: '되돌리기', fn: function () { S.data = JSON.parse(snap); render(); markDirty(); } });
  }

  /* 사진 고르기 → 위치 맞추기 */
  function pickPhoto(slot) {
    var e = S.edit, size = SIZE[e.kind];
    var old = document.getElementById('picker'); if (old) old.remove();
    var inp = document.createElement('input');
    inp.type = 'file'; inp.accept = 'image/*'; inp.id = 'picker'; inp.hidden = true;
    document.body.appendChild(inp);
    inp.addEventListener('change', async function () {
      var file = inp.files && inp.files[0]; inp.remove();
      if (!file || S.edit !== e) return;
      var blob = await cropper(file, size[0], size[1]);
      if (!blob || S.edit !== e) return;
      var it = e.item, path;
      if (e.kind === 'case') path = 'img/cases/' + it.id + (it[slot] || !e.isNew ? '-' + rnd() : '') + '_' + (slot === 'before' ? 'b' : 'a') + '.jpg';
      else path = 'img/blog/' + it.id + (it.img || !e.isNew ? '-' + rnd() : '') + '.jpg';
      S.pending[path] = { blob: blob, url: URL.createObjectURL(blob) };
      it[slot] = path;
      renderSheet();
    });
    inp.click();
  }
  function cropper(file, W, H) {
    return new Promise(function (resolve) {
      var url = URL.createObjectURL(file), im = new Image();
      im.onload = open;
      im.onerror = function () { URL.revokeObjectURL(url); toast('이 사진은 열 수 없어요. JPG나 PNG 사진으로 골라 주세요.'); resolve(null); };
      im.src = url;
      function open() {
        hideToast();
        var wrap = document.createElement('div');
        wrap.className = 'crop'; wrap.setAttribute('role', 'dialog'); wrap.setAttribute('aria-modal', 'true'); wrap.setAttribute('aria-label', '사진 위치 맞추기');
        wrap.innerHTML = '<div class="crop-hd"><button class="b ghost" type="button" data-c="0">취소</button><b>보일 곳 맞추기</b><button class="b pri" type="button" data-c="1">이 사진 쓰기</button></div>' +
          '<div class="crop-stage"><div class="crop-frame"><img alt=""></div></div>' +
          '<div class="crop-ft"><label><span>작게</span><input type="range" min="1" max="4" step="0.01" value="1" aria-label="확대"><span>크게</span></label>' +
          '<p>사진을 끌어서 옮기고, 두 손가락으로 벌리거나 막대로 확대해요.</p></div>';
        document.body.appendChild(wrap);
        var stage = wrap.querySelector('.crop-stage'), frame = wrap.querySelector('.crop-frame'), pic = frame.querySelector('img'), range = wrap.querySelector('input');
        var iw = im.naturalWidth, ih = im.naturalHeight, fw = 0, fh = 0, s0 = 0, z = 1, x = 0, y = 0;
        pic.src = url;
        function layout() {
          var sw = stage.clientWidth - 32, sh = stage.clientHeight - 32, ar = W / H;
          if (sw <= 0 || sh <= 0) return;
          var cx = fw ? (fw / 2 - x) / (s0 * z) : iw / 2, cy = fh ? (fh / 2 - y) / (s0 * z) : ih / 2;
          fw = Math.min(sw, sh * ar); fh = fw / ar;
          frame.style.width = fw + 'px'; frame.style.height = fh + 'px';
          s0 = Math.max(fw / iw, fh / ih);
          x = fw / 2 - cx * s0 * z; y = fh / 2 - cy * s0 * z;
          apply();
        }
        function apply() {
          var s = s0 * z, w = iw * s, h = ih * s;
          x = Math.min(0, Math.max(fw - w, x)); y = Math.min(0, Math.max(fh - h, y));
          pic.style.width = w + 'px'; pic.style.height = h + 'px';
          pic.style.transform = 'translate(' + x + 'px,' + y + 'px)';
        }
        function zoomTo(nz, px, py) {
          nz = Math.max(1, Math.min(4, nz));
          var s = s0 * z, ns = s0 * nz, ix = (px - x) / s, iy = (py - y) / s;
          z = nz; x = px - ix * ns; y = py - iy * ns; apply(); range.value = z;
        }
        var pts = {}, pinch = 0;
        frame.addEventListener('pointerdown', function (ev) { try { frame.setPointerCapture(ev.pointerId); } catch (er) { } pts[ev.pointerId] = [ev.clientX, ev.clientY]; ev.preventDefault(); });
        frame.addEventListener('pointermove', function (ev) {
          var p = pts[ev.pointerId]; if (!p) return;
          pts[ev.pointerId] = [ev.clientX, ev.clientY];
          var ids = Object.keys(pts);
          if (ids.length === 1) { x += ev.clientX - p[0]; y += ev.clientY - p[1]; apply(); return; }
          var a = pts[ids[0]], b = pts[ids[1]], dist = Math.hypot(a[0] - b[0], a[1] - b[1]), r = frame.getBoundingClientRect();
          if (pinch) zoomTo(z * dist / pinch, (a[0] + b[0]) / 2 - r.left, (a[1] + b[1]) / 2 - r.top);
          pinch = dist;
        });
        function up(ev) { delete pts[ev.pointerId]; if (Object.keys(pts).length < 2) pinch = 0; }
        frame.addEventListener('pointerup', up); frame.addEventListener('pointercancel', up);
        frame.addEventListener('wheel', function (ev) { ev.preventDefault(); var r = frame.getBoundingClientRect(); zoomTo(z * (ev.deltaY < 0 ? 1.08 : 1 / 1.08), ev.clientX - r.left, ev.clientY - r.top); }, { passive: false });
        range.addEventListener('input', function () { zoomTo(+range.value, fw / 2, fh / 2); });
        var ro = new ResizeObserver(layout); ro.observe(stage);
        function key(ev) { if (ev.key === 'Escape') { ev.stopPropagation(); done(null); } }
        document.addEventListener('keydown', key, true);
        wrap.addEventListener('click', function (ev) {
          var b = ev.target.closest('[data-c]'); if (!b) return;
          if (b.getAttribute('data-c') !== '1') { done(null); return; }
          var s = s0 * z, cv = document.createElement('canvas'); cv.width = W; cv.height = H;
          var g = cv.getContext('2d'); g.fillStyle = '#fff'; g.fillRect(0, 0, W, H); g.imageSmoothingQuality = 'high';
          g.drawImage(im, -x / s, -y / s, fw / s, fh / s, 0, 0, W, H);
          b.disabled = true;
          cv.toBlob(function (bl) { if (!bl) toast('사진을 만들지 못했어요. 다시 해 주세요.'); done(bl); }, 'image/jpeg', 0.86);
        });
        function done(v) { ro.disconnect(); document.removeEventListener('keydown', key, true); wrap.remove(); URL.revokeObjectURL(url); resolve(v || null); }
      }
    });
  }

  /* ---------- 대화 창 · 알림 ---------- */
  function ask(o) {
    return new Promise(function (res) {
      var w = document.createElement('div'); w.className = 'dlg-wrap';
      w.innerHTML = '<div class="dlg" role="alertdialog" aria-modal="true" aria-labelledby="dlg-t"><h3 id="dlg-t">' + esc(o.title) + '</h3>' +
        (o.text ? String(o.text).split('\n').map(function (t) { return '<p>' + esc(t) + '</p>'; }).join('') : '') + (o.html || '') +
        '<div class="dlg-ft">' + (o.cancel === false ? '' : '<button class="b" type="button" data-v="0">' + esc(o.cancel || '취소') + '</button>') +
        '<button class="b ' + (o.danger ? 'danger-fill' : 'pri') + '" type="button" data-v="1">' + esc(o.ok || '확인') + '</button></div></div>';
      document.body.appendChild(w);
      var first = w.querySelector('input') || w.querySelector('[data-v="1"]'); first.focus();
      function close(v) { document.removeEventListener('keydown', key, true); var vals = {}; w.querySelectorAll('input[name]').forEach(function (i) { vals[i.name] = i.value; }); w.remove(); res(v ? (o.html ? vals : true) : (o.html ? null : false)); }
      function key(ev) { if (ev.key === 'Escape') { ev.stopPropagation(); close(false); } if (ev.key === 'Enter' && ev.target.tagName === 'INPUT') { ev.preventDefault(); close(true); } }
      document.addEventListener('keydown', key, true);
      w.addEventListener('click', function (ev) { var b = ev.target.closest('[data-v]'); if (b) close(b.getAttribute('data-v') === '1'); });
    });
  }
  var toastT;
  function toast(msg, action) {
    var old = document.querySelector('.toast'); if (old) old.remove();
    clearTimeout(toastT);
    var t = document.createElement('div'); t.className = 'toast'; t.setAttribute('role', 'status');
    t.innerHTML = '<span>' + esc(msg) + '</span>' + (action ? '<button type="button">' + esc(action.label) + '</button>' : '');
    if (action) t.querySelector('button').addEventListener('click', function () { t.remove(); action.fn(); });
    document.body.appendChild(t);
    toastT = setTimeout(function () { t.remove(); }, action ? 7000 : 4200);
  }

  /* ---------- 저장 ---------- */
  async function save() {
    if (S.saving || !isDirty()) return;
    var d = S.data, chk = G.check(d), refs = refImages(d), had = refImages(S.saved), missing = [];
    Object.keys(refs).forEach(function (p) { if (!had[p] && !S.pending[p] && !S.local[p]) missing.push(p); });
    if (missing.length) {
      d.cases.forEach(function (c) { if (missing.indexOf(c.before) >= 0 || missing.indexOf(c.after) >= 0) chk.errors.push('사진을 다시 골라 주세요: ' + c.title); });
      d.posts.forEach(function (p) { if (missing.indexOf(p.img) >= 0) chk.errors.push('사진을 다시 골라 주세요: ' + p.title); });
    }
    if (chk.errors.length) {
      await ask({ title: '저장하기 전에 고칠 게 있어요', html: '<ul>' + chk.errors.map(function (t) { return '<li>' + esc(t) + '</li>'; }).join('') + '</ul>', ok: '알겠어요', cancel: false });
      return;
    }
    if (chk.warnings.length && !(await ask({ title: '이대로 저장할까요?', html: '<ul>' + chk.warnings.map(function (t) { return '<li>' + esc(t) + '</li>'; }).join('') + '</ul>', ok: '그래도 저장' }))) return;
    if (S.cap === 'wait' && S.capReady) await S.capReady;
    if (!S.art) { toast('저장 기능을 불러오지 못했어요. claude.ai에서 홈페이지를 열고 #admin 으로 들어와 주세요.'); return; }

    S.auto = (await loadAuto()) || S.auto;  /* 저장 직전에 블로그 자동 사례를 새로 읽어요(그사이 저녁 6시 반영이 있었을 수 있어요) */
    var pages = G.build(d, S.auto), files = {}, json = JSON.stringify(d);
    Object.keys(pages).forEach(function (p) { if (S.baseline[p] !== pages[p]) files[p] = pages[p]; });
    Object.keys(S.baseline).forEach(function (p) { if (!(p in pages)) files[p] = null; });
    files['data/site.json'] = JSON.stringify(d, null, 1) + '\n';
    var sent = Object.keys(S.pending).filter(function (p) { return refs[p]; });
    sent.forEach(function (p) { files[p] = S.pending[p].blob; });

    S.saving = true; updateStatus();
    await saveDraft();
    try {
      try { await S.art.publish(files); }
      catch (er) {
        if (er && er.code === 'upstream_error') { await new Promise(function (r) { setTimeout(r, 900 + Math.random() * 1200); }); await S.art.publish(files); }
        else throw er;
      }
      S.baseline = pages; S.savedJson = json; S.saved = JSON.parse(json); S.savedAt = Date.now();
      sent.forEach(function (p) { S.local[p] = S.pending[p].url; delete S.pending[p]; });
      Object.keys(S.pending).forEach(function (p) { if (!refs[p]) { URL.revokeObjectURL(S.pending[p].url); delete S.pending[p]; } });
      clearDraft();
      toast('저장했어요 · 홈페이지에 올라갔어요');
    } catch (er) {
      var code = er && er.code, msg = ERR[code] || ('저장하지 못했어요' + (er && er.message ? ' (' + er.message + ')' : '') + '. 다시 눌러 주세요.');
      if (code === 'invalid_content' && er.limit && er.limit.kind === 'files') msg = '홈페이지 파일 수 한도(' + er.limit.max + '개)에 걸렸어요. Claude에게 “안 쓰는 사진 정리해 줘”라고 말해 주세요.';
      else if (code === 'invalid_content') msg = '올릴 파일에 문제가 있어서 저장하지 못했어요. 방금 고른 사진을 다른 사진으로 바꿔 보세요.';
      if (code === 'not_writer' || code === 'not_granted' || code === 'consent_required') S.readOnly = true;
      if (code === 'capability_disabled' || code === 'capability_removed' || code === 'not_declared') S.capNote = code;
      ask({ title: code === 'conflict' ? '화면을 새로 불러와요' : '저장하지 못했어요', text: msg, ok: '알겠어요', cancel: false });
    } finally {
      S.saving = false; updateStatus();
      if (S.tab === 'cases' || S.tab === 'posts') { var l = document.getElementById('list'); if (l) l.innerHTML = S.tab === 'cases' ? caseRows() : postRows(); }
    }
  }
  async function revertAll() {
    if (!(await ask({ title: '마지막으로 저장한 상태로 되돌릴까요?', text: '저장 안 한 변경이 모두 사라져요.', ok: '되돌리기', danger: true }))) return;
    S.data = JSON.parse(S.savedJson); render(); markDirty(); toast('되돌렸어요');
  }

  /* ---------- 임시 저장 (이 기기에만) ---------- */
  function idb() {
    return new Promise(function (res, rej) {
      try { var r = indexedDB.open('dm-admin', 1); r.onupgradeneeded = function () { r.result.createObjectStore('kv'); }; r.onsuccess = function () { res(r.result); }; r.onerror = function () { rej(r.error); }; }
      catch (e) { rej(e); }
    });
  }
  async function kv(mode, key, val) {
    var db = await idb();
    return new Promise(function (res, rej) {
      var tx = db.transaction('kv', mode === 'get' ? 'readonly' : 'readwrite'), st = tx.objectStore('kv');
      var r = mode === 'get' ? st.get(key) : mode === 'del' ? st.delete(key) : st.put(val, key);
      r.onsuccess = function () { res(r.result); }; r.onerror = function () { rej(r.error); };
    });
  }
  var draftT;
  function saveDraftSoon() { clearTimeout(draftT); draftT = setTimeout(saveDraft, 800); }
  async function saveDraft() {
    clearTimeout(draftT);
    try {
      if (!isDirty()) { await kv('del', 'draft'); return; }
      var refs = refImages(S.data), blobs = {};
      Object.keys(S.pending).forEach(function (p) { if (refs[p]) blobs[p] = S.pending[p].blob; });
      await kv('put', 'draft', { base: hash(S.savedJson), at: Date.now(), json: JSON.stringify(S.data), blobs: blobs });
    } catch (e) { /* 임시 저장을 못 해도 고치기는 계속 */ }
  }
  function clearDraft() { kv('del', 'draft').catch(function () { }); }
  async function checkDraft() {
    var dr; try { dr = await kv('get', 'draft'); } catch (e) { return; }
    if (!dr || !dr.json) return;
    if (dr.json === S.savedJson) { clearDraft(); return; }
    var moved = dr.base !== hash(S.savedJson);
    var ok = await ask({
      title: '저장 안 한 수정 내용이 있어요',
      text: when(dr.at) + '에 고치던 내용이에요. 이어서 할까요?' + (moved ? '\n그 사이 홈페이지가 한 번 저장됐어요. 이어서 하면 그때 바뀐 내용을 덮어쓸 수 있어요.' : ''),
      ok: '이어서 하기', cancel: '버리기'
    });
    if (!ok) { clearDraft(); return; }
    S.data = JSON.parse(dr.json);
    Object.keys(dr.blobs || {}).forEach(function (p) { S.pending[p] = { blob: dr.blobs[p], url: URL.createObjectURL(dr.blobs[p]) }; });
    render(); markDirty(); toast('고치던 내용을 불러왔어요');
  }

  /* ---------- 미리보기 ---------- */
  function pageLabel(p) {
    if (p === 'index.html') return '메인 화면';
    if (p === 'cases.html') return '수리 사례';
    var s = store(p.replace(/^stores\/|\.html$/g, '')); return s ? s.name + ' 페이지' : p;
  }
  function openPreview(start) {
    hideToast();
    var pages = G.build(S.data, S.auto), root = new URL('.', location.href).href, cur = start || 'index.html', hashTo = '';
    var w = document.createElement('div'); w.className = 'pv'; w.setAttribute('role', 'dialog'); w.setAttribute('aria-modal', 'true'); w.setAttribute('aria-label', '미리보기');
    w.innerHTML = '<div class="pv-hd"><select aria-label="볼 페이지">' + Object.keys(pages).map(function (p) {
      return '<option value="' + esc(p) + '">' + esc(pageLabel(p)) + '</option>';
    }).join('') + '</select><span class="pv-w"><button type="button" data-w="phone" class="on">휴대폰</button><button type="button" data-w="wide">넓게</button></span>' +
      '<button class="b pri" type="button" data-pv="close">닫기</button><span class="note">저장 전 모습이에요 · 미리보기 안에서는 바깥 링크와 전화가 열리지 않아요</span></div>' +
      '<div class="pv-bd phone"><iframe title="저장 전 홈페이지 미리보기"></iframe></div>';
    document.body.appendChild(w); document.body.classList.add('lock');
    var sel = w.querySelector('select'), fr = w.querySelector('iframe'), bd = w.querySelector('.pv-bd');
    function show(p) {
      cur = p; sel.value = p;
      var base = new URL(p, root).href;
      fr.srcdoc = pages[p].replace(/(\s(?:src|href)=")([^"]*)"/g, function (m, pre, u) {
        if (!u || /^(?:[a-z][a-z0-9+.-]*:|#|\/\/)/i.test(u)) return m;
        var abs = new URL(u.replace(/&amp;/g, '&'), base).href, rel = abs.indexOf(root) === 0 ? abs.slice(root.length).split('#')[0].split('?')[0] : '';
        if (rel && S.pending[rel]) return pre + S.pending[rel].url + '"';
        if (rel && S.local[rel]) return pre + S.local[rel] + '"';
        return pre + esc(abs) + '"';
      });
    }
    fr.addEventListener('load', function () {
      var doc; try { doc = fr.contentDocument; } catch (e) { return; }
      if (!doc) return;
      if (hashTo) { var t = doc.getElementById(hashTo); if (t) t.scrollIntoView(); hashTo = ''; }
      doc.addEventListener('click', function (ev) {
        var a = ev.target.closest && ev.target.closest('a[href]'); if (!a) return;
        var href = a.getAttribute('href');
        if (/^#/.test(href)) return;
        ev.preventDefault();
        var abs = new URL(href, new URL(cur, root)).href, rel = abs.indexOf(root) === 0 ? abs.slice(root.length) : '';
        var page = rel.split('#')[0].split('?')[0];
        if (pages[page]) { hashTo = rel.split('#')[1] || ''; show(page); }
        else toast('미리보기에서는 이 링크를 열지 않아요');
      }, true);
    });
    sel.addEventListener('change', function () { show(sel.value); });
    w.addEventListener('click', function (ev) {
      var b = ev.target.closest('[data-w]');
      if (b) { w.querySelectorAll('[data-w]').forEach(function (x) { x.classList.toggle('on', x === b); }); bd.classList.toggle('phone', b.getAttribute('data-w') === 'phone'); }
      if (ev.target.closest('[data-pv="close"]')) close();
    });
    function key(ev) { if (ev.key === 'Escape') { ev.stopPropagation(); close(); } }
    document.addEventListener('keydown', key, true);
    function close() { document.removeEventListener('keydown', key, true); w.remove(); if (!S.edit) document.body.classList.remove('lock'); }
    show(cur);
  }

  /* ---------- 글씨 ---------- */
  var TY_PAGES = [['all', '모든 페이지 공통'], ['index', '메인 화면'], ['cases', '수리 사례'], ['business', '기업 제휴'], ['stores', '매장 페이지 (세 매장)']];
  var TY_DEF = { pc: { title: 58, sub: 40, card: 20, body: 16, small: 16 }, m: { title: 34, sub: 28, card: 18, body: 15, small: 14 } };
  function styleView() {
    var d = S.data, pg = S.tyPage || 'all', dev = S.tyDev || 'pc';
    var v = ((d.style || {})[pg] || {})[dev] || {}, b = 'style.' + pg + '.' + dev + '.', def = TY_DEF[dev];
    var fonts = [['', pg === 'all' ? '그대로 (지금 글꼴)' : '공통 설정 따르기']].concat(Object.keys(G.FONTS).map(function (k) { return [k, G.FONTS[k].name]; }));
    var size = function (k, label, hint) {
      return field({ label: label, bind: b + k, value: v[k], type: 'number', mode: 'numeric', ph: (pg === 'all' ? '지금 약 ' + def[k] : '비우면 공통 설정') + ' (px)', hint: hint });
    };
    var seg = function (act, list, cur) {
      return '<div class="chips" role="group">' + list.map(function (x) {
        return '<button class="chip" type="button" data-act="' + act + '" data-v="' + x[0] + '" aria-pressed="' + (cur === x[0]) + '">' + esc(x[1]) + '</button>';
      }).join('') + '</div>';
    };
    return '<p class="meta-line" style="margin-top:0">페이지마다, PC와 모바일을 따로 정할 수 있어요. 비워 둔 칸은 「모든 페이지 공통」을 따르고, 공통도 비어 있으면 지금 글씨 그대로예요.</p>' +
      '<p class="fh"><b>어느 페이지</b></p>' + seg('ty-page', TY_PAGES, pg) +
      '<p class="fh" style="margin-top:14px"><b>어느 화면</b></p>' + seg('ty-dev', [['pc', 'PC'], ['m', '모바일']], dev) +
      '<section class="card" style="margin-top:16px"><div class="sec-bd">' +
      '<div class="grid2">' + field({ label: '제목 글꼴', bind: b + 'titleFont', value: v.titleFont || '', options: fonts }) +
      field({ label: '본문 글꼴', bind: b + 'bodyFont', value: v.bodyFont || '', options: fonts }) + '</div>' +
      '<div class="grid2">' + size('title', '큰 제목 크기', '첫 화면 맨 큰 제목') + size('sub', '소제목 크기', '각 칸 제목 (예: 이런 곳이라면 편해져요)') + '</div>' +
      '<div class="grid2">' + size('card', '카드 제목 크기', '사례 · 서비스 · 강점 제목') + size('body', '본문 글씨 크기', '설명 글') + '</div>' +
      '<div class="grid2">' + size('small', '작은 글씨 크기', '작은 표시 · 날짜 · 매장 위치') + '</div>' +
      '<p style="margin:14px 0 0"><button class="b" type="button" data-act="ty-reset">이 화면 설정 지우기</button></p>' +
      '</div></section>' +
      '<p class="fh" style="margin-top:12px">바꾼 뒤 위의 「미리보기」에서 PC · 모바일로 확인하고 저장해 주세요.</p>';
  }

  /* ---------- 기업 제휴 ---------- */
  function b2bList(key, label, addLabel, objs) {
    var L = getPath(S.data, 'b2b.' + key) || [], id = 'items-b2b-' + key, ls = 'b2b.' + key;
    return '<ol class="items" id="' + id + '">' + L.map(function (v, i) {
      return '<li class="item"><div class="item-hd"><b>' + pad(i + 1) + '</b>' + moveBtns(ls, i, L.length) + '</div>' +
        (objs ? field({ label: '제목', bind: ls + '.' + i + '.title', value: v.title }) + field({ label: '설명', bind: ls + '.' + i + '.text', value: v.text, rows: 2 })
              : field({ label: label, bind: ls + '.' + i, value: v })) + '</li>';
    }).join('') + '</ol><p style="margin:12px 0 0"><button class="b wide" type="button" data-act="add-item" data-list="' + ls + '">' + ICON.plus + addLabel + '</button></p>';
  }
  function b2bView() {
    var d = S.data; if (!d.b2b) d.b2b = {};
    var B = d.b2b; ['who', 'points', 'steps', 'ask'].forEach(function (k) { if (!B[k]) B[k] = []; });
    return '<p class="meta-line" style="margin-top:0">기업 제휴 페이지(business.html)와 메인 화면 중간의 기업 제휴 띠에 보이는 것들이에요.</p>' +
      sec('b2b-top', '첫 부분 문구', flatLine(B.title),
        field({ label: '큰 제목', bind: 'b2b.title', value: B.title, rows: 2, hint: '줄을 바꾸면 화면에서도 그 자리에서 줄이 바뀌어요' }) +
        field({ label: '제휴 페이지 설명', bind: 'b2b.pageLead', value: B.pageLead, rows: 3 }) +
        field({ label: '메인 화면 띠 설명', bind: 'b2b.lead', value: B.lead, rows: 3 }) +
        '<div class="grid2">' + field({ label: '전화 버튼 글씨', bind: 'b2b.callBtn', value: B.callBtn, ph: '매장에 전화로 문의' }) +
        field({ label: '사진 버튼 글씨', bind: 'b2b.photoBtn', value: B.photoBtn, ph: '사진 먼저 보내기' }) + '</div>' +
        '<p class="fh">버튼을 눌렀을 때 뜨는 매장 고르기 창 문구는 「메인 화면」 탭의 「매장 고르기 창 문구」에서 고쳐요.</p>') +
      sec('b2b-who', '이런 곳이라면 (대상)', B.who.length + '개 · 메인 화면 띠에도 보여요', b2bList('who', '대상', '대상 추가', false)) +
      sec('b2b-points', '강점', B.points.length + '개 · 번호는 순서대로 자동', b2bList('points', '', '강점 추가', true)) +
      sec('b2b-steps', '진행 순서', B.steps.length + '단계', field({ label: '진행 순서 위 설명', bind: 'b2b.processLead', value: B.processLead }) + b2bList('steps', '', '단계 추가', true)) +
      sec('b2b-ask', '문의할 때 알려 주세요', B.ask.length + '개', b2bList('ask', '항목', '항목 추가', false)) +
      sec('b2b-seo', '검색 · 공유할 때 보이는 글', '네이버 검색, 카카오톡으로 링크 보낼 때', field({ label: '설명', bind: 'b2b.pageDescription', value: B.pageDescription, rows: 3 }));
  }

  /* ---------- 목록 순서 ---------- */
  function listRef(key) {
    if (key === 'featured') return S.data.home.featured;
    if (key.indexOf('store:') === 0) return store(key.slice(6)).cases;
    if (key.indexOf('.') > 0) return getPath(S.data, key);
    return S.data[key];
  }
  async function newStore() {
    var v = await ask({
      title: '매장 추가', ok: '추가',
      html: '<div class="f"><label for="ns-n">매장 이름</label><input id="ns-n" name="name" placeholder="예: 분당점" autocomplete="off"></div>' +
        '<div class="f"><label for="ns-i">영문 이름</label><input id="ns-i" name="id" placeholder="예: bundang" autocomplete="off" autocapitalize="off"><p class="fh">매장 페이지 파일 이름에 쓰여요 (영문 소문자 · 숫자). 나중에 못 바꿔요.</p></div>'
    });
    if (!v) return;
    var id = String(v.id || '').trim().toLowerCase().replace(/[^a-z0-9-]/g, ''), name = String(v.name || '').trim();
    if (!id || !name) { toast('매장 이름과 영문 이름을 둘 다 적어 주세요'); return; }
    if (store(id)) { toast('이미 있는 영문 이름이에요'); return; }
    S.data.stores.push({ id: id, name: name, near: '', address: '', tel: '', mobile: '', place: '', blog: '', insta: '', headline: '', intro: '', seo: '', cases: [] });
    S.openStore = id; render(); markDirty();
    toast(name + '을(를) 넣었어요. 주소 · 전화를 채운 뒤 저장해 주세요');
  }

  /* ---------- 손가락 · 키보드 ---------- */
  document.addEventListener('click', async function (ev) {
    var br = ev.target.closest('a.brand');
    if (br && S.data && isDirty()) {
      ev.preventDefault();
      if (await ask({ title: '저장 안 한 변경이 있어요', text: '홈페이지로 가도 고친 내용은 이 기기에 임시 저장돼요. 다시 들어오면 이어서 할 수 있어요.', ok: '홈페이지 보기', cancel: '머무르기' })) { await saveDraft(); location.href = br.getAttribute('href'); }
      return;
    }
    var t = ev.target.closest('[data-act]'); if (!t) return;
    var act = t.getAttribute('data-act'), i = +t.getAttribute('data-i'), list = t.getAttribute('data-list');
    switch (act) {
      case 'tab': S.tab = t.getAttribute('data-v'); S.q = ''; render(); window.scrollTo(0, 0); break;
      case 'filter': S.filter = t.getAttribute('data-v'); render(); break;
      case 'new-case': S.focusBack = t; openCase(null); break;
      case 'edit-case': S.focusBack = t; openCase(t.getAttribute('data-id')); break;
      case 'new-post': S.focusBack = t; openPost(null); break;
      case 'edit-post': S.focusBack = t; openPost(t.getAttribute('data-id')); break;
      case 'sheet-cancel': cancelEdit(); break;
      case 'sheet-done': commitEdit(); break;
      case 'del-case': case 'del-post': deleteEdit(); break;
      case 'pick': pickPhoto(t.getAttribute('data-slot')); break;
      case 'save': save(); break;
      case 'revert': revertAll(); break;
      case 'preview': openPreview(); break;
      case 'new-store': newStore(); break;
      case 'del-store':
        var sid = t.getAttribute('data-id');
        if (await ask({ title: storeName(sid) + '을(를) 지울까요?', text: '저장하면 이 매장 페이지도 홈페이지에서 빠져요.', ok: '지우기', danger: true })) {
          S.data.stores = S.data.stores.filter(function (s) { return s.id !== sid; }); render(); markDirty();
        }
        break;
      case 'move':
        var L = listRef(list), j = i + (+t.getAttribute('data-d'));
        if (j < 0 || j >= L.length) break;
        var tmp = L[i]; L[i] = L[j]; L[j] = tmp; render(); markDirty();
        var again = document.querySelector('[data-act="move"][data-list="' + list + '"][data-i="' + j + '"][data-d="' + t.getAttribute('data-d') + '"]');
        if (again && !again.disabled) again.focus();
        break;
      case 'unlist':
        var LL = listRef(list), snap = JSON.stringify(S.data);
        LL.splice(i, 1); render(); markDirty();
        if (list === 'services' || list === 'guides' || /^b2b\./.test(list)) toast('뺐어요', { label: '되돌리기', fn: function () { S.data = JSON.parse(snap); render(); markDirty(); } });
        break;
      case 'ty-page': S.tyPage = t.getAttribute('data-v'); render(); break;
      case 'ty-dev': S.tyDev = t.getAttribute('data-v'); render(); break;
      case 'ty-reset': var tp = S.tyPage || 'all', td = S.tyDev || 'pc'; if (S.data.style && S.data.style[tp]) { S.data.style[tp][td] = {}; render(); markDirty(); toast('지웠어요'); } break;
      case 'add-item':
        listRef(list).push(/^b2b\.(who|ask)$/.test(list) ? '' : list === 'services' || /^b2b\./.test(list) ? { title: '', text: '' } : { tag: '', title: '', text: '', url: '' });
        render(); markDirty();
        S.openSec[list.replace('.', '-')] = true;
        var items = document.getElementById('items-' + list.replace('.', '-'));
        if (items && items.closest('details')) items.closest('details').open = true;
        var last = items && items.lastElementChild; if (last) { last.scrollIntoView({ block: 'center' }); var inp = last.querySelector('input'); if (inp) inp.focus({ preventScroll: true }); }
        break;
    }
  });
  function onField(t) {
    var bind = t.getAttribute('data-bind'); if (!bind) return;
    var fmt = t.getAttribute('data-fmt'), v = t.value;
    if (fmt === 'date') v = FMT.date(v);
    if (bind.indexOf('@.') === 0) {
      if (!S.edit) return;
      var k = bind.slice(2); if (S.edit.item[k] === v) return;
      S.edit.item[k] = v;
      if (S.edit.kind === 'case' && /^(store|brand|title|work|date)$/.test(k)) {
        if (k === 'store') S.edit.flags.inStore = true;
        refreshCasePreview(k === 'store');
      }
      return;
    }
    if (bind.indexOf('style.') === 0) { var ks = bind.split('.'), o = S.data; for (var q = 0; q < ks.length - 1; q++) { if (!o[ks[q]] || typeof o[ks[q]] !== 'object') o[ks[q]] = {}; o = o[ks[q]]; } }
    if (getPath(S.data, bind) === v) return;
    setPath(S.data, bind, v);
    if (bind === 'home.heroCase') {
      var hc = caseById(v);
      if (hc) { var w = hc.title.split(/\s+/); S.data.home.heroModel = w.slice(0, 2).join(' ').replace(/,$/, ''); S.data.home.heroText = w.slice(2).join(' '); }
      render();
    }
    if (/^stores\.\d+\.(name|near)$/.test(bind)) {
      var box = t.closest('details'), st = getPath(S.data, bind.replace(/\.(name|near)$/, ''));
      if (box && st) { box.querySelector('summary b').textContent = S.data.site.name + ' ' + st.name; box.querySelector('summary small').textContent = st.near || '가까운 곳을 적어 주세요'; }
    }
    markDirty();
  }
  function refreshCasePreview(full) {
    if (full) { renderSheet(); return; }
    var pv = document.querySelector('#sheet .cardpv'); if (pv) pv.outerHTML = cardPreview(S.edit.item);
  }
  /* 글칸을 누르면 아래에 줄바꿈 단추: 모바일에서만 / PC에서만 */
  var brBar = document.createElement('div');
  brBar.className = 'brbar';
  brBar.innerHTML = '<span>여기서 줄바꿈</span><button type="button" data-br="{m}">모바일에서만</button><button type="button" data-br="{pc}">PC에서만</button><small>엔터는 둘 다</small>';
  brBar.addEventListener('mousedown', function (ev) { ev.preventDefault(); });
  brBar.addEventListener('click', function (ev) {
    var b = ev.target.closest('[data-br]'), t = brBar._t; if (!b || !t) return;
    var mk = b.getAttribute('data-br'), a = t.selectionStart, z = t.selectionEnd;
    t.value = t.value.slice(0, a) + mk + t.value.slice(z);
    t.selectionStart = t.selectionEnd = a + mk.length; t.focus();
    t.dispatchEvent(new Event('input', { bubbles: true }));
  });
  document.addEventListener('focusin', function (ev) {
    var t = ev.target;
    if (t.tagName === 'TEXTAREA' && t.hasAttribute('data-bind')) { brBar._t = t; t.insertAdjacentElement('afterend', brBar); brBar.hidden = false; }
  });
  document.addEventListener('focusout', function (ev) {
    if (ev.target === brBar._t) setTimeout(function () { if (document.activeElement !== brBar._t) brBar.hidden = true; }, 150);
  });
  function grow(t) { t.style.height = 'auto'; t.style.height = t.scrollHeight + 3 + 'px'; }
  function growAll() { document.querySelectorAll('textarea.one').forEach(grow); }
  new MutationObserver(function () { requestAnimationFrame(growAll); }).observe(document.getElementById('app'), { childList: true, subtree: true });
  document.addEventListener('toggle', function () { requestAnimationFrame(growAll); }, true);
  document.addEventListener('input', function (ev) {
    var t = ev.target;
    if (t.hasAttribute('data-q')) { S.q = t.value; var l = document.getElementById('list'); if (l) l.innerHTML = S.tab === 'posts' ? postRows() : caseRows(); return; }
    if (t.tagName === 'SELECT' || t.type === 'checkbox') return;
    if (t.classList.contains('one')) grow(t);
    onField(t);
  });
  document.addEventListener('change', function (ev) {
    var t = ev.target;
    if (t.hasAttribute('data-flag')) { if (S.edit) S.edit.flags[t.getAttribute('data-flag')] = t.checked; return; }
    var add = t.getAttribute('data-add');
    if (add) { if (t.value) { listRef(add).push(t.value); render(); markDirty(); } return; }
    if (t.tagName === 'SELECT' || t.type === 'date') { onField(t); return; }
    var fmt = t.getAttribute('data-fmt'), bind = t.getAttribute('data-bind');
    if (!fmt || !bind) return;
    var v = FMT[fmt](t.value);
    if (v !== t.value) t.value = v;
    if (bind.indexOf('@.') === 0) {
      if (!S.edit) return;
      S.edit.item[bind.slice(2)] = v;
      if (S.edit.kind === 'post' && bind === '@.url') {
        var bp = blogPost(v), sid = '';
        S.data.stores.forEach(function (s) { if (bp.blog && blogId(s.blog) === bp.blog.toLowerCase()) sid = s.id; });
        if (sid) S.edit.item.store = sid;
        if (S.edit.autoId && bp.no && !S.data.posts.some(function (p) { return p.id === bp.no; })) S.edit.item.id = bp.no;
        renderSheet();
      }
      return;
    }
    if (getPath(S.data, bind) !== v) { setPath(S.data, bind, v); markDirty(); }
  });
  window.addEventListener('pagehide', function () { if (S.data && isDirty()) saveDraft(); });
  document.addEventListener('visibilitychange', function () { if (document.visibilityState === 'hidden' && S.data && isDirty()) saveDraft(); });
  document.addEventListener('toggle', function (ev) {
    var d = ev.target; if (!d.matches) return;
    if (d.matches('details[data-sec]')) { S.openSec[d.getAttribute('data-sec')] = d.open; return; }
    if (!d.matches('details[data-store]')) return;
    if (d.open) S.openStore = d.getAttribute('data-store'); else if (S.openStore === d.getAttribute('data-store')) S.openStore = '';
  }, true);
  document.addEventListener('keydown', function (ev) {
    if (ev.key === 'Escape' && S.edit && !document.querySelector('.dlg-wrap,.crop,.pv')) cancelEdit();
  });
})();
