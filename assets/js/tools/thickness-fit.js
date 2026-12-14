/*!
 * 박막 두께 피팅 — 계산 코어
 *
 * 측정한 반사율 R 이나 타원계측량 Psi·Delta 에서 박막 두께(와 고른 광학상수)를 찾는다.
 * 순방향 계산은 계산기와 같은 커널(thin-film.js)을 그대로 쓴다. 부호 규약도 같다.
 *
 * 절차
 *   1. 첫 자유 두께를 격자로 훑어 잔차제곱합(SSR) 지형을 그린다.
 *   2. 지형의 국소 최소 몇 곳과 사용자가 넣은 초기값에서 Levenberg-Marquardt 를 각각 출발한다.
 *   3. SSR 이 가장 작은 해를 고르고, 두 번째로 좋은 다른 해와 견주어 모호한지 알린다.
 *   4. 해에서 야코비안으로 공분산 s^2 (J^T J)^-1 을 구한다.
 *
 * 기준값은 _code/tools/thickness-fit/reference.json 이고, 그것은 같은 폴더의 cross_check.py 가
 * 이 파일과 겹치지 않는 경로(numpy 전달행렬 + scipy least_squares)로 만들었다.
 *
 * 의존성 없음. DOM 을 쓰지 않는다. ES 모듈.
 */
import * as tf from './thin-film.js';

/* ── 표 읽기 ───────────────────────────────────────────────────────────── */

const SPLIT = /[\s,;]+/;

/**
 * 붙여 넣은 글이나 파일 내용을 숫자 표로.
 * 쉼표·탭·세미콜론·공백을 모두 구분자로 본다. '#', '%', '//' 로 시작하는 줄과 빈 줄은 건너뛴다.
 * 숫자가 아닌 칸이 있는 줄은 표가 시작되기 전이면 머리줄로, 뒤면 건너뛴 줄로 센다.
 * 소수점은 '.' 만 받는다(쉼표 소수점은 구분자와 겹친다).
 */
export function parseTable(text) {
  const rows = [];
  let header = null;
  let skipped = 0;
  const lines = String(text).replace(/^﻿/, '').split(/\r?\n/);
  for (const raw of lines) {
    const line = raw.trim();
    if (!line || line.startsWith('#') || line.startsWith('%') || line.startsWith('//')) continue;
    const cells = line.split(SPLIT).filter((c) => c !== '');
    const nums = cells.map(Number);
    if (cells.length >= 2 && nums.every(Number.isFinite)) {
      rows.push(nums);
    } else if (rows.length === 0) {
      header = cells;
    } else {
      skipped += 1;
    }
  }
  const ncols = rows.reduce((m, r) => Math.max(m, r.length), 0);
  return { header, rows, ncols, skipped };
}

/**
 * 머리줄 이름으로 열을 짐작한다. 계산기가 내보낸 CSV(sweep_*, Rs, Rp, psi_deg, delta_deg)도 알아본다.
 * 돌려주는 값은 0부터 센 열 번호 { x, y1, y2 }.
 */
export function guessColumns(header, ncols, { mode, axis, pol }) {
  const fallback = { x: 0, y1: Math.min(1, ncols - 1), y2: Math.min(2, ncols - 1) };
  if (!header || header.length < 2) return fallback;
  const h = header.map((s) => s.toLowerCase());
  const find = (pred) => h.findIndex(pred);

  let x = axis === 'aoi'
    ? find((s) => s.startsWith('sweep_aoi') || s.includes('aoi') || s.includes('angle') || s.includes('theta'))
    : find((s) => s.startsWith('sweep_wave') || s.includes('wavelength') || s.includes('lambda') || s === 'wl' || s.startsWith('wl_'));
  if (x < 0) x = 0;

  let y1 = -1;
  let y2 = -1;
  if (mode === 'PD') {
    y1 = find((s) => s.includes('psi') && !s.includes('tan'));
    y2 = find((s) => s.includes('delta') && !s.includes('cos'));
  } else {
    const want = pol === 's' ? 'rs' : pol === 'p' ? 'rp' : null;
    if (want) y1 = find((s) => s === want);
    if (y1 < 0) y1 = find((s) => s === 'r' || s.startsWith('refl') || s === 'r_meas' || s === 'r_measured');
  }
  if (y1 < 0) y1 = x === 0 ? 1 : 0;
  if (y2 < 0) y2 = Math.min(ncols - 1, y1 + 1);
  return { x, y1, y2 };
}

