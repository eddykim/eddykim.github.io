// 단계 G 확인: 위 막대의 라이트·다크 단추와, PWA 오프라인 캐시를 끈 뒤 옛 캐시가 비워지는지.
// 헤드리스 Edge(또는 Chrome)를 CDP 로 몬다. 바깥 꾸러미가 필요 없다(Node 22 이상의 전역 WebSocket·fetch).
//
// 사용(저장소 바깥 아무 곳에서나):
//   JEKYLL_ENV=production bundle exec jekyll b -d C:/tmp/eddykim_site
//   node _code/site/mode-and-pwa/check_mode_pwa.mjs C:/tmp/eddykim_site [그림 저장 폴더]
//
// 하는 일
//   1. 빌드본을 <빌드>_sw_old 로 복사하고, 거기만 단계 G 이전처럼 고친다(app.min.js 에 register=true,
//      swconf.js 를 캐시 켠 판으로). 이것으로 "옛 캐시 서비스 워커가 깔린 재방문자"를 흉내 낸다.
//   2. 옛 판을 띄워 캐시가 생긴 것을 보고, 같은 주소에서 새 빌드로 바꾼 뒤 다시 와서 캐시가 비는지 본다.
//   3. 모드 단추: 기본은 시스템, 누르면 반대로 바뀌고 기억, 사이드바 메뉴와 맞는지, 좁은 화면 배치와 검색 펼침.
//
// 함정: 파이썬 정적 서버는 If-Modified-Since 를 파일 수정 시각으로만 비교한다. 옛 판의 swconf.js 가 새 판보다
// 나중에 쓰이면 304 가 돌아가 서비스 워커가 갱신되지 않는다(GitHub Pages 는 ETag 로 비교하므로 이런 일이 없다).
// 그래서 복사 뒤 새 판 swconf.js 의 시각을 지금으로 맞춘다. 서버는 Pages 처럼 Cache-Control 을 붙인다(pages_server.py).
import { spawn } from 'node:child_process';
import { cpSync, mkdtempSync, readFileSync, rmSync, utimesSync, writeFileSync, existsSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const HERE = dirname(fileURLToPath(import.meta.url));
const BROWSERS = [
  'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',
  'C:/Program Files/Google/Chrome/Application/chrome.exe',
  '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
  '/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge',
];
const EDGE = process.env.BROWSER || BROWSERS.find((p) => existsSync(p));
const [NEW_DIR, SHOT_DIR] = process.argv.slice(2);
if (!NEW_DIR || !EDGE) {
  console.log('사용: node check_mode_pwa.mjs <빌드 폴더> [그림 폴더]   (브라우저는 BROWSER 환경 변수로 지정 가능)');
  process.exit(2);
}
const OLD_DIR = NEW_DIR.replace(/[\\/]+$/, '') + '_sw_old';
const PORT = 4011;
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
let fails = 0;
const ok = (name, cond, extra = '') => {
  console.log(`${cond ? 'ok  ' : 'FAIL'} ${name}${extra ? '  ' + extra : ''}`);
  if (!cond) fails++;
};

// 1. 옛 판 만들기
rmSync(OLD_DIR, { recursive: true, force: true });
cpSync(NEW_DIR, OLD_DIR, { recursive: true });
const idx = join(OLD_DIR, 'index.html');
writeFileSync(idx, readFileSync(idx, 'utf-8').replace('register=false', 'register=true'));
writeFileSync(
  join(OLD_DIR, 'assets/js/data/swconf.js'),
  "const swconf = { cacheName: 'chirpy-old', resources: ['/', '/assets/css/jekyll-theme-chirpy.css'], interceptor: { paths: [], urlPrefixes: [] }, purge: false };\n",
);
const now = new Date(Date.now() + 2000);
utimesSync(join(NEW_DIR, 'assets/js/data/swconf.js'), now, now);
const newConf = readFileSync(join(NEW_DIR, 'assets/js/data/swconf.js'), 'utf-8').trim();
ok('새 빌드의 swconf.js 가 캐시를 비우는 판', newConf === 'const swconf = { purge: true };', newConf);
ok('새 빌드의 첫 화면이 register=false 로 부른다', readFileSync(join(NEW_DIR, 'index.html'), 'utf-8').includes('app.min.js?baseurl=&register=false'));

function serve(dir) {
  return spawn('python', [join(HERE, 'pages_server.py'), String(PORT), dir, '0'], { stdio: 'ignore' });
}

const profile = mkdtempSync(join(tmpdir(), 'edgeprof-'));
const edge = spawn(EDGE, ['--headless=new', '--remote-debugging-port=9333', `--user-data-dir=${profile}`, '--no-first-run', 'about:blank'], { stdio: 'ignore' });
await sleep(2500);

async function newTarget() {
  const r = await fetch('http://127.0.0.1:9333/json/new?about:blank', { method: 'PUT' });
  return r.json();
}
async function closeTarget(id) {
  await fetch(`http://127.0.0.1:9333/json/close/${id}`);
}
function connect(wsUrl) {
  const ws = new WebSocket(wsUrl);
  let id = 0;
  const pend = new Map();
  const listeners = [];
  ws.onmessage = (ev) => {
    const m = JSON.parse(ev.data);
    if (m.id && pend.has(m.id)) {
      const { res, rej } = pend.get(m.id);
      pend.delete(m.id);
      m.error ? rej(new Error(JSON.stringify(m.error))) : res(m.result);
    } else if (m.method) listeners.forEach((f) => f(m));
  };
  const opened = new Promise((r) => (ws.onopen = r));
  const send = async (method, params = {}) => {
    await opened;
    return new Promise((res, rej) => {
      const i = ++id;
      pend.set(i, { res, rej });
      ws.send(JSON.stringify({ id: i, method, params }));
    });
  };
  const evalJs = async (expr) => {
    const r = await send('Runtime.evaluate', { expression: expr, awaitPromise: true, returnByValue: true });
    if (r.exceptionDetails) throw new Error(JSON.stringify(r.exceptionDetails));
    return r.result.value;
  };
  const goto = async (url) => {
    await send('Page.enable');
    const loaded = new Promise((r) => listeners.push((m) => m.method === 'Page.loadEventFired' && r()));
    await send('Page.navigate', { url });
    await loaded;
    await sleep(800);
  };
  const shot = async (name) => {
    if (!SHOT_DIR) return;
    const r = await send('Page.captureScreenshot', { format: 'png' });
    writeFileSync(join(SHOT_DIR, name), Buffer.from(r.data, 'base64'));
  };
  return { send, evalJs, goto, shot, close: () => ws.close() };
}

const BASE = `http://127.0.0.1:${PORT}`;
const state = `(() => {
  const b = document.getElementById('mode-switch');
  const vis = b ? [...b.querySelectorAll('i')].filter(i => getComputedStyle(i).display !== 'none').map(i => i.dataset.showIn) : null;
  const act = [...document.querySelectorAll('#sidebar .dropdown-item.active')].map(e => e.dataset.themeMode);
  return { theme: document.documentElement.dataset.bsTheme, persisted: document.documentElement.hasAttribute('data-theme-persisted'),
    stored: localStorage.getItem('theme'), btn: !!b, btnShown: b ? getComputedStyle(b).display !== 'none' : null, icon: vis, active: act,
    label: b && b.getAttribute('aria-label'), bg: getComputedStyle(document.body).backgroundColor };
})()`;

try {
  // ── 1. 옛 캐시 서비스 워커가 깔린 방문자를 흉내 낸다 ──
  let srv = serve(OLD_DIR);
  await sleep(1200);
  let t = await newTarget();
  let c = connect(t.webSocketDebuggerUrl);
  await c.goto(BASE + '/');
  await sleep(2500);
  const before = await c.evalJs(`(async () => ({ keys: await caches.keys(), ctrl: !!navigator.serviceWorker.controller }))()`);
  await c.goto(BASE + '/');
  await sleep(1000);
  const before2 = await c.evalJs(`(async () => ({ keys: await caches.keys(), ctrl: !!navigator.serviceWorker.controller }))()`);
  ok('옛 SW가 캐시를 만든다', before2.keys.includes('chirpy-old') && before2.ctrl, JSON.stringify(before2));
  c.close();
  await closeTarget(t.id);
  srv.kill();
  await sleep(800);

  // ── 2. 새 빌드로 바꾸고 다시 온다 ──
  srv = serve(NEW_DIR);
  await sleep(1200);
  t = await newTarget();
  c = connect(t.webSocketDebuggerUrl);
  await c.goto(BASE + '/?v=1');
  await sleep(3000);
  const mid = await c.evalJs(`(async () => { const r = await navigator.serviceWorker.getRegistration(); return { keys: await caches.keys(), waiting: !!(r && r.waiting), active: !!(r && r.active) }; })()`);
  ok('새 SW 가 받아져 대기한다(열린 창이 있는 동안 옛 SW 가 계속 맡는다)', mid.waiting && mid.keys.includes('chirpy-old'), JSON.stringify(mid));
  c.close();
  await closeTarget(t.id);
  await sleep(1500);
  // 모든 창이 닫힌 뒤 다시 오면 새 SW가 활성화되어 캐시를 비운다
  t = await newTarget();
  c = connect(t.webSocketDebuggerUrl);
  await c.goto(BASE + '/?v=2');
  await sleep(3000);
  const after = await c.evalJs(`(async () => { const r = await navigator.serviceWorker.getRegistration(); const sw = r && r.active; const conf = await (await fetch('/assets/js/data/swconf.js', {cache:'no-store'})).text(); return { keys: await caches.keys(), waiting: !!(r && r.waiting), conf: conf.trim() }; })()`);
  ok('새 SW가 옛 캐시를 비운다', after.keys.length === 0 && !after.waiting, JSON.stringify(after));

  // ── 3. 모드 단추: 시스템 라이트 ──
  await c.send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-color-scheme', value: 'light' }] });
  await c.send('Emulation.setDeviceMetricsOverride', { width: 1440, height: 900, deviceScaleFactor: 1, mobile: false });
  await c.evalJs(`localStorage.clear()`);
  await c.goto(BASE + '/?v=3');
  let s = await c.evalJs(state);
  ok('기본은 시스템을 따른다(라이트)', s.theme === 'light' && !s.persisted && s.stored === null, JSON.stringify(s));
  ok('라이트에서는 달 아이콘', JSON.stringify(s.icon) === '["light"]');
  ok('한국어 쪽 라벨', s.label === '라이트·다크 모드 전환');
  const pos = await c.evalJs(`(() => { const b = document.getElementById('mode-switch').getBoundingClientRect(); const q = document.getElementById('search').getBoundingClientRect(); const bc = document.getElementById('breadcrumb').getBoundingClientRect(); return { btnRight: b.right, searchLeft: q.left, gap: q.left - b.right, top: b.top, h: b.height, bcRight: bc.right, btnLeft: b.left }; })()`);
  ok('넓은 화면: 단추가 검색 칸 바로 왼쪽', pos.gap >= 0 && pos.gap < 12 && pos.btnLeft > pos.bcRight, JSON.stringify(pos));
  await c.shot('g-desktop-light.png');

  await c.evalJs(`document.getElementById('mode-switch').click()`);
  await sleep(300);
  s = await c.evalJs(state);
  ok('누르면 다크로, 기억한다', s.theme === 'dark' && s.persisted && s.stored === 'dark', JSON.stringify(s));
  ok('다크에서는 해 아이콘', JSON.stringify(s.icon) === '["dark"]');
  ok('사이드바 메뉴 선택 표시가 다크', JSON.stringify(s.active) === '["dark"]');
  await c.shot('g-desktop-dark.png');

  await c.goto(BASE + '/?v=4');
  s = await c.evalJs(state);
  ok('다시 열어도 다크 유지', s.theme === 'dark' && s.stored === 'dark', JSON.stringify(s));

  await c.evalJs(`document.getElementById('mode-switch').click()`);
  await sleep(300);
  s = await c.evalJs(state);
  ok('다시 누르면 라이트', s.theme === 'light' && s.stored === 'light' && JSON.stringify(s.active) === '["light"]', JSON.stringify(s));

  // ── 4. 시스템 다크, 저장 없음 ──
  await c.evalJs(`localStorage.clear()`);
  await c.send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-color-scheme', value: 'dark' }] });
  await c.goto(BASE + '/?v=5');
  s = await c.evalJs(state);
  ok('시스템 다크면 다크, 해 아이콘', s.theme === 'dark' && !s.persisted && JSON.stringify(s.icon) === '["dark"]', JSON.stringify(s));
  // 사이드바 메뉴에서 '시스템'으로 돌아가기
  await c.evalJs(`document.getElementById('mode-switch').click()`);
  await sleep(200);
  await c.evalJs(`document.querySelector('#sidebar .dropdown-item[data-theme-mode="system"]').click()`);
  await sleep(300);
  s = await c.evalJs(state);
  ok('사이드바에서 시스템을 고르면 저장이 지워지고 다크로', s.theme === 'dark' && s.stored === null && !s.persisted && JSON.stringify(s.icon) === '["dark"]', JSON.stringify(s));

  // ── 5. 좁은 화면 ──
  await c.send('Emulation.setDeviceMetricsOverride', { width: 375, height: 800, deviceScaleFactor: 2, mobile: true });
  await c.goto(BASE + '/?v=6');
  const m = await c.evalJs(`(() => { const ids = ['sidebar-trigger','topbar-title','search-trigger','mode-switch']; const r = {}; for (const id of ids) { const b = document.getElementById(id).getBoundingClientRect(); r[id] = [Math.round(b.left), Math.round(b.right), Math.round(b.top)]; } r.docW = document.documentElement.scrollWidth; r.vw = innerWidth; return r; })()`);
  ok('좁은 화면: 넘침 없음, 단추가 맨 오른쪽', m.docW <= m.vw && m['mode-switch'][1] <= m.vw && m['mode-switch'][0] >= m['search-trigger'][1] - 1, JSON.stringify(m));
  await c.shot('g-mobile.png');
  await c.evalJs(`document.getElementById('search-trigger').click()`);
  await sleep(400);
  s = await c.evalJs(state);
  ok('좁은 화면: 검색을 펼치면 단추를 숨긴다', s.btnShown === false, JSON.stringify(s));
  await c.shot('g-mobile-search.png');
  await c.evalJs(`document.getElementById('search-cancel').click()`);
  await sleep(400);
  s = await c.evalJs(state);
  ok('좁은 화면: 취소하면 다시 보인다', s.btnShown === true);

  // ── 6. 영문 쪽과 도구 쪽 ──
  await c.send('Emulation.setDeviceMetricsOverride', { width: 1440, height: 900, deviceScaleFactor: 1, mobile: false });
  await c.goto(BASE + '/en/');
  s = await c.evalJs(state);
  ok('영문 쪽 라벨', s.label === 'Switch between light and dark mode', s.label);
  await c.goto(BASE + '/tools/thickness-fit/');
  s = await c.evalJs(state);
  ok('도구 쪽에도 단추', s.btn && s.btnShown);
  const errs = await c.evalJs(`(async () => { const r = await fetch('/tools/thickness-fit/'); return r.status; })()`);
  ok('도구 쪽 200', errs === 200);
  c.close();
  srv.kill();
} catch (e) {
  console.log('ERROR', e);
  fails++;
} finally {
  edge.kill();
  rmSync(OLD_DIR, { recursive: true, force: true });
}
console.log(fails ? `${fails} 실패` : '전부 통과');
process.exit(fails ? 1 : 0);
