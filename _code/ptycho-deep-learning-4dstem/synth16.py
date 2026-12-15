"""15편 abTEM 합성(synth15.npz)을 AIRPI 입력 형식(h5, 데이터셋 'ds', (60, 60, 64, 64))으로 쓴다.

  python synth16.py                 # 두께 계열 × 선량(실측 281 e/패턴, 잡음 없음) × 방향(실측과 같은 180°)
  python synth16.py orient          # 방향 시험: 회전 0° 그대로 / 검출기 180°
"""
import os, sys
import numpy as np
import h5py
from common16 import RUNS16
import synth_recon15 as S

OUT = os.path.join(RUNS16, 'synth')
os.makedirs(OUT, exist_ok=True)
T_IDX = [1, 3, 5, 8, 13]          # 셀 3, 9, 15, 24, 39 = 1.2, 3.5, 5.9, 9.4, 15.2 nm


def write(name, I):
    with h5py.File(os.path.join(OUT, name + '.h5'), 'w') as f:
        f.create_dataset('ds', data=I.astype(np.float64))


def make(ti, dose, orient, ny=60, center=(32.0, 32.0)):
    """S.make_4d 와 같되 검출기 회전각을 준다. 'r180' 은 실측의 주사-검출기 회전(178.5°)에 맞춘 180°."""
    angle = 180.0 if orient == 'r180' else 0.0
    dp = S.resample_det(S.Z['dp'][ti], center=center, angle=angle)
    idx = np.arange(ny) % dp.shape[0]
    I = dp[idx][:, idx] * S.FRAME
    I = I / I.sum((2, 3)).mean() * S.DOSE
    if dose == 'real':
        I = np.random.default_rng(ti).poisson(I)
    return I.astype(np.float32)


if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'series'
    print('cells', [float(S.CELLS[t]) for t in T_IDX], 'step', S.STEP)
    if mode == 'dose':                 # 1.2 nm 에서 선량 계열과, 잡음 없음·잡음 없이 정수로 반올림
        base = make(1, 'inf', 'r180')
        for d in (30, 100, 281, 1000, 3000, 10000, 100000):
            for seed in (11, 12):
                write(f'dose_t1_{d}_s{seed}', np.random.default_rng(seed).poisson(base * d / S.DOSE).astype(np.float32))
        write('dose_t1_281_round', np.round(base))
        write('dose_t1_10000_inf', base * 10000 / S.DOSE)
    elif mode == 'orient':
        for o in ('r0', 'r180'):
            write(f'orient_{o}_t1_inf', make(1, 'inf', o))
    else:
        for ti in T_IDX:
            for dose in ('real', 'inf'):
                write(f'syn_t{ti}_{dose}', make(ti, dose, 'r180'))
    print('wrote', sorted(os.listdir(OUT)))
