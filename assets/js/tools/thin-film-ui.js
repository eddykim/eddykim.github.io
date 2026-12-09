/*!
 * 박막 반사·타원계측 계산기 — 화면
 *
 * 계산은 thin-film.js 가 한다. 이 파일은 폼·그래프·CSV·링크 공유만 맡는다.
 * 외부 라이브러리를 쓰지 않는다. 그래프는 인라인 SVG 로 직접 그린다.
 *
 * 쓰는 법: 페이지에 <div id="tfc" data-lang="ko"></div> 를 두고
 *          import { mount } from '.../thin-film-ui.js'; mount(document.getElementById('tfc'));
 */
import * as tf from './thin-film.js';

/* ── 문구 ──────────────────────────────────────────────────────────────── */

const T = {
  ko: {
    stack: '구조',
    ambient: '주위 매질',
    film: '박막',
    substrate: '기판',
    material: '재료',
    thickness: '두께',
    addLayer: '박막 추가',
    removeLayer: '이 층 지우기',
    sweepTitle: '훑을 축',
    axis: { wavelength: '파장', aoi: '입사각', thickness: '첫 박막 두께' },
    from: '시작',
    to: '끝',
    points: '점 개수',
    fixed: '고정값',
    wavelength: '파장',
    aoi: '입사각',
    results: '결과',
    chartR: '반사율',
    chartE: '타원계측량',
    readout: '한 점 값',
    at: '지점',
    downloadCsv: 'CSV 내려받기',
    copyLink: '이 설정 링크 복사',
    copied: '복사했다',
    selfcheck: '자기점검 (로아드 vs 전달행렬)',
    selfcheckOk: '두 경로의 차이',
    errBadStack: '구조가 올바르지 않다',
    nk: 'n, k',
    cauchyCoef: 'Cauchy 계수 A, B, C',
    sourceNote: '출처',
    outOfRange: '이 분산식의 검증 범위를 벗어났다',
    units: { nm: 'nm', deg: '°' },
  },
  en: {
    stack: 'Stack',
    ambient: 'Ambient',
    film: 'Film',
    substrate: 'Substrate',
    material: 'Material',
    thickness: 'Thickness',
    addLayer: 'Add film',
    removeLayer: 'Remove this layer',
    sweepTitle: 'Swept axis',
    axis: { wavelength: 'Wavelength', aoi: 'Angle of incidence', thickness: 'First film thickness' },
    from: 'From',
    to: 'To',
    points: 'Points',
    fixed: 'Fixed values',
    wavelength: 'Wavelength',
    aoi: 'Angle of incidence',
    results: 'Results',
    chartR: 'Reflectance',
    chartE: 'Ellipsometric angles',
    readout: 'Single point',
    at: 'at',
    downloadCsv: 'Download CSV',
    copyLink: 'Copy link to this setup',
    copied: 'Copied',
    selfcheck: 'Self-check (Rouard vs transfer matrix)',
    selfcheckOk: 'difference between the two paths',
    errBadStack: 'The stack is not valid',
    nk: 'n, k',
    cauchyCoef: 'Cauchy coefficients A, B, C',
    sourceNote: 'Source',
    outOfRange: 'outside the validated range of this dispersion formula',
    units: { nm: 'nm', deg: '°' },
  },
};

/* ── DOM 도우미 ────────────────────────────────────────────────────────── */

