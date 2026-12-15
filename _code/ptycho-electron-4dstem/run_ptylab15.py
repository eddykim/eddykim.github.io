"""PtyLab(0.3.7) 으로 같은 STO 데이터를 복원해 직접 구현과 견준다.

PtyLab 은 단위를 가리지 않으므로 시편 화소 dxo = lambda zo / (Nd dxd) 가 0.30 Å 이 되게 dxd, zo 를 고른다.
처음 프로브는 run_ptycho15 와 같은 것(조리개 + SSB 수차 + 중심 어긋남 기울기)을 넣는다.
PtyLab 은 위치를 정수 화소로 반올림한다(걸음 1.198 화소 → 최대 0.15 Å 어긋남).
검출기 틀 바깥(0 으로 채운 곳)을 가려 주는 기능은 쓰지 않았다.
  python run_ptylab15.py [반복 수] [엔진 mPIE|rPIE|ePIE] [betaObject] [betaProbe]
"""
import os, sys, time
import numpy as np
import h5py
from stem_core import *
from forward import scan_positions
from run_ptycho15 import cal, probe0, dx, n, view_mask

iters = int(sys.argv[1]) if len(sys.argv) > 1 else 30
engine = sys.argv[2] if len(sys.argv) > 2 else 'rPIE'
bO = float(sys.argv[3]) if len(sys.argv) > 3 else 0.25
bP = float(sys.argv[4]) if len(sys.argv) > 4 else 0.25
lam = wavelength(E0)
d = load_sto().reshape(-1, n, n)
pos = scan_positions(60, 60, cal['step'], cal['theta'], dx)
lam_m, dxo_m, dxd = lam * 1e-10, dx * 1e-10, 1e-4
zo = dxo_m * n * dxd / lam_m
enc = (pos - pos.mean(0)) * dxo_m
h5 = os.path.join(RUNS, 'sto_ptylab.h5')
with h5py.File(h5, 'w') as f:
    f['ptychogram'] = d
    f['encoder'] = enc
    f['Nd'] = n
    f['dxd'] = dxd
    f['zo'] = zo
    f['wavelength'] = lam_m
    f['entrancePupilDiameter'] = 1e-10

import PtyLab
from PtyLab import Engines, ExperimentalData, Params, Reconstruction
from PtyLab.Monitor.Monitor import DummyMonitor
from PtyLab.utils.gpuUtils import asNumpyArray

data = ExperimentalData(h5, operationMode='CPM')
params = Params()
params.gpuSwitch = True
params.positionOrder = 'random'
params.propagatorType = 'Fraunhofer'
params.probePowerCorrectionSwitch = False
params.comStabilizationSwitch = False
params.intensityConstraint = 'standard'
rec = Reconstruction(data, params)
rec.No = int(np.ceil((np.ptp(pos, 0).max() + n + 8) / 2) * 2)
rec.initialProbe, rec.initialObject = 'circ', 'ones'
rec.initializeObjectProbe()
dose = float(d.sum((1, 2)).mean())
P = probe0(cal['ab'], dose)
P *= np.sqrt(dose / (np.abs(P) ** 2).sum())          # PtyLab 의 FFT 는 정규 직교(ortho)
rec.probe = P.astype(np.complex64)[None, None, None, None]
print('dxo %.4f A, No %d, zo %.4f m, positions span %s px' % (rec.dxo * 1e10, rec.No, zo, np.ptp(rec.positions, 0)))
np.random.seed(0)
eng = getattr(Engines, engine)(rec, data, params, DummyMonitor())
eng.numIterations = iters
eng.betaObject, eng.betaProbe = bO, bP
t0 = time.time()
eng.reconstruct()
err = np.asarray([float(e) for e in getattr(rec, 'error', [])])
print('PtyLab %s bO %.2f bP %.2f %d it, %.0fs, error %.4g -> %.4g' % (engine, bO, bP, iters, time.time() - t0, err[0], err[-1]))
np.savez_compressed(os.path.join(RUNS, 'ptylab15_%s.npz' % engine), object=np.squeeze(asNumpyArray(rec.object)),
                    probe=np.squeeze(asNumpyArray(rec.probe)), error=err, positions=np.asarray(rec.positions))
