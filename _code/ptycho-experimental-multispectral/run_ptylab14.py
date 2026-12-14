"""14편의 PtyLab 복원(실측과 합성). PtyLab 0.3.7, GPU 는 CuPy 가 있으면 쓴다.

사용
  python run_ptylab14.py <반복> <출력 이름> [선택지]

  --nl 1|7        파장 수. 1 이면 같은 설정에서 709 nm 하나로만 푼다(Fraunhofer, 1절 대조).
  --setup official|first
                  official: PtyLab 공식 예제 example_CPM_multiWavelength.py 의 설정(1·2·3·5절).
                            배경 10 빼기, 처음 프로브 지름 0.2 mm, 세기 고정 끔, modulusEnforcedProbe,
                            무게중심 맞춤, 5 회마다 직교화, 이웃 파장 프로브 결합 α 0.5, mPIE β 0.25.
                  first   : 필자가 처음 시도한 설정(3절). PtyLab easyInitialize 기본값(처음 프로브 지름 1 mm),
                            곡률 반경 2z 의 이차 위상, 세기 고정 켬, 결합 α 1, 프로브 매끄럽게, 배경 안 뺌.
  --fix           twoStepPolychrome 역전파 버그를 덧대어 고친 판으로 돈다(twostep_fix.py, 3절).
  --data <hdf5>   데이터 파일(기본 Brain). 합성 시험은 synth_poly.py 의 출력.
  --no-coupling   이웃 파장 프로브 결합을 끈다(2절).
  --true-probe <truth.npz>
                  참 프로브로 고정하고 시편만 푼다(2절). 무게중심 맞춤·결합도 끈다.
  --no-com        무게중심 맞춤을 끈다(5절).
  --cpu           CuPy 가 있어도 CPU 로 돈다.

출력 PTY14_RUNS/<이름>.npz: object (nl, No, No), probe (nl, Np, Np), error, dxo, spectral, zo, positions.
"""
import argparse
import os
import sys
import time

import matplotlib
matplotlib.use("Agg")
import numpy as np  # noqa: E402
import PtyLab  # noqa: E402
from PtyLab import Engines, ExperimentalData, Params, Reconstruction  # noqa: E402
from PtyLab.Monitor.Monitor import DummyMonitor  # noqa: E402
from PtyLab.utils.gpuUtils import asNumpyArray  # noqa: E402
from PtyLab.utils.utils import posit  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import twostep_fix  # noqa: E402
from common14 import BRAIN, RUNS  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("iters", type=int)
ap.add_argument("out")
ap.add_argument("--nl", type=int, default=7)
ap.add_argument("--setup", choices=["official", "first"], default="official")
ap.add_argument("--fix", action="store_true")
ap.add_argument("--data", default=BRAIN)
ap.add_argument("--no-coupling", action="store_true")
ap.add_argument("--true-probe")
ap.add_argument("--no-com", action="store_true")
ap.add_argument("--cpu", action="store_true")
a = ap.parse_args()
if a.fix:
    twostep_fix.apply()
nl = a.nl


def official():
    data = ExperimentalData(a.data, operationMode="CPM")
    data.entrancePupilDiameter = 0.2e-3
    data.ptychogram = posit(data.ptychogram - 10)
    params = Params()
    params.gpuSwitch = not a.cpu
    params.positionOrder = "random"
    params.propagatorType = "twoStepPolychrome" if nl > 1 else "Fraunhofer"
    params.probePowerCorrectionSwitch = False
    params.modulusEnforcedProbeSwitch = True
    params.comStabilizationSwitch = not a.no_com
    params.orthogonalizationSwitch = True
    params.orthogonalizationFrequency = 5
    params.intensityConstraint = "standard"
    params.couplingSwitch = nl > 1 and not a.no_coupling
    params.couplingAleph = 0.5
    rec = Reconstruction(data, params)
    rec.No = 2 ** 10
    if nl == 1:
        rec.spectralDensity = np.atleast_1d(rec.wavelength)
    rec.nlambda = nl
    rec.initialProbe, rec.initialObject = "circ", "ones"
    rec.initializeObjectProbe()
    return data, rec, params, DummyMonitor(), 0.25


def first():
    data, rec, params, monitor, _ = PtyLab.easyInitialize(a.data, operationMode="CPM", dummyMonitor=True)
    rec.No = int(rec.No * 0.9)
    rec.npsm, rec.nosm, rec.nslice = 1, 1, 1
    rec.nlambda = nl
    if nl == 1:
        rec.spectralDensity = np.atleast_1d(data.wavelength)
    rec.initialProbe, rec.initialObject = "circ", "ones"
    rec.initializeObjectProbe()
    rec.probe *= np.exp(1.0j * 2 * np.pi / (rec.wavelength * rec.zo * 2) * (rec.Xp ** 2 + rec.Yp ** 2) / 2)
    params.positionOrder = "random"
    params.propagatorType = "twoStepPolychrome" if nl > 1 else "Fraunhofer"
    params.positionCorrectionSwitch = False
    params.probeSmoothenessSwitch = True
    params.probeSmoothnessAleph = 1e-2
    params.probeSmoothenessWidth = 10
    params.comStabilizationSwitch = 10
    params.orthogonalizationSwitch = False
    params.couplingSwitch = nl > 1
    params.couplingAleph = 1
    params.probePowerCorrectionSwitch = True
    params.fftshiftSwitch = False
    params.intensityConstraint = "standard"
    return data, rec, params, monitor, None


data, rec, params, monitor, beta = official() if a.setup == "official" else first()
params.gpuSwitch = not a.cpu
if a.true_probe:
    tr = np.load(a.true_probe)
    rec.probe = (tr["probe"] * np.sqrt(tr["scale"])).astype(np.complex64)[:, None, None, None]
    params.comStabilizationSwitch = False
    params.modulusEnforcedProbeSwitch = False
    params.couplingSwitch = False
np.random.seed(0)
eng = Engines.mPIE(rec, data, params, monitor)
eng.numIterations = a.iters
if beta is not None:
    eng.betaProbe = 0.0 if a.true_probe else beta
    eng.betaObject = beta
t0 = time.time()
eng.reconstruct()
err = np.asarray([float(e) for e in getattr(rec, "error", [])])
print(f"{a.setup} nl={nl} fix={int(a.fix)} gpu={int(params.gpuSwitch)}: {a.iters} it, {time.time() - t0:.0f}s, "
      f"error {err[0]:.4g} -> {err[-1]:.4g}", flush=True)
os.makedirs(RUNS, exist_ok=True)
np.savez_compressed(os.path.join(RUNS, a.out), object=np.squeeze(asNumpyArray(rec.object)),
                    probe=np.squeeze(asNumpyArray(rec.probe)), error=err, dxo=rec.dxo,
                    spectral=np.asarray(rec.spectralDensity), zo=rec.zo, positions=np.asarray(rec.positions))
