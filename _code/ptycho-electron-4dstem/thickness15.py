"""다층 복원의 데이터 오차로 두께 찾기: 가정한 총두께 t 마다 여러 층으로 복원해 마지막 오차를 비교한다.
한 층 복원(30 회)에서 출발한다(위상을 층 수로 나눠 나눠 주고, 프로브도 넘겨받는다). 빈 시편에서 출발하면
실측에서는 오차만 내려가고 영상이 무너졌다.

  python thickness15.py synth 8      # 합성(두께 색인 8 = 24 셀, 9.4 nm), 실측 선량
  python thickness15.py real         # STO 실측
"""
import os, sys, json
import numpy as np
import cupy as cp
from stem_core import *
from ptycho15 import Ptycho
from forward import scan_positions, probe_k

lam = wavelength(E0)
n = 64
dx = 1 / (n * DK)
NS = int(os.environ.get("NS", 4))
WARM, ITERS = 30, 30
T_LIST = [float(x) for x in os.environ.get("T_LIST", "0,20,40,60,94,130,180,250").split(",")]      # Å, 0 은 한 층


def errs_vs_t(I, pos, P0, shape, dmask, seed=0, keep=None):
    p1 = Ptycho(I, pos, P0, shape, dx, lam=lam, xp=cp, det_mask=dmask, seed=seed)
    for it in range(WARM):
        p1.epoch(batch=64, reg=1.0, beta=0.3, update_probe=it >= 5)
    ph1 = cp.angle(p1.O[0])
    rows = []
    for t in T_LIST:
        ns = 1 if t == 0 else NS
        pt = Ptycho(I, pos, P0, shape, dx, lam=lam, nslices=ns, dz=t / ns, xp=cp, det_mask=dmask, seed=seed)
        for s in range(ns):
            pt.O[s] = cp.exp(1j * ph1 / ns).astype(cp.complex64)
        pt.P = p1.P.copy()
        e = [pt.epoch(batch=64, reg=1.0, beta=0.3) for it in range(ITERS)]
        rows.append((t, float(np.mean(e[-5:]))))
        print('t %5.0f A  err %.6f' % rows[-1], flush=True)
        if keep is not None:
            keep[t] = np.array([pt.phase(s) for s in range(ns)])
    return rows


if __name__ == '__main__':
    if sys.argv[1] == 'synth':
        import synth_recon15 as S
        ti = int(sys.argv[2])
        I = S.make_4d(ti, seed=ti)
        theta = 0.0
        pos = scan_positions(60, 60, S.STEP, theta, dx) + 1
        A0, _, _ = probe_k(n, 20.2e-3 / lam, lam, {})
        dmask = S.FRAME
        print('truth thickness %.1f A' % (S.CELLS[ti] * A_STO))
        tag = 'synth%d' % ti
    else:
        from run_ptycho15 import cal, probe0, DMASK
        d = load_sto()
        I = d
        theta, step = cal['theta'], cal['step']
        pos = scan_positions(60, 60, step, theta, dx) + 1
        dmask = DMASK
        tag = 'real'
    shape = (int(pos[:, 0].max()) + n + 3, int(pos[:, 1].max()) + n + 3)
    I = I.reshape(-1, n, n)
    dose = float(I.sum((1, 2)).mean())
    if tag == 'real':
        P0 = probe0(cal['ab'], dose)
    else:
        P0 = np.fft.fftshift(np.fft.ifft2(A0))
        P0 *= np.sqrt(dose / (np.abs(np.fft.fft2(P0)) ** 2).sum())
    keep = {}
    rows = errs_vs_t(I, pos, P0, shape, dmask, keep=keep)
    json.dump(rows, open(os.path.join(RUNS, 'thick15_%s_ns%d.json' % (tag, NS)), 'w'))
    np.savez(os.path.join(RUNS, 'thick15_%s_ns%d.npz' % (tag, NS)), **{'t%d' % t: v for t, v in keep.items()})
