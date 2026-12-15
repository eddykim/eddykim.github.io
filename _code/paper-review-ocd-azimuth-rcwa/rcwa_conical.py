"""1차원 선격자의 원추 회절(conical diffraction) RCWA.

논문 리뷰 1편(OCD 방위각 최적화)의 독자 계산용이다. 논문의 코드·데이터는 쓰지 않았다.

좌표
    x : 격자 주기 방향(선에 수직), y : 선을 따라가는 방향, z : 깊이(+z가 기판 쪽)
    입사각 theta, 방위각 phi 는 입사면이 x축과 이루는 각이다.
    phi = 0   -> 입사면이 선에 수직(고전 배치)
    phi = 90  -> 입사면이 선과 나란함

정식화
    Rumpf, "Improved formulation of scattering matrices for semi-analytical
    methods that is consistent with convention", PIER B 35, 241 (2011)의
    산란 행렬 꼴을 따른다. 시간 의존은 그 글의 공학 규약 exp(+j w t)이다.
    solve()가 내는 존스 행렬도 이 규약이고, mueller_spectrum()은 켤레를 취해
    물리 규약(N = n + i k, 블로그 타원계측 시리즈와 같은 쪽)으로 바꾼 뒤 뮬러 행렬을 만든다.
    선의 벽에 수직인 Ex 에는 Li의 역규칙 [[1/eps]]^-1, 벽에 접하는 Ey·Ez 에는
    Laurent 규칙 [[eps]] 를 쓴다(L. Li, JOSA A 13, 1870 (1996)).

존스 행렬과 편광 기저
    s = z x k / |z x k|,  p = s x k  (입사·반사 모두 같은 정의)
    이렇게 잡으면 균일막 극한에서 rp = (N2 cos t1 - N1 cos t2)/(N2 cos t1 + N1 cos t2),
    rs = (N1 cos t1 - N2 cos t2)/(...) 꼴과 맞는다(verify_uniform_layer.py).
    J = [[r_pp, r_ps], [r_sp, r_ss]]  (앞 첨자가 나가는 편광, 뒤 첨자가 들어온 편광)
"""

from __future__ import annotations

import os
from functools import lru_cache

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))


# ---------------------------------------------------------------------------
# 재료
# ---------------------------------------------------------------------------
@lru_cache(maxsize=1)
def _si_table():
    """Green 2008 결정질 실리콘 n, k (refractiveindex.info, CC0)."""
    rows = []
    with open(os.path.join(HERE, "data", "si_green2008.yml"), encoding="utf-8") as f:
        on = False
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


def eps_si(wl_nm):
    """실리콘 유전율, Rumpf 규약(시간 의존 exp(+j w t), 손실 매질은 Im(eps) < 0).
    물리 규약(exp(-i w t), N = n + i k)의 값은 이것의 켤레다."""
    wl, n, k = _si_table()
    nn = np.interp(wl_nm, wl, n)
    kk = np.interp(wl_nm, wl, k)
    return (nn - 1j * kk) ** 2


# ---------------------------------------------------------------------------
# 푸리에 계수와 합성곱 행렬
# ---------------------------------------------------------------------------
def _fourier_binary(a_line, a_space, fill, M):
    """폭 fill(비율)인 선(값 a_line)과 빈자리(a_space)로 된 한 주기의 푸리에 계수 c_m, m=-2M..2M.
    선은 주기의 가운데에 놓는다."""
    m = np.arange(-2 * M, 2 * M + 1)
    c = np.empty(m.shape, dtype=complex)
    nz = m != 0
    c[nz] = (a_line - a_space) * np.sin(np.pi * m[nz] * fill) / (np.pi * m[nz])
    c[~nz] = fill * a_line + (1.0 - fill) * a_space
    return c


def _toeplitz(c, M):
    N = 2 * M + 1
    idx = np.arange(N)
    return c[(idx[:, None] - idx[None, :]) + 2 * M]


def _star(A, B):
    """Redheffer 별곱. A, B 는 (S11, S12, S21, S22)."""
    A11, A12, A21, A22 = A
    B11, B12, B21, B22 = B
    I = np.eye(A11.shape[0])
    D = A12 @ np.linalg.inv(I - B11 @ A22)
    F = B21 @ np.linalg.inv(I - A22 @ B11)
    return (A11 + D @ B11 @ A21, D @ B12, F @ A21, B22 + F @ A22 @ B12)


