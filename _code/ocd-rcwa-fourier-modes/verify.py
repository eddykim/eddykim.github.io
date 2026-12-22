"""OCD 2편 검증. 실패가 하나라도 있으면 종료 코드 1. results.npz(study.py)가 있어야 한다.

1. 균일막 극한: RCWA(채움비 1) = 단층막 Airy 식(배경이론 1·3편 꼴, s편광)
2. 에너지: 흡수 없는 격자에서 모든 차수의 R + T = 1(고차가 공기·기판으로 나가는 경우 포함, 레일리 이상 근처 포함)
3. 다른 구현: 1편 코드(rcwa_ref.py, S-행렬·공학 규약)와 기준 대상의 r_s(300–800 nm, 2 nm 간격)
4. 0차 하나(M = 0)로 자르면 유효 매질 박막(s편광은 eps_par 만 본다)과 같다
5. 모드: 직사각 선의 고유값 q^2 이 닫힌 분산식(modes.py)의 근으로 수렴하고, 차수에 대해 약 3제곱으로 준다
6. 수렴: r_s 오차가 차수 M 에 대해 약 M^-3 으로 준다(직사각 선과 기준 대상, 400·600 nm)
7. 전달 행렬: 한쪽 6차까지는 안정한 해와 1e-7 안에서 같고(400·600 nm), 10차 이상에서 무너진다
8. 피치를 줄이면 기본 모드의 q^2 이 유효 매질값으로 피치의 2제곱으로 다가간다
9. 1편의 골은 r_p 의 것이다: |r_p| 최소가 400–420 nm, |r_s| 는 그 근처에서 매끄럽다
10. opticore 대조(opticore_reference.json, repo_opticore 1fadc00): 기준 대상 r_s, 차수별 r_s,
    무손실 격자의 차수별 효율과 레일리 이상, 격자층 TE 모드의 Kz^2
"""
from __future__ import annotations

import json
import os
import sys
import warnings

import numpy as np

import rcwa_ref
from materials import eps_si, eps_si_rumpf
from rcwa_te import layer_modes, solve_te, solve_te_transfer
from study import AOI, FILL, HT, PITCH, rect_layers, trapezoid_fills

warnings.filterwarnings("ignore", category=RuntimeWarning)
HERE = os.path.dirname(os.path.abspath(__file__))
FAIL = []


def check(name, ok, detail):
    print(("PASS " if ok else "FAIL ") + name + "  " + detail)
    if not ok:
        FAIL.append(name)


def airy_s(wl, layers, eps_sub, aoi=AOI):
    """등방 박막 적층의 r_s, 물리 규약. layers = [(두께, eps)] 위에서 아래로. Rouard 재귀(배경이론 3편)."""
    s2 = np.sin(np.deg2rad(aoi)) ** 2
    k0 = 2 * np.pi / wl
    br = lambda v: np.where(np.imag(v) < 0, -v, v)
    q_below = br(np.sqrt(eps_sub - s2 + 0j))
    r = None
    for d, e in reversed(layers):
        q = br(np.sqrt(e - s2 + 0j))
        rij = (q - q_below) / (q + q_below)
        r = rij if r is None else (rij + r) / (1 + rij * r)
        r = r * np.exp(2j * k0 * q * d)
        q_below = q
    q0 = np.cos(np.deg2rad(aoi))
    rt = (q0 - q_below) / (q0 + q_below)
    return rt if r is None else (rt + r) / (1 + rt * r)


def slope(x, y):
    return np.polyfit(np.log(x), np.log(y), 1)[0]


