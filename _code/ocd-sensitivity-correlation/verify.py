"""OCD 6편 검증. 실패가 하나라도 있으면 종료 코드 1. results.npz(study.py)가 있어야 한다. 1분 안쪽.

1. opticore 대조 A(opticore_reference.json, repo_opticore ab5a246, 코드 6766eb5): N, C, S 와 변화율, sigma, 상관. (20,16)과 (30,32)
2. opticore 대조 B: 세 입사각 x 세 대역의 sigma 와 상관
3. opticore 대조 C: 열을 맞춘 야코비안의 특잇값, 높이 1 nm 를 상쇄하는 폭과 측벽각
4. 닫힌 식: |d(N,C,S)| = sin 2Psi |d ln r_p - d ln r_s|
5. 어느 변수 쌍으로 풀어도 높이마다 폭의 sigma 는 같다
6. 몬테카를로의 흩어짐과 상관이 예측과 맞는다
7. 안 보이는 조합의 응답은 피치를 바꿔도 |r_p| 의 골을 따라간다. 차수를 0만 남기면 그 봉우리가 없다
8. 안 보이는 조합을 모형으로 실제 움직인 변화가 1차 근사와 맞는다
"""
from __future__ import annotations

import json
import os
import sys
from multiprocessing import Pool

import uncertainty as U
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
FAIL = []
TRI = np.triu_indices(3, 1)
OP = ("cd_mid", "swa", "ht")
FLIP = np.array([1, 1, -1.0])            # opticore 는 n - ik 라 S 의 부호가 반대다


def check(name, ok, detail):
    print(("PASS " if ok else "FAIL ") + name + "  " + detail, flush=True)
    if not ok:
        FAIL.append(name)


def _a(job):
    wl, M, N = job
    return U.amplitude_jacobian(U.BASE, U.KEYS, wl, M=M, N=N)


def compare(J, row):
    C = U.covariance(J)
    s = np.array([row["sigma"][k] for k in OP])
    c = np.array([row["correlation"][k] for k in ("cd_mid_swa", "cd_mid_ht", "swa_ht")])
    return np.abs(U.sigmas(C) / s - 1).max(), np.abs(U.correlation(C)[TRI] - c).max()


