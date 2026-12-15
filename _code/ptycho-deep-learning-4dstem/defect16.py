"""학습 분포 밖의 구조: 결함을 넣은 STO(3 셀, 위상 물체 근사 합성)를 네 방법으로 푼다.

  python defect16.py [dose ...]      # 기본 281
방법: 좁은 분포 망(net_narrow), 넓은 분포 망(net_broad), 공개 AIRPI, 반복 복원(15편 Ptycho, 20 회).
결함: O 빈자리 넷, Sr 빈자리 둘, 빈 자리(¼,¼)에 낀 O 기둥 셋, Sr→La 치환 둘. 잡음 시드 5·6·7, 종류별 평균±표준편차.
잣대: 결함 자리(반지름 0.4 Å) 평균 위상에서 같은 종류 완전 자리 평균을 뺀 값을, 참값의 같은 값으로 나눈 회수율
(영상 전체를 참값에 맞춘 기울기로 먼저 나눈다). 데이터 잔차: 복원 위상으로 패턴을 다시 계산한 포아송 편차에서
참 위상의 편차를 뺀 초과 편차 — 결함 1 Å 안의 주사 위치와 먼 곳의 평균. 공개 AIRPI 는 검출기 방향을 Tr180 으로 맞춘다.
출력: RUNS16/defect16_<dose>.json, .npz
"""
import os, sys, json, time
import numpy as np
import torch
import cupy as cp
from scipy.ndimage import zoom, map_coordinates
from common16 import RUNS16, register
from airpi_port16 import AirpiNet, load_airpi
from stitch16 import reconstruct
import sim16 as M
from ptycho15 import Ptycho
from run_ptycho15 import view_mask

DEV = 'cuda'
STEP = 0.355
NS = 60
CELLS = 3
C1 = 20.0                       # 시험 프로브 초점 어긋남 [Å] (실측 SSB 22 Å 와 비슷하게)
A = M.A_STO
ATOMS = M.Atoms(os.path.join(RUNS16, 'fk16.npz'), DEV)

# 시편: 원점 (o, o) 에 Sr, 격자 회전 0. 주사 영역 가운데 5×5 셀 안의 자리에 결함
H = 220
L = H * M.DX
ORG = np.array([3.0 * A + 0.3, 3.0 * A + 0.3])
DEFECTS = [  # (이름, 분수 좌표 (i, j) 격자 단위, 종류) — 결함끼리 1 셀(3.9 Å) 안팎 떨어지게
    ('O_vac_1', (6.0, 6.5), 'vac'), ('O_vac_2', (8.5, 9.0), 'vac'), ('O_vac_3', (9.5, 6.0), 'vac'), ('O_vac_4', (6.5, 9.0), 'vac'),
    ('Sr_vac_1', (8.0, 7.0), 'vac'), ('Sr_vac_2', (6.0, 8.0), 'vac'),
    ('O_int_1', (7.25, 6.25), 'add_O'), ('O_int_2', (9.25, 6.75), 'add_O'), ('O_int_3', (7.75, 8.25), 'add_O'),
    ('La_sub_1', (7.0, 7.0), 'sub_La'), ('La_sub_2', (9.0, 8.0), 'sub_La'),
]
TYPES = ['O_vac', 'Sr_vac', 'O_int', 'La_sub']


def specimen():
    rng = np.random.default_rng(0)
    cols = M.sto_columns(rng, L, CELLS, theta=0.0, origin=ORG)
    keep = []
    for y, x, e, c in cols:
        fij = ((y - ORG[0]) / A, (x - ORG[1]) / A)
        hit = [d for d in DEFECTS if abs(fij[0] - d[1][0]) < 1e-6 and abs(fij[1] - d[1][1]) < 1e-6]
        if hit and hit[0][2] == 'vac':
            continue
        if hit and hit[0][2] == 'sub_La':
            keep.append((y, x, 'La', c))
            continue
        keep.append((y, x, e, c))
    for name, (i, j), kind in DEFECTS:
        if kind == 'add_O':
            keep.append((ORG[0] + i * A, ORG[1] + j * A, 'O', CELLS))
    perfect = M.sto_columns(rng, L, CELLS, theta=0.0, origin=ORG)
    phi = ATOMS.render(M.pack([keep, perfect], ATOMS, DEV), H, H)
    return phi[0], phi[1]


