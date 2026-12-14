/*
 * 두께 피팅 화면(thickness-fit-ui.js)을 최소 DOM 대역 위에서 실제로 돌려 본다.
 *
 * 브라우저 없이 돌리는 점검이라 모양은 보지 못한다. 보는 것은 이것뿐이다.
 *   · 쿼리 없이 열면 예제를 불러와 피팅까지 끝나는가, 결과 표에 1490.12 nm 가 나오는가
 *   · 그래프 셋(데이터와 피팅, 잔차, SSR 지형)에 점과 선이 실제로 들어갔는가
 *   · 링크에 설정이 담기고 데이터는 빠지는가, 되읽으면 같은 설정이 되는가
 *   · 데이터를 붙여 넣으면 예제 표시가 꺼지고 열 짐작이 바뀌는가 (Ψ·Δ, 계산기 CSV)
 *   · 맞출 값이 없을 때 오류 문구가 나오는가
 *   · 영문 화면
 *
 * 실행: node test_ui.mjs
 */
import { readFileSync } from 'node:fs';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { dirname, resolve } from 'node:path';

/* ── 최소 DOM 대역 ─────────────────────────────────────────────────────── */

class Node {
  constructor(tag, ns = null) {
    this.tagName = tag;
    this.ns = ns;
    this.attrs = {};
    this.children = [];
    this.listeners = {};
    this.className = '';
    this._text = '';
    this.dataset = {};
    this.value = '';
  }

  get textContent() {
    if (this._text) return this._text;
    return this.children.map((c) => c.textContent).join('');
  }

  set textContent(v) { this._text = String(v); this.children = []; }

  setAttribute(k, v) { this.attrs[k] = String(v); }

  removeAttribute(k) { delete this.attrs[k]; }

  getAttribute(k) { return this.attrs[k]; }

  appendChild(c) { this.children.push(c); return c; }

  // 브라우저처럼 노드가 아닌 인자(null 포함)는 글자로 바꿔 넣는다. 화면 코드가 null 을 흘리면 "null" 이 보인다.
  append(...kids) { kids.forEach((k) => this.children.push(asNode(k))); }

  replaceChildren(...kids) { this._text = ''; this.children = kids.map(asNode); }

  addEventListener(ev, fn) { (this.listeners[ev] ||= []).push(fn); }

  remove() {}

  click() { (this.listeners.click || []).forEach((f) => f({ target: this })); }

  fire(ev, target) {
    return Promise.all((this.listeners[ev] || []).map((f) => f({ target: { textContent: '', ...target } })));
  }

  find(pred, acc = []) {
    if (pred(this)) acc.push(this);
    this.children.forEach((c) => c.find && c.find(pred, acc));
    return acc;
  }
}

const asNode = (k) => (k && typeof k === 'object' ? k : new TextNode(String(k)));

class TextNode {
  constructor(t) { this._t = String(t); }

  get textContent() { return this._t; }

  find() { return []; }
}

globalThis.document = {
  createElement: (tag) => new Node(tag),
  createElementNS: (ns, tag) => new Node(tag, ns),
  createTextNode: (t) => new TextNode(t),
  getElementById: () => null,
  readyState: 'complete',
  addEventListener: () => {},
  body: new Node('body'),
};

let currentSearch = '';
globalThis.window = {
  location: {
    get search() { return currentSearch; },
    pathname: '/tools/thickness-fit/',
    origin: 'https://edkim.dev',
  },
  history: {
    replaceState: (_a, _b, url) => {
      const q = String(url).split('?')[1];
      currentSearch = q ? `?${q}` : '';
    },
  },
  prompt: () => null,
};
Object.defineProperty(globalThis, 'navigator', {
  value: { clipboard: { writeText: async () => {} } },
  configurable: true,
});
globalThis.Blob = class { constructor(parts) { this.parts = parts; } };
globalThis.URL.createObjectURL = () => 'blob:stub';

const here = dirname(fileURLToPath(import.meta.url));
const repo = resolve(here, '../../..');
let fetched = [];
globalThis.fetch = async (url) => {
  fetched.push(url);
  const body = readFileSync(resolve(repo, `.${url}`), 'utf8');
  return { ok: true, status: 200, text: async () => body };
};

/* ── 점검 ──────────────────────────────────────────────────────────────── */

const { mount } = await import(pathToFileURL(resolve(repo, 'assets/js/tools/thickness-fit-ui.js')).href);
const tf = await import(pathToFileURL(resolve(repo, 'assets/js/tools/thin-film.js')).href);

const fails = [];
const check = (name, ok, extra = '') => {
  console.log(`  ${ok ? '통과' : '실패'}  ${name}${extra ? `  ${extra}` : ''}`);
  if (!ok) fails.push(name);
};
const cls = (n) => n.className || (n.attrs && n.attrs.class) || '';

async function mountFresh(search = '', lang = 'ko') {
  currentSearch = search;
  fetched = [];
  const root = new Node('div');
  root.dataset.lang = lang;
  const api = mount(root);
  await api.ready;
  return { root, api };
}

const paramRow = (root, startsWith) => {
  const rows = root.find((n) => n.tagName === 'tr');
  const hit = rows.find((tr) => tr.children[0] && tr.children[0].textContent.startsWith(startsWith));
  return hit ? hit.children.map((c) => c.textContent) : null;
};

