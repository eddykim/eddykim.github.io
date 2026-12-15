"""abTEM 합성 데이터(synth15.npz)로 참값 대비 정량.

  python synth_recon15.py pacbed    # 실측 PACBED 와 두께·회전·번짐을 맞춰 시편 두께 추정
  python synth_recon15.py series    # 두께별 iCoM·SSB·반복 복원 vs 참값 (실측과 같은 선량)
  python synth_recon15.py ms        # 두꺼운 시편: 한 층 vs 여러 층 복원
"""
import os, sys, json, time
import numpy as np
from scipy.ndimage import map_coordinates, gaussian_filter, rotate as nd_rotate
from stem_core import *
from forward import scan_positions
from cells15 import lattice_basis, align_origin, site_stats

n = 64
dx = 1 / (n * DK)
lam = wavelength(E0)
SIG = sigma(E0)
Z = np.load(os.path.join(RUNS, 'synth15.npz'))
CELLS = Z['exit_cells']
STEP = float(Z['step'])
DOSE = 281.0
FRAME = det_frame()


def resample_det(dp, center=(32.0, 32.0), angle=0.0):
    """abTEM 회절(표본 간격 samp, 중심 N//2)을 64×64, 간격 DK, 중심 center 로. 세기 보존(면적비)."""
    N = dp.shape[-1]
    s = float(Z['samp'][0])
    ky, kx = np.indices((n, n)).astype(float)
    qy, qx = (ky - center[0]) * DK, (kx - center[1]) * DK
    if angle:
        qy, qx = rotate(qy, qx, -angle)
    cy, cx = qy / s + N // 2, qx / s + N // 2
    flat = dp.reshape(-1, N, N)
    out = np.stack([map_coordinates(f, [cy, cx], order=1, mode='constant') for f in flat])
    return out.reshape(dp.shape[:-2] + (n, n)) * (DK / s) ** 2


def make_4d(ti, dose=DOSE, seed=0, ny=60):
    """두께 색인 ti 의 11×11 주사를 주기적으로 이어 ny×ny 로, 전자 수 dose 로 포아송 잡음."""
    dp = resample_det(Z['dp'][ti])                     # (11, 11, 64, 64)
    idx = np.arange(ny) % dp.shape[0]
    I = dp[idx][:, idx]
    I = I * FRAME                                    # 실측과 같은 틀: 바깥은 측정하지 않음
    I = I / I.sum((2, 3)).mean() * dose
    if seed is None:
        return I.astype(np.float32)
    return np.random.default_rng(seed).poisson(I).astype(np.float32)


def truth_phase(shape, pos0, ncells, theta=0.0):
    """참값: sigma × 투영 퍼텐셜(한 셀 × ncells) 을 복원 격자에 놓는다. 주사 (0,0) 의 프로브 중심이 화소 pos0 + n/2,
    시편 좌표 = R(-theta) × 주사 좌표 이므로 주사(=퍼텐셜) 좌표 = R(theta) × 시편 변위."""
    v = Z['vproj'] * SIG * ncells
    vs = float(Z['vsamp'][0])
    L = v.shape[0] * vs
    start = float(Z['scan_start'])
    yy, xx = np.indices(shape).astype(float)
    sy, sx = rotate((yy - pos0[0] - n / 2) * dx, (xx - pos0[1] - n / 2) * dx, theta)
    py = (start + sy) % L / vs
    px = (start + sx) % L / vs
    # 복원 격자의 대역(검출기 끝 = 나이퀴스트)으로 먼저 거른다
    vf = np.fft.fft2(v)
    f = np.fft.fftfreq(v.shape[0], d=vs)
    FY, FX = np.meshgrid(f, f, indexing='ij')
    vf[(np.abs(FY) > 1 / (2 * dx)) | (np.abs(FX) > 1 / (2 * dx))] = 0
    vb = np.real(np.fft.ifft2(vf))
    return map_coordinates(vb, [py, px], order=1, mode='grid-wrap')


def corr(a, b, m):
    a, b = a[m] - a[m].mean(), b[m] - b[m].mean()
    return float((a * b).sum() / np.sqrt((a * a).sum() * (b * b).sum()))