/** 표에서 고른 열을 데이터로. 축 범위 밖·NaN 줄은 버린다. x 순으로 정렬한다. */
export function pickData(table, cols, mode) {
  const need = Math.max(cols.x, cols.y1, mode === 'PD' ? cols.y2 : 0);
  const pts = table.rows
    .filter((r) => r.length > need)
    .map((r) => ({ x: r[cols.x], y1: r[cols.y1], y2: mode === 'PD' ? r[cols.y2] : undefined }))
    .filter((p) => Number.isFinite(p.x) && Number.isFinite(p.y1) && (mode !== 'PD' || Number.isFinite(p.y2)));
  pts.sort((a, b) => a.x - b.x);
  return {
    x: pts.map((p) => p.x),
    y1: pts.map((p) => p.y1),
    y2: mode === 'PD' ? pts.map((p) => p.y2) : undefined,
  };
}

/* ── 모형 ──────────────────────────────────────────────────────────────── */

/** 층 하나(화면의 상태)를 커널이 쓰는 재료 지정으로. 계산기 화면과 같은 규칙이다. */
export function toSpec(layer) {
  const base = tf.MATERIALS[layer.key] || tf.MATERIALS.const;
  const spec = { ...base };
  if (spec.kind === 'const') {
    if (layer.n !== undefined) spec.n = layer.n;
    if (layer.k !== undefined) spec.k = layer.k;
  } else if (spec.kind === 'cauchy') {
    for (const f of ['A', 'B', 'C', 'k']) if (layer[f] !== undefined) spec[f] = layer[f];
  }
  return spec;
}

/** 이 층에서 맞출 수 있는 값. 주위 매질과 기판은 고정이다. */
export function fittableFields(layer) {
  const kind = (tf.MATERIALS[layer.key] || tf.MATERIALS.const).kind;
  if (kind === 'const') return ['d', 'n', 'k'];
  if (kind === 'cauchy') return ['d', 'A', 'B'];
  return ['d'];
}

/** 값마다 '보통 크기'. 수치미분 간격과 수렴 판정의 척도로 쓴다. */
const TYPICAL = { d: 10, n: 0.1, k: 0.01, A: 0.1, B: 0.001 };
/** 물리적으로 내려갈 수 없는 아래 한계. */
const LOWER = { d: 0, n: 0.01, k: 0, A: 0.01, B: -Infinity };

/** 상태 -> 자유 변수 목록. */
export function freeParams(setup) {
  const list = [];
  setup.layers.forEach((layer, i) => {
    if (i === 0 || i === setup.layers.length - 1) return;
    const allowed = fittableFields(layer);
    for (const f of layer.fit || []) {
      if (!allowed.includes(f)) continue;
      const spec = toSpec(layer);
      const v = f === 'd' ? (layer.d ?? 0) : spec[f];
      list.push({ layer: i, field: f, init: Number(v) || 0 });
    }
  });
  return list;
}

/** 변수 벡터를 층 목록에 넣은 복사본. */
function applyParams(layers, params, p) {
  const out = layers.map((l) => ({ ...l }));
  params.forEach((q, j) => { out[q.layer][q.field] = p[j]; });
  return out;
}

/** 데이터 한 점의 (파장, 입사각). */
const pointAt = (setup, x) => (setup.axis === 'aoi'
  ? { wl: setup.wl, aoi: x }
  : { wl: x, aoi: setup.aoi });

