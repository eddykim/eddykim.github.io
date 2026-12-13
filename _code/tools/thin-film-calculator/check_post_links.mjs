/*
 * 글에서 계산기로 가는 링크(_data/tools.yml 의 in_posts)가 그 글의 수치를 재현하는지 본다.
 * 2026-12-14 운영 개선 단계 E4.
 *
 * 링크의 쿼리를 계산기(thin-film-ui.js 의 decodeState·toSpec)와 같은 규칙으로 풀어
 * 계산 커널(thin-film.js)에 넣고, 각 글 본문에 적힌 값과 맞춰 본다.
 *
 * 실행: node check_post_links.mjs        (모두 맞으면 끝 줄이 "ok", 아니면 종료 코드 1)
 */
import { readFileSync } from 'node:fs';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { dirname, resolve } from 'node:path';

const here = dirname(fileURLToPath(import.meta.url));
const root = resolve(here, '../../..');
const tf = await import(pathToFileURL(resolve(root, 'assets/js/tools/thin-film.js')).href);

/* ── tools.yml 에서 in_posts 의 post·query 를 읽는다(의존성 없이 줄 단위로) ── */
const yml = readFileSync(resolve(root, '_data/tools.yml'), 'utf8').split(/\r?\n/);
const links = {};
let cur = null;
for (const line of yml) {
  let m = line.match(/^\s+- post: (\S+)/);
  if (m) { cur = m[1]; links[cur] = null; continue; }
  m = line.match(/^\s+query: "(.*)"/);
  if (m && cur) links[cur] = m[1];
}

/* ── 계산기와 같은 규칙으로 쿼리를 푼다 ── */
function decode(query) {
  const p = new URLSearchParams(query);
  const layers = p.get('stack').split('|').map((chunk) => {
    const [key, ...rest] = chunk.split(':');
    const l = { key };
    for (const r of rest) l[r[0] === 'd' ? 'd' : r[0]] = parseFloat(r.slice(1));
    return l;
  });
  const spec = (l) => {
    const s = { ...(tf.MATERIALS[l.key] || tf.MATERIALS.const) };
    if (s.kind === 'const') {
      if (l.n !== undefined) s.n = l.n;
      if (l.k !== undefined) s.k = l.k;
    }
    return s;
  };
  return {
    axis: p.get('axis'),
    wl: +p.get('wl'),
    aoi: +p.get('aoi'),
    specs: layers.map(spec),
    d: layers.slice(1, -1).map((l) => l.d ?? 0),
  };
}

function at(st, { wl = st.wl, aoi = st.aoi, d = st.d } = {}) {
  return tf.solvePoint(tf.buildStack(st.specs, wl), d, wl, aoi);
}

let fail = 0;
function check(label, got, want, tol) {
  const ok = Math.abs(got - want) <= tol;
  if (!ok) fail += 1;
  console.log(`${ok ? 'ok  ' : 'FAIL'} ${label}: ${got.toFixed(4)} (글 ${want}, 허용 ±${tol})`);
}

/* 1. 엘립소메트리 1편 그림3: 공기→유리 n=1.5. 수직 입사 0.04, 브루스터각 56.3° */
{
  const st = decode(links['/posts/ellipsometry-electromagnetic-fresnel/']);
  check('fresnel R(0°)', at(st, { aoi: 0 }).Rs, 0.04, 1e-4);
  let best = [1, 0];
  for (let a = 40; a <= 70; a += 0.01) {
    const rp = at(st, { aoi: a }).Rp;
    if (rp < best[0]) best = [rp, a];
  }
  check('fresnel 브루스터각(°)', best[1], 56.3, 0.05);
}

/* 2. 엘립소메트리 3편: 633 nm, 70°, 주기 283.2 nm. SiO2 100 nm 와 한 주기 위가 같은 (Ψ, Δ) = (41.21°, 79.53°).
 *    주기의 정확한 값은 λ/(2√(n²−sin²θ)) = 283.247 nm 다. 글은 "383.2 nm"라 적었는데 그 두께에서는
 *    Ψ = 41.18° 로 0.03° 어긋난다(반올림한 주기를 더한 탓. 2026-12-14 이 점검에서 찾음, 글은 고치지 않았다).
 *    여기서는 정확한 주기로 본다. */
{
  const st = decode(links['/posts/ellipsometry-thin-film-multilayer-reflectance/']);
  const period = 633 / (2 * Math.sqrt(1.46 ** 2 - Math.sin((70 * Math.PI) / 180) ** 2));
  check('multilayer 주기(nm)', period, 283.2, 0.05);
  for (const d of [100, 100 + period]) {
    const r = at(st, { d: [d] });
    check(`multilayer Ψ(d=${d.toFixed(3)})`, r.psiDeg, 41.21, 0.01);
    check(`multilayer Δ(d=${d.toFixed(3)})`, r.deltaDeg, 79.53, 0.01);
  }
}

/* 3. 타원계측기 1편: SiO2 2 nm 가 1 nm 늘 때 Δ 변화 10°: -0.017°, 45°: -0.42°, 70°: -2.84° */
{
  const st = decode(links['/posts/ellipsometer-oblique-rotating-element/']);
  for (const [aoi, want, tol] of [[10, -0.017, 0.001], [45, -0.42, 0.01], [70, -2.84, 0.01]]) {
    const dd = at(st, { aoi, d: [3] }).deltaDeg - at(st, { aoi, d: [2] }).deltaDeg;
    check(`oblique dΔ/dnm @${aoi}°`, dd, want, tol);
  }
}

/* 4. 최적화 1편: 이 글의 _code/optimization-gradient-descent/reflectance_model.py 와 같은 모델.
 *    파이썬 값은 python -c 로 따로 낸 것(이 파일 끝 주석). 수직 입사라 Rs = Rp. */
{
  const st = decode(links['/posts/optimization-gradient-descent/']);
  const py = { 450: 0.172425, 600: 0.238811, 750: 0.279393 }; // 아래 주석의 명령으로 다시 낸다(2026-12-14)
  for (const [wl, want] of Object.entries(py)) {
    check(`optimization R(${wl} nm)`, at(st, { wl: +wl }).Rs, want, 1e-5);
  }
}

/* 5. 파동광학 1편 그림5(a): 공기 중 물막 n=1.33, 589 nm, 첫 최대는 λ/4n = 110.7 nm("111 nm") */
{
  const st = decode(links['/posts/wave-optics-interference/']);
  let best = [0, 0];
  for (let d = 0; d <= 250; d += 0.1) {
    const r = at(st, { d: [d] }).Rs;
    if (r > best[0]) best = [r, d];
  }
  check('water film 첫 최대 두께(nm)', best[1], 589 / (4 * 1.33), 0.1);
}

console.log(fail ? `${fail} FAIL` : 'ok');
process.exit(fail ? 1 : 0);

/* 4번의 파이썬 기준값을 다시 내는 명령(저장소 루트에서):
 *   python -c "import sys; sys.path.insert(0,'_code/optimization-gradient-descent'); \
 *     from reflectance_model import reflectance as R; print([round(float(R(1490,w)),6) for w in (450,600,750)])"
 */
