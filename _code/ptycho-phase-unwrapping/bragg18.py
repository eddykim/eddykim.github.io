"""18편 3절: 17편 브래그 복원(칼날 전위 + 팽창 중심)의 위상을 방법마다 펼쳐 변형률과 변위를 견준다.

복원은 17편 bragg17과 같은 설정으로 시드 0·1·2, 프로브 앎(200회)·모름(600회)을 다시 돌린다(영상을 다 남기려고).
상수·기울기 모호성은 참값으로 뺀 뒤(17편 oracle) 펼치기만 견준다.
방법: 복소 기울기(17편, 펼치지 않음) / Goldstein 자동 절단 / 신뢰도(skimage) / 최소자승 / 진폭 가중 최소자승 /
      미끄럼면(심부 왼쪽, y = 80과 81 사이)에 절단을 일부러 둔 적분.
결과 $PTY18_RUNS/bragg18.json, 영상 bragg18_images.npz.
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "ptycho-near-field-tomography-bragg"))
os.environ.setdefault("PTY17_RUNS", os.environ.get("PTY18_RUNS", "runs18"))

import bragg17 as B                                   # noqa: E402
from core17 import ptycho_far_batch, far_simulate    # noqa: E402
from unwrap18 import (wrap, residues, integrate, goldstein, reliability,  # noqa: E402
                      ls_dct, ls_weighted, congruence)

RUNS = os.environ.get("PTY18_RUNS", "runs18")
os.makedirs(RUNS, exist_ok=True)
K = B.D_PX / (2 * np.pi)          # 위상(rad) → 변위(화소)


def support(O):
    """결정 영역. 기준은 진폭의 75 % 분위수(결정이 캔버스의 45 %를 차지하므로 결정 안의 값)이다.
    최댓값을 기준으로 하면 안 된다: 프로브 모름 복원은 프로브 세기를 고정하며 시편을 반대로 키우므로
    조명이 닿지 않는 구석의 진폭이 끝없이 불어난다(시드 0에서 19만, 12-22). 그런 화소는 빼 두고,
    조명 밖에서 우연히 기준을 넘은 섬도 빼려고 가장 큰 연결 영역 하나만 남긴다."""
    from scipy import ndimage
    a = np.abs(O)
    ref = np.percentile(a, 75)
    m = (a > 0.5 * ref) & (a < 2 * ref)
    lab, n = ndimage.label(m)
    if n > 1:
        m = lab == (np.argmax(np.bincount(lab.ravel())[1:]) + 1)
    return m


def glide_cut(shape):
    """심부 (80.5, 140.5)에서 왼쪽으로, 80행과 81행 사이 변을 막는다(17편 변위 식의 arctan2 절단과 같은 자리)."""
    by = np.zeros((shape[0] - 1, shape[1]), bool)
    by[B.CORE[0], :B.CORE[1] + 1] = True
    return by


def grad_x(u):
    return (np.roll(u, -1, 1) - np.roll(u, 1, 1)) / 2


def grad_y(u):
    return (np.roll(u, -1, 0) - np.roll(u, 1, 0)) / 2


def methods(O, axis):
    """O: 상수·기울기 맞춘 복원. axis: 1이면 G ∥ x(변형률 ε_xx = K ∂φ/∂x), 0이면 G ∥ y."""
    m = support(O)
    w = np.angle(O)
    out = {}
    out["complex"] = None                      # 변형률만(변위는 없다)
    out["goldstein"], cut = goldstein(w, m)
    out["reliability"] = reliability(w, m)
    out["ls"] = np.where(m, ls_dct(w, m), np.nan)
    out["wls"] = np.where(m, ls_weighted(w, np.abs(O) * m)[0], np.nan)
    out["glide"] = integrate(w, m, block_y=glide_cut(w.shape))
    return out, cut, m, w


def evaluate(O, true_u, true_e, axis, evalm):
    U, cut, m, w = methods(O, axis)
    gy, gx = B.phase_grad(O)
    res = {}
    for k, u in U.items():
        if u is None:
            e = K * (gx if axis == 1 else gy)
            res[k] = dict(strain_rms=float(np.sqrt(np.mean((e - true_e)[evalm] ** 2))))
            continue
        e = K * (grad_x(u) if axis == 1 else grad_y(u))
        d = K * u - true_u
        ok = evalm & np.isfinite(d)
        if not ok.any():
            res[k] = dict(n_eval=0)
            continue
        d = d - np.median(d[ok])
        res[k] = dict(strain_rms=float(np.sqrt(np.nanmean((e - true_e)[ok] ** 2))),
                      disp_rms=float(np.sqrt(np.mean(d[ok] ** 2))),
                      frac_off_by_b=float(np.mean(np.abs(d[ok]) > B.D_PX / 2)),
                      congruence=congruence(u, w, ok), n_eval=int(ok.sum()))
    r = residues(w)
    inside = m[:-1, :-1] & m[1:, 1:] & m[:-1, 1:] & m[1:, :-1]
    res["residues"] = [[int(i), int(j), int(r[i, j])] for i, j in np.argwhere((r != 0) & inside)]
    res["n_residues_all"] = int(np.abs(r).sum())
    res["n_residues_support"] = len(res["residues"])
    return res, U, cut, m


def main():
    s = B.shape_fn()
    ux, uy = B.displacement()
    G = 2 * np.pi / B.D_PX
    true = np.stack([s * np.exp(1j * G * ux), s * np.exp(1j * G * uy)])
    exx_t, eyy_t, _ = B.strains(true[0], true[1])
    yy, xx = np.indices((B.H, B.W))
    inner = (np.abs(yy - B.CY) < B.HY - 6) & (np.abs(xx - B.CX) < B.HX - 6)
    core = np.hypot(yy - B.CORE[0] - 0.5, xx - B.CORE[1] - 0.5) < 4
    evalm = inner & ~core
    out = dict(setup=dict(b_px=B.D_PX, core=[B.CORE[0] + 0.5, B.CORE[1] + 0.5], exx_rms=float(np.std(exx_t[evalm])),
                          eyy_rms=float(np.std(eyy_t[evalm]))))
    keep = {}
    # 참값
    for gi, (axis, tu, te) in enumerate([(1, ux, exx_t), (0, uy, eyy_t)]):
        r, U, cut, m = evaluate(true[gi], tu, te, axis, evalm)
        out[f"true_G{gi + 1}"] = r
        print("true", gi + 1, json.dumps(r), flush=True)
        if gi == 0:
            keep.update({"true_" + k: v for k, v in U.items() if v is not None})
            keep["true_cut"] = cut
    # 복원
    P = B.probe()
    runs = []
    for sd in B.SEEDS:
        pos = B.positions(sd)
        I, scale = far_simulate(true, P, pos, B.PHOTONS, sd)
        y, x = np.indices((B.MW, B.MW)) - (B.MW - 1) / 2
        P0 = (np.hypot(y, x) <= 12).astype(complex)
        P0 *= np.sqrt(I.sum(axis=(2, 3)).max() / B.MW**2 / np.sum(np.abs(P0) ** 2))
        for name, Pst, pf, nit in [("known", P * np.sqrt(scale), 10**9, B.N_IT), ("unknown", P0, 5, B.N_IT_UNKNOWN)]:
            O, Pr, res = ptycho_far_batch(I, pos, Pst, (B.H, B.W), nit, sd, alpha=1.0, amp_max=1.0, probe_from=pf)
            row = dict(seed=sd, case=name, res=res)
            for gi, (axis, tu, te) in enumerate([(1, ux, exx_t), (0, uy, eyy_t)]):
                Q = B.oracle(O[gi], true[gi], evalm)
                r, U, cut, m = evaluate(Q, tu, te, axis, evalm)
                row[f"G{gi + 1}"] = r
                if sd == 0 and name == "known" and gi == 0:
                    keep.update({"known_" + k: v for k, v in U.items() if v is not None})
                    keep["known_cut"] = cut
                    keep["known_O1"] = Q
                    keep["known_support"] = m
            runs.append(row)
            print("run", sd, name, json.dumps({k: (v if k in ("seed", "case", "res") else
                                                   {kk: vv for kk, vv in v.items() if kk != "residues"})
                                               for k, v in row.items()}), flush=True)
            print("   residues G1", row["G1"]["residues"], "G2", row["G2"]["residues"], flush=True)
    out["runs"] = runs
    with open(os.path.join(RUNS, "bragg18.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1)
    np.savez_compressed(os.path.join(RUNS, "bragg18_images.npz"), ux=ux, uy=uy, exx_t=exx_t, evalm=evalm, s=s,
                        **{k: (v.astype(np.complex64) if np.iscomplexobj(v) else v) for k, v in keep.items()})
    print("done", flush=True)


if __name__ == "__main__":
    main()
