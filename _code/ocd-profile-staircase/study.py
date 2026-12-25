"""OCD 4편 계산. 결과는 results.npz(커밋하지 않는다)에 절마다 덧쓴다.

실행: python study.py            전부
      python study.py A D        고른 절만
A. 슬랩의 폭을 읽는 자리(가운데·윗면·아랫면)와 수렴
B. 차수 x 슬랩 지도(p편광, 네 파장)
C. 실무 설정의 Psi·Delta 오차와 계산 시간
D. 계단 오차가 피팅에서 옮겨 가는 곳
E. 슬랩 두께를 고정한 모형: 높이를 훑을 때의 톱니
F. 풋팅: 슬랩을 다시 나눌 때와 고정할 때의 스펙트럼
G. 풋팅: 비용 단면과 피팅
H. 라운딩·풋팅의 신호와 계단 수렴
J. 300~800 nm 의 야코비안(C 의 오차를 형상으로 옮기는 데 쓴다)
K. 벽의 법선을 따라 인수분해한 계산(rcwa_slanted.py)의 차수 수렴
L. 차수를 400까지 올렸을 때 성근 계단의 끝값
M. 높이와 피치를 바꿔 본 슬랩 규칙(N = M 과 슬랩 두께 P/2M), 차수를 올린 s편광의 계단 오차
"""
from __future__ import annotations

import fcntl
import os
os.environ.setdefault("VECLIB_MAXIMUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import sys
import time
import warnings
from multiprocessing import Pool

import numpy as np
from scipy.optimize import least_squares

from materials import eps_si
from rcwa_slanted import solve_slanted
from rcwa_te import solve_te
from rcwa_tm import solve_tm
from staircase import (AOI, CD_MID, HT, PITCH, SWA, foot_count, half_width, slice_sections,
                       slice_uniform, to_layers)

warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "results.npz")
WL10 = np.arange(300.0, 801.0, 10.0)
WL20 = np.arange(300.0, 801.0, 20.0)
WORKERS = 3


def r_p(wl, slabs, M):
    e = eps_si(wl)
    return solve_tm(wl, AOI, PITCH, to_layers(slabs, e), e, M=M)


def r_s(wl, slabs, M):
    e = eps_si(wl)
    return solve_te(wl, AOI, PITCH, to_layers(slabs, e), e, M=M)


def psi_delta(rp, rs):
    rho = rp / rs
    return np.degrees(np.arctan(np.abs(rho))), np.degrees(np.angle(rho))


def spectrum(slabs, M, wls):
    """[Psi, Delta] 를 파장마다 번갈아 적은 벡터(도)."""
    out = []
    for w in wls:
        out += list(psi_delta(r_p(w, slabs, M), r_s(w, slabs, M)))
    return np.array(out)


def trap(n, cd=CD_MID, swa=SWA, ht=HT, where="mid"):
    return slice_uniform(half_width(cd, swa, ht), ht, n, where)


def foot(fh, nf, nm, cd=CD_MID, swa=SWA, ht=HT, fw=3.0):
    return slice_sections(half_width(cd, swa, ht, foot_h=fh, foot_w=fw), [fh, ht - fh], [nf, nm])


# A ---------------------------------------------------------------------------
def _a(job):
    wl, where, n = job
    s = trap(n, where=where)
    return r_p(wl, s, 20), r_s(wl, s, 20)


def part_a(pool):
    N = np.array([2, 4, 8, 16, 32, 64, 128])
    out = dict(rule_N=N)
    for wl in (400.0, 600.0):
        ref = np.array(_a((wl, "mid", 1024)))
        for where in ("mid", "top", "bot"):
            v = np.array(pool.map(_a, [(wl, where, int(n)) for n in N]))
            out[f"rule_{where}_{int(wl)}"] = np.abs(v - ref)          # 열: p, s
    return out


# B ---------------------------------------------------------------------------
def _b(job):
    wl, M, n = job
    return r_p(wl, trap(n), M)


def part_b(pool):
    Ms = np.array([10, 20, 30, 40, 60, 80, 120, 160])
    Ns = np.array([2, 4, 8, 16, 32, 64, 128, 256])
    out = dict(map_M=Ms, map_N=Ns)
    for wl in (400.0, 500.0, 600.0, 700.0):
        jobs = [(wl, int(M), int(n)) for M in Ms for n in Ns]
        out[f"map_{int(wl)}"] = np.array(pool.map(_b, jobs, chunksize=1)).reshape(len(Ms), len(Ns))
    return out


