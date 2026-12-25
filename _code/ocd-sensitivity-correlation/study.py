"""OCD 6편 계산. 결과는 results.npz(커밋하지 않는다)에 절마다 덧쓴다.

실행: python study.py            전부(6분쯤. 대부분 E 의 몬테카를로다)
      python study.py A B        고른 절만
A. 기준 대상의 변화율: 입사각 45~75도, 300~800 nm 10 nm 간격
B. 410 nm 의 까닭: 피치, 흡수, 차수를 바꾼 변화율
C. 풋팅과 라운딩을 넣은 변화율
D. 안 보이는 조합을 모형으로 실제로 움직인 스펙트럼, 높이를 1 nm 틀리게 붙잡은 피팅
E. 몬테카를로: 잡음을 300번 새로 얹어 다시 맞춘 결과
"""
from __future__ import annotations

import fcntl
import os
import sys
import time
from multiprocessing import Pool

import uncertainty as U                      # 스레드 수를 먼저 묶는다
import numpy as np

from materials import eps_si

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "results.npz")
WL = np.arange(300.0, 801.0, 10.0)
LONG = WL >= 520.0
AOIS = np.arange(45.0, 76.0, 10.0)
PITCHES = np.arange(80.0, 131.0, 10.0)
WORKERS = 6
TRIALS = 300


def lossless(wl):
    return complex(np.sqrt(eps_si(wl)).real ** 2, 1e-9)


def _jac(job):
    p, names, wl, kw = job
    return U.amplitude_jacobian(p, names, wl, **kw)


def jac(pool, p, names=U.KEYS, wls=WL, **kw):
    R = pool.map(_jac, [(p, names, w, kw) for w in wls])
    return np.array([a for a, _ in R]), np.array([b for _, b in R])


def part_a(pool):
    R = [jac(pool, U.BASE, aoi=a) for a in AOIS]
    return dict(wl=WL, aoi=AOIS, base_r=np.array([a for a, _ in R]), base_D=np.array([b for _, b in R]))


def part_b(pool):
    out = {}
    R = [jac(pool, dict(U.BASE, cd=0.45 * P), pitch=P) for P in PITCHES]
    out.update(pitch=PITCHES, pitch_r=np.array([a for a, _ in R]), pitch_D=np.array([b for _, b in R]))
    out["lossless_r"], out["lossless_D"] = jac(pool, U.BASE, eps=lossless)
    out["order0_r"], out["order0_D"] = jac(pool, U.BASE, M=0)
    return out


def part_c(pool):
    f = dict(U.BASE, foot_h=8.0, foot_w=3.0)
    g = dict(U.BASE, r_top=5.0)
    fr, fD = jac(pool, f, U.KEYS + ("foot_h", "foot_w"))
    gr, gD = jac(pool, g, U.KEYS + ("r_top",), N=32)
    return dict(foot_r=fr, foot_D=fD, round_r=gr, round_D=gD)


def _ncs(job):
    x, wl = job
    return U.ncs(U.amplitudes(dict(zip(U.KEYS, x)), wl))


def model(pool, x, wls):
    return np.array(pool.map(_ncs, [(x, w) for w in wls]))


def base_jacobian():
    r = np.load(OUT)
    i = int(np.argmin(abs(r["aoi"] - 65)))
    return U.ncs_jacobian(r["base_r"][i], r["base_D"][i])


def part_d(pool):
    J = base_jacobian()
    x0 = np.array([U.BASE[k] for k in U.KEYS])
    v = U.compensation(U.covariance(J[LONG]), 2)
    y0 = model(pool, x0, WL)
    moves = {"ht": np.array([0, 0, 1.0]), "swa": np.array([0, v[1], 0]), "both": v}
    out = {f"move_{k}": model(pool, x0 + d, WL) - y0 for k, d in moves.items()}
    out["move_v"] = v
    for tag, m in (("full", WL > 0), ("long", LONG)):          # 높이를 81 nm 로 붙잡고 폭과 측벽각을 맞춘다
        x = x0 + [0, 0, 1.0]
        G = np.linalg.pinv(J[m][:, :, :2].reshape(-1, 2))
        for _ in range(8):
            res = y0[m] - model(pool, x, WL[m])
            step = G @ res.ravel()
            x[:2] += step
        out[f"held_{tag}"] = np.array([*(x - x0), np.sqrt((res ** 2).mean()), np.abs(step).max()])
    return out


def _trial(job):
    seed, wls, G, y0, x0 = job
    y = y0 + U.SIGMA * np.random.default_rng(seed).standard_normal(y0.shape)
    x = x0.copy()
    for _ in range(2):                                          # 고정한 야코비안으로 걷는 가우스-뉴턴
        step = G @ (y - np.array([_ncs((x, w)) for w in wls])).ravel()
        x = x + step
    return np.append(x - x0, np.abs(step).max())


def part_e(pool):
    J = base_jacobian()
    x0 = np.array([U.BASE[k] for k in U.KEYS])
    y0 = model(pool, x0, WL)
    out = {}
    for tag, m in (("full", WL > 0), ("long", LONG)):
        G = np.linalg.pinv(J[m].reshape(-1, 3))
        out[f"mc_{tag}"] = np.array(pool.map(_trial, [(s, WL[m], G, y0[m], x0) for s in range(TRIALS)], chunksize=5))
    return out


PARTS = dict(A=part_a, B=part_b, C=part_c, D=part_d, E=part_e)

if __name__ == "__main__":
    with Pool(WORKERS) as pool:
        for name in (sys.argv[1:] or PARTS):
            t0 = time.time()
            new = PARTS[name](pool)
            with open(OUT + ".lock", "w") as lk:                # 여러 절을 동시에 돌려도 서로 덮어쓰지 않게
                fcntl.flock(lk, fcntl.LOCK_EX)
                old = dict(np.load(OUT)) if os.path.exists(OUT) else {}
                old.update(new)
                np.savez(OUT, **old)
            print(f"{name} {time.time() - t0:.0f} s", flush=True)
