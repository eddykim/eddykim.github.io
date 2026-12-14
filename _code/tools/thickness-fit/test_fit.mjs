/*
 * 두께 피팅 코어(assets/js/tools/thickness-fit.js)를 독립 기준값과 대조한다.
 *
 * 기준값 reference.json 은 cross_check.py 가 numpy 전달행렬 + scipy least_squares 로 만들었다.
 * 보는 것
 *   · 사례 A·B·C: 해가 기준 해와 σ의 1/100 안에서 같은가, σ가 2 % 안에서 같은가, SSR 이 같은가
 *   · 사례 A: 최적화 1편의 답 1490.12 nm 를 내는가, 지형의 이웃 최소(1293, 1689 nm)를 찾는가, 모호하다고 하지 않는가
 *   · 단일 파장·단일 입사각 Ψ·Δ: 두께가 주기 283.25 nm 만큼 다른 두 해를 찾고 모호하다고 알리는가
 *   · 표 읽기: 예제 CSV(주석·머리줄), 계산기 CSV 내보내기의 열 짐작과 왕복
 *
 * 실행: node test_fit.mjs
 */
import { readFileSync } from 'node:fs';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { dirname, resolve } from 'node:path';

const here = dirname(fileURLToPath(import.meta.url));
const repo = resolve(here, '../../..');
const fitMod = await import(pathToFileURL(resolve(repo, 'assets/js/tools/thickness-fit.js')).href);
const tf = await import(pathToFileURL(resolve(repo, 'assets/js/tools/thin-film.js')).href);
const ref = JSON.parse(readFileSync(resolve(here, 'reference.json'), 'utf8'));

let fails = 0;
let count = 0;
function check(name, ok, detail = '') {
  count += 1;
  if (!ok) fails += 1;
  console.log(`${ok ? 'ok  ' : 'FAIL'} ${name}${detail ? `  — ${detail}` : ''}`);
}

/* ── 사례 A·B·C ─────────────────────────────────────────────────────────── */

for (const c of ref.cases) {
  const t0 = performance.now();
  const r = fitMod.fit(c.setup, c.data);
  const ms = performance.now() - t0;
  const e = c.expect;
  const names = r.params.map((q) => q.field);

  r.params.forEach((q, j) => {
    const dv = Math.abs(q.value - e.params[j]);
    check(`${c.id} ${names[j]} 값`, dv < 0.01 * e.sigma[j],
      `JS ${q.value.toPrecision(10)}, scipy ${e.params[j].toPrecision(10)}, 차 ${dv.toExponential(2)} (σ의 ${(dv / e.sigma[j]).toExponential(1)})`);
    const ds = Math.abs(q.sigma / e.sigma[j] - 1);
    check(`${c.id} ${names[j]} σ`, ds < 0.02,
      `JS ${q.sigma.toPrecision(5)}, scipy ${e.sigma[j].toPrecision(5)} (${(100 * ds).toFixed(3)} %)`);
  });
  check(`${c.id} SSR`, Math.abs(r.ssr / e.ssr - 1) < 1e-6,
    `JS ${r.ssr.toPrecision(10)}, scipy ${e.ssr.toPrecision(10)}`);
  check(`${c.id} N·자유도`, r.n === e.n && r.dof === e.dof, `N ${r.n}, dof ${r.dof}`);
  if (r.corr && e.corr.length > 1) {
    let worst = 0;
    r.corr.forEach((row, i) => row.forEach((v, j) => { worst = Math.max(worst, Math.abs(v - e.corr[i][j])); }));
    check(`${c.id} 상관 행렬`, worst < 1e-3, `최대 차 ${worst.toExponential(2)}`);
  }
  check(`${c.id} 모호하지 않음`, !r.ambiguous, `다음 해와의 SSR 비 ${r.ssrRatio.toPrecision(4)}`);
  console.log(`     (${c.id}: LM 출발 ${r.candidates.length}곳, 지형 ${r.landscape ? r.landscape.x.length : 0}점, ${ms.toFixed(0)} ms)`);

  if (c.id === 'A') {
    const d = r.params[0].value;
    check('A 글의 답 1490.12 nm', d.toFixed(2) === e.post_value_nm.toFixed(2), `${d.toFixed(4)} nm`);
    for (const m of e.local_minima) {
      const hit = r.candidates.find((k) => Math.abs(k.p[0] - m.d) < 0.05);
      check(`A 지형의 최소 ${m.d.toFixed(2)} nm`, !!hit && Math.abs(hit.ssr / m.ssr - 1) < 1e-6,
        hit ? `JS ${hit.p[0].toFixed(3)} nm, SSR ${hit.ssr.toPrecision(6)} (scipy ${m.ssr.toPrecision(6)})` : '못 찾음');
    }
  }
}

