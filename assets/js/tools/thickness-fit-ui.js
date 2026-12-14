/*!
 * 박막 두께 피팅 — 화면
 *
 * 계산은 thickness-fit.js(피팅)와 thin-film.js(순방향)가 한다. 이 파일은 데이터 입력·구조 편집·
 * 그래프·CSV·링크만 맡는다. 외부 라이브러리를 쓰지 않는다. 그래프는 인라인 SVG 로 직접 그린다.
 * 데이터는 브라우저 안에서만 읽는다. 어디로도 보내지 않고, 링크에도 넣지 않는다.
 *
 * 쓰는 법: 페이지에 <div id="tkf" data-lang="ko"></div> 를 두면 스스로 붙는다.
 * mount() 는 { ready } 를 돌려준다. 예제를 불러와 첫 피팅을 마치면 ready 가 풀린다(시험용).
 */
import * as tf from './thin-film.js';
import * as fit from './thickness-fit.js';

/* ── 문구 ──────────────────────────────────────────────────────────────── */

const T = {
  ko: {
    dataTitle: '데이터',
    mode: '측정량',
    modes: { R: '반사율 R', PD: '타원계측량 Ψ, Δ' },
    pol: '편광',
    pols: { u: '무편광 (Rs, Rp 평균)', s: 's 편광', p: 'p 편광' },
    axis: '가로축',
    axes: { wavelength: '파장 (nm)', aoi: '입사각 (°)' },
    wavelength: '파장 (nm)',
    aoi: '입사각 (°)',
    paste: '데이터 붙여넣기',
    pasteHint: '한 줄에 한 점. 쉼표·탭·공백으로 나눈다. 머리줄과 # 줄은 건너뛴다.',
    file: '파일 열기',
    fileHint: '파일은 이 브라우저 안에서만 읽는다. 서버로 보내지 않는다.',
    example: '예제 불러오기 (Si 위 SiO2, 최적화 시리즈의 합성 데이터)',
    colX: '가로축 열',
    colY1: { R: 'R 열', PD: 'Ψ 열' },
    colY2: 'Δ 열',
    colN: (i) => `${i + 1}열`,
    parsed: (n, s) => `${n}점을 읽었다${s ? `, 숫자가 아닌 줄 ${s}개는 건너뛰었다` : ''}.`,
    noData: '아직 데이터가 없다.',
    stack: '구조',
    ambient: '주위 매질',
    film: '박막',
    substrate: '기판',
    material: '재료',
    thickness: '두께 (nm)',
    nk: 'n, k',
    cauchyCoef: 'Cauchy 계수 A, B, C',
    fitThis: '맞춤',
    fitWhich: '맞출 값',
    addLayer: '박막 추가',
    removeLayer: '이 층 지우기',
    scanTitle: '두께를 훑을 범위',
    scanHint: '첫 번째로 맞추는 두께를 이 범위에서 격자로 훑어 출발점을 고른다. 해도 이 범위 안에서만 찾는다.',
    from: '시작 (nm)',
    to: '끝 (nm)',
    run: '피팅',
    running: '계산 중…',
    results: '결과',
    param: (q, t) => `${t.film} ${q.layer} ${t.fieldName[q.field]}`,
    fieldName: { d: '두께 (nm)', n: 'n', k: 'k', A: 'Cauchy A', B: 'Cauchy B (μm²)' },
    value: '값',
    sigma: '표준불확도 σ',
    ssr: '잔차제곱합 SSR',
    npts: '잔차 수 N, 자유도',
    sResid: '잔차의 표준편차 s',
    rmsR: 'R 잔차 RMS',
    rmsPsi: 'Ψ 잔차 RMS (°)',
    rmsDelta: 'Δ 잔차 RMS (°)',
    iters: 'LM 반복 / 출발점',
    corr: '상관 행렬',
    chartFit: '데이터와 피팅',
    chartResid: '잔차 (모형 − 데이터)',
    chartLand: '두께에 따른 SSR 지형',
    landHint: (name) => `${name} 말고 다른 값은 초기값에 고정하고 그린 것이다. 세로축은 로그 눈금이다.`,
    legendData: '데이터',
    legendFit: '피팅',
    legendBest: '찾은 해',
    legendRunner: '다음으로 좋은 해',
    warnAmbig: (a, b, r) => `두께 ${a} nm와 ${b} nm가 데이터를 거의 똑같이 설명한다(SSR 비 ${r}). 이 데이터만으로는 둘을 가르지 못한다. 파장 범위나 입사각을 늘리거나, 다른 방법으로 대략의 두께를 알아 훑을 범위를 좁힌다.`,
    warnBound: '해가 훑은 범위의 끝에 붙었다. 범위 밖에 더 나은 해가 있을 수 있으니 범위를 넓혀 다시 본다.',
    warnSingular: '맞추는 값들이 데이터에서 서로 구별되지 않아 σ를 낼 수 없다. 맞출 값을 줄인다.',
    warnIter: '반복 한도에 닿아 멈췄다. 값이 아직 움직이는 중일 수 있다.',
    sigmaNote: 'σ는 잔차가 서로 독립인 노이즈뿐이라고 보고 잔차의 흩어짐에서 낸 값이다. 모형이 틀려서 남은 잔차가 있으면 σ는 실제 불확도보다 작게 나온다.',
    errNoData: '데이터가 없다. 붙여 넣거나 파일을 열거나 예제를 불러온다.',
    errNoParam: '맞출 값이 없다. 박막에서 맞출 값을 하나 이상 고른다.',
    errFew: '맞출 값의 개수보다 데이터 점이 많아야 한다.',
    errFetch: '예제를 불러오지 못했다.',
    downloadCsv: '데이터·피팅·잔차 CSV',
    copyLink: '이 설정 링크 복사 (데이터는 빠진다)',
    copied: '복사했다',
  },
  en: {
    dataTitle: 'Data',
    mode: 'Quantity',
    modes: { R: 'Reflectance R', PD: 'Ellipsometric Ψ, Δ' },
    pol: 'Polarization',
    pols: { u: 'Unpolarized (mean of Rs, Rp)', s: 's', p: 'p' },
    axis: 'Horizontal axis',
    axes: { wavelength: 'Wavelength (nm)', aoi: 'Angle of incidence (°)' },
    wavelength: 'Wavelength (nm)',
    aoi: 'Angle of incidence (°)',
    paste: 'Paste data',
    pasteHint: 'One point per line, separated by commas, tabs or spaces. Header lines and # lines are skipped.',
    file: 'Open file',
    fileHint: 'The file is read inside this browser only. Nothing is uploaded.',
    example: 'Load example (SiO2 on Si, the synthetic data of the optimization series)',
    colX: 'Horizontal-axis column',
    colY1: { R: 'R column', PD: 'Ψ column' },
    colY2: 'Δ column',
    colN: (i) => `column ${i + 1}`,
    parsed: (n, s) => `Read ${n} points${s ? `; skipped ${s} non-numeric lines` : ''}.`,
    noData: 'No data yet.',
    stack: 'Stack',
    ambient: 'Ambient',
    film: 'Film',
    substrate: 'Substrate',
    material: 'Material',
    thickness: 'Thickness (nm)',
    nk: 'n, k',
    cauchyCoef: 'Cauchy coefficients A, B, C',
    fitThis: 'fit',
    fitWhich: 'Fit',
    addLayer: 'Add film',
    removeLayer: 'Remove this layer',
    scanTitle: 'Thickness search range',
    scanHint: 'The first fitted thickness is scanned on a grid over this range to choose starting points. The solution is also kept inside it.',
    from: 'From (nm)',
    to: 'To (nm)',
    run: 'Fit',
    running: 'Fitting…',
    results: 'Results',
    param: (q, t) => `${t.film} ${q.layer} ${t.fieldName[q.field]}`,
    fieldName: { d: 'thickness (nm)', n: 'n', k: 'k', A: 'Cauchy A', B: 'Cauchy B (μm²)' },
    value: 'Value',
    sigma: 'Standard uncertainty σ',
    ssr: 'Sum of squared residuals, SSR',
    npts: 'Residuals N, degrees of freedom',
    sResid: 'Residual standard deviation s',
    rmsR: 'R residual RMS',
    rmsPsi: 'Ψ residual RMS (°)',
    rmsDelta: 'Δ residual RMS (°)',
    iters: 'LM iterations / starting points',
    corr: 'Correlation matrix',
    chartFit: 'Data and fit',
    chartResid: 'Residuals (model − data)',
    chartLand: 'SSR landscape against thickness',
    landHint: (name) => `Drawn with everything except ${name} held at its initial value. Logarithmic vertical axis.`,
    legendData: 'data',
    legendFit: 'fit',
    legendBest: 'solution',
    legendRunner: 'next best',
    warnAmbig: (a, b, r) => `Thicknesses of ${a} nm and ${b} nm explain the data almost equally well (SSR ratio ${r}). These data alone cannot tell them apart. Widen the wavelength range, add angles, or narrow the search range using a rough thickness known by other means.`,
    warnBound: 'The solution sits at the edge of the search range. A better one may lie outside it; widen the range and fit again.',
    warnSingular: 'The fitted quantities cannot be told apart by these data, so σ cannot be computed. Fit fewer quantities.',
    warnIter: 'Stopped at the iteration limit. The values may still have been moving.',
    sigmaNote: 'σ is estimated from the scatter of the residuals, assuming they are independent noise only. If part of the residual comes from a wrong model, σ understates the real uncertainty.',
    errNoData: 'No data. Paste some, open a file, or load the example.',
    errNoParam: 'Nothing to fit. Tick at least one quantity on a film.',
    errFew: 'There must be more data points than fitted quantities.',
    errFetch: 'Could not load the example.',
    downloadCsv: 'CSV of data, fit and residuals',
    copyLink: 'Copy link to this setup (data not included)',
    copied: 'Copied',
  },
};

