"""18편 1절: 공통 시험 장에서 펼치기 방법 넷을 견준다(넘파이만, 맥·winpc 어디서나).

시험 장(160×160): 완만한 언덕(높이 22 rad, 이웃 차 최대 0.44 rad) + 소용돌이 한 쌍(+1, −1, 40 화소 떨어짐).
진폭은 소용돌이 심부에서 0으로 떨어진다(실제 파동장처럼). 참 위상의 절단은 두 심부 사이의 선분이다.
노이즈 0과 0.7 rad(위상에 더한 정규 노이즈).
잣대: 목표 = 참 위상 + 노이즈(측정이 담은 것). 상수를 맞춘 뒤 rms, π 넘게 틀린 화소 비율, 접힘 일치.
결과 $PTY18_RUNS/test18.json, 영상 test18_images.npz.
"""
import json
import os
import time

import numpy as np

from unwrap18 import wrap, residues, goldstein, reliability, ls_dct, ls_weighted, congruence

RUNS = os.environ.get("PTY18_RUNS", "runs18")
os.makedirs(RUNS, exist_ok=True)
M = 160
C1, C2 = (80.5, 60.5), (80.5, 100.5)


def field():
    yy, xx = np.indices((M, M)).astype(float)
    hill = 22 * np.exp(-((yy - 80) ** 2 + (xx - 80) ** 2) / (2 * 30**2))
    vort = np.arctan2(yy - C1[0], xx - C1[1]) - np.arctan2(yy - C2[0], xx - C2[1])
    amp = np.ones((M, M))
    for c in (C1, C2):
        amp *= 1 - np.exp(-((yy - c[0]) ** 2 + (xx - c[1]) ** 2) / (2 * 4**2))
    return hill, vort, amp


def main():
    hill, vort, amp = field()
    truth = hill + vort
    out = dict(setup=dict(M=M, hill_height=22.0, hill_max_step=float(np.abs(np.diff(hill, axis=1)).max()),
                          cores=[C1, C2]))
    keep = dict(truth=truth, amp=amp)
    for noise in (0.0, 0.7):
        n = np.random.default_rng(0).normal(0, noise, truth.shape) if noise else np.zeros_like(truth)
        target = truth + n
        w = wrap(target)
        r = residues(w)
        res = dict(noise=noise, n_residues=int(np.abs(r).sum()))
        t = time.time()
        ug, cut = goldstein(w)
        U = dict(goldstein=ug, reliability=reliability(w), ls=ls_dct(w), wls=ls_weighted(w, amp)[0])
        res["cut_px"] = int(cut.sum())
        for k, u in U.items():
            d = u - target
            d -= np.median(d)
            res[k] = dict(rms=float(np.sqrt(np.mean(d**2))), frac_wrong=float(np.mean(np.abs(d) > np.pi)),
                          congruence=congruence(u, w), range=float(u.max() - u.min()))
        res["true_range"] = float(target.max() - target.min())
        res["sec"] = round(time.time() - t, 2)
        out[f"noise_{noise}"] = res
        print(json.dumps(res), flush=True)
        tag = "n0" if noise == 0 else "n7"
        keep[f"{tag}_w"] = w
        keep[f"{tag}_cut"] = cut
        keep[f"{tag}_res"] = r
        for k, u in U.items():
            d = u - target
            keep[f"{tag}_{k}"] = d - np.median(d)
    # 교차검증: 가중치 1인 가중 최소자승(PCG) = DCT 최소자승
    w = wrap(truth)
    a = ls_dct(w)
    b, nit = ls_weighted(w, np.ones_like(w))
    out["xcheck_wls_ones_vs_dct"] = float(np.abs((a - a.mean()) - (b - b.mean())).max())
    out["xcheck_wls_ones_iters"] = nit
    print("xcheck", out["xcheck_wls_ones_vs_dct"], nit)
    with open(os.path.join(RUNS, "test18.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1)
    np.savez_compressed(os.path.join(RUNS, "test18_images.npz"), **{k: v.astype(np.float32) for k, v in keep.items()})


if __name__ == "__main__":
    main()
