"""원소별 투영 산란 인자 표(abTEM Lobato 매개화)를 뽑는다 (abTEM venv).

  .venv-abtem/Scripts/python.exe atoms16.py
투영 퍼텐셜 V(r) [V·Å] = IFFT[ f(k²) ] / (화소 넓이) 로 다섯 자리까지 맞는 것을 확인했다(Sr, r = 0.3–1.5 Å).
출력: RUNS16/fk16.npz — k2 격자 [Å⁻²] 와 원소마다 f(k2) [V·Å³].
"""
import os
import numpy as np
from abtem.parametrizations import LobatoParametrization

RUNS16 = os.environ.get('PTY16_RUNS', 'E:/repo_ptycho/runs16')
ELEMENTS = ['C', 'N', 'O', 'Mg', 'Al', 'Si', 'S', 'Ti', 'Mn', 'Fe', 'Cu', 'Zn', 'Ga', 'Sr', 'Zr', 'Ba', 'La', 'Hf', 'Pb']
Z = dict(C=6, N=7, O=8, Mg=12, Al=13, Si=14, S=16, Ti=22, Mn=25, Fe=26, Cu=29, Zn=30, Ga=31, Sr=38, Zr=40, Ba=56, La=57, Hf=72, Pb=82)

p = LobatoParametrization()
k2 = np.linspace(0, 40.0, 8001)                      # |k| ≤ 6.3 Å⁻¹ (검출기 끝 1.67 Å⁻¹ 의 넉 배)
tab = {e: p.projected_scattering_factor(e)(k2).astype(np.float64) for e in ELEMENTS}
np.savez(os.path.join(RUNS16, 'fk16.npz'), k2=k2, elements=np.array(ELEMENTS), Z=np.array([Z[e] for e in ELEMENTS]),
         **{f'f_{e}': v for e, v in tab.items()})
print({e: round(float(v[0]), 1) for e, v in tab.items()})