/* ── 단일 파장·단일 입사각: 모호성 ─────────────────────────────────────── */
{
  const layers = [
    { key: 'air' },
    { key: 'const', n: 1.46, k: 0, d: 150, fit: ['d'] },
    { key: 'const', n: 3.88, k: 0.02 },
  ];
  const truth = tf.solvePoint(
    tf.buildStack(layers.map(fitMod.toSpec), 633), [100], 633, 70,
  );
  const setup = { mode: 'PD', axis: 'aoi', wl: 633, aoi: 70, layers, scan: [0, 600] };
  const data = { x: [70], y1: [truth.psiDeg], y2: [truth.deltaDeg] };
  const r = fitMod.fit(setup, data);
  const ds = [r.params[0].value, r.runnerUp ? r.runnerUp.p[0] : NaN].sort((a, b) => a - b);
  const period = 633 / (2 * Math.sqrt(1.46 ** 2 - Math.sin((70 * Math.PI) / 180) ** 2));
  check('단일 점 Ψ·Δ: 모호하다고 알림', r.ambiguous, `SSR 비 ${r.ssrRatio.toPrecision(3)}`);
  check('단일 점 Ψ·Δ: 두 해의 간격이 주기', Math.abs(ds[1] - ds[0] - period) < 1e-3,
    `${ds[0].toFixed(3)}, ${ds[1].toFixed(3)} nm, 간격 ${(ds[1] - ds[0]).toFixed(4)} (주기 ${period.toFixed(4)})`);
}

/* ── 같은 데이터를 여러 입사각으로 재면 모호성이 풀린다 ───────────────── */
{
  const layers = [
    { key: 'air' },
    { key: 'const', n: 1.46, k: 0, d: 150, fit: ['d'] },
    { key: 'const', n: 3.88, k: 0.02 },
  ];
  const aois = tf.linspace(45, 75, 31);
  const specs = layers.map(fitMod.toSpec);
  const pts = aois.map((a) => tf.solvePoint(tf.buildStack(specs, 633), [100], 633, a));
  const setup = { mode: 'PD', axis: 'aoi', wl: 633, aoi: 70, layers, scan: [0, 600] };
  const r = fitMod.fit(setup, { x: aois, y1: pts.map((p) => p.psiDeg), y2: pts.map((p) => p.deltaDeg) });
  check('입사각 31점 Ψ·Δ: 100 nm 를 되찾음', Math.abs(r.params[0].value - 100) < 1e-6,
    `${r.params[0].value.toFixed(8)} nm`);
  check('입사각 31점 Ψ·Δ: 모호하지 않음', !r.ambiguous, `SSR 비 ${r.ssrRatio.toExponential(2)}`);
}