export const wrap180 = (v) => ((((v + 180) % 360) + 360) % 360) - 180;

/** 층 목록으로 데이터 점마다 모형 값을 낸다. R 모드면 [R], Ψ·Δ 모드면 [Ψ, Δ]. */
export function modelValues(setup, layers, xs) {
  const specs = layers.map(toSpec);
  const ds = layers.slice(1, -1).map((l) => l.d ?? 0);
  return xs.map((x) => {
    const { wl, aoi } = pointAt(setup, x);
    const r = tf.solvePoint(tf.buildStack(specs, wl), ds, wl, aoi);
    if (setup.mode === 'PD') return [r.psiDeg, r.deltaDeg];
    if (setup.pol === 's') return [r.Rs];
    if (setup.pol === 'p') return [r.Rp];
    return [(r.Rs + r.Rp) / 2];
  });
}

/** 잔차 벡터. Ψ·Δ 모드는 Ψ 잔차 다음에 Δ 잔차(±180° 안으로 감은 것)를 잇는다. 단위는 R 이거나 도. */
export function residuals(setup, layers, data) {
  const m = modelValues(setup, layers, data.x);
  if (setup.mode === 'PD') {
    return [
      ...m.map((v, i) => v[0] - data.y1[i]),
      ...m.map((v, i) => wrap180(v[1] - data.y2[i])),
    ];
  }
  return m.map((v, i) => v[0] - data.y1[i]);
}

const ssrOf = (r) => r.reduce((s, v) => s + v * v, 0);

/* ── 작은 선형대수 ─────────────────────────────────────────────────────── */

/** 부분 피벗 가우스 소거. 특이하면 null. */
function solve(A, b) {
  const n = b.length;
  const M = A.map((row, i) => [...row, b[i]]);
  for (let c = 0; c < n; c += 1) {
    let piv = c;
    for (let r = c + 1; r < n; r += 1) if (Math.abs(M[r][c]) > Math.abs(M[piv][c])) piv = r;
    if (!(Math.abs(M[piv][c]) > 1e-300)) return null;
    [M[c], M[piv]] = [M[piv], M[c]];
    for (let r = c + 1; r < n; r += 1) {
      const f = M[r][c] / M[c][c];
      for (let k = c; k <= n; k += 1) M[r][k] -= f * M[c][k];
    }
  }
  const x = new Array(n).fill(0);
  for (let r = n - 1; r >= 0; r -= 1) {
    let s = M[r][n];
    for (let k = r + 1; k < n; k += 1) s -= M[r][k] * x[k];
    x[r] = s / M[r][r];
  }
  return x;
}

/** 대칭 양의 정부호 행렬의 역행렬. 열마다 풀어서 만든다. 특이하면 null. */
function inverse(A) {
  const n = A.length;
  const cols = [];
  for (let j = 0; j < n; j += 1) {
    const e = new Array(n).fill(0);
    e[j] = 1;
    const x = solve(A, e);
    if (!x || !x.every(Number.isFinite)) return null;
    cols.push(x);
  }
  return A.map((_, i) => cols.map((c) => c[i]));
}

/** 중심차분 야코비안. 행은 잔차, 열은 변수. */
function jacobian(fun, p, params) {
  const r0 = fun(p);
  const J = r0.map(() => new Array(p.length).fill(0));
  for (let j = 0; j < p.length; j += 1) {
    const h = 1e-6 * Math.max(Math.abs(p[j]), TYPICAL[params[j].field] || 1);
    const a = p.slice();
    const b = p.slice();
    a[j] += h;
    b[j] -= h;
    const ra = fun(a);
    const rb = fun(b);
    for (let i = 0; i < r0.length; i += 1) J[i][j] = (ra[i] - rb[i]) / (2 * h);
  }
  return { r: r0, J };
}

