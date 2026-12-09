/*!
 * 박막 반사·타원계측 계산기 — 계산 커널
 *
 * 부호 규약은 이 블로그의 엘립소메트리 시리즈와 같다.
 *   · 복소굴절률  N = n - i k        (흡수는 허수부가 음수)
 *   · r_s = (Na cos_a - Nb cos_b) / (Na cos_a + Nb cos_b)
 *   · r_p = (Nb cos_a - Na cos_b) / (Nb cos_a + Na cos_b)     (Fresnel 규약)
 *   · rho = r_p / r_s,  Psi = atan|rho|,  Delta = arg(rho)
 *
 * 같은 값을 두 경로로 구한다: 로아드 재귀(rouardR)와 전달행렬법(tmmR).
 * 기준값은 _code/tools/thin-film-calculator/reference.json 이고, 그것은
 * _code/ellipsometry-thin-film-multilayer-reflectance/ 의 파이썬 세 구현
 * (로아드·TMM·SMM)에서 뽑았다.
 *
 * 의존성 없음. ES 모듈.
 */

/* ── 복소수 ────────────────────────────────────────────────────────────── */

export const C = (re, im = 0) => ({ re, im });

export const cadd = (a, b) => ({ re: a.re + b.re, im: a.im + b.im });
export const csub = (a, b) => ({ re: a.re - b.re, im: a.im - b.im });
export const cmul = (a, b) => ({
  re: a.re * b.re - a.im * b.im,
  im: a.re * b.im + a.im * b.re,
});
export const cneg = (a) => ({ re: -a.re, im: -a.im });
export const cabs = (a) => Math.hypot(a.re, a.im);
export const carg = (a) => Math.atan2(a.im, a.re);

export function cdiv(a, b) {
  // 오버플로를 줄이는 Smith 알고리즘.
  if (Math.abs(b.re) >= Math.abs(b.im)) {
    const r = b.im / b.re;
    const d = b.re + b.im * r;
    return { re: (a.re + a.im * r) / d, im: (a.im - a.re * r) / d };
  }
  const r = b.re / b.im;
  const d = b.re * r + b.im;
  return { re: (a.re * r + a.im) / d, im: (a.im * r - a.re) / d };
}

/** 주분지 제곱근. 허수부가 0일 때 numpy 와 같은 분지를 택한다(음수 실수 -> +i). */
export function csqrt(a) {
  if (a.im === 0) {
    return a.re >= 0
      ? { re: Math.sqrt(a.re), im: 0 }
      : { re: 0, im: Math.sqrt(-a.re) };
  }
  const m = cabs(a);
  const re = Math.sqrt((m + a.re) / 2);
  const im = Math.sqrt((m - a.re) / 2);
  return { re, im: a.im >= 0 ? im : -im };
}

/** exp(z) */
export function cexp(a) {
  const e = Math.exp(a.re);
  return { re: e * Math.cos(a.im), im: e * Math.sin(a.im) };
}

export const ccos = (a) => ({
  re: Math.cos(a.re) * Math.cosh(a.im),
  im: -Math.sin(a.re) * Math.sinh(a.im),
});
export const csin = (a) => ({
  re: Math.sin(a.re) * Math.cosh(a.im),
  im: Math.cos(a.re) * Math.sinh(a.im),
});

/* ── 분산 모형 ─────────────────────────────────────────────────────────── */

/**
 * Sellmeier: n^2 - 1 = sum_i B_i L^2 / (L^2 - C_i),  L = 파장[um].
 * C_i 는 길이^2 단위(um^2)다. 흡수는 다루지 않는다.
 */
export function sellmeier(wlNm, B, Cc) {
  const L2 = (wlNm / 1000) ** 2;
  let n2 = 1;
  for (let i = 0; i < B.length; i += 1) n2 += (B[i] * L2) / (L2 - Cc[i]);
  return Math.sqrt(n2);
}

