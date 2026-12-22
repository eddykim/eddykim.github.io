"""18편 4절: 복원이 만든 가짜 소용돌이. 17편 근접장 B(강한 확산판, 위치 16개, 프로브 모름)를
평평한 출발(실패)과 참 프로브 + 위상 섞음 0.5 rad(성공)로 시드 다섯 개씩 다시 돌려 잔여점을 센다.
진짜 소용돌이(브래그 전위)와 견줄 단서: 자리가 시드마다 같은가, 진폭이 어디서 0으로 떨어지는가, 데이터 잔차.
결과 $PTY18_RUNS/vortex18.json, 영상 vortex18_images.npz.
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "ptycho-near-field-tomography-bragg"))
os.environ.setdefault("PTY17_RUNS", os.environ.get("PTY18_RUNS", "runs18"))

import nearfield17 as NF                                      # noqa: E402
from core17 import smooth_noise                              # noqa: E402
from unwrap18 import residues                                # noqa: E402

RUNS = os.environ.get("PTY18_RUNS", "runs18")
os.makedirs(RUNS, exist_ok=True)
SEEDS = (0, 1, 2, 3, 4)


def main():
    P_strong = NF.diffuser(np.pi)
    true = NF.crop(NF.OBJ)
    out = dict(true=dict(n_residues=int(np.abs(residues(np.angle(true))).sum()),
                         amp_min=float(np.abs(true).min()), phase_range=float(np.ptp(np.angle(true)))))
    runs = []
    keep = {"true": true.astype(np.complex64)}
    for start in ("flat", 0.5):
        for sd in SEEDS:
            I = NF.measure(P_strong, NF.scan(4, sd), sd)
            if start == "flat":
                P0 = NF.WIN * np.sqrt(I.mean())
            else:
                P0 = P_strong * np.exp(1j * start * smooth_noise(NF.M, 6.0, np.random.default_rng(300 + sd)))
            r = NF.one(P_strong, 4, sd, P0=P0, probe_from=5 if start == "flat" else 0, keep=True)
            O = r.pop("_O")
            r.pop("_P")
            rr = residues(np.angle(O))
            pos = np.argwhere(rr != 0)
            amp = np.abs(O) / np.median(np.abs(O))
            r.update(start=str(start), n_residues=int(np.abs(rr).sum()),
                     residues=[[int(i), int(j), int(rr[i, j])] for i, j in pos],
                     amp_at_residues=[float(amp[i:i + 2, j:j + 2].min()) for i, j in pos],
                     amp_min=float(amp.min()), amp_true_min=float((np.abs(true) / np.median(np.abs(true))).min()),
                     phase_range=float(np.ptp(np.angle(O))))
            runs.append(r)
            print(start, sd, json.dumps({k: v for k, v in r.items() if k != "hist"}), flush=True)
            if sd in (0, 1):
                keep[f"{start}_{sd}"] = O.astype(np.complex64)
    out["runs"] = runs
    with open(os.path.join(RUNS, "vortex18.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1)
    np.savez_compressed(os.path.join(RUNS, "vortex18_images.npz"), **keep)
    print("done", flush=True)


if __name__ == "__main__":
    main()