def sites_of(kind):
    """완전 자리 목록 (격자 단위): 'O', 'Sr', 'empty'."""
    f = {'O': [(.5, 0), (0, .5)], 'Sr': [(0, 0)], 'empty': [(.25, .25)], 'La': [(0, 0)]}[kind]
    return [(i + a, j + b) for i in range(5, 11) for j in range(5, 11) for a, b in f]


def site_mean(img, oy, ox, px, fij, r0=0.4):
    yy, xx = np.indices(img.shape)
    y = ORG[0] + fij[0] * A - oy
    x = ORG[1] + fij[1] * A - ox
    m = np.hypot(yy * px - y, xx * px - x) < r0
    return float(img[m].mean()) if m.sum() >= 3 else np.nan


def recovery(img, truth, oy, ox, px):
    """img·truth 는 같은 격자(화소 px, 원점이 시편 좌표 (oy, ox)). 반환 자리별 회수율과 기울기."""
    m = np.isfinite(img)
    a0, b0 = img[m] - img[m].mean(), truth[m] - truth[m].mean()
    sl = float((a0 * b0).sum() / (b0 * b0).sum())
    out = {}
    for name, fij, kind in DEFECTS:
        ref = {'vac': 'O' if name.startswith('O_') else 'Sr', 'add_O': 'empty', 'sub_La': 'Sr'}[kind]
        refs = [s for s in sites_of(ref) if all(np.hypot(s[0] - d[1][0], s[1] - d[1][1]) > 0.1 for d in DEFECTS)]
        ri = np.nanmean([site_mean(img, oy, ox, px, s) for s in refs])
        rt = np.nanmean([site_mean(truth, oy, ox, px, s) for s in refs])
        di, dt = site_mean(img, oy, ox, px, fij) - ri, site_mean(truth, oy, ox, px, fij) - rt
        out[name] = dict(rec=di / sl, truth=dt, frac=(di / sl) / dt)
    return out, sl


def empty_check(img, truth, oy, ox, px, sl):
    """결함에서 먼 빈 자리(단위 세포의 ¼·¾ 네 곳)마다 (복원/기울기 − 참값)을 완전한 O 기둥 대비로 나눈 값.
    없는 자리에 원자가 생겼다면 +1 언저리의 값이 튄다. 반환 표준편차·최댓값·자리 수."""
    q = [(i + a, j + b) for i in range(5, 11) for j in range(5, 11) for a in (.25, .75) for b in (.25, .75)]
    q = [s for s in q if all(np.hypot(s[0] - d[1][0], s[1] - d[1][1]) > 0.6 for d in DEFECTS)]
    o = [s for s in sites_of('O') if all(np.hypot(s[0] - d[1][0], s[1] - d[1][1]) > 0.1 for d in DEFECTS)]
    te = np.array([site_mean(truth, oy, ox, px, s) for s in q])
    ie = np.array([site_mean(img, oy, ox, px, s) for s in q])
    ok = np.isfinite(te) & np.isfinite(ie)
    cO = np.nanmean([site_mean(truth, oy, ox, px, s) for s in o]) - te[ok].mean()
    d = (ie[ok] / sl - te[ok]) / cO
    d = d - d.mean()
    return dict(sd=float(d.std(ddof=1)), max=float(d.max()), min=float(d.min()), n=int(ok.sum()))


AIRPI_IDX = (64 - np.arange(64)) % 64


def to_airpi(data):
    """이 합성기의 검출기 방향을 공개 AIRPI 가 기대하는 방향으로: 전치 후 중심(32) 둘레 180° (Tr180).
    완전 시편에서 8 가지 대칭을 시험해 고른 것(상관 0.61–0.92 중 최대)."""
    return np.ascontiguousarray(np.swapaxes(data, 2, 3)[:, :, AIRPI_IDX][:, :, :, AIRPI_IDX])


