"""두께 피팅 도구의 기준값을 독립 경로로 만든다.

브라우저 코어(assets/js/tools/thickness-fit.js)와 겹치는 코드가 없게 짰다.
  · 순방향: 로아드 재귀가 아니라 특성행렬(Abeles) 전달행렬법을 numpy 로 새로 쓴다.
  · 최적화: 손으로 짠 LM 이 아니라 scipy.optimize.least_squares(method='lm', MINPACK).
  · 불확도: 해에서 중심차분 야코비안을 따로 구해 s^2 (J^T J)^-1.

부호 규약은 블로그 엘립소메트리 시리즈와 같다. N = n - ik, 위상 exp(-2i beta),
r_p 는 Fresnel 규약, rho = r_p / r_s, Psi = atan|rho|, Delta = arg(rho).

사례 셋을 reference.json 에 쓴다. 합성 데이터도 함께 넣어 JS 시험이 같은 수를 읽게 한다.
  A. 최적화 1~5편의 예제(R, 수직 입사, 두께 하나)  — 글의 답 1490.12 nm 와도 대조
  B. Ψ·Δ 분광, Cauchy 박막의 두께·A·B 셋
  C. 무편광 R, 입사각 45°, 두 층의 두께 둘

실행: python cross_check.py
"""
from pathlib import Path
import json

import numpy as np
from scipy.optimize import least_squares

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
EXAMPLE = REPO / "assets" / "files" / "tools" / "thickness-fit" / "sio2-1490-synthetic.csv"
OUT = HERE / "reference.json"


# ── 순방향: 특성행렬 ──────────────────────────────────────────────────────

def cos_theta(n0, th0, n):
    s = n0 * np.sin(th0) / n
    c = np.sqrt(1 - s * s + 0j)
    # 감쇠하는 쪽 분지: N cos 의 허수부가 음수(N = n - ik 규약)
    if (n * c).imag > 0:
        c = -c
    return c


def r_total(ns, ds, wl, aoi_deg, pol):
    """ns: [주위, 박막..., 기판] 복소굴절률, ds: 박막 두께[nm]."""
    th0 = np.deg2rad(aoi_deg)
    cs = [cos_theta(ns[0], th0, n) for n in ns]
    eta = [n * c if pol == "s" else n / c for n, c in zip(ns, cs)]
    m = np.eye(2, dtype=complex)
    for j, d in enumerate(ds, start=1):
        beta = 2 * np.pi / wl * ns[j] * d * cs[j]
        m = m @ np.array([[np.cos(beta), 1j * np.sin(beta) / eta[j]],
                          [1j * eta[j] * np.sin(beta), np.cos(beta)]])
    b, c = m @ np.array([1, eta[-1]])
    r = (eta[0] * b - c) / (eta[0] * b + c)
    # 어드미턴스 꼴은 p 에서 Born-Wolf 규약이므로 Fresnel 규약으로 부호를 바꾼다.
    return -r if pol == "p" else r


def psi_delta(ns, ds, wl, aoi):
    rho = r_total(ns, ds, wl, aoi, "p") / r_total(ns, ds, wl, aoi, "s")
    return np.degrees(np.arctan(abs(rho))), np.degrees(np.angle(rho))


def refl(ns, ds, wl, aoi, pol):
    if pol == "u":
        return 0.5 * (abs(r_total(ns, ds, wl, aoi, "s")) ** 2
                      + abs(r_total(ns, ds, wl, aoi, "p")) ** 2)
    return abs(r_total(ns, ds, wl, aoi, pol)) ** 2


def wrap180(x):
    return (x + 180.0) % 360.0 - 180.0


# ── 피팅과 불확도 ─────────────────────────────────────────────────────────

def central_jac(fun, p, rel=1e-6, typ=None):
    p = np.asarray(p, float)
    typ = np.ones_like(p) if typ is None else np.asarray(typ, float)
    cols = []
    for i in range(p.size):
        h = rel * max(abs(p[i]), typ[i])
        a, b = p.copy(), p.copy()
        a[i] += h
        b[i] -= h
        cols.append((fun(a) - fun(b)) / (2 * h))
    return np.column_stack(cols)


def fit(fun, p0, typ):
    res = least_squares(fun, p0, method="lm", xtol=1e-14, ftol=1e-14, gtol=1e-14,
                        max_nfev=20000)
    p = res.x
    r = fun(p)
    ssr = float(r @ r)
    n, k = r.size, p.size
    s2 = ssr / (n - k)
    J = central_jac(fun, p, typ=typ)
    cov = s2 * np.linalg.inv(J.T @ J)
    sig = np.sqrt(np.diag(cov))
    corr = cov / np.outer(sig, sig)
    return {
        "params": p.tolist(),
        "sigma": sig.tolist(),
        "corr": corr.tolist(),
        "ssr": ssr,
        "n": n,
        "dof": n - k,
        "nfev": int(res.nfev),
    }


# ── 사례 ──────────────────────────────────────────────────────────────────