/* ── 해가 훑은 범위 끝에 붙으면 알린다 ───────────────────────────────── */
{
  const c = ref.cases[0];
  const narrow = { ...c.setup, scan: [1500, 1600] };
  const r = fitMod.fit(narrow, c.data);
  check('범위 1500~1600 nm: 해가 아래 끝에 붙었다고 알림', r.atBound && Math.abs(r.params[0].value - 1500) < 1e-9,
    `${r.params[0].value} nm`);
  const wide = fitMod.fit({ ...c.setup, scan: [1400, 1600] }, c.data);
  check('범위 1400~1600 nm: 알리지 않음', !wide.atBound, `${wide.params[0].value.toFixed(3)} nm`);
  const zero = fitMod.fit({ ...c.setup, scan: [0, 1300] }, c.data);
  check('범위 0~1300 nm: 이웃 최소 1293 nm, 끝이 아니므로 알리지 않음', !zero.atBound && Math.abs(zero.params[0].value - 1293.125) < 0.01,
    `${zero.params[0].value.toFixed(3)} nm`);
}

/* ── 표 읽기 ────────────────────────────────────────────────────────────── */
{
  const text = readFileSync(resolve(repo, 'assets/files/tools/thickness-fit/sio2-1490-synthetic.csv'), 'utf8');
  const t = fitMod.parseTable(text);
  const cols = fitMod.guessColumns(t.header, t.ncols, { mode: 'R', axis: 'wavelength', pol: 'u' });
  const d = fitMod.pickData(t, cols, 'R');
  const a = ref.cases[0].data;
  const same = d.x.length === a.x.length
    && d.x.every((v, i) => Math.abs(v - a.x[i]) < 1e-6) && d.y1.every((v, i) => Math.abs(v - a.y1[i]) < 1e-9);
  check('예제 CSV: 주석·머리줄을 넘기고 300점을 읽음', same && t.header?.join(',') === 'wavelength_nm,R',
    `${t.rows.length}줄, 머리 ${t.header}, 열 ${JSON.stringify(cols)}`);
}
{
  // 계산기 CSV 내보내기를 그대로 붙여 넣는 경우
  const layers = [
    { key: 'air' },
    { key: 'sio2-flat', d: 300, fit: ['d'] },
    { key: 'si-633' },
  ];
  const rows = tf.sweep({
    axis: 'wavelength', from: 400, to: 1000, points: 301,
    materials: layers.map(fitMod.toSpec), thickness: [300], wlNm: 633, aoiDeg: 70,
  });
  const csv = tf.toCsv(rows, 'wavelength');
  const t = fitMod.parseTable(csv);
  const pd = fitMod.guessColumns(t.header, t.ncols, { mode: 'PD', axis: 'wavelength' });
  check('계산기 CSV: Ψ·Δ 열 짐작', t.header[pd.x] === 'sweep_wavelength_nm' && t.header[pd.y1] === 'psi_deg' && t.header[pd.y2] === 'delta_deg',
    `${t.header[pd.x]}, ${t.header[pd.y1]}, ${t.header[pd.y2]}`);
  const rp = fitMod.guessColumns(t.header, t.ncols, { mode: 'R', axis: 'wavelength', pol: 'p' });
  check('계산기 CSV: Rp 열 짐작', t.header[rp.y1] === 'Rp', t.header[rp.y1]);

  layers[1].d = 260;
  const setup = { mode: 'PD', axis: 'wavelength', wl: 633, aoi: 70, layers, scan: [0, 1000] };
  const r = fitMod.fit(setup, fitMod.pickData(t, pd, 'PD'));
  check('계산기 CSV 왕복: 300 nm 를 되찾음', Math.abs(r.params[0].value - 300) < 1e-5,
    `${r.params[0].value.toFixed(8)} nm, SSR ${r.ssr.toExponential(2)}`);
}
{
  const t = fitMod.parseTable('lambda\tpsi\tdelta\n500\t30\t100\nbad line here\n600\t31\t101\n');
  check('탭 구분·중간의 깨진 줄', t.rows.length === 2 && t.skipped === 1 && t.header.length === 3,
    `${t.rows.length}줄, 건너뜀 ${t.skipped}`);
}

console.log(`\n${count - fails}/${count} 통과`);
process.exit(fails ? 1 : 0);