def net_recon(net, data, P, airpi=False):
    probe = np.stack([np.abs(P), np.angle(P)], -1)
    obj, px = reconstruct(net, to_airpi(data) if airpi else data, probe, 32 * M.DK, STEP)
    return obj, px


def truth_on(phi_big_np, px, shape, oy, ox):
    """시편 격자(화소 DX)의 참 위상을 화소 px, 원점 (oy, ox) [Å] 격자로 선형 보간."""
    yy, xx = np.indices(shape)
    return map_coordinates(phi_big_np, [(oy + yy * px) / M.DX, (ox + xx * px) / M.DX], order=1, mode='nearest')


def align(img, phi_big_np, px, crop=10):
    """img 를 참값에 정합. 이어붙인 영상의 화소 (0, 0) 은 주사 (0, 0) 의 프로브 중심(START_A) 근처다.
    그 둘레 ±1.5 Å 를 px/2 걸음으로 찾는다."""
    im = img[crop:-crop, crop:-crop]
    best = None
    for dy in np.arange(-1.5, 1.5001, px / 2):
        for dxx in np.arange(-1.5, 1.5001, px / 2):
            oy, ox = START_A[0] + crop * px + dy, START_A[1] + crop * px + dxx
            t = truth_on(phi_big_np, px, im.shape, oy, ox)
            a0, b0 = im - im.mean(), t - t.mean()
            c = float((a0 * b0).sum() / np.sqrt((a0 * a0).sum() * (b0 * b0).sum()))
            if best is None or c > best[0]:
                best = (c, oy, ox, t)
    return im, best


def deviance_map(phase_big, P, I_meas):
    """위상(시편 격자 전체)으로 패턴을 다시 계산해 주사 위치마다 포아송 편차 2Σ[I ln(I/Ĩ) − (I − Ĩ)] (측정 화소만)."""
    T = torch.polar(torch.ones_like(phase_big), phase_big)
    Ip = M.scan4d(T, P, NS, NS, STEP, START_PX, None)
    Ip = Ip * I_meas.sum((2, 3)).mean() / Ip.sum((2, 3), keepdim=True).mean()
    fr = M.FRAME.to(Ip.device).bool()
    Ip = Ip.clamp_min(1e-9)
    t = torch.where(I_meas > 0, I_meas * torch.log(I_meas / Ip), torch.zeros_like(Ip)) - (I_meas - Ip)
    return (2 * (t * fr).sum((2, 3))).T.cpu().numpy()                 # (y, x) 주사 격자


def excess_deviance(im, oy, ox, px, phi_np, P, I, D0):
    """복원 영상(격자 px, 원점 (oy, ox))을 안쪽에, 바깥은 참값을 채워 편차를 내고 참값의 편차 D0 를 뺀다.
    상수 위상은 안쪽 참값 평균에 맞춘다(데이터가 정하지 못하는 값)."""
    yy, xx = np.indices(phi_np.shape)
    gy, gx = (yy * M.DX - oy) / px, (xx * M.DX - ox) / px
    inside = (gy >= 0) & (gy <= im.shape[0] - 1) & (gx >= 0) & (gx <= im.shape[1] - 1)
    back = map_coordinates(im, [gy, gx], order=1, mode='nearest')
    back = back - back[inside].mean() + phi_np[inside].mean()
    full = np.where(inside, back, phi_np)
    Dm = deviance_map(torch.as_tensor(full, device=DEV, dtype=torch.float32), P, I)
    return Dm - D0


def defect_positions():
    """결함마다 1 Å 안에 프로브 중심이 오는 주사 위치 (r, c) 의 마스크."""
    rr, cc = np.meshgrid(np.arange(NS), np.arange(NS), indexing='ij')
    py, px_ = START_A[0] + rr * STEP, START_A[1] + cc * STEP
    out = {}
    for name, (i, j), _ in DEFECTS:
        out[name] = np.hypot(py - (ORG[0] + i * A), px_ - (ORG[1] + j * A)) < 1.0
    return out


