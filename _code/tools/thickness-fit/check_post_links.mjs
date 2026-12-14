/*
 * 글에서 두께 피팅 도구로 가는 링크(_data/tools.yml 의 thickness-fit in_posts)가 그 글의 수치를
 * 재현하는지 본다. 2026-12-14 운영 개선 단계 F.
 *
 * 최적화 방법론 1~5편은 모두 같은 합성 데이터를 쓰고, 링크는 모두 그 예제(example=sio2-1490)를 연다.
 *   · 다섯 편의 링크가 모두 그 예제를 여는가
 *   · 예제의 구조가 글의 모델과 같은가: 노이즈 없는 반사율을 파이썬(글의 reflectance_model.py)과 대조
 *     (단계 E 에서 계산기 쪽 점검에 있던 기준값 셋을 그대로 옮겼다)
 *   · 예제를 화면과 같은 설정으로 맞추면 글의 수가 나오는가: 1490.12 nm(1·2·3·5편),
 *     이웃 골짜기 1293 nm·1689 nm 와 그 J = SSR/2 = 0.867·1.059(1·4편), 노이즈 바닥 J = 0.0024(1편)
 *
 * 실행: node check_post_links.mjs        (모두 맞으면 끝 줄이 "ok", 아니면 종료 코드 1)
 */
import { readFileSync } from 'node:fs';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { dirname, resolve } from 'node:path';

const here = dirname(fileURLToPath(import.meta.url));
const root = resolve(here, '../../..');
const tf = await import(pathToFileURL(resolve(root, 'assets/js/tools/thin-film.js')).href);
const fit = await import(pathToFileURL(resolve(root, 'assets/js/tools/thickness-fit.js')).href);

// 화면 모듈은 document 가 없으면 스스로 붙지 않는다. 예제 정의만 읽는다.
const { EXAMPLES } = await import(pathToFileURL(resolve(root, 'assets/js/tools/thickness-fit-ui.js')).href);

let fail = 0;
function check(label, ok, detail) {
  if (!ok) fail += 1;
  console.log(`${ok ? 'ok  ' : 'FAIL'} ${label}: ${detail}`);
}
const near = (label, got, want, tol) => check(label, Math.abs(got - want) <= tol, `${got.toFixed(6)} (글 ${want}, 허용 ±${tol})`);

/* ── tools.yml 에서 thickness-fit 의 in_posts 를 읽는다(의존성 없이 줄 단위로) ── */
const yml = readFileSync(resolve(root, '_data/tools.yml'), 'utf8').split(/\r?\n/);
const links = {};
let tool = null;
let cur = null;
for (const line of yml) {
  let m = line.match(/^- id: (\S+)/);
  if (m) { tool = m[1]; cur = null; continue; }
  if (tool !== 'thickness-fit') continue;
  m = line.match(/^\s+- post: (\S+)/);
  if (m) { cur = m[1]; links[cur] = null; continue; }
  m = line.match(/^\s+query: "(.*)"/);
  if (m && cur) links[cur] = m[1];
}

const posts = [
  'optimization-gradient-descent', 'optimization-newton-gauss-newton', 'optimization-levenberg-marquardt',
  'optimization-global-heuristics', 'optimization-nn-regression',
];
for (const slug of posts) {
  const q = links[`/posts/${slug}/`];
  check(`${slug} 링크`, q === 'example=sio2-1490', q ?? '없음');
}

/* ── 예제의 구조가 글의 모델과 같은가 ── */
const ex = EXAMPLES['sio2-1490'];
const state = ex.state();
const specs = state.layers.map(fit.toSpec);
// 파이썬 값(저장소 루트에서):
//   python -c "import sys; sys.path.insert(0,'_code/optimization-gradient-descent'); \
//     from reflectance_model import reflectance as R; print([round(float(R(1490,w)),6) for w in (450,600,750)])"
const py = { 450: 0.172425, 600: 0.238811, 750: 0.279393 };
for (const [wl, want] of Object.entries(py)) {
  const r = tf.solvePoint(tf.buildStack(specs, +wl), [1490], +wl, state.aoi);
  near(`예제 구조의 R(${wl} nm, d = 1490)`, (r.Rs + r.Rp) / 2, want, 1e-6);
}

/* ── 예제를 맞추면 글의 수가 나오는가 ── */
const table = fit.parseTable(readFileSync(resolve(root, `.${ex.url}`), 'utf8'));
const data = fit.pickData(table, fit.guessColumns(table.header, table.ncols, state), state.mode);
const r = fit.fit(state, data);
near('두께(nm), 1·2·3·5편의 1490.12', r.params[0].value, 1490.12, 0.005);
near('노이즈 바닥 J = SSR/2, 1편의 0.0024', r.ssr / 2, 0.0024, 0.00005);
for (const [d, j] of [[1293, 0.867], [1689, 1.059]]) {
  const hit = r.candidates.find((c) => Math.abs(c.p[0] - d) < 1);
  check(`이웃 골짜기 ${d} nm, 4편의 J = ${j}`, !!hit && Math.abs(hit.ssr / 2 - j) < 0.0005,
    hit ? `${hit.p[0].toFixed(2)} nm, J = ${(hit.ssr / 2).toFixed(4)}` : '못 찾음');
}

console.log(fail ? `${fail} FAIL` : 'ok');
process.exit(fail ? 1 : 0);