# ---------------------------------------------------------------------------
# 본체
# ---------------------------------------------------------------------------
def solve(wl, theta_deg, phi_deg, pitch, layers, eps_sub, eps_inc=1.0, M=15,
          inverse_rule=True, return_power=False):
    """반사 0차 존스 행렬을 낸다.

    layers : [(두께, eps_line, eps_space, fill), ...]  위(입사 쪽)에서 아래로.
             fill=1 또는 eps_line == eps_space 이면 균일막이다.
    길이 단위는 wl, pitch, 두께가 같기만 하면 된다(nm).
    """
    N = 2 * M + 1
    I = np.eye(N)
    Z = np.zeros((N, N))
    I2 = np.eye(2 * N)
    k0 = 2.0 * np.pi / wl
    th = np.deg2rad(theta_deg)
    ph = np.deg2rad(phi_deg)
    n_inc = np.sqrt(eps_inc)

    kinc = n_inc * np.array([np.sin(th) * np.cos(ph), np.sin(th) * np.sin(ph), np.cos(th)])
    m = np.arange(-M, M + 1)
    kx = kinc[0] - m * wl / pitch
    Kx = np.diag(kx).astype(complex)
    Ky = (kinc[1] * I).astype(complex)

    # 빈틈 매질(공기, 두께 0)
    Kz0 = np.conj(np.sqrt(1.0 - kx ** 2 - kinc[1] ** 2 + 0j))
    Q0 = np.block([[Kx @ Ky, I - Kx @ Kx], [Ky @ Ky - I, -Ky @ Kx]])
    W0 = I2
    V0 = Q0 @ np.linalg.inv(np.block([[np.diag(1j * Kz0), Z], [Z, np.diag(1j * Kz0)]]))
    W0i, V0i = W0, np.linalg.inv(V0)

    # 반사 쪽
    Kz_ref = -np.conj(np.sqrt(np.conj(eps_inc) - kx ** 2 - kinc[1] ** 2 + 0j))
    Q_ref = np.block([[Kx @ Ky, eps_inc * I - Kx @ Kx], [Ky @ Ky - eps_inc * I, -Ky @ Kx]])
    # 모드 행렬은 앞으로 가는 쪽 Kz(> 0)로 만든다. 음의 Kz_ref 는 반사파의 z 성분 계산에만 쓴다.
    lam_ref = np.block([[np.diag(-1j * Kz_ref), Z], [Z, np.diag(-1j * Kz_ref)]])
    W_ref = I2
    V_ref = Q_ref @ np.linalg.inv(lam_ref)
    A = W0i @ W_ref + V0i @ V_ref
    B = W0i @ W_ref - V0i @ V_ref
    Ai = np.linalg.inv(A)
    S = (-Ai @ B, 2.0 * Ai, 0.5 * (A - B @ Ai @ B), B @ Ai)

    # 층들
    for (d, e_line, e_space, fill) in layers:
        E = _toeplitz(_fourier_binary(e_line, e_space, fill, M), M)
        if inverse_rule:
            Exx = np.linalg.inv(_toeplitz(_fourier_binary(1.0 / e_line, 1.0 / e_space, fill, M), M))
        else:
            Exx = E
        Ezi = np.linalg.inv(E)
        P = np.block([[Kx @ Ezi @ Ky, I - Kx @ Ezi @ Kx],
                      [Ky @ Ezi @ Ky - I, -Ky @ Ezi @ Kx]])
        Q = np.block([[Kx @ Ky, E - Kx @ Kx],
                      [Ky @ Ky - Exx, -Ky @ Kx]])
        lam2, W = np.linalg.eig(P @ Q)
        lam = np.sqrt(lam2 + 0j)
        lam = np.where(lam.real < 0, -lam, lam)  # 감쇠하는 가지
        V = Q @ W @ np.diag(1.0 / lam)
        Wi, Vi = np.linalg.inv(W), np.linalg.inv(V)
        A = Wi @ W0 + Vi @ V0
        B = Wi @ W0 - Vi @ V0
        X = np.diag(np.exp(-lam * k0 * d))
        Ai = np.linalg.inv(A)
        Dinv = np.linalg.inv(A - X @ B @ Ai @ X @ B)
        S11 = Dinv @ (X @ B @ Ai @ X @ A - B)
        S12 = Dinv @ X @ (A - B @ Ai @ B)
        S = _star(S, (S11, S12, S12, S11))

    # 투과 쪽(기판)
    Kz_trn = np.conj(np.sqrt(np.conj(eps_sub) - kx ** 2 - kinc[1] ** 2 + 0j))
    Q_trn = np.block([[Kx @ Ky, eps_sub * I - Kx @ Kx], [Ky @ Ky - eps_sub * I, -Ky @ Kx]])
    lam_trn = np.block([[np.diag(1j * Kz_trn), Z], [Z, np.diag(1j * Kz_trn)]])
    W_trn = I2
    V_trn = Q_trn @ np.linalg.inv(lam_trn)
    A = W0i @ W_trn + V0i @ V_trn
    B = W0i @ W_trn - V0i @ V_trn
    Ai = np.linalg.inv(A)
    S = _star(S, (B @ Ai, 0.5 * (A - B @ Ai @ B), 2.0 * Ai, -Ai @ B))
    S11, _, S21, _ = S

    # 편광 기저
    zhat = np.array([0.0, 0.0, 1.0])
    if abs(np.sin(th)) < 1e-12:
        s_hat = np.array([-np.sin(ph), np.cos(ph), 0.0])
    else:
        s_hat = np.cross(zhat, kinc)
        s_hat /= np.linalg.norm(s_hat)
    p_inc = np.cross(s_hat, kinc / np.linalg.norm(kinc))
    k_r = np.array([kinc[0], kinc[1], Kz_ref[M].real])
    p_ref = np.cross(s_hat, k_r / np.linalg.norm(k_r))

    delta = np.zeros(N)
    delta[M] = 1.0
    J = np.zeros((2, 2), dtype=complex)
    R = np.zeros(2)
    T = np.zeros(2)
    for col, pol in enumerate((p_inc, s_hat)):
        esrc = np.concatenate([pol[0] * delta, pol[1] * delta]).astype(complex)
        cref = S11 @ esrc
        rx, ry = cref[:N], cref[N:]
        rz = -(kx * rx + kinc[1] * ry) / Kz_ref
        r0 = np.array([rx[M], ry[M], rz[M]])
        J[0, col] = r0 @ p_ref
        J[1, col] = r0 @ s_hat
        if return_power:
            ctrn = S21 @ esrc
            tx, ty = ctrn[:N], ctrn[N:]
            tz = -(kx * tx + kinc[1] * ty) / Kz_trn
            R[col] = np.sum((np.abs(rx) ** 2 + np.abs(ry) ** 2 + np.abs(rz) ** 2)
                            * np.real(-Kz_ref) / kinc[2])
            T[col] = np.sum((np.abs(tx) ** 2 + np.abs(ty) ** 2 + np.abs(tz) ** 2)
                            * np.real(Kz_trn) / kinc[2])
    if return_power:
        return J, R, T
    return J


