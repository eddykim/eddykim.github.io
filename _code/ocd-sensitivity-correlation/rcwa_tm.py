"""1차원 선격자의 p편광(TM) RCWA. OCD 3편에서 2편의 s편광 판(rcwa_te.py)에 더한다.

규약(2편과 같다)
    물리 규약 exp(-i w t), N = n + i k. x 주기 방향, y 선 방향, z 깊이(+z 가 기판 쪽). 방위각 0.
    p편광은 자기장이 선을 따른다: H = (0, H_y, 0), E = (E_x, 0, E_z).
    차수 m = -M..M, k_m = n_inc sin(theta) - m lambda / P.
장의 이름
    h = Z0 H_y 를 차수로 편다: h(x, z) = sum_m h_m(z) exp(i k0 k_m x). z' = k0 z.
    맥스웰 방정식에서
        eps E_x = -i dh/dz'          (벽에서 이어지는 양 D. E_x 자신은 벽에서 eps 비만큼 뛴다)
        eps E_z = -K h               (벽에서 끊기는 양. E_z 자신은 벽과 나란해서 이어진다)
        dE_x/dz' = i h + i K E_z
인수분해(Li 1996)
    D = eps * E_x 를 E_x = A D 로 적는다. eps 와 E_x 는 벽에서 서로 반대로 끊기고 곱 D 는 이어진다.
                               rule="li"      : A = [[1/eps]]          (Li 의 역규칙: D = [[1/eps]]^-1 E_x)
                               rule="laurent" : A = inv([[eps]])       (로랑 규칙: D = [[eps]] E_x. opticore 의 inv_eps_convmat=None 과 같다)
    E_z = (1/eps) * (eps E_z): 같은 꼴이라 역규칙 E_z = inv([[eps]]) (-K h). 이 자리는 두 꼴이 같다.
    그래서 d^2 h / dz'^2 = -inv(A) (I - K inv([[eps]]) K) h 이고, 고유값 문제는
        inv(A) (I - K inv([[eps]]) K) w = q^2 w.
    균일한 층이면 eps - k^2 로 돌아간다. M = 0 이면 Li 꼴은 1축 박막(eps_x = <1/eps>^-1, eps_z = <eps>),
    로랑 꼴은 등방 <eps> 박막이 된다.
층 잇기(2편의 행렬판 Rouard 와 같다)
    짝이 되는 장은 E_x 다. E_x = Z h 인 행렬 Z 를 기판(Z = diag(q_sub / eps_sub))에서 위로 접어 올린다.
    층의 모드 행렬은 h 쪽이 W, E_x 쪽이 V = A W Q 다(2편의 W Q 자리).
반사계수
    r 은 반사 h 와 입사 h 의 비(H_y 비)다. 균일막에서 (N2 cos t1 - N1 cos t2)/(N2 cos t1 + N1 cos t2) 와 같다.
"""
from __future__ import annotations

import numpy as np

from rcwa_te import branch, conv_matrix, orders


def tm_matrices(e_line, e_space, fill, M, k, rule="li"):
    """격자층의 (A, [[eps]]^-1, 고유값 문제의 행렬). k 는 차수별 가로 파수(k0 로 나눈 값)."""
    E = conv_matrix(e_line, e_space, fill, M)
    Ei = np.linalg.inv(E)
    if rule == "li":
        A = conv_matrix(1.0 / e_line, 1.0 / e_space, fill, M)
    elif rule == "laurent":
        A = Ei
    else:
        raise ValueError(rule)
    K = np.diag(k)
    Mat = np.linalg.solve(A, np.eye(len(k)) - K @ Ei @ K)
    return A, Ei, Mat


def layer_modes_tm(wl, theta_deg, pitch, e_line, e_space, fill, M, rule="li"):
    """격자층의 TM 고유 모드. q 는 Im q >= 0 쪽 가지, W 의 열이 모드의 차수별 h 진폭."""
    _, k = orders(wl, theta_deg, pitch, M)
    _, _, Mat = tm_matrices(e_line, e_space, fill, M, k, rule)
    q2, W = np.linalg.eig(Mat)
    return k, branch(np.sqrt(q2 + 0j)), W


