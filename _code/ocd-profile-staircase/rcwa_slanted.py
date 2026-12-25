"""기울어진 벽의 법선을 따라 인수분해하는 p편광 RCWA. OCD 4편에서 참값을 따로 확인하는 데 쓴다.

rcwa_tm.py 는 슬랩마다 벽이 서 있다고 보고 E_x 를 법선 성분으로 다룬다. 실제 벽은 86도로 기울어
법선이 x 에서 4도 돌아가 있다. 여기서는 벽의 법선 n 과 접선 t 로 장을 나눈다(Popov·Neviere 의 생각).
    D_n = eps E_n : D_n 이 이어진다 -> 역규칙   [[1/eps]]^-1
    D_t = eps E_t : E_t 가 이어진다 -> 로랑 규칙 [[eps]]
    [D] = [[eps]] [E] + ([[1/eps]]^-1 - [[eps]]) n (n . E)
오른쪽 벽의 법선은 (c, -s), 왼쪽 벽은 (-c, -s)(z 는 아래로, c = sin swa, s = cos swa)라서 n_x n_z 만 x 의 부호를
따라 바뀐다. 그 부호가 뒤집히는 곳(선 가운데, 빈틈 가운데)에서 eps 는 매끈하므로 인수분해를 해치지 않는다.
E_z 와 E_x 가 섞여서 고유값 문제는 (E_x, h) 를 함께 푸는 2N 크기가 된다. swa = 90 이면 rcwa_tm 의 Li 꼴과 같다.
"""
from __future__ import annotations

import numpy as np

from rcwa_te import branch, conv_matrix, orders


def sign_matrix(M):
    """sign(x) (-P/2 < x < P/2) 의 합성곱 행렬. 차수의 기저는 exp(-2 pi i m x / P)."""
    n = np.arange(-2 * M, 2 * M + 1)
    c = np.zeros(len(n), complex)
    odd = n % 2 != 0
    c[odd] = 2.0 / (1j * np.pi * n[odd])
    i = np.arange(2 * M + 1)
    return c[-(i[:, None] - i[None, :]) + 2 * M]


def solve_slanted(wl, theta_deg, pitch, layers, eps_sub, swa, M=20):
    """layers 는 rcwa_tm.solve_tm 과 같다. 0차 r_p 를 낸다(입사 쪽은 공기)."""
    N = 2 * M + 1
    I = np.eye(N)
    k0 = 2.0 * np.pi / wl
    _, k = orders(wl, theta_deg, pitch, M)
    K = np.diag(k)
    c, s = np.sin(np.deg2rad(swa)), np.cos(np.deg2rad(swa))
    S = sign_matrix(M)
    Z = np.diag(branch(np.sqrt(eps_sub - k ** 2 + 0j)) / eps_sub)
    for d, e1, e2, f in reversed(layers):
        E = conv_matrix(e1, e2, f, M)
        D = np.linalg.inv(conv_matrix(1.0 / e1, 1.0 / e2, f, M)) - E
        Qxx, Qzz = E + c * c * D, E + s * s * D
        Qxz = -c * s * 0.5 * (D @ S + S @ D)
        iz = np.linalg.inv(Qzz)
        A = np.block([[-K @ iz @ Qxz, I - K @ iz @ K],
                      [Qxx - Qxz @ iz @ Qxz, -Qxz @ iz @ K]])      # d/dz' (E_x, h) = i A (E_x, h)
        q, V = np.linalg.eig(A)
        o = np.argsort(-(q.imag + 1e-9 * q.real))                  # 앞의 N 개가 아래로 가는 모드
        dn, up = o[:N], o[N:]
        Ed, Hd, Eu, Hu = V[:N, dn], V[N:, dn], V[:N, up], V[N:, up]
        Xd, Xu = np.exp(1j * k0 * q[dn] * d), np.exp(-1j * k0 * q[up] * d)
        R = np.linalg.solve(Eu - Z @ Hu, Z @ Hd - Ed) * Xd[None, :]
        G = Xu[:, None] * R
        Z = (Ed + Eu @ G) @ np.linalg.inv(Hd + Hu @ G)
    inc = np.zeros(N, complex)
    inc[M] = 1.0
    Y = np.diag(branch(np.sqrt(1.0 - k ** 2 + 0j)))
    return np.linalg.solve(Y + Z, (Y - Z) @ inc)[M]