# ---------------------------------------------------------------------------
# 존스 -> 뮬러
# ---------------------------------------------------------------------------
_A = np.array([[1, 0, 0, 1],
               [1, 0, 0, -1],
               [0, 1, 1, 0],
               [0, 1j, -1j, 0]])
_Ai = np.linalg.inv(_A)


def mueller(J, normalize=True):
    """(p, s) 기저 존스 행렬의 뮬러 행렬. S1 = |Ep|^2 - |Es|^2."""
    Mm = np.real(_A @ np.kron(J, np.conj(J)) @ _Ai)
    if normalize:
        Mm = Mm / Mm[0, 0]
    return Mm


# 논문 식 (1)이 더하는 원소: 1행 1열을 뺀 위 삼각 9개(0부터 센 첨자)
UPPER9 = [(0, 1), (0, 2), (0, 3), (1, 1), (1, 2), (1, 3), (2, 2), (2, 3), (3, 3)]
# 2x2 비대각 블록(입사면이 거울면이면 0이 되는 원소)
OFFBLOCK = [(0, 2), (0, 3), (1, 2), (1, 3), (2, 0), (2, 1), (3, 0), (3, 1)]


def grating_layers(cd, height, pitch, eps_line):
    """공기 속의 직사각 선 한 층."""
    return [(height, eps_line, 1.0, cd / pitch)]


def mueller_spectrum(wls, theta, phi, pitch, cd, height, M=15):
    """실리콘 기판 위 실리콘 선의 정규화 뮬러 스펙트럼, 모양 (len(wls), 4, 4)."""
    out = np.empty((len(wls), 4, 4))
    for i, wl in enumerate(wls):
        e = eps_si(wl)
        J = solve(wl, theta, phi, pitch, grating_layers(cd, height, pitch, e), e, M=M)
        out[i] = mueller(np.conj(J))
    return out


def sensitivity_eq1(Mmax, Mmin):
    """논문 식 (1)의 꼴: 원소마다 |차이|를 파장에 걸쳐 평균하고 2로 나눈 뒤 9개를 평균."""
    vals = [np.mean(np.abs(Mmax[:, i, j] - Mmin[:, i, j])) / 2.0 for (i, j) in UPPER9]
    return float(np.mean(vals))
