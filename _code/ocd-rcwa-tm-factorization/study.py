"""OCD 3편 계산. 결과는 results.npz(커밋하지 않는다). 맥에서 10분 남짓 걸린다.

A. 장난감: 끊긴 두 함수의 곱을 로랑 규칙과 역규칙으로 복원한다(그림2)
B. 직사각 선 안의 장: E_x 는 벽에서 뛰고 D = eps E_x 와 E_z 는 이어진다(그림1)
C. 수렴: 직사각 선, 400·600 nm, TE·TM(Li)·TM(로랑)(그림3)
D. 슬랩 수에 따른 TM(Li) 수렴, 400 nm(그림4)
E. 실무: 기준 대상의 r_p 오차를 Psi·Delta 로 옮긴 크기(300–800 nm), 계산 시간
F. 1편의 골: 스펙트럼, 차수·입사각·높이에 따른 골, 피치에 따른 골·문턱·둘째 모드 차단(그림6)
G. 흡수를 끈 실리콘에서 차수별 효율(그림5)
"""
from __future__ import annotations

import os
import time
import warnings

import numpy as np
from scipy.optimize import brentq

from materials import eps_si, nk_si
from rcwa_te import fourier_coeffs, solve_te
from rcwa_tm import layer_fields_tm, layer_modes_tm, solve_tm, synth

warnings.filterwarnings("ignore", category=RuntimeWarning)
HERE = os.path.dirname(os.path.abspath(__file__))

PITCH, CD_MID, HT, SWA, AOI = 100.0, 45.0, 80.0, 86.0, 65.0
FILL = CD_MID / PITCH
S0 = np.sin(np.deg2rad(AOI))


def trapezoid_fills(n_slabs=32, cd_mid=CD_MID, swa=SWA, ht=HT, pitch=PITCH):
    """2편 study.py 와 같다: 위에서 아래로, 슬랩 가운데 높이의 폭."""
    dz = ht / n_slabs
    depth = (np.arange(n_slabs) + 0.5) * dz
    width = cd_mid + 2.0 * (depth - ht / 2.0) / np.tan(np.deg2rad(swa))
    return dz, width / pitch


def rect_layers(e, fill=FILL, ht=HT):
    return [(ht, e, 1.0, fill)]


def trap_layers(e, n_slabs=32):
    if n_slabs == 1:
        return rect_layers(e)
    dz, fills = trapezoid_fills(n_slabs)
    return [(dz, e, 1.0, f) for f in fills]


def psi_delta(rp, rs):
    rho = rp / rs
    return np.degrees(np.arctan(np.abs(rho))), np.degrees(np.angle(rho))


def si_threshold(pitch, aoi=AOI, lo=300.0, hi=600.0):
    """실리콘 안에서 블로그 -1차(k = sin(aoi) + lambda/P)가 스치는 파장: sin(aoi) + lambda/P = n_Si."""
    g = lambda w: np.sin(np.deg2rad(aoi)) + w / pitch - nk_si(w)[0]
    ws = np.arange(lo, hi, 1.0)
    v = g(ws)
    i = np.where((v[:-1] < 0) & (v[1:] >= 0))[0][0]
    return brentq(g, ws[i], ws[i + 1])


def tm_mode2_cutoff(pitch, aoi=AOI, M=40):
    """직사각 격자층(채움비 0.45)의 둘째 TM 모드(Re q^2 가 둘째로 큰 것)가 Re q^2 = 0 을 지나는 파장."""
    def g(w):
        _, q, _ = layer_modes_tm(w, aoi, pitch, eps_si(w), 1.0, FILL, M)
        q2 = q ** 2
        return np.sort(q2.real)[::-1][1]
    ws = np.arange(340.0, 560.0, 2.0)
    v = np.array([g(w) for w in ws])
    i = np.where((v[:-1] > 0) & (v[1:] <= 0))[0][0]
    return brentq(g, ws[i], ws[i + 1])


