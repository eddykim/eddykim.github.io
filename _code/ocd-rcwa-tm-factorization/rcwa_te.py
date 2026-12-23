# [복사본] OCD 2편 _code/ocd-rcwa-fourier-modes/rcwa_te.py(커밋 1641f4c)를 그대로 옮겼다. 3편은 conv_matrix, branch, orders, solve_te 를 쓴다.
"""1차원 선격자의 s편광(TE) RCWA. OCD 2편에서 처음부터 세운다.

규약
    물리 규약: 시간 의존 exp(-i w t), 복소 굴절률 N = n + i k(1편과 같다). 유전율은 materials.eps_si()를 그대로 넣는다.
좌표(1편과 같다)
    x : 격자 주기 방향(선에 수직), y : 선 방향, z : 깊이(+z가 기판 쪽). 방위각 0(입사면 = xz 면)만 다룬다.
    s편광은 전기장이 선을 따른다: E = (0, E_y, 0).
차수
    m = -M..M, 가로 파수를 k0로 나눈 값 k_m = n_inc sin(theta) - m lambda / P (1편 2절의 격자 방정식과 같은 부호).
층 안의 식
    E_y(x, z) = sum_m S_m(z) exp(i k0 k_m x) 를 헬름홀츠 식에 넣으면
        d^2 S / d(k0 z)^2 = -([[eps]] - K^2) S,  K = diag(k_m),  [[eps]] = 유전율 푸리에 계수의 테플리츠 행렬.
    ([[eps]] - K^2) W = W diag(q^2) 로 대각화하고, 가지는 Im q >= 0(감쇠), Im q = 0 이면 Re q >= 0 으로 고른다.
    층 안(위 면에서 잰 z, 0 <= z <= d): S(z) = W [exp(i k0 q z) c+ + exp(i k0 q (d - z)) c-].
층 잇기(행렬판 Rouard)
    U = (1 / i k0) dS/dz (자기장 H_x 에 비례). 어떤 면 아래 구조 전체를 어드미턴스 행렬 Y(U = Y S)로 요약해
    기판에서부터 위로 접어 올린다. 지수는 감쇠하는 쪽(|exp(i k0 q d)| <= 1)만 나와서 차수를 늘려도 넘치지 않는다.
"""
from __future__ import annotations

import numpy as np


# ---------------------------------------------------------------------------
# 유전율의 푸리에 계수
# ---------------------------------------------------------------------------
def fourier_coeffs(e_line, e_space, fill, p_max):
    """주기 가운데에 놓인 폭 fill*P 인 선. eps(x) = sum_p eps_p exp(i 2 pi p x / P), p = -p_max..p_max."""
    p = np.arange(-p_max, p_max + 1)
    c = np.empty(p.shape, dtype=complex)
    nz = p != 0
    c[nz] = (e_line - e_space) * np.sin(np.pi * p[nz] * fill) / (np.pi * p[nz])
    c[~nz] = fill * e_line + (1.0 - fill) * e_space
    return p, c


def conv_matrix(e_line, e_space, fill, M):
    """합성곱 행렬 [[eps]]_{mn} = eps_{n-m} (선이 대칭이라 eps_{n-m} = eps_{m-n})."""
    _, c = fourier_coeffs(e_line, e_space, fill, 2 * M)
    idx = np.arange(2 * M + 1)
    return c[(idx[None, :] - idx[:, None]) + 2 * M]


def branch(q):
    q = np.asarray(q, dtype=complex)
    flip = (q.imag < 0) | ((q.imag == 0) & (q.real < 0))
    return np.where(flip, -q, q)


def orders(wl, theta_deg, pitch, M, n_inc=1.0):
    m = np.arange(-M, M + 1)
    return m, n_inc * np.sin(np.deg2rad(theta_deg)) - m * wl / pitch


def layer_modes(wl, theta_deg, pitch, e_line, e_space, fill, M):
    """격자층의 TE 고유 모드. q 는 k0 로 나눈 z 방향 전파 상수, W 의 열이 모드의 차수별 진폭."""
    _, k = orders(wl, theta_deg, pitch, M)
    q2, W = np.linalg.eig(conv_matrix(e_line, e_space, fill, M) - np.diag(k ** 2))
    return k, branch(np.sqrt(q2 + 0j)), W