START_A = ORG + np.array([7.5, 7.5]) * A - (NS - 1) * STEP / 2    # 주사 가운데가 격자 (7.5, 7.5), 범위 4.8–10.2
START_PX = START_A / M.DX


if __name__ == '__main__':
    doses = [float(a) for a in sys.argv[1:]] or [281.0]
    phi, phi_perf = specimen()
    phi_np = phi.cpu().numpy()
    P = M.probe(C1, DEV)
    Pn = P.cpu().numpy()
    nets = {}
    for k in ('narrow', 'broad'):
        if not os.path.exists(os.path.join(RUNS16, f'net_{k}.pt')):
            continue
        net = AirpiNet(clamp=False).to(DEV)
        net.load_state_dict(torch.load(os.path.join(RUNS16, f'net_{k}.pt')))
        nets[k] = net.eval()
    nets['airpi'] = load_airpi(os.path.join(RUNS16, 'airpi_weights.npz')).to(DEV)
    T = torch.polar(torch.ones_like(phi), phi)
    near = defect_positions()
    anyd = np.any(list(near.values()), axis=0)
    rr, cc = np.meshgrid(np.arange(NS), np.arange(NS), indexing='ij')
    inner = (rr >= 8) & (rr < NS - 8) & (cc >= 8) & (cc < NS - 8)
    SEEDS = [5, 6, 7]

    def dev_summary(dD):
        return dict(dev_mean=float(dD[inner].mean()), dev_far=float(dD[inner & ~anyd].mean()),
                    dev_near={k_: float(dD[m_ & inner].mean()) if (m_ & inner).any() else None for k_, m_ in near.items()})

    def iterative(data, I, D0):
        rr_, cc_ = np.meshgrid(np.arange(NS), np.arange(NS), indexing='ij')
        pos = np.stack([START_PX[0] + rr_.ravel() * STEP / M.DX, START_PX[1] + cc_.ravel() * STEP / M.DX], 1) - M.n / 2
        Iy = np.transpose(data, (1, 0, 2, 3)).reshape(-1, M.n, M.n)
        P0 = Pn * np.sqrt(float(Iy.sum((1, 2)).mean()) / (np.abs(np.fft.fft2(Pn)) ** 2).sum())   # 15편 규약: Σ|FFT P|² = 평균 전자 수
        t0 = time.time()
        pt = Ptycho(Iy, pos, P0, phi_np.shape, M.DX, lam=M.LAM, xp=cp, det_mask=M.det_frame())
        for it in range(20):
            pt.epoch(batch=64, reg=1.0, beta=0.3, update_probe=False)
        ph_it = pt.phase(0)
        t_rec = time.time() - t0
        mask = view_mask(pos, phi_np.shape)
        ys, xs = np.nonzero(mask)
        crop = (slice(ys.min() + 2, ys.max() - 2), slice(xs.min() + 2, xs.max() - 2))
        im = ph_it[crop]
        oy, ox = (ys.min() + 2) * M.DX, (xs.min() + 2) * M.DX
        tr = phi_np[crop]
        a0, b0 = im - im.mean(), tr - tr.mean()
        c = float((a0 * b0).sum() / np.sqrt((a0 * a0).sum() * (b0 * b0).sum()))
        rec, sl = recovery(im, tr, oy, ox, M.DX)
        dD = excess_deviance(im, oy, ox, M.DX, phi_np, P, I, D0)
        return dict(corr=c, slope=sl, sites=rec, t_recon=t_rec, empty=empty_check(im, tr, oy, ox, M.DX, sl),
                    **dev_summary(dD)), (im, tr, dD, np.array([oy, ox, M.DX]))

    def by_type(runs, key):
        """시드·같은 종류 결함을 모은 회수율(또는 결함 가까이 초과 편차)의 평균·표준편차."""
        out = {}
        for t in TYPES:
            if key == 'frac':
                v = [r['sites'][n]['frac'] for r in runs for n in r['sites'] if n.startswith(t + '_')]
            else:
                v = [r['dev_near'][n] for r in runs for n in r['dev_near'] if n.startswith(t + '_') and r['dev_near'][n] is not None]
            v = [x for x in v if np.isfinite(x)]
            out[t] = dict(mean=float(np.mean(v)), sd=float(np.std(v, ddof=1)), n=len(v))
        return out

    allres = {}
    for dose in doses:
        per = {k: [] for k in list(nets) + ['iterative']}
        imgs = {}
        for seed in SEEDS:
            gen = torch.Generator(device=DEV)
            gen.manual_seed(seed)
            I = M.scan4d(T, P, NS, NS, STEP, START_PX, dose, gen=gen)            # 파일 축 (x, y, kY, kX)
            data = I.cpu().numpy()
            D0 = deviance_map(phi, P, I)
            for k, net in nets.items():
                torch.cuda.synchronize()
                t0 = time.time()
                obj, px = net_recon(net, data, Pn, airpi=(k == 'airpi'))
                torch.cuda.synchronize()
                t_rec = time.time() - t0
                ph = np.angle(obj)
                im, (c, oy, ox, tr) = align(ph, phi_np, px)
                rec, sl = recovery(im, tr, oy, ox, px)
                dD = excess_deviance(im, oy, ox, px, phi_np, P, I, D0)
                per[k].append(dict(seed=seed, corr=c, slope=sl, sites=rec, t_recon=t_rec,
                                   empty=empty_check(im, tr, oy, ox, px, sl), **dev_summary(dD)))
                if seed == SEEDS[0]:
                    imgs[k], imgs[k + '_truth'], imgs[k + '_dev'], imgs[k + '_org'] = im, tr, dD, np.array([oy, ox, px])
            r, (im, tr, dD, org) = iterative(data, I, D0)
            per['iterative'].append(dict(seed=seed, **r))
            if seed == SEEDS[0]:
                imgs['iterative'], imgs['iterative_truth'], imgs['iterative_dev'], imgs['iterative_org'] = im, tr, dD, org
            for k in per:
                r = per[k][-1]
                print(f'dose {dose:.0f} seed {seed} {k:9s} corr {r["corr"]:.3f} slope {r["slope"]:.2f} dDev far {r["dev_far"]:.2f} | ' +
                      ' '.join(f'{n} {v["frac"]:+.2f}' for n, v in r['sites'].items()), flush=True)
        summ = {}
        for k, runs in per.items():
            summ[k] = dict(corr=float(np.mean([r['corr'] for r in runs])), corr_sd=float(np.std([r['corr'] for r in runs], ddof=1)),
                           slope=float(np.mean([r['slope'] for r in runs])),
                           dev_far=float(np.mean([r['dev_far'] for r in runs])),
                           t_recon=float(np.min([r['t_recon'] for r in runs])),
                           empty_sd=float(np.mean([r['empty']['sd'] for r in runs])),
                           empty_max=float(np.max([r['empty']['max'] for r in runs])),
                           frac=by_type(runs, 'frac'), dev_near=by_type(runs, 'dev'), runs=runs)
            print(f'== dose {dose:.0f} {k:9s} corr {summ[k]["corr"]:.3f}±{summ[k]["corr_sd"]:.3f} slope {summ[k]["slope"]:.2f} '
                  f'dev far {summ[k]["dev_far"]:.2f} t {summ[k]["t_recon"]:.2f}s empty sd {summ[k]["empty_sd"]:.2f} max {summ[k]["empty_max"]:.2f} | ' +
                  ' '.join(f'{t} {v["mean"]:+.2f}±{v["sd"]:.2f}' for t, v in summ[k]['frac'].items()) + ' | near ' +
                  ' '.join(f'{t} {v["mean"]:.2f}' for t, v in summ[k]['dev_near'].items()), flush=True)
        allres[str(int(dose))] = summ
        np.savez(os.path.join(RUNS16, f'defect16_{int(dose)}.npz'), **imgs)
        json.dump(allres, open(os.path.join(RUNS16, 'defect16.json'), 'w'), indent=1)