/* ── 예제 ──────────────────────────────────────────────────────────────── */

export const EXAMPLES = {
  'sio2-1490': {
    url: '/assets/files/tools/thickness-fit/sio2-1490-synthetic.csv',
    state: () => ({
      mode: 'R',
      pol: 'u',
      axis: 'wavelength',
      wl: 633,
      aoi: 0,
      scan: [0, 3000],
      layers: [
        { key: 'air' },
        { key: 'sio2-flat', n: 1.46, k: 0, d: 1540, fit: ['d'] },
        { key: 'const', n: 3.9, k: 0.02 },
      ],
    }),
  },
};

/* ── DOM 도우미 ────────────────────────────────────────────────────────── */

function el(tag, attrs = {}, kids = []) {
  const n = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (k === 'class') n.className = v;
    else if (k === 'text') n.textContent = v;
    else if (k.startsWith('on')) n.addEventListener(k.slice(2), v);
    else if (v !== null && v !== undefined && v !== false) n.setAttribute(k, v === true ? '' : v);
  }
  for (const kid of [].concat(kids)) {
    if (kid) n.appendChild(typeof kid === 'string' ? document.createTextNode(kid) : kid);
  }
  return n;
}

const svgEl = (tag, attrs = {}) => {
  const n = document.createElementNS('http://www.w3.org/2000/svg', tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (v !== null && v !== undefined) n.setAttribute(k, v);
  }
  return n;
};