console.log('한국어 화면, 쿼리 없이');
let { root, api } = await mountFresh('');
check('예제를 불러왔다', fetched.length === 1 && fetched[0].endsWith('sio2-1490-synthetic.csv'), fetched.join(','));
const row = paramRow(root, '박막 1 두께');
check('결과 표에 두께가 나왔다', !!row, JSON.stringify(row));
check('두께가 글의 답 1490.12 nm 다', row && parseFloat(row[1]).toFixed(2) === '1490.12', row && row[1]);
check('σ가 0.0786 nm 다', row && Math.abs(parseFloat(row[2]) - 0.0786) < 0.00051, row && row[2]);

const svgs = root.find((n) => n.tagName === 'svg');
check('그래프 셋', svgs.length === 3, `svg ${svgs.length}개`);
const dots = root.find((n) => n.tagName === 'circle');
check('데이터·잔차 점이 300개씩', dots.length === 600, `circle ${dots.length}개`);
const lines = root.find((n) => n.tagName === 'path');
check('피팅 곡선과 지형 선', lines.length === 2 && lines.every((p) => /^M[\d.]+,[\d.]+L/.test(p.attrs.d || '')), `path ${lines.length}개`);
check('모호성 알림이 없다', root.find((n) => cls(n).includes('tkf-warn')).length === 0);

check('링크에 예제와 구조가 담겼다', /example=sio2-1490/.test(currentSearch) && /stack=/.test(currentSearch), currentSearch.slice(0, 90));
check('링크에 데이터가 없다', !/450|0\.179/.test(decodeURIComponent(currentSearch.replace(/stack=[^&]*/, ''))));

check('화면에 글자 "null" 이 없다', !root.textContent.includes('null'));

console.log('\n링크 왕복');
const saved = currentSearch;
({ root } = await mountFresh(saved));
const row2 = paramRow(root, '박막 1 두께');
check('되읽으면 같은 두께', row2 && row && row2[1] === row[1], `${row2 && row2[1]} vs ${row && row[1]}`);

console.log('\n데이터 붙여넣기: 계산기 CSV, Ψ·Δ');
({ root, api } = await mountFresh(''));
const textarea = root.find((n) => n.tagName === 'textarea')[0];
// 예제의 구조(공기 / SiO2 n=1.46 / n=3.9, k=0.02)와 같은 시편으로 계산기 CSV 를 만든다.
const rows = tf.sweep({
  axis: 'wavelength', from: 400, to: 900, points: 101,
  materials: [tf.MATERIALS.air, tf.MATERIALS['sio2-flat'], { kind: 'const', n: 3.9, k: 0.02 }],
  thickness: [250], wlNm: 633, aoiDeg: 70,
});
const csv = tf.toCsv(rows, 'wavelength');
textarea.value = csv;
await textarea.fire('input', { value: csv });
check('붙여 넣으면 예제 표시가 꺼진다', !/example=/.test(currentSearch), currentSearch.slice(0, 60));
const modeSel = root.find((n) => n.tagName === 'select' && n.children.some((o) => o.attrs && o.attrs.value === 'PD'))[0];
await modeSel.fire('change', { value: 'PD' });
const aoiInput = root.find((n) => n.tagName === 'input' && n.attrs.max === '89.9')[0];
await aoiInput.fire('input', { value: '70' });
const selected = (sel) => sel.children.find((o) => o.attrs.selected)?.textContent;
const colSels = root.find((n) => n.tagName === 'select' && n.children.some((o) => o.textContent === 'psi_deg'));
check('열 짐작이 Ψ·Δ 로 바뀐다', colSels.length === 3 && selected(colSels[1]) === 'psi_deg' && selected(colSels[2]) === 'delta_deg',
  colSels.map(selected).join(', '));
const status = root.find((n) => cls(n).includes('tkf-status'))[0];
check('읽은 점 수', status && status.textContent.startsWith('101점'), status && status.textContent);
const r = await api.runFit();
check('Ψ·Δ 로 250 nm 를 되찾는다', r && Math.abs(r.params[0].value - 250) < 1e-5, r && r.params[0].value.toFixed(6));
check('Ψ·Δ 그래프 넷(Ψ, Δ, 잔차, 지형)', root.find((n) => n.tagName === 'svg').length === 4);

console.log('\n맞출 값이 없을 때');
const box = root.find((n) => n.tagName === 'input' && n.attrs.type === 'checkbox' && n.attrs.checked !== undefined);
for (const b of box) await b.fire('change', { checked: false });
await api.runFit();
check('맞춤 체크 상자를 다 껐다', box.length === 1 && api.getState().layers[1].fit.length === 0, `상자 ${box.length}개`);
check('오류 문구', root.find((n) => cls(n) === 'tfc-err' && n.textContent.includes('맞출 값이 없다')).length === 1);

console.log('\n영문 화면');
({ root } = await mountFresh('', 'en'));
const rowEn = paramRow(root, 'Film 1 thickness');
check('영문 결과 표', rowEn && parseFloat(rowEn[1]).toFixed(2) === '1490.12', JSON.stringify(rowEn));
check('영문 문구', root.find((n) => n.textContent === 'Substrate').length > 0);

console.log(fails.length ? `\n실패 ${fails.length}개: ${fails.join(' / ')}` : '\n전부 통과.');
process.exit(fails.length ? 1 : 0);