# C ---------------------------------------------------------------------------
SETTINGS = [(10, 8), (10, 32), (20, 16), (20, 32), (30, 16), (30, 32), (60, 32), (60, 64)]


def _c(wl):
    # 기준: 차수는 M 80·120 의 1/M 외삽, 슬랩은 128·256 의 1/N^2 외삽(차수 40에서 잰 차이를 더한다)
    a, b = r_p(wl, trap(128), 80), r_p(wl, trap(128), 120)
    c, d = r_p(wl, trap(128), 40), r_p(wl, trap(256), 40)
    ref_p = (120 * b - 80 * a) / 40 + (4 * d - c) / 3 - c
    c, d = r_s(wl, trap(128), 40), r_s(wl, trap(256), 40)
    ref = psi_delta(ref_p, (4 * d - c) / 3)
    rows = [psi_delta(r_p(wl, trap(n), M), r_s(wl, trap(n), M)) for M, n in SETTINGS]
    return [ref] + rows


def part_c(pool):
    v = np.array(pool.map(_c, WL10, chunksize=1))                      # (파장, 1+설정, 2)
    tt = []
    for M, n in SETTINGS:
        best = 1e9
        for _ in range(7):
            t = time.perf_counter()
            r_p(400.0, trap(n), M)
            best = min(best, time.perf_counter() - t)
        tt.append(best)
    return dict(prac_wl=WL10, prac_set=np.array(SETTINGS), prac_ref=v[:, 0], prac_val=v[:, 1:], prac_time=np.array(tt))


# D ---------------------------------------------------------------------------
def _d(job):
    where, n, data = job
    f = lambda p: spectrum(trap(n, *p, where=where), 20, WL10) - data
    s = least_squares(f, (CD_MID, SWA, HT), diff_step=1e-4, method="lm")
    before = f((CD_MID, SWA, HT))
    return [*(s.x - np.array([CD_MID, SWA, HT])), np.abs(before).max(), np.abs(s.fun).max()]


def part_d(pool):
    data = spectrum(trap(256), 20, WL10)
    N = np.array([4, 8, 16, 32, 64])
    v = pool.map(_d, [(w, int(n), data) for w in ("mid", "top") for n in N], chunksize=1)
    v = np.array(v).reshape(2, len(N), 5)
    return dict(leak_N=N, leak_mid=v[0], leak_top=v[1])


# E ---------------------------------------------------------------------------
E_CFG = [("mid", 10.0), ("mid", 2.5), ("top", 10.0), ("top", 2.5)]


def _e(ht):
    ref = spectrum(trap(128, ht=ht), 15, WL20)
    return [ref] + [spectrum(trap(int(np.floor(ht / dz + 0.5)), ht=ht, where=w), 15, WL20) for w, dz in E_CFG]


def jac(f, p0, h=0.1):
    p0 = np.array(p0, float)
    cols = []
    for i in range(len(p0)):
        d = np.zeros(len(p0)); d[i] = h
        cols.append((f(p0 + d) - f(p0 - d)) / (2 * h))
    return np.array(cols).T


def part_e(pool):
    hts = np.arange(71.0, 89.01, 0.25)
    v = np.array(pool.map(_e, hts, chunksize=1))
    J = jac(lambda p: spectrum(trap(128, *p), 15, WL20), (CD_MID, SWA, HT))
    out = dict(saw_ht=hts, saw_J=J)
    for i, (w, dz) in enumerate(E_CFG):
        diff = v[:, i + 1] - v[:, 0]
        # 모형과 참의 차이를 상쇄하려고 피팅이 옮길 값(선형 근사). 열: CD, SWA, HT
        out[f"saw_{w}_{dz:g}"] = np.array([-np.linalg.lstsq(J, d, rcond=None)[0] for d in diff])
    return out


# F ---------------------------------------------------------------------------
FH0 = 8.0


def _f(fh):
    ref = spectrum(foot(fh, 24, 72), 15, WL20)
    row = [ref]
    for n in (16, 32):
        for nf in (foot_count(fh, n), foot_count(FH0, n)):
            row.append(spectrum(foot(fh, nf, n - nf), 15, WL20))
    return row