function el(tag, attrs = {}, kids = []) {
  const n = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (k === 'class') n.className = v;
    else if (k === 'text') n.textContent = v;
    else if (k.startsWith('on')) n.addEventListener(k.slice(2), v);
    else if (v !== null && v !== undefined) n.setAttribute(k, v);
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

/* ── 기본 상태 ─────────────────────────────────────────────────────────── */

const DEFAULT = () => ({
  axis: 'wavelength',
  from: 400,
  to: 1000,
  points: 301,
  wlNm: 633,
  aoiDeg: 70,
  layers: [
    { key: 'air' },
    { key: 'sio2-flat', d: 300 },
    { key: 'si-633' },
  ],
});

/** 재료 지정 하나를 계산 커널이 쓰는 형태로. */
function toSpec(layer) {
  const base = tf.MATERIALS[layer.key] || tf.MATERIALS.const;
  const spec = { ...base };
  if (spec.kind === 'const') {
    if (layer.n !== undefined) spec.n = layer.n;
    if (layer.k !== undefined) spec.k = layer.k;
  } else if (spec.kind === 'cauchy') {
    if (layer.A !== undefined) spec.A = layer.A;
    if (layer.B !== undefined) spec.B = layer.B;
    if (layer.C !== undefined) spec.C = layer.C;
    if (layer.k !== undefined) spec.k = layer.k;
  }
  return spec;
}

/* ── 링크에 상태 담기 ──────────────────────────────────────────────────── */

function encodeState(s) {
  const p = new URLSearchParams();
  p.set('axis', s.axis);
  p.set('from', s.from);
  p.set('to', s.to);
  p.set('pts', s.points);
  p.set('wl', s.wlNm);
  p.set('aoi', s.aoiDeg);
  p.set('stack', s.layers.map((l) => {
    const bits = [l.key];
    if (l.d !== undefined) bits.push(`d${l.d}`);
    for (const f of ['n', 'k', 'A', 'B', 'C']) {
      if (l[f] !== undefined) bits.push(`${f}${l[f]}`);
    }
    return bits.join(':');
  }).join('|'));
  return p.toString();
}

function decodeState(search) {
  const p = new URLSearchParams(search);
  if (!p.has('stack')) return null;
  try {
    const layers = p.get('stack').split('|').map((chunk) => {
      const [key, ...rest] = chunk.split(':');
      const l = { key };
      for (const r of rest) {
        const f = r[0];
        const v = parseFloat(r.slice(1));
        if (!Number.isFinite(v)) continue;
        l[f === 'd' ? 'd' : f] = v;
      }
      return l;
    });
    if (layers.length < 2) return null;
    const s = DEFAULT();
    s.layers = layers;
    s.axis = ['wavelength', 'aoi', 'thickness'].includes(p.get('axis')) ? p.get('axis') : s.axis;
    s.from = num(p.get('from'), s.from);
    s.to = num(p.get('to'), s.to);
    s.points = Math.min(2001, Math.max(2, Math.round(num(p.get('pts'), s.points))));
    s.wlNm = num(p.get('wl'), s.wlNm);
    s.aoiDeg = num(p.get('aoi'), s.aoiDeg);
    return s;
  } catch {
    return null;
  }
}

/* ── 그래프 ────────────────────────────────────────────────────────────── */

const PAL = ['var(--tfc-c1)', 'var(--tfc-c2)', 'var(--tfc-c3)', 'var(--tfc-c4)'];

function lineChart({
  xs, series, xLabel, yLabel, yMin, yMax, yTicks = 5,
}) {
  const W = 680;
  const H = 240;
  const M = { t: 12, r: 14, b: 38, l: 54 };
  const iw = W - M.l - M.r;
  const ih = H - M.t - M.b;

  const x0 = xs[0];
  const x1 = xs[xs.length - 1];
  const sx = (v) => M.l + (iw * (v - x0)) / ((x1 - x0) || 1);
  const sy = (v) => M.t + ih - (ih * (v - yMin)) / ((yMax - yMin) || 1);

  const svg = svgEl('svg', {
    viewBox: `0 0 ${W} ${H}`,
    class: 'tfc-chart',
    role: 'img',
    'aria-label': `${yLabel} vs ${xLabel}`,
  });

  // 격자와 y 눈금
  for (let i = 0; i <= yTicks; i += 1) {
    const v = yMin + ((yMax - yMin) * i) / yTicks;
    const y = sy(v);
    svg.appendChild(svgEl('line', {
      x1: M.l, x2: M.l + iw, y1: y, y2: y, class: 'tfc-grid',
    }));
    const t = svgEl('text', { x: M.l - 8, y: y + 4, class: 'tfc-tick tfc-tick-y' });
    t.textContent = Math.abs(v) >= 100 ? v.toFixed(0) : v.toFixed(2).replace(/\.?0+$/, '');
    svg.appendChild(t);
  }

  // x 눈금
  for (let i = 0; i <= 5; i += 1) {
    const v = x0 + ((x1 - x0) * i) / 5;
    const x = sx(v);
    svg.appendChild(svgEl('line', {
      x1: x, x2: x, y1: M.t + ih, y2: M.t + ih + 4, class: 'tfc-grid',
    }));
    const t = svgEl('text', { x, y: M.t + ih + 18, class: 'tfc-tick tfc-tick-x' });
    t.textContent = Math.abs(v) >= 100 ? v.toFixed(0) : v.toFixed(1);
    svg.appendChild(t);
  }

  // 축
  svg.appendChild(svgEl('line', {
    x1: M.l, x2: M.l + iw, y1: M.t + ih, y2: M.t + ih, class: 'tfc-axis',
  }));
  svg.appendChild(svgEl('line', {
    x1: M.l, x2: M.l, y1: M.t, y2: M.t + ih, class: 'tfc-axis',
  }));

  // 선
  series.forEach((s, i) => {
    const d = s.values.map((v, j) => `${j === 0 ? 'M' : 'L'}${sx(xs[j]).toFixed(2)},${sy(v).toFixed(2)}`).join('');
    svg.appendChild(svgEl('path', {
      d, fill: 'none', stroke: PAL[i % PAL.length], 'stroke-width': 2, class: 'tfc-line',
    }));
  });

  // 축 이름
  const xt = svgEl('text', { x: M.l + iw / 2, y: H - 4, class: 'tfc-axis-label' });
  xt.textContent = xLabel;
  svg.appendChild(xt);
  const yt = svgEl('text', {
    x: 0, y: 0, class: 'tfc-axis-label',
    transform: `translate(13,${M.t + ih / 2}) rotate(-90)`,
  });
  yt.textContent = yLabel;
  svg.appendChild(yt);

  return svg;
}

const legend = (items) => el('div', { class: 'tfc-legend' }, items.map((it, i) => el(
  'span',
  { class: 'tfc-legend-item' },
  [
    el('span', { class: 'tfc-swatch', style: `background:${PAL[i % PAL.length]}` }),
    it,
  ],
)));

/* ── 본체 ──────────────────────────────────────────────────────────────── */

export function mount(root) {
  const lang = root.dataset.lang === 'en' ? 'en' : 'ko';
  const t = T[lang];
  let state = decodeState(window.location.search) || DEFAULT();

  const form = el('div', { class: 'tfc-form' });
  const out = el('div', { class: 'tfc-out' });
  root.appendChild(form);
  root.appendChild(out);

  const label = (text, node, hint) => el('label', { class: 'tfc-field' }, [
    el('span', { class: 'tfc-label', text }),
    node,
    hint ? el('span', { class: 'tfc-hint', text: hint }) : null,
  ]);

  function numberInput(value, onInput, attrs = {}) {
    return el('input', {
      type: 'number', value, inputmode: 'decimal', class: 'tfc-input', ...attrs, oninput: onInput,
    });
  }

  /* 구조 */
  function renderStack() {
    const box = el('div', { class: 'tfc-stack' });
    state.layers.forEach((layer, idx) => {
      const isAmbient = idx === 0;
      const isSub = idx === state.layers.length - 1;
      const role = isAmbient ? t.ambient : isSub ? t.substrate : `${t.film} ${idx}`;

      const sel = el('select', {
        class: 'tfc-input',
        onchange: (e) => {
          layer.key = e.target.value;
          const base = tf.MATERIALS[layer.key];
          for (const f of ['n', 'k', 'A', 'B', 'C']) delete layer[f];
          if (base.kind === 'const') { layer.n = base.n; layer.k = base.k; }
          if (base.kind === 'cauchy') { layer.A = base.A; layer.B = base.B; layer.C = base.C; layer.k = base.k || 0; }
          redraw();
        },
      });
      for (const [key, m] of Object.entries(tf.MATERIALS)) {
        const o = el('option', { value: key, text: m.label[lang] });
        if (key === layer.key) o.setAttribute('selected', 'selected');
        sel.appendChild(o);
      }

      const fields = [label(t.material, sel)];
      const spec = toSpec(layer);

      if (spec.kind === 'const') {
        fields.push(label(t.nk, el('span', { class: 'tfc-pair' }, [
          numberInput(spec.n, (e) => { layer.n = num(e.target.value, spec.n); redraw(); }, { step: '0.001', min: '0.001' }),
          numberInput(spec.k || 0, (e) => { layer.k = num(e.target.value, 0); redraw(); }, { step: '0.001', min: '0' }),
        ])));
      } else if (spec.kind === 'cauchy') {
        fields.push(label(t.cauchyCoef, el('span', { class: 'tfc-pair' }, [
          numberInput(spec.A, (e) => { layer.A = num(e.target.value, spec.A); redraw(); }, { step: '0.001' }),
          numberInput(spec.B, (e) => { layer.B = num(e.target.value, spec.B); redraw(); }, { step: '0.0001' }),
          numberInput(spec.C || 0, (e) => { layer.C = num(e.target.value, 0); redraw(); }, { step: '0.00001' }),
        ])));
        fields.push(label('k', numberInput(spec.k || 0, (e) => { layer.k = num(e.target.value, 0); redraw(); }, { step: '0.001', min: '0' })));
      }

      if (!isAmbient && !isSub) {
        fields.push(label(`${t.thickness} (${t.units.nm})`, numberInput(
          layer.d ?? 100,
          (e) => { layer.d = num(e.target.value, 100); redraw(); },
          { step: '1', min: '0' },
        )));
      }

      const head = el('div', { class: 'tfc-row-head' }, [
        el('strong', { text: role }),
        (!isAmbient && !isSub && state.layers.length > 3)
          ? el('button', {
            type: 'button', class: 'tfc-mini', text: '×', title: t.removeLayer,
            onclick: () => { state.layers.splice(idx, 1); redraw(); },
          })
          : null,
      ]);

      const src = tf.MATERIALS[layer.key]?.source;
      box.appendChild(el('div', { class: 'tfc-layer' }, [
        head,
        el('div', { class: 'tfc-fields' }, fields),
        src ? el('p', { class: 'tfc-src' }, [
          `${t.sourceNote}: ${src.text}`,
          src.doi ? el('a', { href: `https://doi.org/${src.doi}`, text: ` doi:${src.doi}` }) : null,
        ]) : null,
      ]));
    });

    box.appendChild(el('button', {
      type: 'button', class: 'tfc-add', text: `+ ${t.addLayer}`,
      onclick: () => {
        state.layers.splice(state.layers.length - 1, 0, { key: 'sio2-flat', d: 100 });
        redraw();
      },
    }));
    return box;
  }

  /* 훑기 설정 */
  function renderSweep() {
    const axisSel = el('select', {
      class: 'tfc-input',
      onchange: (e) => {
        state.axis = e.target.value;
        const d = { wavelength: [400, 1000, 301], aoi: [0, 89, 301], thickness: [0, 600, 301] }[state.axis];
        [state.from, state.to, state.points] = d;
        redraw();
      },
    });
    for (const k of ['wavelength', 'aoi', 'thickness']) {
      const o = el('option', { value: k, text: t.axis[k] });
      if (k === state.axis) o.setAttribute('selected', 'selected');
      axisSel.appendChild(o);
    }

    const unit = state.axis === 'aoi' ? t.units.deg : t.units.nm;
    const fixed = [];
    if (state.axis !== 'wavelength') {
      fixed.push(label(`${t.wavelength} (${t.units.nm})`, numberInput(
        state.wlNm, (e) => { state.wlNm = num(e.target.value, state.wlNm); redraw(); }, { step: '1', min: '1' },
      )));
    }
    if (state.axis !== 'aoi') {
      fixed.push(label(`${t.aoi} (${t.units.deg})`, numberInput(
        state.aoiDeg, (e) => { state.aoiDeg = num(e.target.value, state.aoiDeg); redraw(); }, { step: '0.1', min: '0', max: '89.9' },
      )));
    }

    return el('div', { class: 'tfc-sweep' }, [
      el('div', { class: 'tfc-row-head' }, [el('strong', { text: t.sweepTitle })]),
      el('div', { class: 'tfc-fields' }, [
        label(t.sweepTitle, axisSel),
        label(`${t.from} (${unit})`, numberInput(state.from, (e) => { state.from = num(e.target.value, state.from); redraw(); }, { step: 'any' })),
        label(`${t.to} (${unit})`, numberInput(state.to, (e) => { state.to = num(e.target.value, state.to); redraw(); }, { step: 'any' })),
        label(t.points, numberInput(state.points, (e) => {
          state.points = Math.min(2001, Math.max(2, Math.round(num(e.target.value, state.points))));
          redraw();
        }, { step: '1', min: '2', max: '2001' })),
        ...fixed,
      ]),
    ]);
  }

  /* 결과 */
  function renderOut() {
    const box = el('div');
    let rows;
    try {
      rows = tf.sweep({
        axis: state.axis,
        from: state.from,
        to: state.to,
        points: state.points,
        materials: state.layers.map(toSpec),
        thickness: state.layers.slice(1, -1).map((l) => l.d ?? 0),
        wlNm: state.wlNm,
        aoiDeg: state.aoiDeg,
      });
    } catch (err) {
      box.appendChild(el('p', { class: 'tfc-err', text: `${t.errBadStack}: ${err.message}` }));
      return box;
    }

    const xs = rows.map((r) => r.x);
    const xLabel = `${t.axis[state.axis]} (${state.axis === 'aoi' ? t.units.deg : t.units.nm})`;

    box.appendChild(el('h3', { text: t.chartR }));
    box.appendChild(lineChart({
      xs,
      series: [
        { values: rows.map((r) => r.Rs) },
        { values: rows.map((r) => r.Rp) },
      ],
      xLabel,
      yLabel: 'R',
      yMin: 0,
      yMax: 1,
    }));
    box.appendChild(legend(['Rs', 'Rp']));

    box.appendChild(el('h3', { text: t.chartE }));
    box.appendChild(lineChart({
      xs,
      series: [{ values: rows.map((r) => r.psiDeg) }],
      xLabel,
      yLabel: `Ψ (${t.units.deg})`,
      yMin: 0,
      yMax: 90,
      yTicks: 3,
    }));
    box.appendChild(legend(['Ψ']));
    box.appendChild(lineChart({
      xs,
      series: [{ values: rows.map((r) => r.deltaDeg) }],
      xLabel,
      yLabel: `Δ (${t.units.deg})`,
      yMin: -180,
      yMax: 180,
      yTicks: 4,
    }));
    box.appendChild(legend(['Δ']));

    // 한 점 값
    const mid = rows[Math.floor(rows.length / 2)];
    const fmt = (v, p = 5) => (Number.isFinite(v) ? v.toPrecision(p) : '—');
    box.appendChild(el('h3', { text: t.readout }));
    const tbl = el('table', { class: 'tfc-table' });
    const tb = el('tbody');
    const line = (k, v) => tb.appendChild(el('tr', {}, [el('th', { text: k }), el('td', { text: v })]));
    line(`${t.at}`, `${t.wavelength} ${fmt(mid.wl, 6)} ${t.units.nm}, ${t.aoi} ${fmt(mid.aoi, 5)}${t.units.deg}`
      + (mid.d.length ? `, ${t.thickness} ${mid.d.map((d) => fmt(d, 5)).join(' / ')} ${t.units.nm}` : ''));
    line('Rs', fmt(mid.Rs, 6));
    line('Rp', fmt(mid.Rp, 6));
    line(`Ψ (${t.units.deg})`, fmt(mid.psiDeg, 7));
    line(`Δ (${t.units.deg})`, fmt(mid.deltaDeg, 7));
    line('tan Ψ', fmt(mid.tanPsi, 7));
    line('cos Δ', fmt(mid.cosDelta, 7));
    line('r_s', `${fmt(mid.rs.re, 6)} ${mid.rs.im < 0 ? '−' : '+'} ${fmt(Math.abs(mid.rs.im), 6)} i`);
    line('r_p', `${fmt(mid.rp.re, 6)} ${mid.rp.im < 0 ? '−' : '+'} ${fmt(Math.abs(mid.rp.im), 6)} i`);
    tbl.appendChild(tb);
    box.appendChild(tbl);

    // 자기점검
    let worst = 0;
    const step = Math.max(1, Math.floor(rows.length / 24));
    for (let i = 0; i < rows.length; i += step) {
      const r = rows[i];
      worst = Math.max(worst, tf.selfCheck(
        tf.buildStack(state.layers.map(toSpec), r.wl), r.d, r.wl, r.aoi,
      ));
    }
    box.appendChild(el('p', { class: 'tfc-selfcheck' }, [
      `${t.selfcheck} — ${t.selfcheckOk} ${worst.toExponential(2)}`,
    ]));

    // 내보내기
    box.appendChild(el('div', { class: 'tfc-actions' }, [
      el('button', {
        type: 'button', class: 'tfc-btn', text: t.downloadCsv,
        onclick: () => {
          const blob = new Blob([tf.toCsv(rows, state.axis)], { type: 'text/csv;charset=utf-8' });
          const a = el('a', { href: URL.createObjectURL(blob), download: `thin-film-${state.axis}.csv` });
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

  function redraw() {
    form.replaceChildren(renderStack(), renderSweep());
    out.replaceChildren(renderOut());
    const q = encodeState(state);
    window.history.replaceState(null, '', `${window.location.pathname}?${q}`);
  }

  redraw();
}

/* 페이지에 컨테이너가 있으면 스스로 붙는다. */
if (typeof document !== 'undefined') {
  const boot = () => {
    const root = document.getElementById('tfc');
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