const num = (v, d) => {
  const x = parseFloat(v);
  return Number.isFinite(x) ? x : d;
};

const fmt = (v, p = 6) => (Number.isFinite(v) ? Number(v.toPrecision(p)).toString() : '—');

/* ── 기본 상태와 링크 ──────────────────────────────────────────────────── */

const DEFAULT = () => ({ ...EXAMPLES['sio2-1490'].state(), example: 'sio2-1490', cols: null });

function encodeState(s) {
  const p = new URLSearchParams();
  if (s.example) p.set('example', s.example);
  p.set('mode', s.mode);
  if (s.mode === 'R') p.set('pol', s.pol);
  p.set('axis', s.axis);
  p.set('wl', s.wl);
  p.set('aoi', s.aoi);
  p.set('from', s.scan[0]);
  p.set('to', s.scan[1]);
  p.set('stack', s.layers.map((l) => {
    const bits = [l.key];
    if (l.d !== undefined) bits.push(`d${l.d}`);
    for (const f of ['n', 'k', 'A', 'B', 'C']) if (l[f] !== undefined) bits.push(`${f}${l[f]}`);
    if (l.fit && l.fit.length) bits.push(`f${l.fit.join('')}`);
    return bits.join(':');
  }).join('|'));
  if (s.cols) p.set('cols', [s.cols.x, s.cols.y1, s.cols.y2].join(','));
  return p.toString();
}

function decodeState(search) {
  const p = new URLSearchParams(search);
  const ex = EXAMPLES[p.get('example')] ? p.get('example') : null;
  if (!p.has('stack')) {
    if (!ex) return null;
    return { ...EXAMPLES[ex].state(), example: ex, cols: null };
  }
  try {
    const layers = p.get('stack').split('|').map((chunk) => {
      const [key, ...rest] = chunk.split(':');
      const l = { key: tf.MATERIALS[key] ? key : 'const' };
      for (const r of rest) {
        if (/^f[dnkAB]+$/.test(r)) {
          l.fit = [...new Set(r.slice(1).split(''))];
          continue;
        }
        const v = parseFloat(r.slice(1));
        if (Number.isFinite(v) && 'dnkABC'.includes(r[0])) l[r[0]] = v;
      }
      return l;
    });
    if (layers.length < 3) return null;
    const s = DEFAULT();
    s.example = ex;
    s.layers = layers;
    s.mode = p.get('mode') === 'PD' ? 'PD' : 'R';
    s.pol = ['u', 's', 'p'].includes(p.get('pol')) ? p.get('pol') : 'u';
    s.axis = p.get('axis') === 'aoi' ? 'aoi' : 'wavelength';
    s.wl = num(p.get('wl'), s.wl);
    s.aoi = num(p.get('aoi'), s.aoi);
    s.scan = [num(p.get('from'), s.scan[0]), num(p.get('to'), s.scan[1])];
    const c = (p.get('cols') || '').split(',').map((v) => parseInt(v, 10));
    s.cols = c.length === 3 && c.every((v) => v >= 0) ? { x: c[0], y1: c[1], y2: c[2] } : null;
    return s;
  } catch {
    return null;
  }
}

/* ── 그래프 ────────────────────────────────────────────────────────────── */

const PAL = ['var(--tfc-c1)', 'var(--tfc-c2)', 'var(--tfc-c3)', 'var(--tfc-c4)'];
const DATA_COLOR = 'var(--tfc-axis)';

function tickText(v, span) {
  if (v === 0) return '0';
  const digits = Math.max(0, Math.min(6, Math.ceil(-Math.log10(span / 5)) + 1));
  const s = Math.abs(v) >= 1e4 || (Math.abs(v) < 1e-3 && span < 1e-3) ? v.toExponential(1) : v.toFixed(digits);
  return s.includes('e') ? s : s.replace(/(\.\d*?)0+$/, '$1').replace(/\.$/, '');
}

/**
 * series: [{ x, y, kind: 'line'|'dots', color }]
 * vlines: [{ x, color, dash }]
 */