def part_f(pool):
    fhs = np.round(np.arange(5.0, 11.001, 0.1), 3)
    v = np.array(pool.map(_f, fhs, chunksize=1))
    return dict(foot_fh=fhs, foot_wl=WL20, foot_ref=v[:, 0], foot_free16=v[:, 1], foot_fixed16=v[:, 2],
                foot_free32=v[:, 3], foot_fixed32=v[:, 4])


# G ---------------------------------------------------------------------------
P0 = (CD_MID, SWA, HT)


def foot_model(p, n, nf=None):
    """p = (CD, SWA, HT, fh). nf 를 주지 않으면 fh 가 바뀔 때마다 다시 나눈다."""
    fh = max(p[3], 0.5)
    k = foot_count(fh, n, p[2]) if nf is None else nf
    return spectrum(foot(fh, k, n - k, *p[:3]), 15, WL20)


def _g_cost(job):
    """fh 를 붙잡고 CD·SWA·HT 를 맞춘 비용(제곱합의 절반)."""
    fh, nf, data = job
    s = least_squares(lambda q: foot_model((*q, fh), 16, nf) - data, P0, diff_step=1e-4, method="lm")
    return s.cost


def _g_fit(job):
    truth, start, n, nf = job
    data = spectrum(foot(truth, 24, 72), 15, WL20)
    s = least_squares(lambda p: foot_model(p, n, nf) - data, (*P0, start), diff_step=1e-4, method="lm")
    k = foot_count(s.x[3], n, s.x[2]) if nf is None else nf
    return [truth, start, *(s.x - np.array([*P0, truth])), s.cost, k]


def part_g(pool):
    data = spectrum(foot(7.0, 24, 72), 15, WL20)
    grid = np.round(np.arange(5.5, 9.001, 0.125), 4)
    c = np.array(pool.map(_g_cost, [(f, k, data) for k in (1, 2) for f in grid], chunksize=1)).reshape(2, -1)
    out = dict(cost_fh=grid, cost_nf1=c[0], cost_nf2=c[1])
    for n, truths in ((16, np.arange(6.4, 8.61, 0.2)), (32, np.arange(8.0, 9.61, 0.2))):
        truths = np.round(truths, 3)
        for name, nf in (("free", None), ("fixed", foot_count(FH0, n))):
            jobs = [(t, t + d, n, nf) for t in truths for d in (-1.5, 1.5)]
            out[f"fit_{name}{n}"] = np.array(pool.map(_g_fit, jobs, chunksize=1))
            print("  G", name, n, flush=True)
    return out


# H ---------------------------------------------------------------------------
def _h(job):
    kind, n, wls, M = job
    ht = HT
    if kind == "base":
        s = trap(n)
    elif kind == "cd":
        s = trap(n, cd=CD_MID + 1)
    elif kind == "swa":
        s = trap(n, swa=SWA + 0.5)
    elif kind == "ht":
        s = trap(n, ht=HT + 1)
    elif kind.startswith("r"):
        s = slice_uniform(half_width(r_top=float(kind[1:])), ht, n)
    elif kind == "foot_uni":
        s = slice_uniform(half_width(foot_h=8.0, foot_w=3.0), ht, n)
    elif kind == "foot_sec":
        nf = foot_count(8.0, n)
        s = foot(8.0, nf, n - nf)
    if len(wls) > 1:
        return spectrum(s, M, wls)
    return r_p(wls[0], s, M)


def part_h(pool):
    kinds = ("base", "cd", "swa", "ht", "r3", "r6", "foot_sec")
    v = pool.map(_h, [(k, 128, WL10, 20) for k in kinds], chunksize=1)
    out = dict(sig_wl=WL10)
    for k, a in zip(kinds[1:], v[1:]):
        out[f"sig_{k}"] = (a - v[0]).reshape(-1, 2)
    N = np.array([5, 8, 10, 16, 20, 32, 40, 64, 80, 128, 160])
    out["kink_N"] = N
    for wl in (400.0, 600.0):
        for k in ("base", "r6", "foot_uni", "foot_sec"):
            ref = _h(("foot_sec" if k == "foot_uni" else k, 1280, [wl], 20))
            out[f"kink_{k}_{int(wl)}"] = np.abs(np.array(pool.map(_h, [(k, int(n), [wl], 20) for n in N])) - ref)
    return out


# J ---------------------------------------------------------------------------
def _j(job):
    i, sgn = job
    p = np.array(P0, float)
    p[i] += sgn * 0.1
    return spectrum(trap(64, *p), 20, WL10)