/** Cauchy: n(L) = A + B/L^2 + C/L^4,  L = 파장[um]. */
export function cauchy(wlNm, A, B, Cc) {
  const L = wlNm / 1000;
  return A + B / L ** 2 + Cc / L ** 4;
}

/**
 * 계산기가 품는 재료. 표로 된 n·k 데이터는 재배포 권한이 걸려 넣지 않았고,
 * 논문에 실린 분산식과 그 계수만 출처를 달아 둔다.
 */
export const MATERIALS = {
  air: {
    label: { ko: '공기 / 진공', en: 'Air / vacuum' },
    kind: 'const',
    n: 1,
    k: 0,
    source: null,
  },
  'fused-silica': {
    label: { ko: '용융실리카 (SiO2, 분산)', en: 'Fused silica (SiO2, dispersive)' },
    kind: 'sellmeier',
    B: [0.6961663, 0.4079426, 0.8974794],
    C: [0.0684043 ** 2, 0.1162414 ** 2, 9.896161 ** 2],
    range: [210, 6700],
    source: {
      text: 'I. H. Malitson, J. Opt. Soc. Am. 55, 1205 (1965)',
      doi: '10.1364/JOSA.55.001205',
    },
  },
  'sio2-flat': {
    label: { ko: 'SiO2 (비분산 근사 n=1.46)', en: 'SiO2 (non-dispersive, n=1.46)' },
    kind: 'const',
    n: 1.46,
    k: 0,
    source: null,
  },
  'si-633': {
    label: { ko: 'Si (633 nm 근처 예시값)', en: 'Si (example value near 633 nm)' },
    kind: 'const',
    n: 3.88,
    k: 0.02,
    source: {
      text: '이 블로그 엘립소메트리 3편에서 쓴 예시값. 파장에 따라 크게 변하므로 다른 파장에서는 직접 넣어야 한다.',
      doi: null,
    },
  },
  cauchy: {
    label: { ko: 'Cauchy 계수 직접 입력', en: 'Cauchy coefficients' },
    kind: 'cauchy',
    A: 1.45,
    B: 0.004,
    C: 0,
    k: 0,
    source: null,
  },
  const: {
    label: { ko: 'n, k 직접 입력', en: 'Constant n, k' },
    kind: 'const',
    n: 1.5,
    k: 0,
    source: null,
  },
};

/** 재료 지정 -> 그 파장에서의 복소굴절률 N = n - i k. */
export function evalMaterial(spec, wlNm) {
  switch (spec.kind) {
    case 'const':
      return C(spec.n, -(spec.k || 0));
    case 'cauchy':
      return C(cauchy(wlNm, spec.A, spec.B, spec.C || 0), -(spec.k || 0));
    case 'sellmeier':
      return C(sellmeier(wlNm, spec.B, spec.C), -(spec.k || 0));
    default:
      throw new Error(`모르는 분산 모형: ${spec.kind}`);
    }
}

/** 재료 지정 목록 -> 그 파장에서의 복소굴절률 목록. */
export const buildStack = (specs, wlNm) => specs.map((s) => evalMaterial(s, wlNm));

/* ── 프레넬·다층 ───────────────────────────────────────────────────────── */

/** 스넬의 법칙 N0 sin(th0) = N sin(th) 에서 cos(th). */
export function cosTheta(n0, theta0, n) {
  const sinT = cmul(cdiv(n0, n), C(Math.sin(theta0)));
  return csqrt(csub(C(1), cmul(sinT, sinT)));
}

/** 계면 반사계수 r_ab. pol 은 's' 또는 'p'. */
export function fresnelR(na, cosa, nb, cosb, pol) {
  if (pol === 's') {
    const x = cmul(na, cosa);
    const y = cmul(nb, cosb);
    return cdiv(csub(x, y), cadd(x, y));
  }
  const x = cmul(nb, cosa);
  const y = cmul(na, cosb);
  return cdiv(csub(x, y), cadd(x, y));
}

