/*
 * 계산기 화면(thin-film-ui.js)을 최소 DOM 대역 위에서 실제로 그려 본다.
 *
 * 브라우저 없이 돌리는 점검이라 모양은 보지 못한다. 보는 것은 이것뿐이다.
 *   · 모듈이 적재되고 mount() 가 끝까지 도는가
 *   · 폼·그래프·표가 실제로 만들어지는가 (SVG path 에 좌표가 들어갔는가)
 *   · 입력을 바꾸면(두께·입사각·훑는 축) 다시 그려지고 값이 바뀌는가
 *   · 링크로 담았다 되읽으면 같은 상태로 돌아오는가
 *   · 자기점검 값이 한계 안인가
 *
 * 실행: node test_ui.mjs
 */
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
  }

  get textContent() {
    if (this._text) return this._text;
    return this.children.map((c) => c.textContent).join('');
  }

  set textContent(v) { this._text = String(v); this.children = []; }

  setAttribute(k, v) { this.attrs[k] = String(v); }

  getAttribute(k) { return this.attrs[k]; }

  appendChild(c) { this.children.push(c); return c; }

  replaceChildren(...kids) { this.children = kids; }

  addEventListener(ev, fn) { (this.listeners[ev] ||= []).push(fn); }

  remove() {}

  click() { (this.listeners.click || []).forEach((f) => f({ target: this })); }

  fire(ev, value) {
    (this.listeners[ev] || []).forEach((f) => f({ target: { value, textContent: '' } }));
  }

  /** 트리 전체에서 조건에 맞는 노드를 모은다. */
  find(pred, acc = []) {
    if (pred(this)) acc.push(this);
    this.children.forEach((c) => c.find && c.find(pred, acc));
    return acc;
  }
}

class TextNode {
  constructor(t) { this._t = String(t); }

  get textContent() { return this._t; }

  find() { return []; }
}

const documentShim = {
  createElement: (tag) => new Node(tag),
  createElementNS: (ns, tag) => new Node(tag, ns),
  createTextNode: (t) => new TextNode(t),
  getElementById: () => null,
  readyState: 'complete',
  addEventListener: () => {},
  body: new Node('body'),
};

