"""410 nm 근처의 골을 2 nm 간격으로 다시 푼다(study.py 의 10 nm 간격이 꼭짓점을 자른다).

결과는 results_fine.npz(커밋하지 않는다). 그림 4·6과 본문의 최댓값은 study.py 의 10 nm 격자와
이 촘촘한 격자를 합친 것에서 읽는다. 실행: python -u study_fine.py  (약 15분)
"""
from __future__ import annotations

import os
import time

import numpy as np

from ema import CD_MID, HT, PITCH, SWA, rp_rs_ema, rp_rs_rcwa, trapezoid_fills

HERE = os.path.dirname(os.path.abspath(__file__))
WLF = np.arange(370.0, 461.0, 2.0)
CASES = {"": {}, "cd+1": dict(cd=CD_MID + 1), "swa+0.5": dict(swa=SWA + 0.5), "ht+1": dict(ht=HT + 1)}


def main():
    t0 = time.time()
    out = {"wl": WLF}
    for name, kw in CASES.items():
        p = dict(cd=CD_MID, swa=SWA, ht=HT)
        p.update(kw)
        dz, f = trapezoid_fills(p["cd"], p["swa"], p["ht"], PITCH, 32)
        a = np.empty((len(WLF), 2), dtype=complex)
        b = np.empty_like(a)
        for i, w in enumerate(WLF):
            a[i] = rp_rs_rcwa(w, f, dz, M=30)
            b[i] = rp_rs_ema(w, f, dz)
        out["fit_" + name if name else "fit"] = a
        out["ema_" + name if name else "ema"] = b
        print(f"{name or 'nominal'} done {time.time() - t0:.0f} s", flush=True)
    np.savez(os.path.join(HERE, "results_fine.npz"), **out)


if __name__ == "__main__":
    main()
