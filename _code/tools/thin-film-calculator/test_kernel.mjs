/*
 * JS 계산 커널을 파이썬 기준표와 맞춰 본다.
 *
 *   기준표: reference.json  (make_reference.py 가 쓴다. 파이썬 로아드·TMM·SMM 합의값)
 *   대상  : assets/js/tools/thin-film.js  의 로아드 경로와 TMM 경로 둘 다
 *
 * 실행: node test_kernel.mjs
 * 통과 조건: 복소 반사계수의 절대오차 < 1e-9, Psi·Delta 의 각도 오차 < 1e-7 deg
 *
 * 한계를 하나 적어 둔다. 기준점 대부분은 1e-13 아래에서 맞지만, 전반사의
 * 임계각(유리 n=1.5 -> 공기, asin(1/1.5) = 41.8103149 deg) 바로 그 점에서만
 * 7e-11 쯤으로 벌어진다. 그 자리에서 1 - sin^2(theta) 가 0 에 붙어 제곱근이
 * 자리수 소실을 키우기 때문이고, 식 자체의 조건수 문제다. 구현의 잘못이 아니라
 * 임계각 바로 위아래의 값을 믿지 말라는 뜻이어서, 한계값을 1e-9 로 두었다.
 */
import { readFileSync } from 'node:fs';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { dirname, resolve } from 'node:path';

const here = dirname(fileURLToPath(import.meta.url));
const KERNEL = resolve(here, '../../../assets/js/tools/thin-film.js');
const REF = resolve(here, 'reference.json');

const {
  C, csub, cabs, solvePoint, selfCheck, sellmeier, cauchy, MATERIALS, sweep, toCsv,
} = await import(pathToFileURL(KERNEL).href);

const ref = JSON.parse(readFileSync(REF, 'utf8'));

const TOL_R = 1e-9;      // 복소 반사계수
const TOL_ANG = 1e-7;    // 각도[deg]

/** Delta 는 ±180 에서 감기므로 감김을 고려해 잰다. */
const angGap = (a, b) => {
  let d = Math.abs(a - b) % 360;
  if (d > 180) d = 360 - d;
  return d;
};

let worstR = 0;
let worstAng = 0;
let worstSelf = 0;
let nPoints = 0;
const failures = [];

for (const method of ['rouard', 'tmm']) {
  for (const cs of ref.cases) {
    for (const row of cs.rows) {
      const nList = row.n.map(([re, im]) => C(re, im));
      const got = solvePoint(nList, cs.d, row.wl, row.aoi, method);

      const gR = Math.max(
        cabs(csub(got.rs, C(row.rs[0], row.rs[1]))),
        cabs(csub(got.rp, C(row.rp[0], row.rp[1]))),
      );
      const gA = Math.max(
        angGap(got.psiDeg, row.psi_deg),
        angGap(got.deltaDeg, row.delta_deg),
      );
      worstR = Math.max(worstR, gR);
      worstAng = Math.max(worstAng, gA);
      if (method === 'rouard') {
        worstSelf = Math.max(worstSelf, selfCheck(nList, cs.d, row.wl, row.aoi));
        nPoints += 1;
      }
      if (gR > TOL_R || gA > TOL_ANG) {
        failures.push(
          `${method} ${cs.name} wl=${row.wl} aoi=${row.aoi}  dr=${gR.toExponential(2)} dang=${gA.toExponential(2)}`,
        );
      }
    }
  }
}

// 분산식 계수가 파이썬 쪽과 같은 값인지 본다.
const fs = ref.dispersion.fused_silica_sellmeier;
const mine = MATERIALS['fused-silica'];
const coeffSame = fs.B.every((b, i) => b === mine.B[i]) && fs.C.every((c, i) => c === mine.C[i]);
if (!coeffSame) failures.push('용융실리카 Sellmeier 계수가 파이썬 기준과 다르다');
const cex = ref.dispersion.cauchy_example;
const cauchyAt633 = cauchy(633, cex.A, cex.B, cex.C);

// CSV 머리줄: 세 축 모두에서 열 이름이 겹치지 않고, 줄 수가 점 개수 + 1 인지 본다.
// (2026-12-10 첫 열과 둘째 열이 둘 다 wavelength_nm 이던 것을 실물에서 찾았다)
for (const axis of ['wavelength', 'aoi', 'thickness']) {
  const rows = sweep({
    axis, from: axis === 'wavelength' ? 400 : axis === 'aoi' ? 0 : 0,
    to: axis === 'wavelength' ? 800 : axis === 'aoi' ? 80 : 500, points: 5,
    materials: [
      { kind: 'const', n: 1 }, { kind: 'const', n: 1.46 }, { kind: 'const', n: 3.88, k: 0.02 },
    ],
    thickness: [300], wlNm: 633, aoiDeg: 70,
  });
  const lines = toCsv(rows, axis).replace(/^﻿/, '').trimEnd().split('\n');
  const head = lines[0].split(',');
  const dup = head.filter((h, i) => head.indexOf(h) !== i);
  if (dup.length) failures.push(`CSV(${axis}) 열 이름이 겹친다: ${dup.join(', ')}`);
  if (!head[0].startsWith('sweep_')) failures.push(`CSV(${axis}) 첫 열 이름이 sweep_ 로 시작하지 않는다: ${head[0]}`);
  if (lines.length !== 6) failures.push(`CSV(${axis}) 줄 수가 ${lines.length}다(머리줄 + 5)`);
  if (lines.slice(1).some((l) => l.split(',').length !== head.length)) failures.push(`CSV(${axis}) 열 수가 머리줄과 다른 줄이 있다`);
}

console.log(`기준점 ${nPoints}개 × 두 경로(로아드·TMM)`);
console.log(`  복소 반사계수 최대 오차 : ${worstR.toExponential(3)}   (한계 ${TOL_R.toExponential(0)})`);
console.log(`  Psi·Delta 최대 오차     : ${worstAng.toExponential(3)} deg (한계 ${TOL_ANG.toExponential(0)})`);
console.log(`  브라우저 자기점검(로아드 vs TMM) 최대 차이 : ${worstSelf.toExponential(3)}`);
console.log(`  분산식 점검: 용융실리카 n(633nm) = ${sellmeier(633, fs.B, fs.C).toFixed(9)} (계수 일치 ${coeffSame ? 'OK' : '어긋남'})`);
console.log(`              Cauchy n(633nm)     = ${cauchyAt633.toFixed(9)}`);

if (failures.length) {
  console.error(`\n어긋난 점 ${failures.length}개:`);
  failures.slice(0, 20).forEach((f) => console.error(`  ${f}`));
  process.exit(1);
}
console.log('\n통과.');