def slope(rec, tru, m):
    a, b = rec[m] - rec[m].mean(), tru[m] - tru[m].mean()
    return float((a * b).sum() / (b * b).sum())


if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'pacbed':
        real = load_sto().mean((0, 1))
        cal = json.load(open(os.path.join(RUNS, 'calib15.json')))
        c = cal['center']
        pac = Z['dp'].mean((1, 2))                     # (두께, N, N)
        yy, xx = np.indices((n, n))
        rr = np.hypot(yy - c[0], xx - c[1])
        w = det_frame(load_sto())
        rows = []
        for ang in np.arange(0, 90, 6):
            sim = resample_det(pac, center=c, angle=ang)
            for blur in (0.0, 0.7, 1.2, 1.8, 2.5, 3.5):
                for ti in range(len(CELLS)):
                    s = gaussian_filter(sim[ti], blur) if blur else sim[ti]
                    a, b = s[w] / s[w].sum(), real[w] / real[w].sum()
                    rows.append((ang, blur, ti, float(np.sum((a - b) ** 2) / np.sum(b ** 2))))
        rows.sort(key=lambda r: r[3])
        for r in rows[:6]:
            print('angle %4.1f blur %.1f thickness %2d cells (%.1f nm)  rel.err %.4f' % (r[0], r[1], CELLS[r[2]], CELLS[r[2]] * A_STO / 10, r[3]))
        best = rows[0]
        prof = [(CELLS[r[2]], r[3]) for r in rows if r[0] == best[0] and r[1] == best[1]]
        prof.sort()
        print('err vs thickness at best angle/blur:', ' '.join('%d:%.4f' % p for p in prof))
        sim = resample_det(pac, center=c, angle=best[0])
        np.savez(os.path.join(RUNS, 'pacbed15.npz'), real=real, sim=sim, prof=np.array(prof), best=np.array(best[:3]),
                 cells=CELLS)
    elif mode in ('series', 'ms'):
        import cupy as cp
        from ptycho15 import Ptycho
        from run_ptycho15 import view_mask
        from forward import probe_k
        # 회전: 잡음 없는 두께 0 이 아닌 얇은 시편에서 CoM 으로
        I3 = make_4d(1, seed=None)
        cy_, cx_ = com(I3, (32.0, 32.0))
        icm = icom(cy_, cx_)
        pk = [(a, b) for a, b, _ in lattice_peaks(icm, n_peaks=4)]
        rr = rotation_from_com(cy_, cx_, pk)
        th0 = rr[0][1]
        print('CoM perp/para %.4f (transposed %.4f)' % (rr[0][0], rotation_from_com(cy_, cx_, pk, transpose=True)[0][0]))
        from scipy.stats import skew
        cands = [th0, th0 + 180 if th0 < 0 else th0 - 180]
        theta = cands[int(np.argmax([skew(icom(*rotate(cy_, cx_, t)).ravel()) for t in cands]))]
        print('synthetic rotation %.1f' % theta)
        ka = 20.2e-3 / lam

        def run(I, ns=1, dz=0.0, iters=60, track=None, truth=None, m=None):
            pos = scan_positions(I.shape[0], I.shape[1], STEP, theta, dx) + 1
            shape = (int(pos[:, 0].max()) + n + 3, int(pos[:, 1].max()) + n + 3)
            A0, _, _ = probe_k(n, ka, lam, {})
            P0 = np.fft.fftshift(np.fft.ifft2(A0))
            dose = float(I.sum((2, 3)).mean())
            P0 *= np.sqrt(dose / (np.abs(np.fft.fft2(P0)) ** 2).sum())
            pt = Ptycho(I.reshape(-1, n, n), pos, P0, shape, dx, lam=lam, nslices=ns, dz=dz, xp=cp, det_mask=FRAME)
            hist = []
            for it in range(iters):
                pt.epoch(batch=64, reg=1.0, beta=0.3, update_probe=it >= 5)
                if truth is not None:
                    ph = sum(pt.phase(s) for s in range(ns))
                    hist.append(corr(ph, truth, m))
            return pt, pos, hist

        if mode == 'series':
            out = {}
            for ti in [1, 3, 5, 8, 13, 20, 26]:
                nc = CELLS[ti]
                I = make_4d(ti, seed=ti)
                pos0 = scan_positions(60, 60, STEP, theta, dx) + 1
                shape = (int(pos0[:, 0].max()) + n + 3, int(pos0[:, 1].max()) + n + 3)
                tr = truth_phase(shape, pos0[0], nc, theta)
                m = view_mask(pos0, shape)
                pt, pos, hist = run(I, iters=60, truth=tr, m=m)
                ph = pt.phase(0)
                # 같은 시편, 잡음 없는 데이터
                pt0, _, hist0 = run(make_4d(ti, seed=None), iters=60, truth=tr, m=m)
                ssb = SSB(I, (32.0, 32.0), ka, xp=cp).phase(STEP, theta, {}, lam)
                cy_, cx_ = com(I, (32.0, 32.0))
                icm = icom(*rotate(cy_, cx_, theta))
                # 주사 격자 위 참값
                p = pos + n / 2
                tr_scan = map_coordinates(tr, [p[:, 0], p[:, 1]], order=1).reshape(60, 60)
                ms_ = np.ones((60, 60), bool)
                res = dict(cells=float(nc), nm=float(nc * A_STO / 10), ptycho_hist=hist, ptycho_noisefree_hist=hist0,
                           ptycho_slope=slope(ph, tr, m), ssb_corr=corr(ssb, tr_scan, ms_), ssb_slope=slope(ssb, tr_scan, ms_),
                           icom_corr=corr(icm, tr_scan, ms_), truth_range=float(np.ptp(tr[m])))
                out[int(nc)] = res
                print('%2d cells %.1f nm  ptycho corr it5 %.3f it20 %.3f it60 %.3f (best %.3f@%d; noise-free it60 %.3f)  slope %.2f | SSB %.3f slope %.2f | iCoM %.3f | truth p2p %.1f rad'
                      % (nc, nc * A_STO / 10, hist[4], hist[19], hist[59], max(hist), int(np.argmax(hist)), hist0[59],
                         res['ptycho_slope'], res['ssb_corr'], res['ssb_slope'], res['icom_corr'], res['truth_range']), flush=True)
                np.savez(os.path.join(RUNS, 'synthrec_%02d.npz' % nc), phase=ph, phase_nf=pt0.phase(0), truth=tr, mask=m,
                         ssb=ssb, icom=icm, truth_scan=tr_scan, probe=pt.get(pt.P))
            json.dump(out, open(os.path.join(RUNS, 'synth_series15.json'), 'w'), indent=1)
        if mode == 'ms':
            out = {}
            for ti in [int(a) for a in sys.argv[2].split(',')] if len(sys.argv) > 2 else [8, 13]:
                nc = CELLS[ti]
                t_nm = nc * A_STO
                pos0 = scan_positions(60, 60, STEP, theta, dx) + 1
                shape = (int(pos0[:, 0].max()) + n + 3, int(pos0[:, 1].max()) + n + 3)
                tr = truth_phase(shape, pos0[0], nc, theta)
                m = view_mask(pos0, shape)
                for dose in (None, DOSE, 10 * DOSE):
                    I = make_4d(ti, seed=None) if dose is None else make_4d(ti, dose=dose, seed=ti)
                    for ns in (1, 4, 8):
                        t0 = time.time()
                        pt, pos, hist = run(I, ns=ns, dz=t_nm / ns, iters=60, truth=tr, m=m)
                        ph = sum(pt.phase(s) for s in range(ns))
                        key = '%d_%s_%d' % (nc, 'inf' if dose is None else int(dose), ns)
                        out[key] = dict(hist=hist, slope=slope(ph, tr, m))
                        print('%2d cells dose %s ns %d: corr it10 %.3f it30 %.3f it60 %.3f best %.3f@%d slope %.2f  %.0fs' % (
                            nc, dose, ns, hist[9], hist[29], hist[59], max(hist), int(np.argmax(hist)), out[key]['slope'], time.time() - t0), flush=True)
                        np.savez(os.path.join(RUNS, 'ms_%s.npz' % key), phase=ph, slices=np.array([pt.phase(s) for s in range(ns)]),
                                 truth=tr, mask=m)
            json.dump(out, open(os.path.join(RUNS, 'ms15.json'), 'w'), indent=1)