/**
 * 로아드 재귀로 구한 총반사계수.
 *   nList: [N0(주위), N1..NM(박막), Nsub(기판)]   길이 M+2
 *   dList: [d1..dM]  박막 두께[nm]                길이 M
 *   wlNm:  파장[nm],  theta0: 입사각[rad]
 */
export function rouardR(nList, dList, wlNm, theta0, pol) {
  const M = dList.length;
  if (nList.length !== M + 2) {
    throw new Error(`층 수가 맞지 않는다: n ${nList.length}개, d ${M}개`);
  }
  const cs = nList.map((n) => cosTheta(nList[0], theta0, n));

  let rho = fresnelR(nList[M], cs[M], nList[M + 1], cs[M + 1], pol);
  for (let m = M; m >= 1; m -= 1) {
    const beta = cmul(
      C((2 * Math.PI * dList[m - 1]) / wlNm),
      cmul(nList[m], cs[m]),
    );
    const rTop = fresnelR(nList[m - 1], cs[m - 1], nList[m], cs[m], pol);
    const phase = cexp(C(2 * beta.im, -2 * beta.re)); // exp(-2 i beta)
    const num = cadd(rTop, cmul(rho, phase));
    const den = cadd(C(1), cmul(cmul(rTop, rho), phase));
    rho = cdiv(num, den);
  }
  return rho;
}

/**
 * 전달행렬법(Abeles 특성행렬)으로 구한 총반사계수. 같은 값을 두 번째 경로로 구한다.
 * p-편광은 광학 어드미턴스로 세운 행렬이 Born-Wolf 규약을 주므로 부호를 뒤집어
 * Fresnel 규약에 맞춘다 (tmm.py 와 같다).
 */
export function tmmR(nList, dList, wlNm, theta0, pol) {
  const M = dList.length;
  const cs = nList.map((n) => cosTheta(nList[0], theta0, n));
  const eta = nList.map((n, i) => (pol === 's' ? cmul(n, cs[i]) : cdiv(n, cs[i])));

  // M = inv(D0) . prod(Q_m) . Dsub 를 2x2 복소행렬로 직접 곱한다.
  const e0 = eta[0];
  // inv(D0) = 1/2 * [[1, 1/e0], [1, -1/e0]]
  const invE0 = cdiv(C(1), e0);
  let m00 = C(0.5);
  let m01 = cmul(C(0.5), invE0);
  let m10 = C(0.5);
  let m11 = cmul(C(-0.5), invE0);

  for (let j = 1; j <= M; j += 1) {
    const beta = cmul(
      C((2 * Math.PI * dList[j - 1]) / wlNm),
      cmul(nList[j], cs[j]),
    );
    const cb = ccos(beta);
    const sb = csin(beta);
    const ej = eta[j];
    const q00 = cb;
    const q01 = cmul(cdiv(C(0, 1), ej), sb);
    const q10 = cmul(cmul(C(0, 1), ej), sb);
    const q11 = cb;

    const a00 = cadd(cmul(m00, q00), cmul(m01, q10));
    const a01 = cadd(cmul(m00, q01), cmul(m01, q11));
    const a10 = cadd(cmul(m10, q00), cmul(m11, q10));
    const a11 = cadd(cmul(m10, q01), cmul(m11, q11));
    m00 = a00; m01 = a01; m10 = a10; m11 = a11;
  }

  const es = eta[M + 1];
  // Dsub = [[1, 1], [es, -es]]
  const t00 = cadd(m00, cmul(m01, es));
  const t10 = cadd(m10, cmul(m11, es));

  const r = cdiv(t10, t00);
  return pol === 'p' ? cneg(r) : r;
}

/* ── 타원계측량 ────────────────────────────────────────────────────────── */

/**
 * 한 점(파장·입사각·두께)의 반사·타원계측량.
 * method: 'rouard'(기본) | 'tmm'
 */
