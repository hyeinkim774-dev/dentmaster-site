/* dentmaster.site 관리자 저장: 바뀐 파일만 Netlify에 올려요.
   관리자 화면(admin.js)이 쓰는 저장 함수(publish)를 Netlify용으로 바꿔 끼워요. */
(function () {
  var API = 'https://api.netlify.com/api/v1';
  var KEY = 'dmNetlifyToken';
  var SITE = location.hostname;

  function getToken() {
    try { return sessionStorage.getItem(KEY) || ''; } catch (e) { return ''; }
  }
  function setToken(t) { try { sessionStorage.setItem(KEY, t); } catch (e) {} }
  try { localStorage.removeItem(KEY); } catch (e) {}  /* 예전 방식으로 남은 키는 지워요 */
  function fail(code, message) { var e = new Error(message || code); e.code = code; return e; }

  async function api(method, path, body, raw) {
    var token = getToken();
    var res;
    try {
      res = await fetch(API + path, {
        method: method,
        headers: Object.assign({ Authorization: 'Bearer ' + token }, raw ? { 'Content-Type': 'application/octet-stream' } : body ? { 'Content-Type': 'application/json' } : {}),
        body: raw ? body : body ? JSON.stringify(body) : undefined
      });
    } catch (e) { throw fail('upstream_error'); }
    if (res.status === 401 || res.status === 403) { try { sessionStorage.removeItem(KEY); } catch (e) {} throw fail('bad_token'); }
    if (res.status === 404) throw fail('no_site');
    if (res.status === 429) throw fail('rate_limited');
    if (!res.ok) throw fail('upstream_error', 'Netlify ' + res.status);
    var txt = await res.text();
    return txt ? JSON.parse(txt) : null;
  }

  async function sha1(bytes) {
    var h = new Uint8Array(await crypto.subtle.digest('SHA-1', bytes));
    return Array.prototype.map.call(h, function (b) { return ('0' + b.toString(16)).slice(-2); }).join('');
  }
  function encPath(p) { return p.split('/').map(encodeURIComponent).join('/'); }

  async function currentFiles() {
    var all = {}, page = 1;
    while (true) {
      var list = await api('GET', '/sites/' + SITE + '/files?per_page=500&page=' + page);
      list.forEach(function (f) { all[f.path] = f.sha; });
      if (list.length < 500) break;
      page++;
    }
    return all;
  }

  async function publish(files) {
    if (!getToken()) throw fail('bad_token');
    var manifest = await currentFiles(), bodies = {};
    var paths = Object.keys(files);
    for (var i = 0; i < paths.length; i++) {
      var p = paths[i], key = '/' + p, v = files[p];
      if (v === null) { delete manifest[key]; continue; }
      var bytes = typeof v === 'string' ? new TextEncoder().encode(v) : new Uint8Array(await v.arrayBuffer());
      manifest[key] = await sha1(bytes);
      bodies[key] = bytes;
    }
    var d = await api('POST', '/sites/' + SITE + '/deploys', { files: manifest });
    var need = d.required || [];
    var keys = Object.keys(bodies);
    for (var j = 0; j < keys.length; j++) {
      if (need.indexOf(manifest[keys[j]]) >= 0) await api('PUT', '/deploys/' + d.id + '/files' + encPath(keys[j]), bodies[keys[j]], true);
    }
    for (var k = 0; k < 40; k++) {
      var st = await api('GET', '/deploys/' + d.id);
      if (st.state === 'ready') return;
      if (st.state === 'error') throw fail('upstream_error', st.error_message || 'deploy error');
      await new Promise(function (r) { setTimeout(r, 1500); });
    }
  }

  window.claude = {
    use: function (name) {
      if (name === 'artifact') return Promise.resolve({ publish: publish });
      if (name === 'user') return Promise.resolve({ canEdit: function () { return Promise.resolve(true); } });
      return Promise.reject(fail('not_declared'));
    }
  };
  /* ---------- 로그인: 아이디 · 비밀번호로 접속 키를 잠가 둬요 ----------
     admin-key.json 에는 접속 키가 아이디·비밀번호로 암호화돼 들어 있어요.
     아이디·비밀번호가 맞아야만 풀리고, 풀린 키는 이 탭을 닫으면 사라져요. */
  var KEYFILE = 'admin-key.json', ITER = 600000;
  var te = new TextEncoder(), td = new TextDecoder();
  function b64(u) { var s = ''; u = new Uint8Array(u); for (var i = 0; i < u.length; i++) s += String.fromCharCode(u[i]); return btoa(s); }
  function unb64(s) { var b = atob(s), u = new Uint8Array(b.length); for (var i = 0; i < b.length; i++) u[i] = b.charCodeAt(i); return u; }
  async function derive(id, pw, salt, iter) {
    var base = await crypto.subtle.importKey('raw', te.encode(id.trim().toLowerCase() + '\n' + pw), 'PBKDF2', false, ['deriveKey']);
    return crypto.subtle.deriveKey({ name: 'PBKDF2', hash: 'SHA-256', salt: salt, iterations: iter }, base, { name: 'AES-GCM', length: 256 }, false, ['encrypt', 'decrypt']);
  }
  async function lock(id, pw, token) {
    var salt = crypto.getRandomValues(new Uint8Array(16)), iv = crypto.getRandomValues(new Uint8Array(12));
    var ct = await crypto.subtle.encrypt({ name: 'AES-GCM', iv: iv }, await derive(id, pw, salt, ITER), te.encode(token));
    return JSON.stringify({ v: 1, iter: ITER, salt: b64(salt), iv: b64(iv), ct: b64(ct) });
  }
  async function unlock(box, id, pw) {
    var k = await derive(id, pw, unb64(box.salt), box.iter);
    return td.decode(await crypto.subtle.decrypt({ name: 'AES-GCM', iv: unb64(box.iv) }, k, unb64(box.ct)));
  }
  async function readBox() {
    try { var r = await fetch(KEYFILE + '?t=' + Date.now(), { cache: 'no-store' }); if (!r.ok) return null; var j = await r.json(); return j && j.ct ? j : null; }
    catch (e) { return null; }
  }

  var CSS = '.lg{min-height:100vh;display:grid;place-items:center;padding:24px;background:#0B0B0C;color:#fff;font-family:inherit}' +
    '.lg form{width:100%;max-width:360px;display:grid;gap:14px}.lg h1{font-size:22px;margin:0 0 4px;letter-spacing:-.03em}' +
    '.lg p{margin:0;color:#9A9AA0;font-size:14px;line-height:1.6}.lg label{display:grid;gap:6px;font-size:14px;color:#cfcfd4}' +
    '.lg input{height:48px;padding:0 14px;border:1px solid #3A3A40;background:#141416;color:#fff;font:inherit;font-size:16px;border-radius:0}' +
    '.lg input:focus{outline:2px solid #8E8E95;outline-offset:0}' +
    '.lg button{height:50px;border:0;background:#5B5B61;color:#fff;font:inherit;font-size:16px;font-weight:700;cursor:pointer}' +
    '.lg button:disabled{opacity:.6;cursor:wait}.lg .err{color:#FF8A80;min-height:1.2em}' +
    '.lg .lnk{background:none;height:auto;color:#9A9AA0;font-weight:400;font-size:14px;text-decoration:underline;text-underline-offset:3px;justify-self:center}' +
    '.lg-out{display:block;margin:32px auto 48px;height:40px;padding:0 14px;border:1px solid #ccc;background:#fff;color:#111;font:inherit;font-size:13px;cursor:pointer}';

  function view(html) {
    var app = document.getElementById('app');
    app.className = 'lg'; app.innerHTML = html;
    return app;
  }
  function field(name, label, type, ac) {
    return '<label>' + label + '<input name="' + name + '" type="' + type + '" autocomplete="' + ac + '" required' + (type === 'text' ? ' autocapitalize="none" spellcheck="false"' : '') + '></label>';
  }

  function loginView(box) {
    var app = view('<form novalidate><h1>덴트마스터 관리자</h1><p>아이디와 비밀번호를 넣어 주세요.</p>' +
      field('id', '아이디', 'text', 'username') + field('pw', '비밀번호', 'password', 'current-password') +
      '<div class="err" role="alert"></div><button type="submit">들어가기</button>' +
      '<button class="lnk" type="button" data-reset>아이디 · 비밀번호 새로 정하기</button></form>');
    var f = app.querySelector('form'), err = app.querySelector('.err'), btn = f.querySelector('[type=submit]'), tries = 0;
    f.id.focus();
    app.querySelector('[data-reset]').onclick = function () { setupView(true); };
    f.onsubmit = async function (e) {
      e.preventDefault(); err.textContent = '';
      if (!f.id.value.trim() || !f.pw.value) { err.textContent = '아이디와 비밀번호를 모두 넣어 주세요.'; return; }
      btn.disabled = true; btn.textContent = '확인하는 중…';
      try { var t = await unlock(box, f.id.value, f.pw.value); setToken(t); start(); }
      catch (x) {
        tries++;
        await new Promise(function (r) { setTimeout(r, Math.min(tries, 5) * 1000); });
        err.textContent = '아이디나 비밀번호가 맞지 않아요.'; f.pw.value = ''; f.pw.focus();
        btn.disabled = false; btn.textContent = '들어가기';
      }
    };
  }

  function setupView(again) {
    var app = view('<form novalidate><h1>' + (again ? '아이디 · 비밀번호 새로 정하기' : '처음 한 번만 설정해요') + '</h1>' +
      '<p>앞으로 들어올 때 쓸 아이디와 비밀번호를 정해 주세요. 확인을 위해 Netlify 접속 키(토큰)도 한 번 넣어 주세요.</p>' +
      field('id', '아이디', 'text', 'username') + field('pw', '비밀번호 (10자 이상)', 'password', 'new-password') +
      field('pw2', '비밀번호 한 번 더', 'password', 'new-password') + field('tk', 'Netlify 접속 키 (토큰)', 'password', 'off') +
      '<div class="err" role="alert"></div><button type="submit">저장하고 들어가기</button>' +
      (again ? '<button class="lnk" type="button" data-back>돌아가기</button>' : '') + '</form>');
    var f = app.querySelector('form'), err = app.querySelector('.err'), btn = f.querySelector('[type=submit]');
    f.id.focus();
    var back = app.querySelector('[data-back]'); if (back) back.onclick = function () { init(); };
    f.onsubmit = async function (e) {
      e.preventDefault(); err.textContent = '';
      var id = f.id.value.trim(), pw = f.pw.value, tk = f.tk.value.trim();
      if (id.length < 3) { err.textContent = '아이디는 3자 이상으로 정해 주세요.'; return; }
      if (pw.length < 10) { err.textContent = '비밀번호는 10자 이상으로 정해 주세요.'; return; }
      if (pw !== f.pw2.value) { err.textContent = '두 비밀번호가 서로 달라요.'; return; }
      if (!tk) { err.textContent = 'Netlify 접속 키를 넣어 주세요.'; return; }
      btn.disabled = true; btn.textContent = '저장하는 중… (1분 정도 걸려요)';
      setToken(tk);
      try {
        await api('GET', '/sites/' + SITE);
        await publish(Object.fromEntries([[KEYFILE, await lock(id, pw, tk)]]));
        start();
      } catch (x) {
        try { sessionStorage.removeItem(KEY); } catch (e2) {}
        err.textContent = x.code === 'bad_token' ? '접속 키가 맞지 않아요. Netlify에서 다시 확인해 주세요.'
          : x.code === 'no_site' ? '이 사이트를 그 접속 키로 찾을 수 없어요.' : '저장하지 못했어요. 잠시 뒤 다시 해 주세요.';
        btn.disabled = false; btn.textContent = '저장하고 들어가기';
      }
    };
  }

  function start() {
    var app = document.getElementById('app');
    app.className = 'boot'; app.textContent = '관리자 화면을 여는 중이에요…';
    var out = document.createElement('button');
    out.className = 'lg-out'; out.type = 'button'; out.textContent = '로그아웃';
    out.onclick = function () { try { sessionStorage.removeItem(KEY); } catch (e) {} location.reload(); };
    document.body.appendChild(out);
    var sc = document.createElement('script'); sc.src = 'admin.js'; document.body.appendChild(sc);
  }

  async function init() {
    if (getToken()) return start();
    var box = await readBox();
    if (box) loginView(box); else setupView(false);
  }

  var st = document.createElement('style'); st.textContent = CSS; document.head.appendChild(st);
  window.dmLogout = function () { try { sessionStorage.removeItem(KEY); } catch (e) {} };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