def main():
    r = np.load(os.path.join(HERE, "results.npz"))

    # 1
    worst = 0.0
    for wl in (350.0, 500.0, 700.0):
        e = eps_si(wl)
        for d, ef in ((30.0, 2.25 + 0j), (80.0, e), (500.0, 2.25 + 0j)):
            a = solve_te(wl, AOI, PITCH, [(d, ef, ef, 1.0)], e, M=10)
            worst = max(worst, abs(a - airy_s(wl, [(d, ef)], e)))
    check("1 uniform film = Airy", worst < 1e-12, f"max |dr_s| = {worst:.1e}")

    # 2
    worst, props = 0.0, []
    for (wl, P, th) in ((500.0, 100.0, 65.0), (500.0, 400.0, 65.0), (400.0, 700.0, 20.0)):
        o = solve_te(wl, th, P, [(80.0, 4.0, 1.0, 0.45)], 2.25, M=25, full=True)
        worst = max(worst, abs(o["R"].sum() + o["T"].sum() - 1))
        props.append((int(np.sum(o["q_inc"].real > 0)), int(np.sum(o["q_sub"].real > 0))))
    sweep = np.max(np.abs(r["E_sumR"] + r["E_sumT"] - 1))
    check("2 energy, lossless", worst < 1e-12 and sweep < 1e-12,
          f"three cases {worst:.1e} (propagating R/T orders {props}), Rayleigh sweep 600-900 nm {sweep:.1e}")

    # 3
    d3 = np.max(np.abs(r["F_rs"] - r["F_rs_ref"]))
    dz, fills = trapezoid_fills()
    e, er = eps_si(555.0), eps_si_rumpf(555.0)
    a = solve_te(555.0, AOI, PITCH, [(dz, e, 1.0, f) for f in fills], e, M=20)
    b = np.conj(rcwa_ref.solve(555.0, AOI, 0.0, PITCH, [(dz, er, 1.0, f) for f in fills], er, M=20))[1, 1]
    check("3 r_s vs part-1 code (S-matrix, other convention)", d3 < 1e-10 and abs(a - b) < 1e-10,
          f"reference target 300-800 nm M 30: {d3:.1e}; 555 nm M 20: {abs(a - b):.1e}")

    # 4
    worst = 0.0
    for wl in (400.0, 600.0):
        e = eps_si(wl)
        a = solve_te(wl, AOI, PITCH, [(dz, e, 1.0, f) for f in fills], e, M=0)
        b = airy_s(wl, [(dz, f * e + (1 - f)) for f in fills], e)
        worst = max(worst, abs(a - b))
    check("4 M = 0 equals the effective-medium film (s)", worst < 1e-12, f"max |dr_s| = {worst:.1e}")

    # 5
    msg, ok = [], True
    for wl in (400, 600):
        err = r[f"B_err_{wl}"][:, 0]
        Mb = r["B_M"]
        sl = slope(Mb[4:9], err[4:9])
        ok &= err[-1] < 1e-5 and -3.3 < sl < -2.5
        msg.append(f"{wl} nm: err(M=80) {err[-1]:.1e}, slope {sl:.2f}")
    check("5 eigenvalues -> closed-form roots", ok, "; ".join(msg))

    # 6
    msg, ok = [], True
    M = r["A_M"]
    sel = (M >= 7) & (M <= 40)
    for k in ("rect_400", "rect_600", "trap_400", "trap_600"):
        sl = slope(M[sel], r[f"A_{k}"][sel])
        ok &= -3.2 < sl < -2.7
        msg.append(f"{k} {sl:.2f}")
    e10 = max(r["A_rect_400"][M == 10][0], r["A_trap_400"][M == 10][0])
    check("6 r_s converges as M^-3", ok and e10 < 5e-5, ", ".join(msg) + f"; worst at M 10: {e10:.1e}")

    # 7
    Md = r["D_M"]
    low = max(np.max(np.abs(r[f"D_transfer_{w}"][Md <= 6] - r[f"D_stable_{w}"][Md <= 6])) for w in (400, 600))
    high = np.nanmin(np.r_[r["D_transfer_600"][Md >= 10], r["D_transfer_400"][Md >= 10]])
    check("7 transfer matrix: same for M <= 6, breaks for M >= 10", low < 1e-7 and high > 1e-2,
          f"M<=6 diff {low:.1e}; M>=10 smallest error {high:.2f}")

    # 8
    d = np.abs(r["B_fund600"] - r["B_ema_600"])
    ratios = d[:-1] / d[1:]
    check("8 fundamental mode -> EMA as pitch^2", np.all((ratios > 3.5) & (ratios < 4.5)),
          "q2 - EMA " + " ".join(f"{v:.4f}" for v in d) + "; ratios " + " ".join(f"{v:.2f}" for v in ratios))

    # 9
    wl, rs, rp = r["F_wl"], np.abs(r["F_rs"]), np.abs(r["F_rp_ref"])
    i = np.argmin(rp)
    band = (wl >= 380) & (wl <= 440)
    jump = np.max(np.abs(np.diff(rs[band])))
    check("9 the part-1 dip belongs to r_p", 400 <= wl[i] <= 420 and jump < 0.01,
          f"min |r_p| {rp[i]:.3f} at {wl[i]:.0f} nm; |r_s| largest 2 nm step in 380-440 nm {jump:.4f}")

    # 10
    path = os.path.join(HERE, "opticore_reference.json")
    if not os.path.exists(path):
        print("PENDING 10 opticore cross-check (opticore_reference.json not yet received)")
    else:
        check10(json.load(open(path, encoding="utf-8")), r)

    print("\n%d failed" % len(FAIL))
    sys.exit(1 if FAIL else 0)


