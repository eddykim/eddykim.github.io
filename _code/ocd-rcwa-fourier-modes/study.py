"""OCD 2편 계산. results.npz 를 만든다(커밋하지 않는다, 다시 만든다).

A 수렴: 직사각 선과 기준 대상(32 슬랩), 400·600 nm, 차수에 따른 r_s 오차
B 모드: 직사각 선의 고유값 q^2 와 닫힌 분산식의 근, 차수에 따른 고유값 오차, 피치에 따른 기본 모드
C 모드 꼴: 실공간에서 본 모드
D 전달 행렬의 붕괴
E 레일리 이상: 피치 400 nm 무손실 격자
F 기준 대상의 |r_s|(이 코드)와 |r_p|(1편 코드)
G 장 지도: 차수 0, 1, 30
실행: python study.py   (맥에서 약 3분)
"""
from __future__ import annotations

import os
import time
import warnings

import numpy as np

import rcwa_ref
from materials import eps_si, eps_si_rumpf
from modes import refine
from rcwa_te import field_ey, layer_modes, solve_te, solve_te_transfer

warnings.filterwarnings("ignore", category=RuntimeWarning)  # 맥 Accelerate matmul 경고(결과는 정상)

HERE = os.path.dirname(os.path.abspath(__file__))
PITCH, CD_MID, HT, SWA, AOI = 100.0, 45.0, 80.0, 86.0, 65.0
FILL = CD_MID / PITCH      # 직사각 선의 채움비 0.45


def trapezoid_fills(cd_mid=CD_MID, swa=SWA, ht=HT, pitch=PITCH, n_slabs=32):
    """1편 ema.trapezoid_fills 와 같다: 위에서 아래로, 슬랩 가운데 높이의 폭."""
    dz = ht / n_slabs
    depth = (np.arange(n_slabs) + 0.5) * dz
    width = cd_mid + 2.0 * (depth - ht / 2.0) / np.tan(np.deg2rad(swa))
    return dz, width / pitch


def rect_layers(e, fill=FILL, ht=HT):
    return [(ht, e, 1.0, fill)]


def trap_layers(e, n_slabs=32):
    dz, fills = trapezoid_fills(n_slabs=n_slabs)
    return [(dz, e, 1.0, f) for f in fills]


