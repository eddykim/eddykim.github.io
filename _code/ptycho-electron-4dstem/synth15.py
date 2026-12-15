"""abTEM 으로 STO [001] 4D-STEM 합성 데이터 (두께 여러 개). abTEM venv 에서 돌린다:
    E:/repo_ptycho/.venv-abtem/Scripts/python.exe synth15.py [max_cells] [num_configs] [gpts]
단위 세포 하나를 11×11 로 주사한다(걸음 a/11 = 0.355 Å). 시편이 주기적이므로 재구성 쪽에서 60×60 으로 이어 붙인다.
결과: RUNS/synth15.npz — dp (두께, 11, 11, ky, kx) 세기, 각 축 표본 간격, 두께 [Å], 한 셀 두께의 투영 퍼텐셜.
"""
import os, sys, time
import numpy as np
import abtem
from ase import Atoms

RUNS = os.environ.get('PTY15_RUNS', 'E:/repo_ptycho/runs15')
os.makedirs(RUNS, exist_ok=True)
a = 3.905
max_cells = int(sys.argv[1]) if len(sys.argv) > 1 else 78
configs = int(sys.argv[2]) if len(sys.argv) > 2 else 6
gpts = int(sys.argv[3]) if len(sys.argv) > 3 else 384
every = 3                                           # 출구면 간격 [셀]

abtem.config.set({'device': 'cpu', 'fft': 'fftw'})
unit = Atoms('SrTiO3', scaled_positions=[(0, 0, 0), (.5, .5, .5), (.5, .5, 0), (.5, 0, .5), (0, .5, .5)],
             cell=[a, a, a], pbc=True)
atoms = unit * (5, 5, max_cells)
# 상온 열진동 rms 변위 [Å] (방향마다): 대략값
fp = abtem.FrozenPhonons(atoms, num_configs=configs, sigmas={'Sr': 0.088, 'Ti': 0.075, 'O': 0.09}, seed=1)
pot = abtem.Potential(fp, gpts=gpts, slice_thickness=a / 2, projection='infinite', exit_planes=2 * every)
probe = abtem.Probe(energy=300e3, semiangle_cutoff=20.2, aberrations={'C10': 0.0})
probe.grid.match(pot)
scan = abtem.GridScan(start=(2 * a, 2 * a), end=(3 * a, 3 * a), gpts=11, endpoint=False)
det = abtem.PixelatedDetector(max_angle=42)
t = time.time()
m = probe.scan(pot, scan=scan, detectors=det).compute()
arr = np.asarray(m.array)
print('shape', arr.shape, 'time %.0fs' % (time.time() - t))
samp = m.sampling[-2:]
thick = (np.arange(arr.shape[0])) * every * a       # 첫 출구면은 입사면(0 셀)인지 확인용
print('reciprocal sampling', samp, 'exit planes', arr.shape[0])
# 한 셀 두께의 투영 퍼텐셜 [V·Å] (열진동 없이)
p1 = abtem.Potential(unit * (5, 5, 1), gpts=gpts, slice_thickness=a, projection='infinite').build().compute()
vproj = np.asarray(p1.array).sum(0)
np.savez(os.path.join(RUNS, 'synth15.npz'), dp=arr.astype(np.float32), samp=np.array(samp),
         exit_cells=(np.array(pot.exit_planes) + 1) / 2,     # 출구면 = 슬라이스 색인, 반 셀씩
         vproj=vproj, vsamp=np.array(p1.sampling), scan_start=2 * a, step=a / 11)
