"""STO 실측 반복 복원.

  python run_ptycho15.py geom    # 걸음·회전 후보마다 짧게 돌려 데이터 오차 비교 (기록값 0.1818 Å 포함)
  python run_ptycho15.py split   # 전자 수를 이항 분할한 두 반쪽을 따로 복원 → 반복 횟수별 반쪽 사이 FRC·상관
  python run_ptycho15.py full    # 전체 데이터로 복원해 저장
보정값은 run_ssb15.py 가 쓴 RUNS/calib15.json 에서 읽는다.
"""
import os, sys, json, time
import numpy as np
import cupy as cp
from stem_core import *
from forward import scan_positions
from ptycho15 import Ptycho

lam = wavelength(E0)
cal = json.load(open(os.path.join(RUNS, 'calib15.json')))
n = 64
dx = 1 / (n * DK)
k_alpha = cal['k_alpha']
c = cal['center']
REG, BETA, BATCH = 1.0, 0.3, 64
DMASK = det_frame(load_sto())


def probe0(ab, dose):
    """조리개 + 수차, 검출기 중심이 n//2 에서 어긋난 만큼 기울인 프로브 (실공간, 창 가운데)."""
    f = np.fft.fftfreq(n, d=dx)
    ky, kx = np.meshgrid(f, f, indexing='ij')
    oy, ox = (c[0] - n // 2) * DK, (c[1] - n // 2) * DK
    A = aperture(ky - oy, kx - ox, k_alpha) * np.exp(-1j * chi(ky - oy, kx - ox, lam, ab))
    P = np.fft.fftshift(np.fft.ifft2(A))
    return P * np.sqrt(dose / (np.abs(np.fft.fft2(P)) ** 2).sum())


def setup(D, step, theta, ab, seed=0, nslices=1, dz=0.0, det_mask=None):
    pos = scan_positions(D.shape[0], D.shape[1], step, theta, dx) + 1
    shape = (int(pos[:, 0].max()) + n + 3, int(pos[:, 1].max()) + n + 3)
    I = D.reshape(-1, n, n)
    dose = float(I.sum((1, 2)).mean())
    return Ptycho(I, pos, probe0(ab, dose), shape, dx, lam=lam, nslices=nslices, dz=dz, xp=cp, seed=seed,
                  det_mask=DMASK if det_mask is None else det_mask), pos


def view_mask(pos, shape, margin=4):
    """주사 영역 안쪽(프로브 중심이 지나간 곳)."""
    p = pos + n / 2
    m = np.zeros(shape, bool)
    m[int(p[:, 0].min()) + margin:int(p[:, 0].max()) - margin, int(p[:, 1].min()) + margin:int(p[:, 1].max()) - margin] = True
    return m


def frc(a, b, nbins=20):
    A, B = np.fft.fft2(a), np.fft.fft2(b)
    fy, fx = np.meshgrid(np.fft.fftfreq(a.shape[0]), np.fft.fftfreq(a.shape[1]), indexing='ij')
    r = np.hypot(fy, fx)
    edges = np.linspace(0, 0.5, nbins + 1)
    out = []
    for lo, hi in zip(edges[:-1], edges[1:]):
        m = (r >= lo) & (r < hi)
        out.append(np.real((A[m] * np.conj(B[m])).sum()) / np.sqrt((np.abs(A[m]) ** 2).sum() * (np.abs(B[m]) ** 2).sum()))
    return 0.5 * (edges[:-1] + edges[1:]), np.array(out)


def crop_square(img, m):
    ys, xs = np.nonzero(m)
    L = min(ys.max() - ys.min(), xs.max() - xs.min())
    y0, x0 = ys.min(), xs.min()
    w = np.outer(np.hanning(L), np.hanning(L))
    a = img[y0:y0 + L, x0:x0 + L]
    return (a - a.mean()) * w


if __name__ == '__main__':
    mode = sys.argv[1]
    d = load_sto()
    ab = cal['ab']
    if mode == 'geom':
        rows = []
        for step in [cal['step'] * 0.97, cal['step'], cal['step'] * 1.03, 0.1818]:
            for theta in [cal['theta'] - 6, cal['theta'] - 3, cal['theta'], cal['theta'] + 3]:
                pt, pos = setup(d, step, theta, ab)
                for it in range(15):
                    e = pt.epoch(batch=BATCH, reg=REG, beta=BETA, update_probe=it >= 5)
                rows.append((step, theta, e))
                print('step %.4f theta %6.1f err %.5f' % (step, theta, e), flush=True)
        np.save(os.path.join(RUNS, 'geom15.npy'), np.array(rows))
    elif mode == 'split':
        rng = np.random.default_rng(1)
        h1 = rng.binomial(d.astype(np.int64), 0.5).astype(np.float32)
        h2 = d - h1
        pts = [setup(h, cal['step'], cal['theta'], ab, seed=k)[0] for k, h in enumerate((h1, h2))]
        pos = setup(h1, cal['step'], cal['theta'], ab)[1]
        m = view_mask(pos, pts[0].O.shape[1:])
        log = []
        for it in range(60):
            for pt in pts:
                pt.epoch(batch=BATCH, reg=REG, beta=BETA, update_probe=it >= 5)
            a, b = [crop_square(pt.phase(0), m) for pt in pts]
            f, F = frc(a, b)
            cc = (a * b).sum() / np.sqrt((a * a).sum() * (b * b).sum())
            log.append((it, cc, *F))
            if it in (0, 4, 9, 14, 19, 29, 39, 59):
                print('it %d half-corr %.3f FRC(0.1,0.2,0.3,0.4 1/px) %s' % (it, cc, np.round(F[[3, 7, 11, 15]], 3)), flush=True)
        np.savez(os.path.join(RUNS, 'split15.npz'), log=np.array(log), f=f)
    elif mode == 'full':
        iters = int(sys.argv[2]) if len(sys.argv) > 2 else 20
        pt, pos = setup(d, cal['step'], cal['theta'], ab)
        errs = [pt.epoch(batch=BATCH, reg=REG, beta=BETA, update_probe=it >= 5) for it in range(iters)]
        np.savez(os.path.join(RUNS, 'ptycho15.npz'), phase=pt.phase(0), obj=pt.get(pt.O[0]), probe=pt.get(pt.P),
                 errs=np.array(errs), mask=view_mask(pos, pt.O.shape[1:]), pos=pos)
        print('done, err %.5f' % errs[-1])
