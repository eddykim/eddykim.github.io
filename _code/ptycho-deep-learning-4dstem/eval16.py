"""16편 합성 정량: AIRPI(이식본, GPU) 대 반복 복원·SSB(15편 코드) — 참값 상관과 기울기.

  python eval16.py dose        # 1.2 nm, 선량 30–100000 e/패턴 × 시드 2, 잡음 없음·반올림
  python eval16.py thick       # 두께 1.2–15 nm, 실측 선량 × 시드 2 (+ 잡음 없음)
결과: RUNS16/eval16_<mode>.json
AIRPI 입력은 실측과 같은 방향(검출기 180°), 반복·SSB 는 15편과 같은 방향(0°)과 CoM 회전.
"""
import os, sys, json, time
import numpy as np
import torch
import cupy as cp
from common16 import RUNS16, band_truth, register, sites
from airpi_port16 import load_airpi
from stitch16 import reconstruct
from stem_core import sigma, E0, SSB, com, icom, rotate, lattice_peaks, rotation_from_com
import synth_recon15 as S
from synth16 import make
from ptycho15 import Ptycho
from run_ptycho15 import view_mask
from forward import probe_k, scan_positions

NET = load_airpi(os.path.join(RUNS16, 'airpi_weights.npz')).cuda()
REF = np.load(os.path.join(RUNS16, 'airpi_tf_ref.npz'))      # 공식 경로가 실측 PACBED 로 만든 프로브와 gmax
SIG = sigma(E0)
n, dx, lam = S.n, S.dx, S.lam
KA = 20.2e-3 / lam


def airpi(I):
    obj, px = reconstruct(NET, I, REF['probe'], float(REF['gmax']), S.STEP)
    return obj, px


def airpi_score(obj, nc, crop=12):
    ph = np.angle(obj)[crop:-crop, crop:-crop]
    T = band_truth(S.Z['vproj'], float(S.Z['vsamp'][0]), nc, SIG, S.STEP / 2, (ph.shape[0] + 24, ph.shape[1] + 24))
    c, sl, _, _ = register(ph, T, ops=('id',))
    return c, sl


def theta_synth():
    I3 = S.make_4d(1, seed=None)
    cy_, cx_ = com(I3, (32.0, 32.0))
    pk = [(a, b) for a, b, _ in lattice_peaks(icom(cy_, cx_), n_peaks=4)]
    th0 = rotation_from_com(cy_, cx_, pk)[0][1]
    from scipy.stats import skew
    cands = [th0, th0 + 180 if th0 < 0 else th0 - 180]
    return cands[int(np.argmax([skew(icom(*rotate(cy_, cx_, t)).ravel()) for t in cands]))]


TH = theta_synth()
POS = scan_positions(60, 60, S.STEP, TH, dx) + 1
SHAPE = (int(POS[:, 0].max()) + n + 3, int(POS[:, 1].max()) + n + 3)
MASK = view_mask(POS, SHAPE)


def iterative(I, truth, iters=20):
    A0, _, _ = probe_k(n, KA, lam, {})
    P0 = np.fft.fftshift(np.fft.ifft2(A0))
    P0 *= np.sqrt(float(I.sum((2, 3)).mean()) / (np.abs(np.fft.fft2(P0)) ** 2).sum())
    pt = Ptycho(I.reshape(-1, n, n), POS, P0, SHAPE, dx, lam=lam, xp=cp, det_mask=S.FRAME)
    hist = []
    for it in range(iters):
        pt.epoch(batch=64, reg=1.0, beta=0.3, update_probe=it >= 5)
        hist.append(S.corr(pt.phase(0), truth, MASK))
    return hist, S.slope(pt.phase(0), truth, MASK)


def ssb_score(I, nc):
    from scipy.ndimage import map_coordinates
    tr = S.truth_phase(SHAPE, POS[0], nc, TH)
    ssb = SSB(I, (32.0, 32.0), KA, xp=cp).phase(S.STEP, TH, {}, lam)
    p = POS + n / 2
    ts = map_coordinates(tr, [p[:, 0], p[:, 1]], order=1).reshape(60, 60)
    m = np.ones((60, 60), bool)
    return S.corr(ssb, ts, m), S.slope(ssb, ts, m)


def noisy(base, dose, seed):
    return np.random.default_rng(seed).poisson(base * dose / S.DOSE).astype(np.float32)


if __name__ == '__main__':
    mode = sys.argv[1]
    out = {'theta_synth': TH}
    if mode == 'dose':
        ti, nc = 1, float(S.CELLS[1])
        tr = S.truth_phase(SHAPE, POS[0], nc, TH)
        b180, b0 = make(ti, 'inf', 'r180'), make(ti, 'inf', 'r0')
        rows = {}
        for dose in (30, 100, 281, 1000, 3000, 10000, 100000):
            for seed in (11, 12):
                t0 = time.time()
                a = airpi_score(airpi(noisy(b180, dose, seed))[0], nc)
                I0 = noisy(b0, dose, seed)
                h, sl = iterative(I0, tr)
                s = ssb_score(I0, nc)
                rows[f'{dose}_{seed}'] = dict(dose=dose, seed=seed, airpi=a, iter_hist=h, iter_slope=sl, ssb=s)
                print(f'dose {dose:6d} seed {seed}: AIRPI {a[0]:.3f}/{a[1]:.2f}  iter20 {h[-1]:.3f} (best {max(h):.3f}@{int(np.argmax(h)) + 1})/{sl:.2f}'
                      f'  SSB {s[0]:.3f}/{s[1]:.2f}  {time.time() - t0:.0f}s', flush=True)
        for tag, I in (('inf', b180), ('round', np.round(b180)), ('inf_x36', b180 * 10000 / S.DOSE)):
            rows[tag] = dict(airpi=airpi_score(airpi(I)[0], nc))
            print(tag, rows[tag], flush=True)
        out['rows'] = rows
    elif mode == 'thick':
        rows = {}
        for ti in (1, 3, 5, 8, 13):
            nc = float(S.CELLS[ti])
            b180 = make(ti, 'inf', 'r180')
            for seed in (11, 12):
                a = airpi_score(airpi(noisy(b180, S.DOSE, seed))[0], nc)
                rows[f'{ti}_{seed}'] = dict(nm=nc * 3.905 / 10, airpi=a)
                print(f'{nc * 0.3905:.1f} nm seed {seed}: AIRPI {a[0]:.3f}/{a[1]:.2f}', flush=True)
            rows[f'{ti}_inf'] = dict(nm=nc * 3.905 / 10, airpi=airpi_score(airpi(b180)[0], nc))
        out['rows'] = rows
    json.dump(out, open(os.path.join(RUNS16, f'eval16_{mode}.json'), 'w'), indent=1)
