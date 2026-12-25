"""감도, 공분산, 상관. OCD 6편.

측정량은 파장마다 N = cos 2Psi, C = sin 2Psi cos Delta, S = sin 2Psi sin Delta 셋이다(rho = r_p / r_s = tan Psi exp(i Delta)).
잡음은 원소와 파장마다 크기가 같고 서로 독립이라고 둔다(SIGMA).
변수의 단위는 폭과 높이가 nm, 측벽각이 도다.
"""
from __future__ import annotations

import os
os.environ.setdefault("VECLIB_MAXIMUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import warnings

import numpy as np

from materials import eps_si
from rcwa_te import solve_te
from rcwa_tm import solve_tm
from staircase import AOI, PITCH, half_width, slice_sections, slice_uniform, to_layers

warnings.filterwarnings("ignore")
SIGMA = 1e-3
BASE = dict(cd=45.0, swa=86.0, ht=80.0)
KEYS = ("cd", "swa", "ht")
STEP = 0.01


def slabs(p, N=16, n_foot=4):
    """p 에 foot_h, foot_w 가 있으면 풋팅 구간에 n_foot 장을 고정해 준다(4편). r_top 은 윗모서리 라운딩."""
    hw = half_width(p["cd"], p["swa"], p["ht"], p.get("r_top", 0.0), p.get("foot_h", 0.0), p.get("foot_w", 0.0))
    if p.get("foot_h", 0.0) > 0:
        return slice_sections(hw, [p["foot_h"], p["ht"] - p["foot_h"]], [n_foot, N])
    return slice_uniform(hw, p["ht"], N)


def amplitudes(p, wl, aoi=AOI, M=20, N=16, pitch=PITCH, eps=eps_si):
    """0차 반사계수 (r_p, r_s)."""
    e = eps(wl)
    L = to_layers(slabs(p, N), e, pitch)
    return np.array([solve_tm(wl, aoi, pitch, L, e, M=M), solve_te(wl, aoi, pitch, L, e, M=M)])


def ncs(r):
    rho = r[..., 0] / r[..., 1]
    d = 1 + np.abs(rho) ** 2
    return np.stack([(1 - np.abs(rho) ** 2) / d, 2 * rho.real / d, 2 * rho.imag / d], -1)


def amplitude_jacobian(p, names, wl, h=STEP, **kw):
    """(r_p, r_s) 와 그 변화율 (2, 변수 수). 중심차분."""
    out = []
    for n in names:
        a, b = dict(p), dict(p)
        a[n] += h
        b[n] -= h
        out.append((amplitudes(a, wl, **kw) - amplitudes(b, wl, **kw)) / (2 * h))
    return amplitudes(p, wl, **kw), np.array(out).T


def log_derivatives(r, D):
    """d ln r_p, d ln r_s: (..., 2, 변수 수)"""
    return D / r[..., None]


def ncs_jacobian(r, D):
    """dN, dC, dS: (..., 3, 변수 수). 길이는 sin 2Psi |d ln r_p - d ln r_s| 와 같다."""
    rho = (r[..., 0] / r[..., 1])[..., None]
    g = log_derivatives(r, D)
    dr = rho * (g[..., 0, :] - g[..., 1, :])
    d = 1 + np.abs(rho) ** 2
    da = 2 * (np.conj(rho) * dr).real
    return np.stack([-2 * da / d ** 2, 2 * dr.real / d - 2 * rho.real * da / d ** 2,
                     2 * dr.imag / d - 2 * rho.imag * da / d ** 2], -2)


def psi_delta_jacobian(r, D):
    """dPsi, dDelta(도): (..., 2, 변수 수)"""
    psi = np.arctan(np.abs(r[..., 0] / r[..., 1]))[..., None]
    g = log_derivatives(r, D)
    g = g[..., 0, :] - g[..., 1, :]
    return np.degrees(np.stack([0.5 * np.sin(2 * psi) * g.real, g.imag], -2))


def covariance(J, sigma=SIGMA, prior=None):
    """C = (J^T J / sigma^2 + diag(1/prior^2))^-1. 열의 크기를 1로 맞춘 뒤 푼다. prior 는 변수별 표준편차(없으면 inf)."""
    A = J.reshape(-1, J.shape[-1]) / sigma
    if prior is not None:
        A = np.vstack([A, np.diag(1.0 / np.asarray(prior, float))])
    n = np.linalg.norm(A, axis=0)
    _, s, vt = np.linalg.svd(A / n, full_matrices=False)
    V = vt.T / n[:, None]
    return (V / s ** 2) @ V.T


def sigmas(C):
    return np.sqrt(np.diag(C))


def alone(J, sigma=SIGMA):
    """나머지 변수를 참값으로 알 때, 곧 하나만 맞출 때의 표준편차."""
    return sigma / np.linalg.norm(J.reshape(-1, J.shape[-1]), axis=0)


def correlation(C):
    s = sigmas(C)
    return C / np.outer(s, s)


def cosine(J, i, j):
    """두 신호의 닮음."""
    A = J.reshape(-1, J.shape[-1])
    return A[:, i] @ A[:, j] / np.linalg.norm(A[:, i]) / np.linalg.norm(A[:, j])


def compensation(C, k):
    """변수 k 를 1 만큼 틀리게 두었을 때 나머지가 따라가는 양(k 자리는 1). 열의 눈금에 기대지 않는다."""
    return C[:, k] / C[k, k]


def width_row(u, p=BASE):
    """높이 비율 u(0 바닥, 1 꼭대기)의 폭 w = cd + ht (1 - 2u) / tan(swa) 를 (cd, swa, ht) 로 미분한 줄."""
    t = np.radians(p["swa"])
    return np.array([1.0, -p["ht"] * (1 - 2 * u) / np.sin(t) ** 2 * np.pi / 180, (1 - 2 * u) / np.tan(t)])


PAIRS = {"cd_mid, swa": (width_row(0.5), np.array([0, 1.0, 0])), "cd_top, cd_bot": (width_row(1.0), width_row(0.0)),
         "cd_top, swa": (width_row(1.0), np.array([0, 1.0, 0])), "cd_bot, swa": (width_row(0.0), np.array([0, 1.0, 0]))}


def change_variables(C, pair):
    """(cd_mid, swa, ht) 의 공분산을 (pair 의 두 변수, ht) 의 공분산으로."""
    T = np.array([*PAIRS[pair], [0, 0, 1.0]])
    return T @ C @ T.T