function chart({
  series, xLabel, yLabel, yMin, yMax, yTicks = 4, vlines = [], zero = false, yFormat = null,
}) {
  const W = 680;
  const H = 230;
  const M = { t: 12, r: 14, b: 38, l: 62 };
  const iw = W - M.l - M.r;
  const ih = H - M.t - M.b;

  const allX = series.flatMap((s) => s.x);
  const allY = series.flatMap((s) => s.y).filter(Number.isFinite);
  const x0 = Math.min(...allX);
  const x1 = Math.max(...allX);
  let lo = yMin ?? Math.min(...allY);
  let hi = yMax ?? Math.max(...allY);
  if (zero) { lo = Math.min(lo, 0); hi = Math.max(hi, 0); }
  if (!(hi > lo)) { hi = lo + 1; lo -= 1; }
  if (yMin === undefined) lo -= (hi - lo) * 0.05;
  if (yMax === undefined) hi += (hi - lo) * 0.05;

  const sx = (v) => M.l + (iw * (v - x0)) / ((x1 - x0) || 1);
  const sy = (v) => M.t + ih - (ih * (v - lo)) / ((hi - lo) || 1);

  const svg = svgEl('svg', {
    viewBox: `0 0 ${W} ${H}`, class: 'tfc-chart', role: 'img', 'aria-label': `${yLabel} vs ${xLabel}`,
  });

  for (let i = 0; i <= yTicks; i += 1) {
    const v = lo + ((hi - lo) * i) / yTicks;
    const y = sy(v);
    svg.appendChild(svgEl('line', { x1: M.l, x2: M.l + iw, y1: y, y2: y, class: 'tfc-grid' }));
    const t = svgEl('text', { x: M.l - 8, y: y + 4, class: 'tfc-tick tfc-tick-y' });
    t.textContent = yFormat ? yFormat(v) : tickText(v, hi - lo);
    svg.appendChild(t);
  }
  for (let i = 0; i <= 5; i += 1) {
    const v = x0 + ((x1 - x0) * i) / 5;
    const x = sx(v);
    svg.appendChild(svgEl('line', { x1: x, x2: x, y1: M.t + ih, y2: M.t + ih + 4, class: 'tfc-grid' }));
    const t = svgEl('text', { x, y: M.t + ih + 18, class: 'tfc-tick tfc-tick-x' });
    t.textContent = tickText(v, x1 - x0);
    svg.appendChild(t);
  }
  svg.appendChild(svgEl('line', { x1: M.l, x2: M.l + iw, y1: M.t + ih, y2: M.t + ih, class: 'tfc-axis' }));
  svg.appendChild(svgEl('line', { x1: M.l, x2: M.l, y1: M.t, y2: M.t + ih, class: 'tfc-axis' }));
  if (zero && lo < 0 && hi > 0) {
    svg.appendChild(svgEl('line', { x1: M.l, x2: M.l + iw, y1: sy(0), y2: sy(0), class: 'tfc-axis' }));
  }

  for (const v of vlines) {
    if (!(v.x >= x0 && v.x <= x1)) continue;
    svg.appendChild(svgEl('line', {
      x1: sx(v.x), x2: sx(v.x), y1: M.t, y2: M.t + ih,
      stroke: v.color, 'stroke-width': 1.5, 'stroke-dasharray': v.dash || null,
    }));
  }

  for (const s of series) {
    if (s.kind === 'dots') {
      const g = svgEl('g', { fill: s.color, class: 'tkf-dots' });
      s.x.forEach((x, j) => {
        if (!Number.isFinite(s.y[j])) return;
        g.appendChild(svgEl('circle', { cx: sx(x).toFixed(2), cy: sy(s.y[j]).toFixed(2), r: 1.9 }));
      });
      svg.appendChild(g);
    } else {
      const d = s.x.map((x, j) => `${j === 0 ? 'M' : 'L'}${sx(x).toFixed(2)},${sy(s.y[j]).toFixed(2)}`).join('');
      svg.appendChild(svgEl('path', {
        d, fill: 'none', stroke: s.color, 'stroke-width': 2, class: 'tfc-line',
      }));
    }
  }

  const xt = svgEl('text', { x: M.l + iw / 2, y: H - 4, class: 'tfc-axis-label' });
  xt.textContent = xLabel;
  svg.appendChild(xt);
  const yt = svgEl('text', {
    x: 0, y: 0, class: 'tfc-axis-label', transform: `translate(13,${M.t + ih / 2}) rotate(-90)`,
  });
  yt.textContent = yLabel;
  svg.appendChild(yt);
  return svg;
}

const legend = (items) => el('div', { class: 'tfc-legend' }, items.map(([text, color, dots]) => el(
  'span', { class: 'tfc-legend-item' },
  [el('span', { class: dots ? 'tfc-swatch tkf-swatch-dot' : 'tfc-swatch', style: `background:${color}` }), text],
)));

/* ── 본체 ──────────────────────────────────────────────────────────────── */