def check10(d, r):
    """opticore 대조. 숫자는 opticore 창이 만들었다(repo_opticore 커밋 1fadc00,
    crosscheck/blog_ocd/part2_rcwa_te.json; 계산 코드 7a958a0).

    규약(JSON 의 E_conventions):
    - 차수: opticore 는 kx = kx0 + m K, 이 시리즈는 k_m = sin(theta) - m lambda / P 라
      opticore 의 m 차가 여기의 -m 차다.
    - opticore 의 r_s 는 N = n - ik 쪽이라 이 시리즈(n + ik) 값의 켤레다.
    - Kz^2 의 kz2_rcwa_convention 은 이 시리즈와 같은 규약(exp(-i w t), (n + ik)^2)이다.
    - 위상 기준면은 둘 다 격자 꼭대기, Si 는 둘 다 Aspnes 1983 의 n, k 를 따로 선형 보간.
    JSON 의 r_s 는 소수 열째 자리, 효율은 열두째, Kz^2 는 여덟째 자리로 반올림되어 있다.
    """
    # A. 기준 대상 명목값, 본문 설정(30 차, 32 슬랩)과 참조 설정(60, 64)
    A = d["A_nominal"]
    wl = np.array(A["wavelength_nm"])
    for key, M, ns in (("fit", 30, 32), ("synthetic", 60, 64)):
        s = A["settings"][key]
        oc = np.conj(np.array(s["r_s_real"]) + 1j * np.array(s["r_s_imag"]))
        dz, fills = trapezoid_fills(n_slabs=ns)
        me = np.array([solve_te(w, AOI, PITCH, [(dz, eps_si(w), 1.0, f) for f in fills], eps_si(w), M=M)
                       for w in wl])
        err = np.abs(me - oc).max()
        check(f"10A opticore r_s, reference target ({key}: M {M}, {ns} slabs)", err < 1e-9,
              f"max |r_s - conj(r_s opticore)| {err:.1e} over {wl.size} wavelengths")

    # B. 직사각 선, 차수별
    worst = 0.0
    for w, row in d["B_convergence"]["wavelengths"].items():
        e = eps_si(float(w))
        for it in row["by_orders"]:
            oc = np.conj(it["r_s"][0] + 1j * it["r_s"][1])
            worst = max(worst, abs(solve_te(float(w), AOI, PITCH, rect_layers(e), e, M=it["N"]) - oc))
    check("10B opticore r_s vs orders, rectangular line (400, 600 nm, N 2-200)", worst < 1e-9,
          f"max |dr_s| {worst:.1e}")

    # C. 무손실 격자의 차수별 효율과 레일리 이상
    C = d["C_lossless_efficiencies"]
    g = C["geometry"]
    Mc = g["fourier_orders_each_side"]
    werr, rerr, sets_ok = 0.0, 0.0, True
    for row in C["rows"]:
        o = solve_te(row["wavelength_nm"], g["aoi_deg"], g["pitch_nm"],
                     [(g["ht_nm"], g["line_eps"], g["gap_eps"], g["fill_factor"])],
                     g["substrate_index"] ** 2, M=Mc, full=True)
        for side, key, qk in (("reflected", "R", "q_inc"), ("transmitted", "T", "q_sub")):
            listed = sorted(-it["order"] for it in row[side])           # 이 시리즈의 차수 번호
            mine = sorted(int(m) for m in o["m"][o[qk].real > 0])
            sets_ok &= listed == mine
            for it in row[side]:
                werr = max(werr, abs(o[key][Mc - it["order"]] - it[key]))
        rerr = max(rerr, abs(o["r"][Mc] - np.conj(row["r_s_order0"][0] + 1j * row["r_s_order0"][1])))
    thr = abs(C["rayleigh_anomaly"]["wavelength_nm"] - r["E_threshold"])
    check("10C opticore lossless efficiencies across the Rayleigh anomaly",
          sets_ok and werr < 1e-10 and rerr < 1e-9 and thr < 1e-5,
          f"{len(C['rows'])} wavelengths, same propagating orders (opticore m = -m here) {sets_ok}; "
          f"max |dR|,|dT| {werr:.1e}; max |dr_0| {rerr:.1e}; threshold {r['E_threshold']:.3f} nm, diff {thr:.1e}")

    # D. 격자층 TE 모드의 Kz^2(실수부가 큰 넷, 한쪽 40차)
    worst = 0.0
    for w, row in d["D_te_eigenvalues"]["wavelengths"].items():
        _, q, _ = layer_modes(float(w), AOI, PITCH, eps_si(float(w)), 1.0, FILL, d["D_te_eigenvalues"]["fourier_orders_each_side"])
        q2 = (q ** 2)[np.argsort(-(q ** 2).real)][:4]
        oc = np.array([a + 1j * b for a, b in row["kz2_rcwa_convention"]])
        worst = max(worst, np.abs(q2 - oc).max())
    check("10D opticore TE eigenvalues Kz^2 (400, 600 nm, M 40)", worst < 1e-7, f"max |dq^2| {worst:.1e}")


if __name__ == "__main__":
    main()