def main():
    r = np.load(os.path.join(HERE, "results.npz"))
    op = json.load(open(os.path.join(HERE, "opticore_reference.json"), encoding="utf-8"))
    wl = r["wl"]
    Js = {a: U.ncs_jacobian(r["base_r"][i], r["base_D"][i]) for i, a in enumerate(r["aoi"])}
    J, long = Js[65.0], wl >= 520

    with Pool(6) as pool:
        for M, N in ((20, 16), (30, 32)):
            S = op["A_sensitivity"]["settings"][f"{M},{N}"]
            R = pool.map(_a, [(w["wavelength_nm"], M, N) for w in S["by_wavelength"]])
            a, D = np.array([x for x, _ in R]), np.array([x for _, x in R])
            v = np.array([[w[q] for q in "NCS"] for w in S["by_wavelength"]]) * FLIP
            d = np.array([[[w["d_" + k][q] for k in OP] for q in "NCS"] for w in S["by_wavelength"]]) * FLIP[:, None]
            Ja = U.ncs_jacobian(a, D)
            e = abs(U.ncs(a) - v).max(), abs(Ja - d).max(), *compare(Ja, S)
            check(f"1 opticore A ({M},{N})", e[0] < 1e-9 and e[1] < 3e-7 and max(e[2:]) < 1e-4,
                  "NCS %.0e, 변화율 %.0e, sigma %.0e, 상관 %.0e" % e)

    e = np.array([compare(Js[float(q["aoi_deg"])][(wl >= q["band_nm"][0]) & (wl <= q["band_nm"][1])], q) for q in op["B_angle_and_band"]["rows"]])
    check("2 opticore B", e.max() < 1e-4, f"{len(e)}칸, sigma {e[:, 0].max():.0e}, 상관 {e[:, 1].max():.0e}")

    c = op["C_singular_values"]
    A = J[long].reshape(-1, 3)
    s = np.linalg.svd(A / np.linalg.norm(A, axis=0), compute_uv=False)
    v = U.compensation(U.covariance(J[long]), 2)
    b = c["best_compensation_per_1_nm_height"]
    e = abs(s - np.array(c["singular_values"])).max(), abs(v[0] - b["cd_mid_nm"]), abs(v[1] - b["swa_deg"])
    check("3 opticore C", max(e) < 1e-4, "특잇값 %.0e, 폭 %.0e nm, 측벽각 %.0e 도" % e)

    i = list(r["aoi"]).index(65.0)
    g = U.log_derivatives(r["base_r"][i], r["base_D"][i])
    psi = np.arctan(abs(r["base_r"][i][:, 0] / r["base_r"][i][:, 1]))
    e = abs(np.linalg.norm(J, axis=1) - np.sin(2 * psi)[:, None] * abs(g[:, 0] - g[:, 1])).max()
    check("4 닫힌 식", e < 1e-12, f"최대 차 {e:.0e}")

    e = 0
    for pair in U.PAIRS:
        T = np.array([*U.PAIRS[pair], [0, 0, 1.0]])
        Cp = U.covariance(J @ np.linalg.inv(T))
        for u in np.linspace(0, 1, 11):
            w = U.width_row(u)
            wp = w @ np.linalg.inv(T)
            e = max(e, abs(np.sqrt(wp @ Cp @ wp) / np.sqrt(w @ U.covariance(J) @ w) - 1))
    check("5 변수 쌍", e < 1e-9, f"네 쌍, 폭의 sigma 상대 차 {e:.0e}")

    for tag, m in (("full", wl > 0), ("long", long)):
        x = r[f"mc_{tag}"]
        C = U.covariance(J[m])
        S = np.cov(x[:, :3].T)
        q = U.sigmas(S) / U.sigmas(C)
        z = (np.arctanh(U.correlation(S)[TRI]) - np.arctanh(U.correlation(C)[TRI])) * np.sqrt(len(x) - 3)
        check(f"6 몬테카를로 {tag}", abs(q - 1).max() < 3 / np.sqrt(2 * len(x)) and abs(z).max() < 3,
              f"{len(x)}회, sigma 비 {np.round(q, 3)}, 상관 {np.round(U.correlation(S)[TRI], 4)} (예측 {np.round(U.correlation(C)[TRI], 4)}), 마지막 걸음 {x[:, 3].max():.0e}")

    dip, peak = [], []
    for a, D in zip(r["pitch_r"], r["pitch_D"]):
        K = U.ncs_jacobian(a, D)
        dip.append(wl[np.argmin(abs(a[:, 0]))])
        peak.append(wl[np.argmax(np.linalg.norm(K @ U.compensation(U.covariance(K[wl >= 600]), 2), axis=1))])
    K0 = U.ncs_jacobian(r["order0_r"], r["order0_D"])
    w0 = np.linalg.norm(K0 @ U.compensation(U.covariance(K0[long]), 2), axis=1)
    w1 = np.linalg.norm(J @ v, axis=1)
    k = int(np.argmin(abs(wl - 410)))
    check("7 골", abs(np.array(dip) - peak).max() <= 10 and w0[k] < 0.4 * w1[k], f"골 {np.array(dip, int)}, 봉우리 {np.array(peak, int)}, 410 nm 응답 {w1[k]:.3f} (0차만 {w0[k]:.3f})")

    e = np.sqrt((r["move_both"][~long] ** 2).mean()), np.sqrt(((J @ r["move_v"])[~long] ** 2).mean()), np.sqrt((r["move_both"][long] ** 2).mean())
    check("8 실제로 움직인 변화", abs(e[0] / e[1] - 1) < 0.05 and e[2] < 1e-3, "520 nm 아래 %.4f (1차 근사 %.4f), 520 nm 이상 %.5f" % e)
    sys.exit(1 if FAIL else 0)


if __name__ == "__main__":
    main()
