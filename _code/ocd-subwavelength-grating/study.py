"""OCD 1편의 계산. 결과는 results.npz(커밋하지 않는다, 이 스크립트로 다시 만든다).

실행: python study.py   (수 분)
"""
from __future__ import annotations

import os
import time

import numpy as np

from ema import (AOI, CD_MID, HT, PITCH, SWA, ema_eps, psi_delta, rp_rs_ema,
                 rp_rs_rcwa, trapezoid_fills)
from materials import eps_si, nk_si

HERE = os.path.dirname(os.path.abspath(__file__))
WL = np.arange(300.0, 801.0, 10.0)
FIT = dict(M=30, n_slabs=32)     # 본문의 엄밀해 설정
REF = dict(M=60, n_slabs=64)     # 수렴 확인용
SIN = np.sin(np.deg2rad(AOI))


def spectrum(cd=CD_MID, swa=SWA, ht=HT, M=30, n_slabs=32, ema=False):
    dz, f = trapezoid_fills(cd, swa, ht, PITCH, n_slabs)
    out = np.empty((len(WL), 2), dtype=complex)
    for i, w in enumerate(WL):
        out[i] = rp_rs_ema(w, f, dz) if ema else rp_rs_rcwa(w, f, dz, M=M)
    return out


def crossover(sign):
    """Si 안에서 m = ±1 차가 전파하기 시작하는 파장: lambda = P (n(lambda) + sign*sin th)."""
    w = np.linspace(300.0, 800.0, 50001)
    n, _ = nk_si(w)
    g = PITCH * (n + sign * SIN) - w
    i = np.where(np.diff(np.sign(g)) != 0)[0]
    return w[i]


def main():
    t0 = time.time()
    r = {}
    r["wl"] = WL
    r["air_threshold"] = PITCH * (1 + SIN)
    r["si_cross_plus"] = crossover(+1)     # |sin th - lambda/P| < n 의 끝
    r["si_cross_minus"] = crossover(-1)
    n, k = nk_si(WL)
    r["n_si"], r["k_si"] = n, k

    # 형태 복굴절의 크기(직사각, 채움비 0.45, 600 nm)
    par, perp = ema_eps(0.45, eps_si(600.0))
    r["n_par_600"], r["n_perp_600"] = np.sqrt(par), np.sqrt(perp)

    # 기준 대상 스펙트럼
    r["fit"] = spectrum(**FIT)
    print("fit", time.time() - t0)
    r["ref"] = spectrum(**REF)
    print("ref", time.time() - t0)
    r["ema"] = spectrum(ema=True)

    # 감도(같은 설정의 엄밀해와 유효 매질)
    cases = {"cd+1": dict(cd=CD_MID + 1), "swa+0.5": dict(swa=SWA + 0.5),
             "swa-0.5": dict(swa=SWA - 0.5), "ht+1": dict(ht=HT + 1)}
    for name, kw in cases.items():
        r["fit_" + name] = spectrum(**kw, **FIT)
        r["ema_" + name] = spectrum(**kw, ema=True)
    print("sens", time.time() - t0)

    # 피치 축척: 직사각 선(채움비 0.45, 높이 80), 600·800 nm
    pitches = PITCH / 2.0 ** np.arange(6)       # 100 ... 3.125
    r["scale_pitch"] = pitches
    for w in (600.0, 800.0):
        ex = np.empty((len(pitches), 2), dtype=complex)
        ex40 = np.empty_like(ex)
        em = np.empty_like(ex)
        for i, P in enumerate(pitches):
            ex[i] = rp_rs_rcwa(w, [0.45], HT, pitch=P, M=20)
            ex40[i] = rp_rs_rcwa(w, [0.45], HT, pitch=P, M=40)
            em[i] = rp_rs_ema(w, [0.45], HT)
        r[f"scale_ex_{w:.0f}"], r[f"scale_ex40_{w:.0f}"], r[f"scale_ema_{w:.0f}"] = ex, ex40, em
    print("scale", time.time() - t0)

    np.savez(os.path.join(HERE, "results.npz"), **r)

    # 요약
    pf, df = psi_delta(*r["fit"].T)
    pr, dr = psi_delta(*r["ref"].T)
    pe, de = psi_delta(*r["ema"].T)
    print("air threshold", r["air_threshold"], "Si crossovers +", r["si_cross_plus"], "-", r["si_cross_minus"])
    print("n_par, n_perp @600", r["n_par_600"], r["n_perp_600"])
    print("fit vs ref max |dPsi| %.4f |dDelta| %.4f" % (np.abs(pf - pr).max(), np.abs(df - dr).max()))
    for w in (300, 400, 500, 600, 700, 800):
        i = np.argmin(abs(WL - w))
        print("%d nm  RCWA %.2f %.2f   EMA %.2f %.2f" % (w, pr[i], dr[i], pe[i], de[i]))
    for name in cases:
        p1, d1 = psi_delta(*r["fit_" + name].T)
        q1, e1 = psi_delta(*r["ema_" + name].T)
        i = np.argmax(np.abs(d1 - df))
        print("%-8s RCWA max|dPsi| %.2f max|dDelta| %.2f @%d | EMA %.2f %.2f"
              % (name, np.abs(p1 - pf).max(), np.abs(d1 - df).max(), WL[i], np.abs(q1 - pe).max(),
                 np.abs((e1 - de + 180) % 360 - 180).max()))
    for w in (600, 800):
        ex, em = r[f"scale_ex_{w}"], r[f"scale_ema_{w}"]
        print(w, "pitch, |drp|, |drs|, dPsi, dDelta, trunc(M20-40)")
        for i, P in enumerate(pitches):
            a, b = psi_delta(*ex[i]), psi_delta(*em[i])
            print("  %7.3f %.3e %.3e %.4f %.4f %.1e" % (P, abs(ex[i, 0] - em[i, 0]), abs(ex[i, 1] - em[i, 1]),
                  a[0] - b[0], a[1] - b[1], np.abs(ex[i] - r[f"scale_ex40_{w}"][i]).max()))


if __name__ == "__main__":
    main()