# ---------------------------------------------------------------------------
# 본체
# ---------------------------------------------------------------------------
def solve_te(wl, theta_deg, pitch, layers, eps_sub, M=20, eps_inc=1.0, full=False):
    """layers = [(두께, eps_line, eps_space, fill), ...] 위(입사 쪽)에서 아래로.
    full=False 이면 0차 반사계수 r_s 하나, True 이면 차수별 진폭·효율과 층마다의 모드를 사전으로 낸다."""
    N = 2 * M + 1
    I = np.eye(N)
    k0 = 2.0 * np.pi / wl
    m, k = orders(wl, theta_deg, pitch, M, np.sqrt(eps_inc))
    q_inc = branch(np.sqrt(eps_inc - k ** 2 + 0j))
    q_sub = branch(np.sqrt(eps_sub - k ** 2 + 0j))

    Y = np.diag(q_sub)                      # 기판: 내려가는 평면파뿐이라 U = q S
    store = []
    for (d, e1, e2, f) in reversed(layers):
        q2, W = np.linalg.eig(conv_matrix(e1, e2, f, M) - np.diag(k ** 2))
        q = branch(np.sqrt(q2 + 0j))
        X = np.exp(1j * k0 * q * d)         # |X| <= 1
        WQ = W * q[None, :]
        Rb = np.linalg.solve(WQ + Y @ W, WQ - Y @ W)   # 아래 면에서 c- = Rb X c+
        G = (X[:, None] * Rb) * X[None, :]             # X Rb X
        A = W @ (I + G)                                # 위 면의 S = A c+
        Y = (WQ @ (I - G)) @ np.linalg.inv(A)          # 위 면의 어드미턴스
        store.append(dict(d=d, W=W, q=q, X=X, Rb=Rb, A=A))

    inc = np.zeros(N, dtype=complex)
    inc[M] = 1.0
    r = np.linalg.solve(np.diag(q_inc) + Y, (np.diag(q_inc) - Y) @ inc)
    if not full:
        return r[M]

    S = inc + r
    lay = []
    for L in reversed(store):               # 위에서 아래로 내려가며 층마다 c+, c- 를 푼다
        cp = np.linalg.solve(L["A"], S)
        cm = L["Rb"] @ (L["X"] * cp)
        lay.append(dict(L, cp=cp, cm=cm))
        S = L["W"] @ (L["X"] * cp + cm)
    t = S
    norm = np.real(q_inc[M])
    R = np.abs(r) ** 2 * np.real(q_inc) / norm
    T = np.abs(t) ** 2 * np.real(q_sub) / norm   # 흡수 기판이면 의미가 없다(무손실 검사용)
    return dict(m=m, k=k, r=r, t=t, R=R, T=T, q_inc=q_inc, q_sub=q_sub, layers=lay,
                k0=k0, M=M, inc=inc)


def field_ey(sol, x, z):
    """solve_te(full=True)의 결과로 E_y(x, z)를 합성한다. z = 0 이 맨 위 층의 윗면, 기판 윗면은 층 두께의 합."""
    k0, k = sol["k0"], sol["k"]
    phase_x = np.exp(1j * k0 * np.outer(x, k))          # (len(x), N)
    out = np.zeros((len(z), len(x)), dtype=complex)
    z_top = 0.0
    bounds = []
    for L in sol["layers"]:
        bounds.append((z_top, z_top + L["d"], L))
        z_top += L["d"]
    z_sub = z_top
    for i, zz in enumerate(z):
        if zz < 0:
            S = sol["inc"] * np.exp(1j * k0 * sol["q_inc"] * zz) + sol["r"] * np.exp(-1j * k0 * sol["q_inc"] * zz)
        elif zz >= z_sub:
            S = sol["t"] * np.exp(1j * k0 * sol["q_sub"] * (zz - z_sub))
        else:
            for (a, b, L) in bounds:
                if a <= zz < b:
                    zl = zz - a
                    S = L["W"] @ (np.exp(1j * k0 * L["q"] * zl) * L["cp"]
                                  + np.exp(1j * k0 * L["q"] * (L["d"] - zl)) * L["cm"])
                    break
        out[i] = phase_x @ S
    return out


# ---------------------------------------------------------------------------
# 대조용: 장을 위에서 아래로 그대로 옮기는 전달 행렬(한 층). 차수가 늘면 무너진다
# ---------------------------------------------------------------------------
def solve_te_transfer(wl, theta_deg, pitch, d, e1, e2, f, eps_sub, M):
    N = 2 * M + 1
    k0 = 2.0 * np.pi / wl
    m, k = orders(wl, theta_deg, pitch, M)
    qi = branch(np.sqrt(1.0 - k ** 2 + 0j))
    qs = branch(np.sqrt(eps_sub - k ** 2 + 0j))
    q2, W = np.linalg.eig(conv_matrix(e1, e2, f, M) - np.diag(k ** 2))
    q = branch(np.sqrt(q2 + 0j))
    Wi = np.linalg.inv(W)
    ep, em = np.exp(1j * k0 * q * d), np.exp(-1j * k0 * q * d)   # em 은 exp(+kappa d) 로 자란다
    T11 = W @ np.diag((ep + em) / 2) @ Wi
    T12 = W @ np.diag((ep - em) / (2 * q)) @ Wi
    T21 = W @ np.diag(q * (ep - em) / 2) @ Wi
    T22 = T11
    inc = np.zeros(N, dtype=complex)
    inc[M] = 1.0
    A = np.block([[T11 - T12 * qi[None, :], -np.eye(N)], [T21 - T22 * qi[None, :], -np.diag(qs)]])
    b = -np.concatenate([(T11 + T12 * qi[None, :]) @ inc, (T21 + T22 * qi[None, :]) @ inc])
    return np.linalg.solve(A, b)[M]