def case_a():
    raw = np.loadtxt(EXAMPLE, delimiter=",", comments="#", skiprows=3)
    wl, R = raw[:, 0], raw[:, 1]
    ns = lambda: [1.0 + 0j, 1.46 + 0j, 3.9 - 0.02j]

    def fun(p):
        return np.array([refl(ns(), [p[0]], w, 0.0, "s") for w in wl]) - R

    out = fit(fun, [1500.0], typ=[10.0])
    # 두께에 따른 SSR 지형의 국소 최소(글 1·4편: 1293, 1490, 1689 nm 근처)
    grid = np.arange(1150.0, 1850.0 + 1e-9, 0.5)
    ssr = np.array([float(fun([d]) @ fun([d])) for d in grid])
    loc = [i for i in range(1, grid.size - 1) if ssr[i] <= ssr[i - 1] and ssr[i] <= ssr[i + 1]]
    local = []
    for i in loc:
        f = fit(fun, [grid[i]], typ=[10.0])
        local.append({"d": f["params"][0], "ssr": f["ssr"]})
    local.sort(key=lambda x: x["d"])
    return {
        "id": "A",
        "note": "optimization series example: R, normal incidence, fit SiO2 thickness",
        "setup": {
            "mode": "R", "pol": "s", "axis": "wavelength", "wl": 633, "aoi": 0,
            "layers": [
                {"key": "air"},
                {"key": "const", "n": 1.46, "k": 0, "d": 1540, "fit": ["d"]},
                {"key": "const", "n": 3.9, "k": 0.02},
            ],
            "scan": [0, 3000],
        },
        "data": {"x": wl.tolist(), "y1": R.tolist()},
        "expect": {**out, "post_value_nm": 1490.12, "local_minima": local},
    }


def case_b():
    rng = np.random.default_rng(7)
    wl = np.linspace(400.0, 800.0, 81)
    aoi = 70.0
    true = {"d": 312.0, "A": 1.455, "B": 0.0042}
    sub = 3.88 - 0.02j

    def stack(d, A, B, w):
        L = w / 1000.0
        return [1.0 + 0j, (A + B / L ** 2) + 0j, sub], [d]

    psi_t, del_t = np.array([psi_delta(*stack(true["d"], true["A"], true["B"], w), w, aoi)
                             for w in wl]).T
    psi = psi_t + rng.normal(0, 0.02, wl.size)
    dlt = wrap180(del_t + rng.normal(0, 0.05, wl.size))

    def fun(p):
        m = np.array([psi_delta(*stack(p[0], p[1], p[2], w), w, aoi) for w in wl])
        return np.concatenate([m[:, 0] - psi, wrap180(m[:, 1] - dlt)])

    out = fit(fun, [300.0, 1.45, 0.004], typ=[10.0, 0.1, 0.001])
    return {
        "id": "B",
        "note": "spectroscopic psi/delta at 70 deg, Cauchy film: fit d, A, B",
        "setup": {
            "mode": "PD", "axis": "wavelength", "wl": 633, "aoi": aoi,
            "layers": [
                {"key": "air"},
                {"key": "cauchy", "A": 1.45, "B": 0.004, "C": 0, "k": 0, "d": 300,
                 "fit": ["d", "A", "B"]},
                {"key": "const", "n": 3.88, "k": 0.02},
            ],
            "scan": [0, 1000],
        },
        "truth": true,
        "data": {"x": wl.tolist(), "y1": psi.tolist(), "y2": dlt.tolist()},
        "expect": out,
    }


def case_c():
    rng = np.random.default_rng(11)
    wl = np.linspace(400.0, 900.0, 126)
    aoi = 45.0
    true = [120.0, 75.0]
    ns = [1.0 + 0j, 1.46 + 0j, 2.02 + 0j, 3.88 - 0.02j]
    R = np.array([refl(ns, true, w, aoi, "u") for w in wl]) + rng.normal(0, 0.002, wl.size)

    def fun(p):
        return np.array([refl(ns, [p[0], p[1]], w, aoi, "u") for w in wl]) - R

    out = fit(fun, [110.0, 70.0], typ=[10.0, 10.0])
    return {
        "id": "C",
        "note": "unpolarized R at 45 deg, two films: fit both thicknesses",
        "setup": {
            "mode": "R", "pol": "u", "axis": "wavelength", "wl": 633, "aoi": aoi,
            "layers": [
                {"key": "air"},
                {"key": "const", "n": 1.46, "k": 0, "d": 100, "fit": ["d"]},
                {"key": "const", "n": 2.02, "k": 0, "d": 60, "fit": ["d"]},
                {"key": "const", "n": 3.88, "k": 0.02},
            ],
            "scan": [0, 400],
        },
        "truth": {"d": true},
        "data": {"x": wl.tolist(), "y1": R.tolist()},
        "expect": out,
    }


def main():
    cases = [case_a(), case_b(), case_c()]
    OUT.write_text(json.dumps({"cases": cases}, indent=1), encoding="utf-8")
    for c in cases:
        e = c["expect"]
        vals = ", ".join(f"{p:.6g} ± {s:.3g}" for p, s in zip(e["params"], e["sigma"]))
        print(f"{c['id']}: {vals}   SSR {e['ssr']:.6g}  N {e['n']}  nfev {e['nfev']}")
    a = cases[0]["expect"]
    print("A local minima:", ", ".join(f"{m['d']:.2f} ({m['ssr']:.4g})" for m in a["local_minima"]))


if __name__ == "__main__":
    main()
