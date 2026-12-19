"""격자 단면, 유효 매질 박막, 그리고 Psi·Delta.

좌표(rcwa.py 와 같다): x 는 주기 방향(선에 수직), y 는 선 방향, z 는 깊이.
방위각 0(입사면 = xz 면)만 다룬다. 이때 s(E 가 y)와 p(E 가 xz 면) 가 섞이지 않는다.

유효 매질(0차, 형태 복굴절)
    선(eps1)과 빈자리(eps2)가 채움비 f 로 번갈아 놓이면, 주기가 파장보다 충분히 짧을 때
      E 가 선을 따라(y) 또는 벽을 따라(z) 놓이면 산술 평균   eps_par  = f eps1 + (1 - f) eps2
      E 가 선을 가로지르면(x)                          조화 평균   eps_perp = 1 / (f/eps1 + (1 - f)/eps2)
    인 일축 박막(광축 x)으로 본다. s 는 eps_yy = eps_par 만, p 는 eps_xx = eps_perp 와 eps_zz = eps_par 를 본다.
반사(물리 규약, N = n + i k)
    s : q = kz,          kz = sqrt(eps_yy - sin^2 th)
    p : q = kz / eps_xx, kz = sqrt(eps_xx (1 - sin^2 th / eps_zz))
    계면 반사 r_ij = (q_i - q_j) / (q_i + q_j). 이 부호에서 균일막의 r_p 는 배경이론 1편의
    (N2 cos t1 - N1 cos t2)/(N2 cos t1 + N1 cos t2) 와 같다(수직 입사에서 r_p = -r_s).
    층은 아래에서 위로 Rouard 방법으로 접어 올린다(배경이론 3편).
"""
from __future__ import annotations

import numpy as np

import rcwa
from materials import eps_si, eps_si_rumpf

# 기준 대상(opticore milab.targets.ocd_line 과 같은 수)
PITCH, CD_MID, HT, SWA, AOI = 100.0, 45.0, 80.0, 86.0, 65.0


# ---------------------------------------------------------------------------
# 단면
# ---------------------------------------------------------------------------
def trapezoid_fills(cd_mid=CD_MID, swa=SWA, ht=HT, pitch=PITCH, n_slabs=32):
    """사다리꼴 선을 위에서 아래로 n_slabs 개의 슬랩으로 썬다.
    swa 는 기판면에서 잰 측벽각(90 = 수직), cd_mid 는 높이의 가운데에서 잰 폭.
    슬랩의 폭은 그 슬랩 가운데 높이에서의 폭이다(벽이 곧으면 슬랩 넓이와 같다).
    돌려주는 값: (슬랩 두께, 채움비 배열)."""
    dz = ht / n_slabs
    depth = (np.arange(n_slabs) + 0.5) * dz          # 선 꼭대기에서 잰 깊이
    width = cd_mid + 2.0 * (depth - ht / 2.0) / np.tan(np.deg2rad(swa))
    if np.any(width <= 0) or np.any(width >= pitch):
        raise ValueError("slab width outside (0, pitch)")
    return dz, width / pitch


# ---------------------------------------------------------------------------
# 엄밀해(RCWA)
# ---------------------------------------------------------------------------
def rp_rs_rcwa(wl, fills, dz, pitch=PITCH, aoi=AOI, M=30):
    """0차 (r_p, r_s), 물리 규약. fills 는 위에서 아래로."""
    e = eps_si_rumpf(wl)
    layers = [(dz, e, 1.0, f) for f in fills]
    J = np.conj(rcwa.solve(wl, aoi, 0.0, pitch, layers, e, M=M))
    return J[0, 0], J[1, 1]


# ---------------------------------------------------------------------------
# 유효 매질 박막
# ---------------------------------------------------------------------------
def ema_eps(f, eps1, eps2=1.0):
    eps_par = f * eps1 + (1 - f) * eps2
    eps_perp = 1.0 / (f / eps1 + (1 - f) / eps2)
    return eps_par, eps_perp


def _branch(v):
    return np.where(np.imag(v) < 0, -v, v)


def rp_rs_film(wl, layers, eps_sub, aoi=AOI):
    """일축 박막 적층의 (r_p, r_s). layers = [(두께, eps_xx, eps_yy, eps_zz)] 위에서 아래로, 입사 매질은 공기."""
    s2 = np.sin(np.deg2rad(aoi)) ** 2
    k0 = 2 * np.pi / wl
    out = []
    for pol in ("p", "s"):
        if pol == "s":
            q_sub = _branch(np.sqrt(eps_sub - s2 + 0j))
            kzs = [_branch(np.sqrt(ey - s2 + 0j)) for (_, ex, ey, ez) in layers]
            qs = kzs
        else:
            q_sub = _branch(np.sqrt(eps_sub - s2 + 0j)) / eps_sub
            kzs = [_branch(np.sqrt(ex * (1 - s2 / ez) + 0j)) for (_, ex, ey, ez) in layers]
            qs = [k / ex for k, (_, ex, ey, ez) in zip(kzs, layers)]
        q0 = np.cos(np.deg2rad(aoi))
        r, q_below = None, q_sub
        for (d, *_), q, kz in reversed(list(zip(layers, qs, kzs))):
            rij = (q - q_below) / (q + q_below)
            r = rij if r is None else (rij + r) / (1 + rij * r)
            r = r * np.exp(2j * k0 * kz * d)
            q_below = q
        rtop = (q0 - q_below) / (q0 + q_below)
        out.append(rtop if r is None else (rtop + r) / (1 + rtop * r))
    return out[0], out[1]


def rp_rs_ema(wl, fills, dz, aoi=AOI):
    e1 = eps_si(wl)
    layers = []
    for f in fills:
        par, perp = ema_eps(f, e1)
        layers.append((dz, perp, par, par))
    return rp_rs_film(wl, layers, e1, aoi)


def psi_delta(rp, rs):
    """rho = r_p / r_s = tan(Psi) exp(i Delta). 도, Delta 는 (-180, 180]."""
    rho = rp / rs
    return np.degrees(np.arctan(np.abs(rho))), np.degrees(np.angle(rho))
