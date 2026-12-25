# [복사본] OCD 2편 _code/ocd-rcwa-fourier-modes/materials.py(커밋 1641f4c)를 그대로 옮겼다.
"""재료: 결정질 실리콘(Aspnes & Studna 1983, refractiveindex.info, CC0).

규약
    이 시리즈는 물리 규약을 쓴다: 시간 의존 exp(-i w t), 복소 굴절률 N = n + i k.
    eps_si() 가 이 규약의 유전율 (n + i k)^2 을 낸다.
    rcwa.py(Rumpf 2011의 공학 규약 exp(+j w t))에는 켤레 eps_si_rumpf() 를 넘기고,
    rcwa.solve() 가 낸 존스 행렬은 다시 켤레를 취해 이 규약으로 돌린다.
보간
    n 과 k 를 파장(nm)에 대해 따로 선형 보간한다. 표의 범위(206.6–826.6 nm) 밖은 거절한다.
"""
from __future__ import annotations

import os
from functools import lru_cache

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))


@lru_cache(maxsize=1)
def si_table():
    rows, on = [], False
    with open(os.path.join(HERE, "data", "si_aspnes1983.yml"), encoding="utf-8") as f:
        for line in f:
            s = line.strip()
            if s.startswith("data: |"):
                on = True
                continue
            if on:
                parts = s.split()
                if len(parts) != 3:
                    break
                rows.append([float(v) for v in parts])
    a = np.array(rows)
    return a[:, 0] * 1000.0, a[:, 1], a[:, 2]  # nm, n, k


def nk_si(wl_nm):
    wl, n, k = si_table()
    w = np.asarray(wl_nm, dtype=float)
    if np.any(w < wl[0]) or np.any(w > wl[-1]):
        raise ValueError(f"wavelength outside the Aspnes table ({wl[0]:.1f}-{wl[-1]:.1f} nm)")
    return np.interp(w, wl, n), np.interp(w, wl, k)


def eps_si(wl_nm):
    n, k = nk_si(wl_nm)
    return (n + 1j * k) ** 2


def eps_si_rumpf(wl_nm):
    return np.conj(eps_si(wl_nm))
