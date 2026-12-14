"""14편 2절: Brain 과 같은 기하로 일곱 파장이 섞인 합성 데이터를 만든다.
사용: python synth_poly.py <probe_npz> <out_h5> [seed]
  probe_npz : 실측 복원 결과(PTY14_RUNS/fixed_nl7_100.npz)의 일곱 프로브를 참 프로브로 쓴다.
  out_h5    : PtyLab 이 읽는 hdf5. 참 시편·표지 위치는 같은 이름의 _truth.npz 에 둔다.
시편: 위상 무늬 φ(λ) = φ0·λ0/λ (분산 없는 얇은 시편) + 파장 k 에만 있는 표지 원판 k (0.6 rad).
잡음: 실측 패턴 한 장의 평균 광자 수에 맞춘 포아송.
"""
import os
import sys

import h5py
import numpy as np
from PtyLab import ExperimentalData, Params, Reconstruction
from PtyLab.Operators import Operators as O
from scipy.ndimage import gaussian_filter

from common14 import BRAIN as SRC

probe_npz, out_h5 = sys.argv[1], sys.argv[2]
seed = int(sys.argv[3]) if len(sys.argv) > 3 else 0
rng = np.random.default_rng(seed)

data = ExperimentalData(SRC, operationMode="CPM")
data.entrancePupilDiameter = 0.2e-3
params = Params()
params.gpuSwitch = False
params.propagatorType = "twoStepPolychrome"
rec = Reconstruction(data, params)
rec.No = 2 ** 10
rec.nlambda = len(rec.spectralDensity)
rec.initialProbe, rec.initialObject = "circ", "ones"
rec.initializeObjectProbe()
rec.esw = None  # 정방향 함수가 돌려주기만 하는 자리
lam = np.asarray(rec.spectralDensity, float)
nl, No, Np = rec.nlambda, rec.No, rec.Np

# 참 프로브: 실측 복원의 일곱 프로브
P = np.load(probe_npz)["probe"].astype(np.complex64)  # (7, Np, Np)
assert P.shape == (nl, Np, Np), P.shape
PSHIFT = float(os.environ.get("SYN_PROBESHIFT", "0"))  # 파장 k 의 프로브를 열 방향으로 k·PSHIFT px 옮긴다(가로 색수차 흉내)
if PSHIFT:
    from scipy.ndimage import fourier_shift
    for k in range(nl):
        P[k] = np.fft.ifft2(fourier_shift(np.fft.fft2(P[k]), (0, k * PSHIFT))).astype(np.complex64)
    print("probe shifted by", [k * PSHIFT for k in range(nl)], "px")

# 참 시편
c = No // 2
tex = gaussian_filter(rng.standard_normal((No, No)), 6)
tex *= 0.5 / tex.std()  # 709 nm 에서 위상 표준편차 0.5 rad
amp = 1 - 0.15 * np.clip(gaussian_filter(rng.standard_normal((No, No)), 10) / 0.03, -1, 1)
yy, xx = np.mgrid[:No, :No]
ang = 2 * np.pi * np.arange(nl) / nl
markers = [(int(c + 200 * np.sin(a)), int(c + 200 * np.cos(a))) for a in ang]
obj = np.empty((nl, No, No), np.complex64)
for k in range(nl):
    phi = tex * lam[0] / lam[k]
    r0, c0 = markers[k]
    phi = phi + 0.6 * (((yy - r0) ** 2 + (xx - c0) ** 2) < 15 ** 2)
    obj[k] = amp * np.exp(1j * phi)

# 앞 전파: PtyLab 의 정방향(버그 없음)을 그대로 쓴다
pos = np.asarray(rec.positions)
I = np.zeros((len(pos), Np, Np), np.float32)
for j, (r, q) in enumerate(pos):
    esw = (P * obj[:, r:r + Np, q:q + Np])[:, None, None, None]
    _, ESW = O.propagate_twoStepPolychrome(esw, params, rec)
    I[j] = np.sum(np.abs(ESW) ** 2, axis=(0, 1, 2, 3))

with h5py.File(SRC, "r") as f:
    real = np.clip(f["ptychogram"][:50].astype(float) - 10, 0, None)
scale = real.sum(axis=(1, 2)).mean() / I.sum(axis=(1, 2)).mean()
I = rng.poisson(I * scale).astype(np.float32) + 10  # 실측처럼 배경 10 을 얹어 둔다(복원에서 뺀다)
print(f"photons/pattern {real.sum(axis=(1, 2)).mean():.3g}, scale {scale:.3g}, max {I.max():.0f}")

with h5py.File(SRC, "r") as f, h5py.File(out_h5, "w") as g:
    for k in ["Nd", "dxd", "encoder", "entrancePupilDiameter", "spectralDensity", "wavelength", "zo"]:
        g[k] = f[k][()]
    g["ptychogram"] = I
np.savez_compressed(out_h5.replace(".hdf5", "_truth.npz"), object=obj, probe=P, markers=np.array(markers),
                    positions=pos, spectral=lam, scale=scale)
print("done", out_h5)