function normalEq(J, r) {
  const n = J[0]?.length || 0;
  const A = Array.from({ length: n }, () => new Array(n).fill(0));
  const g = new Array(n).fill(0);
  for (let i = 0; i < J.length; i += 1) {
    const row = J[i];
    for (let a = 0; a < n; a += 1) {
      g[a] += row[a] * r[i];
      for (let b = a; b < n; b += 1) A[a][b] += row[a] * row[b];
    }
  }
  for (let a = 0; a < n; a += 1) for (let b = 0; b < a; b += 1) A[a][b] = A[b][a];
  return { A, g };
}

/* ── Levenberg-Marquardt ───────────────────────────────────────────────── */

/**
 * (J^T J + mu D) h = -J^T r,  D = diag(J^T J)  (Marquardt 의 대각 척도: 두께 nm 와 굴절률처럼
 * 크기가 다른 값을 함께 맞춰도 댐핑이 한쪽만 누르지 않는다).
 * mu 는 이득비 rho 로 조정한다(Madsen, Nielsen, Tingleff 2004, 식 3.16 의 규칙).
 */
export function levenbergMarquardt(fun, p0, params, { maxIter = 200, tau = 1e-3, bounds = null } = {}) {
  let p = p0.slice();
  const lo = params.map((q, j) => Math.max(LOWER[q.field] ?? -Infinity, bounds?.[j]?.[0] ?? -Infinity));
  const hi = params.map((q, j) => bounds?.[j]?.[1] ?? Infinity);
  const clamp = (v) => v.map((x, j) => Math.min(hi[j], Math.max(lo[j], x)));
  p = clamp(p);
  let { r, J } = jacobian(fun, p, params);
  let F = ssrOf(r) / 2;
  let { A, g } = normalEq(J, r);
  let mu = tau;
  let nu = 2;
  let iter = 0;
  let reason = 'maxIter';

  for (; iter < maxIter; iter += 1) {
    const D = A.map((row, i) => Math.max(row[i], 1e-30));
    const M = A.map((row, i) => row.map((v, j) => (i === j ? v + mu * D[i] : v)));
    const h = solve(M, g.map((v) => -v));
    if (!h) { reason = 'singular'; break; }

    const pn = clamp(p.map((v, j) => v + h[j]));
    const step = pn.map((v, j) => v - p[j]);
    const small = step.every((s, j) => Math.abs(s) <= 1e-10 * (Math.abs(p[j]) + (TYPICAL[params[j].field] || 1)));
    if (small) { reason = 'step'; break; }

    const rn = fun(pn);
    const Fn = ssrOf(rn) / 2;
    // 선형 모형이 예측한 감소량 L(0) - L(h) = 1/2 h^T (mu D h - g)
    let pred = 0;
    for (let j = 0; j < step.length; j += 1) pred += step[j] * (mu * D[j] * step[j] - g[j]);
    pred /= 2;
    const rho = pred > 0 ? (F - Fn) / pred : -1;

    if (rho > 0 && Number.isFinite(Fn)) {
      const dropRel = (F - Fn) / Math.max(F, 1e-300);
      p = pn;
      ({ r, J } = jacobian(fun, p, params));
      F = ssrOf(r) / 2;
      ({ A, g } = normalEq(J, r));
      mu *= Math.max(1 / 3, 1 - (2 * rho - 1) ** 3);
      nu = 2;
      if (dropRel < 1e-15) { reason = 'ftol'; iter += 1; break; }
    } else {
      mu *= nu;
      nu *= 2;
      if (mu > 1e16) { reason = 'stalled'; break; }
    }
  }
  return { p, r, J, ssr: 2 * F, iter, reason };
}

/* ── 전체 피팅 ─────────────────────────────────────────────────────────── */