def part_j(pool):
    v = pool.map(_j, [(i, s) for i in range(3) for s in (1, -1)], chunksize=1)
    return dict(prac_J=np.array([(v[2 * i] - v[2 * i + 1]) / 0.2 for i in range(3)]).T)


# K ---------------------------------------------------------------------------
def _k(job):
    kind, wl, M = job
    e = eps_si(wl)
    lay = to_layers(trap(128), e)
    if kind == "slant":
        return solve_slanted(wl, AOI, PITCH, lay, e, SWA, M=M)
    return solve_tm(wl, AOI, PITCH, lay, e, M=M)


def part_k(pool):
    Ms = np.array([5, 7, 10, 15, 20, 30, 40, 60])
    out = dict(slant_M=Ms)
    for wl in (400.0, 600.0):
        for kind in ("slant", "li"):
            out[f"slant_{kind}_{int(wl)}"] = np.array(pool.map(_k, [(kind, wl, int(M)) for M in Ms[::-1]], chunksize=1))[::-1]
    return out


# L ---------------------------------------------------------------------------
def part_l(pool):
    Ms, Ns = np.array([10, 15, 20, 30, 40, 60, 80, 120, 160, 240, 400]), np.array([4, 8, 16, 32])
    jobs = [(400.0, int(M), int(n)) for M in Ms[::-1] for n in Ns]
    v = np.array(pool.map(_b, jobs, chunksize=1)).reshape(len(Ms), len(Ns))[::-1]
    return dict(high_M=Ms, high_N=Ns, high_400=v)


# M ---------------------------------------------------------------------------
SHAPES = [(100.0, 45.0, 40.0), (100.0, 45.0, 80.0), (100.0, 45.0, 160.0), (200.0, 90.0, 80.0), (200.0, 90.0, 160.0)]


def _m(job):
    kind, wl, (P, cd, ht), M, n = job
    e = eps_si(wl)
    lay = to_layers(slice_uniform(half_width(cd, SWA, ht), ht, n), e, P)
    return (solve_te if kind == "s" else solve_tm)(wl, AOI, P, lay, e, M=M)


def part_m(pool):
    """rule_ratio[파장, 모양, 차수, 규칙]: 촘촘한 계단(0.625 nm)이 같은 차수에서 남기는 오차의 몇 배인가."""
    Ms, wls = (20, 40), (400.0, 600.0)
    jobs = []
    for wl in wls:
        for sh in SHAPES:
            P, _, ht = sh
            fine = int(round(ht / 0.625))
            for M, n in [(60, fine), (80, fine)] + [(M, n) for M in Ms for n in (M, int(round(2 * M * ht / P)), fine)]:
                jobs.append(("p", wl, sh, M, n))
    for M in (20, 80):
        jobs += [("s", 400.0, SHAPES[1], M, n) for n in (8, 16, 32, 128, 256)]
    order = np.argsort([-(j[3] ** 3) * j[4] for j in jobs])              # 무거운 것부터
    v = np.empty(len(jobs), complex)
    v[order] = pool.map(_m, [jobs[i] for i in order], chunksize=1)
    p = v[:80].reshape(2, 5, 8)
    ref = (80 * p[..., 1] - 60 * p[..., 0]) / 20
    err = np.abs(p[..., 2:] - ref[..., None]).reshape(2, 5, 2, 3)
    s = v[80:].reshape(2, 5)
    s_ref = (4 * s[:, 4] - s[:, 3]) / 3
    return dict(scale_shape=np.array(SHAPES), scale_M=np.array(Ms), scale_err=err, scale_ratio=err[..., :2] / err[..., 2:],
                scale_s=np.abs(s[:, :3] - s_ref[:, None]))


PARTS = dict(A=part_a, B=part_b, C=part_c, D=part_d, E=part_e, F=part_f, G=part_g, H=part_h, J=part_j, K=part_k, L=part_l, M=part_m)

if __name__ == "__main__":
    with Pool(WORKERS) as pool:
        for name in (sys.argv[1:] or PARTS):
            t0 = time.time()
            new = PARTS[name](pool)
            with open(OUT + ".lock", "w") as lk:           # 여러 절을 동시에 돌려도 서로 덮어쓰지 않게
                fcntl.flock(lk, fcntl.LOCK_EX)
                old = dict(np.load(OUT)) if os.path.exists(OUT) else {}
                old.update(new)
                np.savez(OUT, **old)
            print(f"{name} {time.time() - t0:.0f} s", flush=True)
