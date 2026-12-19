"""유효 매질 모형으로 엄밀해 스펙트럼을 맞추면 형상을 얼마나 틀리게 읽는가.

엄밀해(results.npz 의 ref, M 60·슬랩 64)를 '측정'으로 놓고, 유효 매질 계단 박막의
cd_mid(그리고 swa, ht)를 최소제곱으로 맞춘다. 잔차는 Psi·Delta(도)를 그대로 쓴다.
파장 대역은 전체(300–800)와 유효 매질이 덜 틀리는 긴 쪽(520–800) 둘.
실행: python ema_fit.py  (study.py 뒤)
"""
from __future__ import annotations

import os

import numpy as np
from scipy.optimize import least_squares

from ema import CD_MID, HT, SWA, PITCH, psi_delta, rp_rs_ema, trapezoid_fills

HERE = os.path.dirname(os.path.abspath(__file__))


def model(x, names, wl):
    p = dict(cd_mid=CD_MID, swa=SWA, ht=HT)
    p.update(dict(zip(names, x)))
    dz, f = trapezoid_fills(p["cd_mid"], p["swa"], p["ht"], PITCH, 32)
    out = np.array([psi_delta(*rp_rs_ema(w, f, dz)) for w in wl])
    return out


def resid(x, names, wl, meas):
    m = model(x, names, wl)
    d = m - meas
    d[:, 1] = (d[:, 1] + 180) % 360 - 180
    return d.ravel()


def main():
    r = np.load(os.path.join(HERE, "results.npz"))
    wl_all = r["wl"]
    meas_all = np.array(psi_delta(*r["ref"].T)).T
    rows = []
    for lo in (300.0, 520.0):
        sel = wl_all >= lo
        wl, meas = wl_all[sel], meas_all[sel]
        for names, x0, lb, ub in ((("cd_mid",), [CD_MID], [5], [95]),
                                  (("cd_mid", "swa", "ht"), [CD_MID, SWA, HT], [5, 80, 40], [95, 90, 120])):
            fit = least_squares(resid, x0, args=(names, wl, meas), bounds=(lb, ub), x_scale=[1.0] * len(x0))
            rms = np.sqrt(np.mean(fit.fun ** 2))
            rows.append((lo, names, fit.x, rms))
            print("band %.0f-800  fit %s -> %s   rms %.3f deg" % (lo, names, np.round(fit.x, 2), rms))
    # 명목 형상 그대로 둔 유효 매질의 rms
    for lo in (300.0, 520.0):
        sel = wl_all >= lo
        print("band %.0f-800  nominal EMA rms %.3f deg" % (lo, np.sqrt(np.mean(resid([CD_MID], ("cd_mid",), wl_all[sel], meas_all[sel]) ** 2))))


if __name__ == "__main__":
    main()