/** 격자 간격: 가장 짧은 파장에서 그 층의 무늬 주기 lambda / (2 n cos) 의 1/12 이하. */
function gridFor(setup, layers, data, pIdx, params, scan) {
  const q = params[pIdx];
  const xs = data.x;
  let lamMin = Infinity;
  let worst = 1;
  for (const x of xs) {
    const { wl, aoi } = pointAt(setup, x);
    lamMin = Math.min(lamMin, wl);
    const N = tf.evalMaterial(toSpec(layers[q.layer]), wl);
    const n0 = tf.evalMaterial(toSpec(layers[0]), wl);
    const c = tf.cosTheta(n0, (aoi * Math.PI) / 180, N);
    worst = Math.max(worst, tf.cmul(N, c).re);
  }
  const period = lamMin / (2 * worst);
  const [lo, hi] = scan;
  const step = period / 12;
  const n = Math.min(2001, Math.max(201, Math.ceil((hi - lo) / step) + 1));
  return tf.linspace(lo, hi, n);
}

/**
 * 피팅 한 번.
 *   setup: { mode: 'R'|'PD', pol: 's'|'p'|'u', axis: 'wavelength'|'aoi', wl, aoi, layers, scan: [lo, hi] }
 *          layers[i].fit = ['d', 'n', ...]  맞출 값
 *   data:  { x, y1, y2? }
 * 돌려주는 값은 아래 return 문을 본다.
 */
export function fit(setup, data, { starts = 6, ambiguityRatio = 1.5, perfectRms = 1e-6 } = {}) {
  const params = freeParams(setup);
  const N = data.x.length * (setup.mode === 'PD' ? 2 : 1);
  if (data.x.length < 1) throw new Error('no-data');
  if (params.length === 0) throw new Error('no-free-params');
  if (N <= params.length) throw new Error('too-few-points');

  const fun = (p) => residuals(setup, applyParams(setup.layers, params, p), data);
  const p0 = params.map((q) => q.init);

  // 1. 첫 자유 두께로 지형 훑기
  const dIdx = params.findIndex((q) => q.field === 'd');
  let landscape = null;
  const seeds = [p0];
  if (dIdx >= 0 && setup.scan && setup.scan[1] > setup.scan[0]) {
    const grid = gridFor(setup, setup.layers, data, dIdx, params, setup.scan);
    const ssr = grid.map((d) => {
      const p = p0.slice();
      p[dIdx] = d;
      return ssrOf(fun(p));
    });
    landscape = { x: grid, ssr };
    const mins = [];
    for (let i = 0; i < grid.length; i += 1) {
      const left = i === 0 ? Infinity : ssr[i - 1];
      const right = i === grid.length - 1 ? Infinity : ssr[i + 1];
      if (ssr[i] <= left && ssr[i] <= right) mins.push(i);
    }
    mins.sort((a, b) => ssr[a] - ssr[b]);
    for (const i of mins.slice(0, starts)) {
      const p = p0.slice();
      p[dIdx] = grid[i];
      seeds.push(p);
    }
  }

  // 2. 출발점마다 LM. 훑은 두께는 훑은 범위 안에 묶는다(범위 밖의 해는 사용자가 범위를 넓혀 찾는다).
  const bounds = params.map((_, j) => (j === dIdx && landscape ? [setup.scan[0], setup.scan[1]] : null));
  const runs = seeds.map((s) => ({ start: s, ...levenbergMarquardt(fun, s, params, { bounds }) }));
  runs.sort((a, b) => a.ssr - b.ssr);
  const best = runs[0];

  // 3. 불확도
  const dof = N - params.length;
  const s2 = best.ssr / dof;
  const { A } = normalEq(best.J, best.r);
  const inv = inverse(A);
  const cov = inv ? inv.map((row) => row.map((v) => v * s2)) : null;
  const sigma = cov ? cov.map((row, i) => Math.sqrt(Math.max(row[i], 0))) : params.map(() => NaN);
  const corr = cov ? cov.map((row, i) => row.map((v, j) => v / (sigma[i] * sigma[j]))) : null;

  // 4. 다른 해 가운데 가장 좋은 것 (두께가 σ의 세 배와 1 nm 가운데 큰 것보다 멀면 다른 해로 본다)
  let runnerUp = null;
  if (dIdx >= 0) {
    const tol = Math.max(1, 3 * (Number.isFinite(sigma[dIdx]) ? sigma[dIdx] : 0));
    runnerUp = runs.find((r) => Math.abs(r.p[dIdx] - best.p[dIdx]) > tol) || null;
  }
  const ratio = runnerUp ? runnerUp.ssr / Math.max(best.ssr, 1e-300) : Infinity;
  // 노이즈 없는 데이터면 두 해의 SSR 이 모두 0 근처라 비가 뜻이 없다. 잔차 RMS 가 perfectRms 아래면 둘 다 완전히 맞은 것으로 본다.
  const perfect = runnerUp ? runnerUp.ssr <= N * perfectRms ** 2 : false;
  // 해가 훑은 범위 끝에 붙었으면 범위 밖에 더 나은 해가 있을 수 있다. 아래 끝 0 nm 는 물리적 한계라 빼고 본다.
  const atBound = Boolean(landscape && dIdx >= 0 && (
    Math.abs(best.p[dIdx] - setup.scan[1]) < 1e-9
    || (setup.scan[0] > 0 && Math.abs(best.p[dIdx] - setup.scan[0]) < 1e-9)));

  const fitted = applyParams(setup.layers, params, best.p);
  const res = best.r;
  const half = data.x.length;
  return {
    params: params.map((q, j) => ({ ...q, value: best.p[j], sigma: sigma[j] })),
    layers: fitted,
    ssr: best.ssr,
    n: N,
    dof,
    s: Math.sqrt(s2),
    rms: setup.mode === 'PD'
      ? {
        psi: Math.sqrt(ssrOf(res.slice(0, half)) / half),
        delta: Math.sqrt(ssrOf(res.slice(half)) / half),
      }
      : { R: Math.sqrt(best.ssr / half) },
    corr,
    singular: !cov,
    iter: best.iter,
    reason: best.reason,
    residuals: res,
    landscape,
    candidates: runs.map((r) => ({ p: r.p, ssr: r.ssr, iter: r.iter })),
    runnerUp: runnerUp ? { p: runnerUp.p, ssr: runnerUp.ssr } : null,
    ssrRatio: ratio,
    ambiguous: ratio < ambiguityRatio || perfect,
    atBound,
    dIndex: dIdx,
  };
}