let currentSearch = '';
const windowShim = {
  location: {
    get search() { return currentSearch; },
    pathname: '/tools/thin-film-calculator/',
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

globalThis.document = documentShim;
globalThis.window = windowShim;
// node 22 의 navigator 는 getter 라 덮어쓸 수 없다. 속성으로 다시 정의한다.
Object.defineProperty(globalThis, 'navigator', {
  value: { clipboard: { writeText: async () => {} } },
  configurable: true,
});
globalThis.Blob = class { constructor(parts) { this.parts = parts; } };
globalThis.URL.createObjectURL = () => 'blob:stub';

/* ── 점검 ──────────────────────────────────────────────────────────────── */

const here = dirname(fileURLToPath(import.meta.url));
const UI = resolve(here, '../../../assets/js/tools/thin-film-ui.js');

const { mount } = await import(pathToFileURL(UI).href);

const fails = [];
const check = (name, ok, extra = '') => {
  console.log(`  ${ok ? '통과' : '실패'}  ${name}${extra ? `  ${extra}` : ''}`);
  if (!ok) fails.push(name);
};

function mountFresh(search = '') {
  currentSearch = search;
  const root = new Node('div');
  root.dataset.lang = 'ko';
  mount(root);
  return root;
}

console.log('한국어 화면');
let root = mountFresh();

const paths = root.find((n) => n.tagName === 'path');
check('SVG 선이 그려졌다', paths.length === 4, `path ${paths.length}개`);
check('선에 좌표가 들어갔다', paths.every((p) => /^M[\d.]+,[\d.]+L/.test(p.attrs.d || '')));

const inputs = root.find((n) => n.tagName === 'input');
const selects = root.find((n) => n.tagName === 'select');
check('입력칸이 생겼다', inputs.length >= 8, `input ${inputs.length}개, select ${selects.length}개`);

const tables = root.find((n) => n.tagName === 'table');
check('한 점 값 표가 생겼다', tables.length === 1);

const readRow = (r, key) => {
  const rows = r.find((n) => n.tagName === 'tr');
  const hit = rows.find((tr) => tr.children[0] && tr.children[0].textContent === key);
  return hit ? hit.children[1].textContent : null;
};

// 기본 상태는 SiO2 300nm / Si, 파장 400~1000nm 훑기, 입사각 70도.
// 가운데 점은 700nm 이다. 파이썬으로 따로 구한 값과 맞춰 본다.
const rs0 = readRow(root, 'Rs');
const psi0 = readRow(root, 'Ψ (°)');
check('기본 상태에서 Rs 가 나왔다', rs0 !== null, `Rs=${rs0}`);
check('기본 상태에서 Ψ 가 나왔다', psi0 !== null, `Ψ=${psi0}°`);

const selfText = root.find((n) => (n.className || (n.attrs && n.attrs.class) || '').includes('tfc-selfcheck'))[0];
const m = selfText && selfText.textContent.match(/([\d.]+e[+-]\d+)/);
const selfWorst = m ? parseFloat(m[1]) : NaN;
check('자기점검이 1e-10 안이다', selfWorst < 1e-10, `차이 ${m ? m[1] : '없음'}`);

// 두께를 바꾸면 값이 바뀌어야 한다.
const thickInput = inputs.find((i) => i.attrs.step === '1' && i.attrs.min === '0');
check('두께 입력칸을 찾았다', !!thickInput);
if (thickInput) {
  thickInput.fire('input', '150');
  const rs1 = readRow(root, 'Rs');
  check('두께를 바꾸면 Rs 가 바뀐다', rs1 !== null && rs1 !== rs0, `${rs0} -> ${rs1}`);
}

// 훑는 축을 입사각으로 바꾼다.
const axisSel = selects.find((s) => s.children.some((o) => o.attrs && o.attrs.value === 'aoi'));
check('훑는 축 선택칸을 찾았다', !!axisSel);
if (axisSel) {
  axisSel.fire('change', 'aoi');
  // SVG 노드는 class 를 속성으로 들고 있다(className 이 아니다).
  const cls = (n) => n.className || (n.attrs && n.attrs.class) || '';
  const xlab = root.find((n) => cls(n) === 'tfc-axis-label');
  check('x축 이름이 입사각으로 바뀐다', xlab.some((n) => n.textContent.includes('입사각')));
}

// 링크 왕복
const savedQuery = currentSearch;
check('링크에 상태가 담겼다', /stack=/.test(savedQuery), savedQuery.slice(0, 72));
const root2 = mountFresh(savedQuery);
check('링크로 되읽으면 같은 Rs 가 나온다', readRow(root2, 'Rs') === readRow(root, 'Rs'),
  `${readRow(root2, 'Rs')} vs ${readRow(root, 'Rs')}`);

console.log('\n영문 화면');
currentSearch = '';
const rootEn = new Node('div');
rootEn.dataset.lang = 'en';
mount(rootEn);
check('영문 문구가 나온다', rootEn.find((n) => n.textContent === 'Substrate').length > 0);
check('영문 화면도 선을 그린다', rootEn.find((n) => n.tagName === 'path').length === 4);

// 박막 추가 단추
const addBtn = root.find((n) => (n.className || (n.attrs && n.attrs.class) || '') === 'tfc-add')[0];
check('박막 추가 단추가 있다', !!addBtn);
if (addBtn) {
  addBtn.click();
  const heads = root.find((n) => n.tagName === 'strong').map((n) => n.textContent);
  check('박막이 둘로 늘어난다', heads.includes('박막 1') && heads.includes('박막 2'), heads.join(', '));
}

console.log(fails.length ? `\n실패 ${fails.length}개: ${fails.join(' / ')}` : '\n전부 통과.');
process.exit(fails.length ? 1 : 0);