def main():
    t0 = time.time()
    out = {}

    # A. 장난감 ---------------------------------------------------------------
    # eps(x): 가운데 폭 0.45 P 에 12, 나머지 1. g = 1/eps. 곱 D = eps * g = 1 은 어디서나 이어진다.
    e_hi = 12.0
    xs = np.linspace(-0.5, 0.5, 4001)                # 주기로 나눈 x
    toyM = np.array([5, 10, 20, 40, 80, 160, 320])
    rec_l, rec_i, err0, errmax_far = [], [], [], []
    for M in toyM:
        p, ce = fourier_coeffs(e_hi, 1.0, FILL, 2 * M)
        _, cg = fourier_coeffs(1.0 / e_hi, 1.0, FILL, 2 * M)
        idx = np.arange(2 * M + 1)
        T_eps = ce[(idx[None, :] - idx[:, None]) + 2 * M]       # [[eps]]
        T_inv = cg[(idx[None, :] - idx[:, None]) + 2 * M]       # [[1/eps]]
        g = cg[2 * M - M: 2 * M + M + 1]                         # g 의 계수 -M..M
        dl = T_eps @ g                                           # 로랑 규칙
        di = np.linalg.solve(T_inv, g)                           # 역규칙
        n = np.arange(-M, M + 1)
        ph = np.exp(2j * np.pi * np.outer(xs, n))
        rec_l.append((ph @ dl).real)
        rec_i.append((ph @ di).real)
        err0.append(abs(dl[M] - 1.0))
        far = np.abs(xs - FILL / 2) > 0.05                       # 벽에서 0.05 P 넘게 떨어진 곳
        errmax_far.append(np.max(np.abs((ph @ dl).real - 1.0)[far & (np.abs(xs + FILL / 2) > 0.05)]))
    out.update(toy_x=xs, toy_M=toyM, toy_eps=e_hi, toy_err0=np.array(err0), toy_errfar=np.array(errmax_far))
    for i, M in enumerate(toyM):
        out[f"toy_lau_{M}"] = rec_l[i]
        out[f"toy_inv_{M}"] = rec_i[i]
    # 로랑 규칙의 넘침이 가는 값(Li 1996 정리 2): |f^ g^| / 8, f^ g^ = -(1 - a)^2 / a
    out["toy_overshoot_limit"] = (1.0 - e_hi) ** 2 / e_hi / 8.0
    print("A", time.time() - t0)

    # B. 직사각 선 안의 장(400 nm, Li, M = 60, 높이 가운데) --------------------------
    wl = 400.0
    e = eps_si(wl)
    sol = solve_tm(wl, AOI, PITCH, rect_layers(e), e, M=60, full=True)
    xb = np.linspace(-PITCH / 2, PITCH / 2, 2001)
    h, D, Ex, Ez = layer_fields_tm(sol, 0, HT / 2)
    k0, k = sol["k0"], sol["k"]
    out.update(fld_x=xb, fld_h=synth(h, k, k0, xb), fld_D=synth(D, k, k0, xb),
               fld_Ex=synth(Ex, k, k0, xb), fld_Ez=synth(Ez, k, k0, xb), fld_eps=e)
    print("B", time.time() - t0)

    # C. 수렴(직사각 선) -------------------------------------------------------
    Ms = np.array([1, 2, 3, 5, 7, 10, 15, 20, 30, 40, 60, 80, 120])
    out["conv_M"] = Ms
    for wl in (400.0, 600.0):
        e = eps_si(wl)
        lay = rect_layers(e)
        ref_tm = solve_tm(wl, AOI, PITCH, lay, e, M=500, rule="li")
        ref_te = solve_te(wl, AOI, PITCH, lay, e, M=500)
        li = np.array([solve_tm(wl, AOI, PITCH, lay, e, M=M, rule="li") for M in Ms])
        la = np.array([solve_tm(wl, AOI, PITCH, lay, e, M=M, rule="laurent") for M in Ms])
        te = np.array([solve_te(wl, AOI, PITCH, lay, e, M=M) for M in Ms])
        la500 = solve_tm(wl, AOI, PITCH, lay, e, M=500, rule="laurent")
        key = int(wl)
        out.update({f"conv_li_{key}": li, f"conv_la_{key}": la, f"conv_te_{key}": te,
                    f"conv_ref_tm_{key}": ref_tm, f"conv_ref_te_{key}": ref_te, f"conv_la500_{key}": la500})
    print("C", time.time() - t0)

    # D. 슬랩 수(400 nm, Li) --------------------------------------------------
    wl = 400.0
    e = eps_si(wl)
    Md = np.array([5, 7, 10, 15, 20, 30, 40, 60, 80])
    slabs = np.array([1, 4, 8, 16, 32])
    out.update(slab_M=Md, slab_n=slabs)
    for ns in slabs:
        lay = trap_layers(e, int(ns))
        Mref = 500 if ns == 1 else (600 if ns == 32 else 400)
        ref = solve_tm(wl, AOI, PITCH, lay, e, M=Mref)
        out[f"slab_ref_{ns}"] = ref
        out[f"slab_li_{ns}"] = np.array([solve_tm(wl, AOI, PITCH, lay, e, M=int(M)) for M in Md])
        print("  slabs", ns, time.time() - t0)
    lay32 = trap_layers(e, 32)
    ref_te32 = solve_te(wl, AOI, PITCH, lay32, e, M=300)
    out["slab_te32"] = np.array([solve_te(wl, AOI, PITCH, lay32, e, M=int(M)) for M in Md])
    out["slab_te32_ref"] = ref_te32
    out["slab_la32"] = np.array([solve_tm(wl, AOI, PITCH, lay32, e, M=int(M), rule="laurent") for M in Md])
    # 1/M 외삽: a + b/M 을 두 차수로 맞춘 극한
    Mx = np.array([40, 60, 80, 120, 160, 200, 300])
    rx = np.array([solve_tm(wl, AOI, PITCH, lay32, e, M=int(M)) for M in Mx])
    out.update(extrap_M=Mx, extrap_r=rx)
    print("D", time.time() - t0)

    # E. 실무: 300–800 nm 에서 Psi·Delta 오차, 계산 시간 ---------------------------
    wls = np.arange(300.0, 801.0, 10.0)
    Me = np.array([10, 20, 30, 60])
    rp = np.zeros((len(Me), len(wls)), complex)
    rp_ref = np.zeros(len(wls), complex)
    rs = np.zeros(len(wls), complex)
    for j, w in enumerate(wls):
        e = eps_si(w)
        lay = trap_layers(e, 32)
        rs[j] = solve_te(w, AOI, PITCH, lay, e, M=60)
        rp_ref[j] = solve_tm(w, AOI, PITCH, lay, e, M=200)
        for i, M in enumerate(Me):
            rp[i, j] = solve_tm(w, AOI, PITCH, lay, e, M=int(M))
    out.update(prac_wl=wls, prac_M=Me, prac_rp=rp, prac_rp_ref=rp_ref, prac_rs=rs)
    e = eps_si(400.0)
    lay = trap_layers(e, 32)
    tt = []
    for M in Me:
        t1 = time.time()
        for _ in range(3):
            solve_tm(400.0, AOI, PITCH, lay, e, M=int(M))
        tt.append((time.time() - t1) / 3)
    out["prac_time"] = np.array(tt)
    print("E", time.time() - t0)

    # F. 1편의 골 --------------------------------------------------------------
    wf = np.arange(360.0, 471.0, 1.0)
    out["dip_wl"] = wf
    out["dip_rp"] = np.array([solve_tm(w, AOI, PITCH, trap_layers(eps_si(w)), eps_si(w), M=30) for w in wf])
    out["dip_rs"] = np.array([solve_te(w, AOI, PITCH, trap_layers(eps_si(w)), eps_si(w), M=30) for w in wf])
    for M in (0, 1, 2, 3, 5):
        for rule in ("li", "laurent"):
            out[f"dip_{rule}_M{M}"] = np.array([abs(solve_tm(w, AOI, PITCH, trap_layers(eps_si(w)), eps_si(w), M=M, rule=rule)) for w in wf])
    for a in (45.0, 55.0, 65.0, 75.0):
        out[f"dip_aoi_{int(a)}"] = np.array([abs(solve_tm(w, a, PITCH, trap_layers(eps_si(w)), eps_si(w), M=30)) for w in wf])
    for hh in (40.0, 80.0, 120.0):
        out[f"dip_rect_h{int(hh)}"] = np.array([abs(solve_tm(w, AOI, PITCH, [(hh, eps_si(w), 1.0, FILL)], eps_si(w), M=30)) for w in wf])
    pitches = np.array([80.0, 90.0, 100.0, 110.0, 120.0, 130.0])
    wp = np.arange(330.0, 501.0, 1.0)
    dips, thr, cut = [], [], []
    for P in pitches:
        a = np.array([abs(solve_tm(w, AOI, P, trap_layers(eps_si(w)), eps_si(w), M=20)) for w in wp])
        dips.append(wp[np.argmin(a)])
        thr.append(si_threshold(P))
        cut.append(tm_mode2_cutoff(P))
    out.update(pitch_P=pitches, pitch_dip=np.array(dips), pitch_thr=np.array(thr), pitch_cut=np.array(cut))
    print("F", time.time() - t0)

    # G. 흡수를 끈 실리콘(eps = n^2)에서 차수별 효율 --------------------------------
    wg = np.arange(380.0, 453.0, 2.0)
    rows = {}
    for pol in ("TM", "TE"):
        R0, T0, Tp, Tm, tot = [], [], [], [], []
        for w in wg:
            n, _ = nk_si(w)
            e = n ** 2 + 0j
            if pol == "TM":
                s = solve_tm(w, AOI, PITCH, trap_layers(e), e, M=30, full=True)
            else:
                s = solve_te(w, AOI, PITCH, trap_layers(e), e, M=30, full=True)
            c = 30
            R0.append(s["R"][c]); T0.append(s["T"][c])
            Tp.append(s["T"][c + 1]); Tm.append(s["T"][c - 1])     # 블로그 +1차(k = sin - lambda/P), -1차
            tot.append(s["R"].sum() + s["T"].sum())
        rows[pol] = np.array([R0, T0, Tp, Tm, tot])
    out.update(eff_wl=wg, eff_TM=rows["TM"], eff_TE=rows["TE"])
    print("G", time.time() - t0)

    np.savez(os.path.join(HERE, "results.npz"), **out)
    print("saved", time.time() - t0)


if __name__ == "__main__":
    main()