def solve_tm(wl, theta_deg, pitch, layers, eps_sub, M=20, eps_inc=1.0, rule="li", full=False):
    """layers = [(두께, eps_line, eps_space, fill), ...] 위(입사 쪽)에서 아래로.
    full=False 이면 0차 반사계수 r_p 하나, True 이면 차수별 진폭·효율과 층마다의 모드를 사전으로 낸다."""
    N = 2 * M + 1
    I = np.eye(N)
    k0 = 2.0 * np.pi / wl
    m, k = orders(wl, theta_deg, pitch, M, np.sqrt(eps_inc))
    q_inc = branch(np.sqrt(eps_inc - k ** 2 + 0j))
    q_sub = branch(np.sqrt(eps_sub - k ** 2 + 0j))

    Z = np.diag(q_sub / eps_sub)            # 기판: 내려가는 평면파뿐이라 E_x = (q / eps) h
    store = []
    for (d, e1, e2, f) in reversed(layers):
        A, Ei, Mat = tm_matrices(e1, e2, f, M, k, rule)
        q2, W = np.linalg.eig(Mat)
        q = branch(np.sqrt(q2 + 0j))
        X = np.exp(1j * k0 * q * d)         # |X| <= 1
        V = A @ (W * q[None, :])            # 모드의 E_x 쪽 행렬(2편의 W Q 자리)
        Rb = np.linalg.solve(V + Z @ W, V - Z @ W)     # 아래 면에서 c- = Rb X c+
        G = (X[:, None] * Rb) * X[None, :]             # X Rb X
        Atop = W @ (I + G)                             # 위 면의 h = Atop c+
        Z = (V @ (I - G)) @ np.linalg.inv(Atop)        # 위 면에서 E_x = Z h
        store.append(dict(d=d, W=W, q=q, X=X, Rb=Rb, A=Atop, Afac=A, Ei=Ei))

    inc = np.zeros(N, dtype=complex)
    inc[M] = 1.0
    Yi = np.diag(q_inc / eps_inc)
    r = np.linalg.solve(Yi + Z, (Yi - Z) @ inc)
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
    norm = np.real(q_inc[M] / eps_inc)
    R = np.abs(r) ** 2 * np.real(q_inc / eps_inc) / norm
    T = np.abs(t) ** 2 * np.real(q_sub / eps_sub) / norm   # 흡수 기판이면 의미가 없다(무손실 검사용)
    return dict(m=m, k=k, r=r, t=t, R=R, T=T, q_inc=q_inc, q_sub=q_sub, layers=lay,
                k0=k0, M=M, inc=inc)


def layer_fields_tm(sol, i_layer, z_local):
    """solve_tm(full=True)의 i_layer 번째 층(위에서 0) 안, 윗면에서 z_local 만큼 내려간 깊이의
    차수별 (h, D = eps E_x, E_x, E_z). 모두 E 를 Z0 H 와 같은 단위로 잰 값이다."""
    L = sol["layers"][i_layer]
    k0, k = sol["k0"], sol["k"]
    down = np.exp(1j * k0 * L["q"] * z_local) * L["cp"]
    up = np.exp(1j * k0 * L["q"] * (L["d"] - z_local)) * L["cm"]
    h = L["W"] @ (down + up)
    D = L["W"] @ (L["q"] * (down - up))     # -i dh/dz'
    Ex = L["Afac"] @ D
    Ez = L["Ei"] @ (-k * h)
    return h, D, Ex, Ez


def synth(coeffs, k, k0, x):
    """차수별 진폭을 x 에서 합성한다: sum_m c_m exp(i k0 k_m x)."""
    return np.exp(1j * k0 * np.outer(x, k)) @ coeffs


# ---------------------------------------------------------------------------
# 닫힌 식: 1축 박막 적층의 r_p (균일막과 M = 0 극한의 대조용)
# ---------------------------------------------------------------------------
def rp_uniaxial_film(wl, layers, eps_sub, aoi, eps_inc=1.0):
    """layers = [(두께, eps_x, eps_z)] 위에서 아래로. 등방이면 eps_x = eps_z.
    층 안: q^2 = eps_x (1 - s^2 / eps_z), E_x / h = q / eps_x. 기판에서 위로 접어 올린다(배경이론 3편)."""
    s2 = eps_inc * np.sin(np.deg2rad(aoi)) ** 2
    k0 = 2.0 * np.pi / wl
    yb = branch(np.sqrt(eps_sub - s2 + 0j)) / eps_sub
    for d, ex, ez in reversed(layers):
        q = branch(np.sqrt(ex * (1.0 - s2 / ez) + 0j))
        y = q / ex
        rt = (y - yb) / (y + yb) * np.exp(2j * k0 * q * d)   # 아랫면 반사를 윗면으로 옮긴 값
        yb = y * (1.0 - rt) / (1.0 + rt)                     # 이 층 윗면에서 본 어드미턴스
    y0 = branch(np.sqrt(eps_inc - s2 + 0j)) / eps_inc
    return (y0 - yb) / (y0 + yb)