export function solvePoint(nList, dList, wlNm, aoiDeg, method = 'rouard') {
  const theta0 = (aoiDeg * Math.PI) / 180;
  const f = method === 'tmm' ? tmmR : rouardR;
  const rs = f(nList, dList, wlNm, theta0, 's');
  const rp = f(nList, dList, wlNm, theta0, 'p');
  const rho = cdiv(rp, rs);
  const absRho = cabs(rho);
  return {
    rs,
    rp,
    Rs: cabs(rs) ** 2,
    Rp: cabs(rp) ** 2,
    psiDeg: (Math.atan(absRho) * 180) / Math.PI,
    deltaDeg: (carg(rho) * 180) / Math.PI,
    tanPsi: absRho,
    cosDelta: Math.cos(carg(rho)),
  };
}

/** 두 경로(로아드·TMM)의 차이. 브라우저에서도 자기 점검을 한다. */
export function selfCheck(nList, dList, wlNm, aoiDeg) {
  const a = solvePoint(nList, dList, wlNm, aoiDeg, 'rouard');
  const b = solvePoint(nList, dList, wlNm, aoiDeg, 'tmm');
  return Math.max(
    cabs(csub(a.rs, b.rs)),
    cabs(csub(a.rp, b.rp)),
  );
}

/* ── 훑기 ──────────────────────────────────────────────────────────────── */

export const linspace = (a, b, n) => (n <= 1
  ? [a]
  : Array.from({ length: n }, (_, i) => a + ((b - a) * i) / (n - 1)));

/**
 * 한 축을 훑어 표를 만든다.
 *   axis: 'wavelength' | 'aoi' | 'thickness'
 *   fixed: { wlNm, aoiDeg, thicknessNm }  (훑는 축의 값은 무시된다)
 *   materials: 재료 지정 목록 [주위, 박막..., 기판]
 *   thickness: 박막 두께 목록[nm]. axis 가 'thickness' 면 첫 박막만 훑는다.
 */
export function sweep({
  axis, from, to, points, materials, thickness, wlNm, aoiDeg, method = 'rouard',
}) {
  const xs = linspace(from, to, points);
  const rows = [];
  for (const x of xs) {
    const wl = axis === 'wavelength' ? x : wlNm;
    const aoi = axis === 'aoi' ? x : aoiDeg;
    const d = thickness.slice();
    if (axis === 'thickness' && d.length > 0) d[0] = x;
    const nList = buildStack(materials, wl);
    rows.push({ x, wl, aoi, d: d.slice(), ...solvePoint(nList, d, wl, aoi, method) });
  }
  return rows;
}

/**
 * 표를 CSV 로. 엑셀이 UTF-8 로 열게 BOM 을 붙인다.
 * 첫 열은 훑은 축의 값이라 뒤의 세 열 가운데 하나와 같은 수다. 이름까지 같으면
 * 표 도구가 열을 가르지 못하므로(pandas 는 '.1' 을 붙인다) 'sweep_' 을 앞에 단다.
 */
export function toCsv(rows, axis) {
  const head = [
    `sweep_${axis === 'wavelength' ? 'wavelength_nm'
      : axis === 'aoi' ? 'aoi_deg' : 'thickness_nm'}`,
    'wavelength_nm', 'aoi_deg', 'thickness_nm',
    'Rs', 'Rp', 'psi_deg', 'delta_deg', 'tan_psi', 'cos_delta',
    're_rs', 'im_rs', 're_rp', 'im_rp',
  ];
  const body = rows.map((r) => [
    r.x, r.wl, r.aoi, r.d[0] ?? '',
    r.Rs, r.Rp, r.psiDeg, r.deltaDeg, r.tanPsi, r.cosDelta,
    r.rs.re, r.rs.im, r.rp.re, r.rp.im,
  ].map((v) => (typeof v === 'number' ? v.toPrecision(10) : v)).join(','));
  return `﻿${head.join(',')}\n${body.join('\n')}\n`;
}
