"""혼합 방식: 망의 출력을 반복 복원(15편 Ptycho)의 출발점으로 쓰면 무엇이 달라지는가. 결함 시편(defect16)으로.

  python hybrid16.py [dose ...]      # 기본 30 100 281
출발점: 빈 시편(1), 넓은 분포 망, 좁은 분포 망, 공개 AIRPI. 반복 40 회(β 0.3, 프로브는 아는 값), 매 회 참값 상관과
결함 회수율. 잡음 시드 5·6·7, 종류별 평균±표준편차. 출력 RUNS16/hybrid16.json
"""
import os, sys, json
import numpy as np
import torch
import cupy as cp
from scipy.ndimage import map_coordinates
import defect16 as D
import sim16 as M
from airpi_port16 import AirpiNet, load_airpi
from ptycho15 import Ptycho
from run_ptycho15 import view_mask
from common16 import RUNS16

ITERS = 40
SNAPS = (5, 10, 20)


def run(I, P, phi_np, init=None):
    data = I.cpu().numpy()
    rr, cc = np.meshgrid(np.arange(D.NS), np.arange(D.NS), indexing='ij')
    pos = np.stack([D.START_PX[0] + rr.ravel() * D.STEP / M.DX, D.START_PX[1] + cc.ravel() * D.STEP / M.DX], 1) - M.n / 2
    Iy = np.transpose(data, (1, 0, 2, 3)).reshape(-1, M.n, M.n)
    Pn = P.cpu().numpy()
    P0 = Pn * np.sqrt(float(Iy.sum((1, 2)).mean()) / (np.abs(np.fft.fft2(Pn)) ** 2).sum())
    pt = Ptycho(Iy, pos, P0, phi_np.shape, M.DX, lam=M.LAM, xp=cp, det_mask=M.det_frame())
    mask = view_mask(pos, phi_np.shape)
    if init is not None:
        pt.O[0] = cp.asarray(np.where(mask, np.exp(1j * init), 1.0).astype(np.complex64))
    ys, xs = np.nonzero(mask)
    crop = (slice(ys.min() + 2, ys.max() - 2), slice(xs.min() + 2, xs.max() - 2))
    oy, ox = (ys.min() + 2) * M.DX, (xs.min() + 2) * M.DX
    tr = phi_np[crop]

    def score():
        im = pt.phase(0)[crop]
        a0, b0 = im - im.mean(), tr - tr.mean()
        return float((a0 * b0).sum() / np.sqrt((a0 * a0).sum() * (b0 * b0).sum())), im

    hist = [score()[0]]
    snap = {}
    for it in range(ITERS):
        pt.epoch(batch=64, reg=1.0, beta=0.3, update_probe=False)
        c, im = score()
        hist.append(c)
        if it + 1 in SNAPS:
            snap[it + 1] = D.recovery(im, tr, oy, ox, M.DX)[0]
    rec, sl = D.recovery(im, tr, oy, ox, M.DX)
    return hist, rec, sl, im, snap


if __name__ == '__main__':
    doses = [float(a) for a in sys.argv[1:]] or [30.0, 100.0, 281.0]
    phi, _ = D.specimen()
    phi_np = phi.cpu().numpy()
    P = M.probe(D.C1, D.DEV)
    nets = {}
    for k in ('broad', 'narrow'):
        net = AirpiNet(clamp=False).to(D.DEV)
        net.load_state_dict(torch.load(os.path.join(RUNS16, f'net_{k}.pt')))
        nets[k] = net.eval()
    nets['airpi'] = load_airpi(os.path.join(RUNS16, 'airpi_weights.npz')).to(D.DEV)
    T = torch.polar(torch.ones_like(phi), phi)
    out = {}
    yy, xx = np.indices(phi_np.shape)
    SEEDS = [5, 6, 7]
    for dose in doses:
        per = {k: [] for k in ['flat'] + list(nets)}
        for seed in SEEDS:
            gen = torch.Generator(device=D.DEV)
            gen.manual_seed(seed)
            I = M.scan4d(T, P, D.NS, D.NS, D.STEP, D.START_PX, dose, gen=gen)
            for k in per:
                c0, init = None, None
                if k != 'flat':
                    obj, px = D.net_recon(nets[k], I.cpu().numpy(), P.cpu().numpy(), airpi=(k == 'airpi'))
                    im0, (c0, oy, ox, _) = D.align(np.angle(obj), phi_np, px)
                    init = map_coordinates(im0, [(yy * M.DX - oy) / px, (xx * M.DX - ox) / px], order=1, mode='nearest')
                    init = init - np.median(init)
                h, rec, sl, im, snap = run(I, P, phi_np, init)
                per[k].append(dict(seed=seed, hist=h, sites=rec, slope=sl, net_corr=c0, snap=snap))
                print(f'dose {dose:.0f} seed {seed} {k:6s} it0 {h[0]:.3f} it10 {h[10]:.3f} it20 {h[20]:.3f} it40 {h[40]:.3f} '
                      f'best {max(h):.3f}@{int(np.argmax(h))} | ' + ' '.join(f'{n} {v["frac"]:+.2f}' for n, v in rec.items()), flush=True)
        res = {}
        for k, runs in per.items():
            H_ = np.array([r['hist'] for r in runs])
            ft = {}
            for t in D.TYPES:
                v = [r['sites'][n]['frac'] for r in runs for n in r['sites'] if n.startswith(t + '_')]
                ft[t] = dict(mean=float(np.mean(v)), sd=float(np.std(v, ddof=1)), n=len(v))
            fs = {}
            for it in SNAPS:
                fs[str(it)] = {}
                for t in D.TYPES:
                    v = [r['snap'][it][n]['frac'] for r in runs for n in r['snap'][it] if n.startswith(t + '_')]
                    fs[str(it)][t] = dict(mean=float(np.mean(v)), sd=float(np.std(v, ddof=1)), n=len(v))
            res[k] = dict(hist=H_.mean(0).tolist(), hist_sd=H_.std(0, ddof=1).tolist(), frac=ft, frac_at=fs,
                          slope=float(np.mean([r['slope'] for r in runs])), runs=runs)
            print(f'== dose {dose:.0f} {k:6s} corr it0 {H_[:, 0].mean():.3f} it10 {H_[:, 10].mean():.3f} it20 {H_[:, 20].mean():.3f} '
                  f'it40 {H_[:, 40].mean():.3f} | ' + ' '.join(f'{t} {v["mean"]:+.2f}±{v["sd"]:.2f}' for t, v in ft.items()) +
                  ' | it5 ' + ' '.join(f'{v["mean"]:+.2f}' for v in fs['5'].values()) +
                  ' | it10 ' + ' '.join(f'{v["mean"]:+.2f}' for v in fs['10'].values()), flush=True)
        out[str(int(dose))] = res
        json.dump(out, open(os.path.join(RUNS16, 'hybrid16.json'), 'w'), indent=1)