def main():
    t0 = time.time()
    out = {}

    # A. 수렴
    Ms = np.array([1, 2, 3, 5, 7, 10, 15, 20, 30, 40, 60, 80])
    for name, lay, Mref in (("rect", rect_layers, 200), ("trap", trap_layers, 150)):
        for wl in (400.0, 600.0):
            e = eps_si(wl)
            ref = solve_te(wl, AOI, PITCH, lay(e), e, M=Mref)
            err = [abs(solve_te(wl, AOI, PITCH, lay(e), e, M=int(M)) - ref) for M in Ms]
            out[f"A_{name}_{int(wl)}"] = np.array(err)
            out[f"A_{name}_{int(wl)}_ref"] = ref
    out["A_M"] = Ms
    print("A done", round(time.time() - t0, 1))

    # B. 모드 고유값
    for wl in (400.0, 600.0):
        e = eps_si(wl)
        k, q, W = layer_modes(wl, AOI, PITCH, e, 1.0, FILL, 40)
        q2 = q ** 2
        order = np.argsort(-q2.real)
        q2 = q2[order]
        exact = np.array([refine(v, wl, AOI, PITCH, e, 1.0, FILL) for v in q2[:6]])
        out[f"B_q2_{int(wl)}"] = q2
        out[f"B_exact_{int(wl)}"] = exact
        out[f"B_ema_{int(wl)}"] = FILL * e + (1 - FILL) - np.sin(np.deg2rad(AOI)) ** 2
        Mb = np.array([2, 3, 5, 7, 10, 15, 20, 30, 40, 60, 80])
        errs = []
        for M in Mb:
            _, qq, _ = layer_modes(wl, AOI, PITCH, e, 1.0, FILL, int(M))
            qq2 = (qq ** 2)[np.argsort(-(qq ** 2).real)][:4]
            errs.append(np.abs(qq2 - exact[:4]))
        out["B_M"] = Mb
        out[f"B_err_{int(wl)}"] = np.array(errs)
    pitches = np.array([100.0, 50.0, 25.0, 12.5, 6.25])
    e6 = eps_si(600.0)
    fund = []
    for P in pitches:
        _, q, _ = layer_modes(600.0, AOI, P, e6, 1.0, FILL, 40)
        fund.append((q ** 2)[np.argmax((q ** 2).real)])
    out["B_pitches"], out["B_fund600"] = pitches, np.array(fund)
    print("B done", round(time.time() - t0, 1))

    # C. 모드 꼴(실공간), 한 주기 -P/2..P/2
    x = np.linspace(-PITCH / 2, PITCH / 2, 401)
    out["C_x"] = x
    for wl in (400.0, 600.0):
        e = eps_si(wl)
        k, q, W = layer_modes(wl, AOI, PITCH, e, 1.0, FILL, 40)
        order = np.argsort(-(q ** 2).real)[:3]
        k0 = 2 * np.pi / wl
        prof = []
        for j in order:
            fx = np.exp(1j * k0 * np.outer(x, k)) @ W[:, j]
            fx = fx / fx[np.argmax(np.abs(fx))]
            prof.append(fx)
        out[f"C_prof_{int(wl)}"] = np.array(prof)
        out[f"C_q2_{int(wl)}"] = (q ** 2)[order]

    # D. 전달 행렬
    Md = np.arange(0, 31)
    for wl in (600.0, 400.0):
        e = eps_si(wl)
        ref = solve_te(wl, AOI, PITCH, rect_layers(e), e, M=200)
        stab = [abs(solve_te(wl, AOI, PITCH, rect_layers(e), e, M=int(M)) - ref) for M in Md]
        tm = []
        for M in Md:
            try:
                tm.append(abs(solve_te_transfer(wl, AOI, PITCH, HT, e, 1.0, FILL, e, int(M)) - ref))
            except np.linalg.LinAlgError:
                tm.append(np.nan)
        out["D_M"] = Md
        out[f"D_stable_{int(wl)}"], out[f"D_transfer_{int(wl)}"] = np.array(stab), np.array(tm)
        kmax = np.sin(np.deg2rad(AOI)) + Md * wl / PITCH
        out[f"D_growth_{int(wl)}"] = 2 * np.pi / wl * np.sqrt(kmax ** 2 - 1 + 0j).real * HT / np.log(10)
    print("D done", round(time.time() - t0, 1))

    # E. 레일리 이상: 피치 400 nm, 선 eps 4, 빈틈 1, f 0.45, 높이 80, 기판 n 1.5, 65°
    P4, eL, nS = 400.0, 4.0, 1.5
    wls = np.round(np.arange(600.0, 900.01, 0.5), 3)
    R0, Rp1, sumR, sumT, Tm = [], [], [], [], []
    for wl in wls:
        o = solve_te(wl, AOI, P4, [(HT, eL, 1.0, FILL)], nS ** 2, M=30, full=True)
        R0.append(o["R"][30]); Rp1.append(o["R"][31]); sumR.append(o["R"].sum()); sumT.append(o["T"].sum())
        Tm.append(o["T"][28:33])
    out.update(E_wl=wls, E_R0=np.array(R0), E_Rp1=np.array(Rp1), E_sumR=np.array(sumR), E_sumT=np.array(sumT),
               E_T=np.array(Tm), E_threshold=P4 * (1 + np.sin(np.deg2rad(AOI))))
    print("E done", round(time.time() - t0, 1))

    # F. 기준 대상 300–800 nm, 2 nm
    wlf = np.arange(300.0, 800.01, 2.0)
    rs_own, rs_ref, rp_ref = [], [], []
    dz, fills = trapezoid_fills()
    for wl in wlf:
        e = eps_si(wl)
        rs_own.append(solve_te(wl, AOI, PITCH, trap_layers(e), e, M=30))
        er = eps_si_rumpf(wl)
        J = np.conj(rcwa_ref.solve(wl, AOI, 0.0, PITCH, [(dz, er, 1.0, f) for f in fills], er, M=30))
        rp_ref.append(J[0, 0]); rs_ref.append(J[1, 1])
    out.update(F_wl=wlf, F_rs=np.array(rs_own), F_rs_ref=np.array(rs_ref), F_rp_ref=np.array(rp_ref))
    print("F done", round(time.time() - t0, 1))

    # G. 장 지도: 직사각 선, 두 주기, 차수 0, 1, 30
    xg = np.linspace(-PITCH, PITCH, 201)
    zg = np.linspace(-120.0, 200.0, 161)
    out["G_x"], out["G_z"] = xg, zg
    for wl in (600.0, 400.0):
        e = eps_si(wl)
        for M in (0, 1, 30):
            sol = solve_te(wl, AOI, PITCH, rect_layers(e), e, M=M, full=True)
            out[f"G_{int(wl)}_{M}"] = field_ey(sol, xg, zg)
    print("G done", round(time.time() - t0, 1))

    np.savez(os.path.join(HERE, "results.npz"), **out)
    print("saved results.npz", round(time.time() - t0, 1), "s")


if __name__ == "__main__":
    main()