export function mount(root) {
  const lang = root.dataset.lang === 'en' ? 'en' : 'ko';
  const t = T[lang];
  let state = decodeState(window.location.search) || DEFAULT();
  let text = '';
  let table = null;
  let result = null;
  let resultFor = null; // 결과를 낸 설정·데이터(그 뒤 바뀌면 그래프는 그대로 두되 표시한다)

  const dataBox = el('div', { class: 'tfc-form' });
  const stackBox = el('div', { class: 'tfc-form' });
  const runBox = el('div', { class: 'tfc-actions tkf-run' });
  const out = el('div', { class: 'tfc-out', 'aria-live': 'polite' });
  root.append(dataBox, stackBox, runBox, out);

  // extra 는 글이면 작은 설명 줄, 노드면 그대로 붙인다(맞춤 체크 상자). 체크 상자가 든 칸은
  // <label> 로 감싸면 칸 어디를 눌러도 상자가 토글되므로 <div> 로 둔다.
  const label = (txt, node, extra) => el(extra && typeof extra !== 'string' ? 'div' : 'label', { class: 'tfc-field' }, [
    el('span', { class: 'tfc-label', text: txt }),
    node,
    typeof extra === 'string' ? el('span', { class: 'tfc-hint', text: extra }) : extra || null,
  ]);
  const numberInput = (value, onInput, attrs = {}) => el('input', {
    type: 'number', value, inputmode: 'decimal', class: 'tfc-input', ...attrs, oninput: onInput,
  });
  const select = (options, current, onChange) => {
    const s = el('select', { class: 'tfc-input', onchange: (e) => onChange(e.target.value) });
    for (const [v, txt] of options) {
      const o = el('option', { value: v, text: txt });
      if (String(v) === String(current)) o.setAttribute('selected', 'selected');
      s.appendChild(o);
    }
    return s;
  };

  const saveUrl = () => {
    window.history.replaceState(null, '', `${window.location.pathname}?${encodeState(state)}`);
  };

  /* 데이터 */
  function currentCols() {
    if (!table || table.ncols < 2) return null;
    const guess = fit.guessColumns(table.header, table.ncols, state);
    const c = state.cols || guess;
    const ok = (v) => Number.isInteger(v) && v >= 0 && v < table.ncols;
    return { x: ok(c.x) ? c.x : guess.x, y1: ok(c.y1) ? c.y1 : guess.y1, y2: ok(c.y2) ? c.y2 : guess.y2 };
  }

  function currentData() {
    const cols = currentCols();
    return cols ? fit.pickData(table, cols, state.mode) : { x: [], y1: [], y2: [] };
  }

  const status = el('p', { class: 'tfc-hint tkf-status' });
  const colsBox = el('div', { class: 'tfc-fields' });

  function renderCols() {
    const cols = currentCols();
    const data = currentData();
    status.textContent = data.x.length ? t.parsed(data.x.length, table.skipped) : t.noData;
    if (!cols) { colsBox.replaceChildren(); return; }
    const names = Array.from({ length: table.ncols }, (_, i) => [i, table.header?.[i] || t.colN(i)]);
    const set = (k) => (v) => { state.cols = { ...cols, [k]: parseInt(v, 10) }; saveUrl(); renderCols(); };
    // replaceChildren(null) 은 브라우저에서 글자 "null" 을 넣으므로 빈 자리는 걸러 낸다.
    colsBox.replaceChildren(...[
      label(t.colX, select(names, cols.x, set('x'))),
      label(t.colY1[state.mode], select(names, cols.y1, set('y1'))),
      state.mode === 'PD' ? label(t.colY2, select(names, cols.y2, set('y2'))) : null,
    ].filter(Boolean));
  }

  function setText(v) {
    text = v;
    table = fit.parseTable(text);
    renderCols();
  }

  const textarea = el('textarea', {
    class: 'tfc-input tkf-text', rows: 7, spellcheck: 'false', 'aria-label': t.paste,
    oninput: (e) => { state.cols = null; state.example = null; setText(e.target.value); saveUrl(); },
  });
  const fileInput = el('input', {
    type: 'file', class: 'tkf-file', accept: '.csv,.tsv,.txt,.dat,text/plain,text/csv',
    onchange: (e) => {
      const f = e.target.files && e.target.files[0];
      if (!f) return;
      const reader = new FileReader();
      reader.onload = () => {
        state.cols = null;
        state.example = null;
        textarea.value = String(reader.result);
        setText(textarea.value);
        saveUrl();
      };
      reader.readAsText(f);
    },
  });

  async function loadExample(id) {
    const ex = EXAMPLES[id];
    const resp = await fetch(ex.url);
    if (!resp.ok) throw new Error(String(resp.status));
    const body = await resp.text();
    textarea.value = body;
    setText(body);
  }

  function renderData() {
    const fixed = state.axis === 'wavelength'
      ? label(t.aoi, numberInput(state.aoi, (e) => { state.aoi = num(e.target.value, state.aoi); saveUrl(); }, { step: '0.1', min: '0', max: '89.9' }))
      : label(t.wavelength, numberInput(state.wl, (e) => { state.wl = num(e.target.value, state.wl); saveUrl(); }, { step: '0.1', min: '1' }));
    dataBox.replaceChildren(el('div', { class: 'tfc-sweep' }, [
      el('div', { class: 'tfc-row-head' }, [el('strong', { text: t.dataTitle })]),
      el('div', { class: 'tfc-fields' }, [
        label(t.mode, select(Object.entries(t.modes), state.mode, (v) => {
          state.mode = v; state.cols = null; saveUrl(); renderData(); renderCols();
        })),
        state.mode === 'R' ? label(t.pol, select(Object.entries(t.pols), state.pol, (v) => {
          state.pol = v; state.cols = null; saveUrl(); renderCols();
        })) : null,
        label(t.axis, select(Object.entries(t.axes), state.axis, (v) => {
          state.axis = v; state.cols = null; saveUrl(); renderData(); renderCols();
        })),
        fixed,
      ]),
      el('label', { class: 'tfc-field tkf-wide' }, [
        el('span', { class: 'tfc-label', text: t.paste }),
        textarea,
        el('span', { class: 'tfc-hint', text: t.pasteHint }),
      ]),
      el('div', { class: 'tfc-actions tkf-load' }, [
        el('label', { class: 'tfc-btn tkf-file-btn' }, [t.file, fileInput]),
        el('button', {
          type: 'button', class: 'tfc-btn', text: t.example,
          onclick: async () => {
            state = { ...EXAMPLES['sio2-1490'].state(), example: 'sio2-1490', cols: null };
            renderData();
            renderStack();
            try { await loadExample('sio2-1490'); } catch { out.replaceChildren(el('p', { class: 'tfc-err', text: t.errFetch })); return; }
            saveUrl();
            await runFit();
          },
        }),
      ]),
      el('p', { class: 'tfc-hint', text: t.fileHint }),
      colsBox,
      status,
    ]));
    textarea.value = text;
  }

  /* 구조 */
  function renderStack() {
    const box = el('div', { class: 'tfc-stack' });
    state.layers.forEach((layer, idx) => {
      const isAmbient = idx === 0;
      const isSub = idx === state.layers.length - 1;
      const isFilm = !isAmbient && !isSub;
      const role = isAmbient ? t.ambient : isSub ? t.substrate : `${t.film} ${idx}`;
      const spec = fit.toSpec(layer);
      const fitSet = new Set(layer.fit || []);

      const tick = (field) => (isFilm ? el('label', { class: 'tkf-tick' }, [
        el('input', {
          type: 'checkbox', checked: fitSet.has(field),
          onchange: (e) => {
            const s = new Set(layer.fit || []);
            if (e.target.checked) s.add(field); else s.delete(field);
            layer.fit = [...s];
            saveUrl();
          },
        }),
        ` ${t.fitThis} ${field === 'd' ? t.fieldName.d.split(' ')[0] : field}`,
      ]) : null);

      const fields = [label(t.material, select(
        Object.entries(tf.MATERIALS).map(([k, m]) => [k, m.label[lang]]),
        layer.key,
        (v) => {
          layer.key = v;
          const base = tf.MATERIALS[v];
          for (const f of ['n', 'k', 'A', 'B', 'C']) delete layer[f];
          if (base.kind === 'const') { layer.n = base.n; layer.k = base.k; }
          if (base.kind === 'cauchy') { layer.A = base.A; layer.B = base.B; layer.C = base.C; layer.k = base.k || 0; }
          const allowed = fit.fittableFields(layer);
          layer.fit = (layer.fit || []).filter((f) => allowed.includes(f));
          saveUrl();
          renderStack();
        },
      ))];

      if (spec.kind === 'const') {
        fields.push(label(t.nk, el('span', { class: 'tfc-pair' }, [
          numberInput(spec.n, (e) => { layer.n = num(e.target.value, spec.n); saveUrl(); }, { step: '0.001', min: '0.001' }),
          numberInput(spec.k || 0, (e) => { layer.k = num(e.target.value, 0); saveUrl(); }, { step: '0.001', min: '0' }),
        ]), isFilm ? el('span', { class: 'tkf-ticks' }, [tick('n'), tick('k')]) : null));
      } else if (spec.kind === 'cauchy') {
        fields.push(label(t.cauchyCoef, el('span', { class: 'tfc-pair' }, [
          numberInput(spec.A, (e) => { layer.A = num(e.target.value, spec.A); saveUrl(); }, { step: '0.001' }),
          numberInput(spec.B, (e) => { layer.B = num(e.target.value, spec.B); saveUrl(); }, { step: '0.0001' }),
          numberInput(spec.C || 0, (e) => { layer.C = num(e.target.value, 0); saveUrl(); }, { step: '0.00001' }),
        ]), isFilm ? el('span', { class: 'tkf-ticks' }, [tick('A'), tick('B')]) : null));
        fields.push(label('k', numberInput(spec.k || 0, (e) => { layer.k = num(e.target.value, 0); saveUrl(); }, { step: '0.001', min: '0' })));
      }
      if (isFilm) {
        fields.push(label(t.thickness, numberInput(
          layer.d ?? 100,
          (e) => { layer.d = num(e.target.value, 100); saveUrl(); },
          { step: '1', min: '0' },
        ), el('span', { class: 'tkf-ticks' }, [tick('d')])));
      }

      const src = tf.MATERIALS[layer.key]?.source;
      box.appendChild(el('div', { class: 'tfc-layer' }, [
        el('div', { class: 'tfc-row-head' }, [
          el('strong', { text: role }),
          (isFilm && state.layers.length > 3) ? el('button', {
            type: 'button', class: 'tfc-mini', text: '×', title: t.removeLayer, 'aria-label': t.removeLayer,
            onclick: () => { state.layers.splice(idx, 1); saveUrl(); renderStack(); },
          }) : null,
        ]),
        el('div', { class: 'tfc-fields' }, fields),
        src ? el('p', { class: 'tfc-src' }, [
          src.text,
          src.doi ? el('a', { href: `https://doi.org/${src.doi}`, text: ` doi:${src.doi}` }) : null,
        ]) : null,
      ]));
    });

    box.appendChild(el('button', {
      type: 'button', class: 'tfc-add', text: `+ ${t.addLayer}`,
      onclick: () => {
        state.layers.splice(state.layers.length - 1, 0, { key: 'sio2-flat', n: 1.46, k: 0, d: 100, fit: [] });
        saveUrl();
        renderStack();
      },
    }));

    const scan = el('div', { class: 'tfc-sweep' }, [
      el('div', { class: 'tfc-row-head' }, [el('strong', { text: t.scanTitle })]),
      el('div', { class: 'tfc-fields' }, [
        label(t.from, numberInput(state.scan[0], (e) => { state.scan[0] = Math.max(0, num(e.target.value, state.scan[0])); saveUrl(); }, { step: 'any', min: '0' })),
        label(t.to, numberInput(state.scan[1], (e) => { state.scan[1] = num(e.target.value, state.scan[1]); saveUrl(); }, { step: 'any', min: '0' })),
      ]),
      el('p', { class: 'tfc-hint', text: t.scanHint }),
    ]);
    stackBox.replaceChildren(
      el('div', { class: 'tfc-row-head tkf-section' }, [el('strong', { text: t.stack })]),
      box,
      scan,
    );
  }

  /* 피팅과 결과 */
  const runBtn = el('button', { type: 'button', class: 'tfc-btn tkf-go', text: t.run, onclick: () => runFit() });
  runBox.appendChild(runBtn);

  function runFit() {
    const data = currentData();
    runBtn.textContent = t.running;
    runBtn.setAttribute('disabled', '');
    return new Promise((done) => {
      setTimeout(() => {
        const setup = JSON.parse(JSON.stringify(state));
        try {
          result = fit.fit(setup, data);
          resultFor = { setup, data };
          out.replaceChildren(renderResult(setup, data, result));
        } catch (err) {
          const msg = { 'no-data': t.errNoData, 'no-free-params': t.errNoParam, 'too-few-points': t.errFew }[err.message] || err.message;
          out.replaceChildren(el('p', { class: 'tfc-err', text: msg }));
        }
        runBtn.textContent = t.run;
        runBtn.removeAttribute('disabled');
        done(result);
      }, 30);
    });
  }

  function renderResult(setup, data, r) {
    const box = el('div');
    box.appendChild(el('h3', { text: t.results }));

    const warns = [];
    if (r.ambiguous && r.runnerUp && r.dIndex >= 0) {
      const a = r.params[r.dIndex].value;
      const b = r.runnerUp.p[r.dIndex];
      warns.push(t.warnAmbig(fmt(Math.min(a, b), 6), fmt(Math.max(a, b), 6), fmt(r.ssrRatio, 3)));
    }
    if (r.atBound) warns.push(t.warnBound);
    if (r.singular) warns.push(t.warnSingular);
    if (r.reason === 'maxIter') warns.push(t.warnIter);
    for (const w of warns) box.appendChild(el('p', { class: 'tfc-err tkf-warn', role: 'status', text: w }));

    const tbl = el('table', { class: 'tfc-table tkf-params' });
    const tb = el('tbody');
    tb.appendChild(el('tr', {}, [el('th', { text: '' }), el('th', { text: t.value }), el('th', { text: t.sigma })]));
    for (const q of r.params) {
      const digits = Number.isFinite(q.sigma) && q.sigma > 0
        ? Math.max(1, Math.min(10, Math.ceil(Math.log10(Math.abs(q.value) || 1) - Math.log10(q.sigma)) + 2))
        : 6;
      tb.appendChild(el('tr', {}, [
        el('th', { text: t.param(q, t) }),
        el('td', { text: fmt(q.value, digits) }),
        el('td', { text: fmt(q.sigma, 2) }),
      ]));
    }
    tbl.appendChild(tb);
    box.appendChild(tbl);

    const stats = el('table', { class: 'tfc-table' });
    const sb = el('tbody');
    const line = (k, v) => sb.appendChild(el('tr', {}, [el('th', { text: k }), el('td', { text: v })]));
    line(t.ssr, fmt(r.ssr, 5));
    line(t.npts, `${r.n}, ${r.dof}`);
    line(t.sResid, fmt(r.s, 4));
    if (setup.mode === 'PD') {
      line(t.rmsPsi, fmt(r.rms.psi, 4));
      line(t.rmsDelta, fmt(r.rms.delta, 4));
    } else {
      line(t.rmsR, fmt(r.rms.R, 4));
    }
    line(t.iters, `${r.iter} / ${r.candidates.length}`);
    stats.appendChild(sb);
    box.appendChild(stats);
    box.appendChild(el('p', { class: 'tfc-hint', text: t.sigmaNote }));

    if (r.corr && r.params.length > 1) {
      box.appendChild(el('h3', { text: t.corr }));
      const ct = el('table', { class: 'tfc-table' });
      const cb = el('tbody');
      const names = r.params.map((q) => t.param(q, t));
      cb.appendChild(el('tr', {}, [el('th', { text: '' }), ...names.map((n) => el('th', { text: n }))]));
      r.corr.forEach((row, i) => cb.appendChild(el('tr', {}, [
        el('th', { text: names[i] }), ...row.map((v) => el('td', { text: v.toFixed(3) })),
      ])));
      ct.appendChild(cb);
      box.appendChild(ct);
    }

    const m = fit.modelValues(setup, r.layers, data.x);
    // 피팅 곡선은 데이터 점 사이도 매끄럽게 보이도록 촘촘히 다시 계산한다.
    const dense = tf.linspace(data.x[0], data.x[data.x.length - 1], Math.min(1200, Math.max(400, data.x.length * 3)));
    const md = fit.modelValues(setup, r.layers, dense);
    const xLabel = t.axes[setup.axis];

    box.appendChild(el('h3', { text: t.chartFit }));
    if (setup.mode === 'PD') {
      box.appendChild(chart({
        series: [
          { x: dense, y: md.map((v) => v[0]), kind: 'line', color: PAL[0] },
          { x: data.x, y: data.y1, kind: 'dots', color: DATA_COLOR },
        ],
        xLabel, yLabel: 'Ψ (°)',
      }));
      // Δ 는 데이터 쪽으로 감아서 그린다(±180° 경계에서 선이 끊겨 보이지 않게).
      const ref = (x) => {
        let j = 0;
        while (j < data.x.length - 1 && data.x[j + 1] <= x) j += 1;
        return data.y2[j];
      };
      box.appendChild(chart({
        series: [
          { x: dense, y: md.map((v, i) => ref(dense[i]) + fit.wrap180(v[1] - ref(dense[i]))), kind: 'line', color: PAL[0] },
          { x: data.x, y: data.y2, kind: 'dots', color: DATA_COLOR },
        ],
        xLabel, yLabel: 'Δ (°)',
      }));
    } else {
      box.appendChild(chart({
        series: [
          { x: dense, y: md.map((v) => v[0]), kind: 'line', color: PAL[0] },
          { x: data.x, y: data.y1, kind: 'dots', color: DATA_COLOR },
        ],
        xLabel, yLabel: 'R',
      }));
    }
    box.appendChild(legend([[t.legendData, DATA_COLOR, true], [t.legendFit, PAL[0]]]));

    box.appendChild(el('h3', { text: t.chartResid }));
    if (setup.mode === 'PD') {
      box.appendChild(chart({
        series: [
          { x: data.x, y: m.map((v, i) => v[0] - data.y1[i]), kind: 'dots', color: PAL[1] },
          { x: data.x, y: m.map((v, i) => fit.wrap180(v[1] - data.y2[i])), kind: 'dots', color: PAL[2] },
        ],
        xLabel, yLabel: '°', zero: true,
      }));
      box.appendChild(legend([['Ψ', PAL[1], true], ['Δ', PAL[2], true]]));
    } else {
      box.appendChild(chart({
        series: [{ x: data.x, y: m.map((v, i) => v[0] - data.y1[i]), kind: 'dots', color: PAL[1] }],
        xLabel, yLabel: 'ΔR', zero: true,
      }));
    }

    if (r.landscape) {
      const q = r.params[r.dIndex];
      const name = t.param(q, t);
      box.appendChild(el('h3', { text: t.chartLand }));
      const floor = Math.max(Math.min(...r.landscape.ssr.filter((v) => v > 0)), 1e-300);
      const vlines = [{ x: q.value, color: PAL[0] }];
      if (r.runnerUp) vlines.push({ x: r.runnerUp.p[r.dIndex], color: PAL[3], dash: '4 3' });
      box.appendChild(chart({
        series: [{ x: r.landscape.x, y: r.landscape.ssr.map((v) => Math.log10(Math.max(v, floor))), kind: 'line', color: PAL[1] }],
        xLabel: name, yLabel: 'SSR', vlines, yFormat: (v) => Number((10 ** v).toPrecision(2)).toString(),
      }));
      box.appendChild(legend([
        ['SSR', PAL[1]],
        [`${t.legendBest} ${fmt(q.value, 6)}`, PAL[0]],
        ...(r.runnerUp ? [[`${t.legendRunner} ${fmt(r.runnerUp.p[r.dIndex], 6)}`, PAL[3]]] : []),
      ]));
      box.appendChild(el('p', { class: 'tfc-hint', text: t.landHint(name) }));
    }

    box.appendChild(el('div', { class: 'tfc-actions' }, [
      el('button', {
        type: 'button', class: 'tfc-btn', text: t.downloadCsv,
        onclick: () => {
          const blob = new Blob([fit.resultCsv(setup, data, r)], { type: 'text/csv;charset=utf-8' });
          const a = el('a', { href: URL.createObjectURL(blob), download: 'thickness-fit.csv' });
          document.body.appendChild(a);
          a.click();
          a.remove();
        },
      }),
      el('button', {
        type: 'button', class: 'tfc-btn', text: t.copyLink,
        onclick: async (e) => {
          const url = `${window.location.origin}${window.location.pathname}?${encodeState(state)}`;
          try {
            await navigator.clipboard.writeText(url);
            const b = e.target;
            const old = b.textContent;
            b.textContent = t.copied;
            setTimeout(() => { b.textContent = old; }, 1400);
          } catch {
            window.prompt(t.copyLink, url);
          }
        },
      }),
    ]));
    return box;
  }

  renderData();
  renderStack();
  renderCols();
  saveUrl();

  const ready = (async () => {
    if (state.example) {
      try {
        await loadExample(state.example);
        await runFit();
      } catch {
        out.replaceChildren(el('p', { class: 'tfc-err', text: t.errFetch }));
      }
    }
  })();
  return { ready, getState: () => state, getResult: () => result, getResultFor: () => resultFor, runFit, setText };
}

/* 페이지에 컨테이너가 있으면 스스로 붙는다. */
if (typeof document !== 'undefined') {
  const boot = () => {
    const root = document.getElementById('tkf');
    if (root && !root.dataset.mounted) {
      root.dataset.mounted = '1';
      mount(root);
    }
  };
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', boot);
  } else {
    boot();
  }
}
