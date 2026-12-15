#!/usr/bin/env node
/* 홈페이지 페이지 다시 만들기 + 사이트맵 날짜 맞추기
   - data/site.json(관리자에서 고치는 내용) + data/auto.json(네이버 블로그 새 수리 글)으로 gen.js 틀을 돌려
     index.html · cases.html · business.html · stores/*.html 을 만들어요. 내용이 바뀐 페이지만 새로 써요.
   - sitemap.xml 에 페이지마다 마지막으로 고친 날짜(lastmod)를 적어요. 구글 · 네이버가 바뀐 페이지를 더 빨리 다시 가져가요.
     이번에 바뀐 페이지는 오늘(한국 날짜), 나머지는 그 페이지 파일을 마지막으로 고친 커밋 날짜예요(관리자 저장도 포함).
   GitHub 가 매일 저녁 6시 블로그 반영 때 자동으로 돌려요(.github/workflows/naver-sync.yml).
   손으로 돌릴 때: node scripts/build.js */
'use strict';
const fs = require('fs');
const path = require('path');
const { execFileSync } = require('child_process');

const ROOT = path.join(__dirname, '..');
const G = require(path.join(ROOT, 'gen.js'));
const file = (p) => path.join(ROOT, p);
const readText = (p) => (fs.existsSync(file(p)) ? fs.readFileSync(file(p), 'utf8') : null);

const data = JSON.parse(readText('data/site.json'));
let auto = null;
try { auto = JSON.parse(readText('data/auto.json')); } catch (e) { console.log('data/auto.json 을 못 읽어서 블로그 자동 사례 없이 만들어요'); }

const chk = G.check(data);
chk.errors.forEach((t) => console.log('확인 필요: ' + t));

/* 1) 페이지 만들기 */
const pages = G.build(data, auto);
const changed = [];
Object.keys(pages).forEach((p) => {
  if (readText(p) === pages[p]) return;
  fs.mkdirSync(path.dirname(file(p)), { recursive: true });
  fs.writeFileSync(file(p), pages[p]);
  changed.push(p);
});

/* 2) 사이트맵 */
const kstDate = (d) => new Date(d.getTime() + 9 * 3600e3).toISOString().slice(0, 10);
const today = kstDate(new Date());
const origin = String(data.site.origin).replace(/\/+$/, '');
const urlOf = (p) => (p === 'index.html' ? origin + '/' : p === 'guides/index.html' ? origin + '/guides' : origin + '/' + p.replace(/\.html$/, ''));
const git = (args) => execFileSync('git', args, { cwd: ROOT, encoding: 'utf8', stdio: ['ignore', 'pipe', 'ignore'] }).trim();
let history = false;  /* 얕게 받은 저장소(커밋 1개)면 날짜가 다 같게 나와서 커밋 날짜를 안 써요 */
try { history = git(['rev-parse', '--is-shallow-repository']) === 'false'; } catch (e) { history = false; }
const lastCommitDate = (p) => {
  if (!history) return '';
  try { const t = git(['log', '-1', '--format=%cI', '--', p]); return t ? kstDate(new Date(t)) : ''; } catch (e) { return ''; }
};
const before = {};
String(readText('sitemap.xml') || '').replace(/<loc>([^<]+)<\/loc>\s*(?:<lastmod>([^<]+)<\/lastmod>)?/g, (m, loc, lm) => { before[loc] = lm || ''; return m; });

const order = ['index.html'].concat((data.stores || []).map((s) => 'stores/' + s.id + '.html'), ['cases.html', 'business.html'])
  .filter((p) => p in pages);
Object.keys(pages).forEach((p) => { if (order.indexOf(p) < 0) order.push(p); });
const sitemap = '<?xml version="1.0" encoding="UTF-8"?>\n' +
  '<!-- 구글 · 네이버에 홈페이지 페이지 목록과 마지막으로 고친 날짜를 알려 주는 파일이에요. scripts/build.js 가 페이지를 만들 때 자동으로 채워요(손으로 안 고쳐도 돼요). -->\n' +
  '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
  order.map((p) => {
    const lm = changed.indexOf(p) >= 0 ? today : (lastCommitDate(p) || before[urlOf(p)] || today);
    return '  <url><loc>' + urlOf(p) + '</loc><lastmod>' + lm + '</lastmod></url>';
  }).join('\n') + '\n</urlset>\n';
const sitemapChanged = readText('sitemap.xml') !== sitemap;
if (sitemapChanged) fs.writeFileSync(file('sitemap.xml'), sitemap);

/* 3) AI 검색용 요약(llms.txt) */
const llmsText = G.llms(data);
const llmsChanged = readText('llms.txt') !== llmsText;
if (llmsChanged) fs.writeFileSync(file('llms.txt'), llmsText);

const autoCount = auto && Array.isArray(auto.items) ? auto.items.length : 0;
console.log('블로그 자동 글 ' + autoCount + '개 반영 · 바뀐 페이지: ' + (changed.length ? changed.join(', ') : '없음') + ' · 사이트맵: ' + (sitemapChanged ? '고침' : '그대로') + ' · llms.txt: ' + (llmsChanged ? '고침' : '그대로'));