/** 데이터·피팅·잔차를 CSV 로. 엑셀이 UTF-8 로 열게 BOM 을 붙인다. */
export function resultCsv(setup, data, result) {
  const xName = setup.axis === 'aoi' ? 'aoi_deg' : 'wavelength_nm';
  const m = modelValues(setup, result.layers, data.x);
  const fmt = (v) => (Number.isFinite(v) ? v.toPrecision(10) : '');
  const head = setup.mode === 'PD'
    ? [xName, 'psi_data_deg', 'delta_data_deg', 'psi_fit_deg', 'delta_fit_deg', 'psi_resid_deg', 'delta_resid_deg']
    : [xName, 'R_data', 'R_fit', 'R_resid'];
  const body = data.x.map((x, i) => (setup.mode === 'PD'
    ? [x, data.y1[i], data.y2[i], m[i][0], m[i][1], m[i][0] - data.y1[i], wrap180(m[i][1] - data.y2[i])]
    : [x, data.y1[i], m[i][0], m[i][0] - data.y1[i]]).map(fmt).join(','));
  const notes = result.params.map((q) => `# fit ${q.field} (layer ${q.layer}) = ${fmt(q.value)} +/- ${fmt(q.sigma)}`);
  return `﻿${notes.join('\n')}\n# SSR = ${fmt(result.ssr)}, N = ${result.n}, dof = ${result.dof}\n${head.join(',')}\n${body.join('\n')}\n`;
}
