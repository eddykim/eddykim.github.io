"""15편 본문 수치와 그림 입력을 한곳에서 만든다. 앞 단계 출력이 RUNS 에 있어야 한다:
  run_ssb15.py → calib15.json, ssb15.npz
  run_ptylab15.py 20 ePIE 0.25 0.02 → ptylab15_ePIE.npz
  synth15.py (abTEM venv) → synth15.npz;  synth_recon15.py series → synth_series15.json, synthrec_*.npz
  synth_recon15.py ms 8 / ms 13 → ms_*.npz, ms15.json (두 번 돌려 ms15_24.json, ms15_39.json 로 복사)
  T_LIST=0,20,40,70,94,130,180,250,350 thickness15.py synth 8 / real → thick15_*_ns4.json/npz
이 스크립트는 실측 최종 복원(한 층 20 회), 빈 출발 다층(8 층 250 Å), 합성 반-수렴 곡선을 더 돌리고
results15.json 과 fig 입력 npz 를 쓴다.
"""
import os, json
import numpy as np
import cupy as cp
from stem_core import *
from cells15 import lattice_basis, align_origin, fold, site_stats
from run_ptycho15 import setup, view_mask, cal, dx, BATCH, REG, BETA
from forward import scan_positions, probe_k
from ptycho15 import Ptycho
import synth_recon15 as S

R = {}
lam = wavelength(E0)
R['lambda_pm'] = lam * 100
R['sigma'] = sigma(E0)
R['k_alpha'] = cal['k_alpha']
R['alpha_mrad'] = cal['k_alpha'] * lam * 1e3
R['step'] = cal['step']
R['a_px'] = cal['a_px']
R['theta'] = cal['theta']
R['center'] = cal['center']
R['r_bf'] = cal['r_bf']
R['dx'] = dx
R['ab_ssb'] = cal['ab']
d = load_sto()
R['counts_mean'] = float(d.sum((2, 3)).mean())
R['counts_std'] = float(d.sum((2, 3)).std())
R['dose_e_per_A2'] = R['counts_mean'] / cal['step'] ** 2
R['dose_record'] = R['counts_mean'] / 0.1818 ** 2
R['field_A'] = 60 * cal['step']
R['max_count'] = float(d.max())


def sites(img, pix, ref=None):
    im = img - img.mean()
    r = im if ref is None else ref - ref.mean()
    b1, b2 = lattice_basis(r, pix, A_STO)
    o = align_origin(r, pix, b1, b2)
    st = site_stats(im, pix, b1, b2, o)
    cat = (st['A'][0] + st['B'][0]) / 2
    out = dict(cat_empty=cat - st['empty'][0], O_empty=st['O'][0] - st['empty'][0],
               O_se=(st['O'][0] - st['empty'][0]) / np.hypot(st['O'][1], st['empty'][1]),
               AB_se=(st['A'][0] - st['B'][0]) / np.hypot(st['A'][1], st['B'][1]),
               a=[1 / np.linalg.norm(b1), 1 / np.linalg.norm(b2)], n_O=st['O'][2], n_empty=st['empty'][2])
    avg, _, _ = fold(im, pix, b1, b2, origin=o, nb=24)
    return out, avg


def crop(a, m):
    ys, xs = np.nonzero(m)
    return a[ys.min():ys.max(), xs.min():xs.max()]


# ---- 실측 최종: 한 층 20 회
pt, pos = setup(d, cal['step'], cal['theta'], cal['ab'])
errs = [pt.epoch(batch=BATCH, reg=REG, beta=BETA, update_probe=it >= 5) for it in range(20)]
m = view_mask(pos, pt.O.shape[1:])
ph = crop(pt.phase(0), m)
P = pt.get(pt.P)
R['real_err'] = errs[-1]
R['real_sites'], avg_real = sites(ph, dx)
c = cal['center']
ab_p, rms_p = fit_probe_aberrations(P, dx, cal['k_alpha'], lam, ((c[0] - 32) * DK, (c[1] - 32) * DK))
R['probe_ab'] = ab_p
R['probe_ab_rms'] = rms_p
R['A2_phase_at_alpha'] = float(2 * np.pi / 3 * lam ** 2 * cal['k_alpha'] ** 3 * np.hypot(ab_p['A2a'], ab_p['A2b']))
z = np.load(os.path.join(RUNS, 'ssb15.npz'))
R['ssb_sites'], avg_ssb = sites(z['ssb'], cal['step'])
R['icom_sites'], avg_icom = sites(z['icom'], cal['step'])
prof = z['prof']
R['ssb_score_gain'] = float(prof[:, 1].max() / np.interp(0.0, prof[:, 0], prof[:, 1])) if prof[:, 0].min() < 0 else None
# PtyLab: 직접 구현과 정합
pl = np.angle(np.load(os.path.join(RUNS, 'ptylab15_ePIE.npz'))['object'])
ys, xs = np.nonzero(m)
best = None
for dy in range(-12, 13):
    for dxx in range(-12, 13):
        b = pl[ys.min() + dy:ys.max() + dy, xs.min() + dxx:xs.max() + dxx]
        if b.shape != ph.shape:
            continue
        a_, b_ = ph - ph.mean(), b - b.mean()
        cc = float((a_ * b_).sum() / np.sqrt((a_ * a_).sum() * (b_ * b_).sum()))
        if best is None or cc > best[0]:
            best = (cc, b)
R['ptylab_corr'] = best[0]
R['ptylab_sites'], _ = sites(best[1], dx)
np.savez(os.path.join(RUNS, 'fig_real.npz'), phase=ph, probe=P, avg=avg_real, avg_ssb=avg_ssb, avg_icom=avg_icom,
         ptylab=best[1], errs=np.array(errs))

# ---- 실측 다층: 빈 출발 8 층 250 Å (60 회), 한 층 해 출발 4 층 (thickness15 결과)
pt8, pos8 = setup(d, cal['step'], cal['theta'], cal['ab'], nslices=8, dz=250.0 / 8)
e8 = [pt8.epoch(batch=BATCH, reg=REG, beta=BETA, update_probe=it >= 5) for it in range(60)]
cold = crop(sum(pt8.phase(s) for s in range(8)), view_mask(pos8, pt8.O.shape[1:]))
R['cold_err'] = float(np.mean(e8[-5:]))
try:
    R['cold_sites'], _ = sites(cold, dx)
except RuntimeError:
    R['cold_sites'] = None                       # (110) 반사도 못 찾을 만큼 무너짐
tz = np.load(os.path.join(RUNS, 'thick15_real_ns4.npz'))
pos0 = scan_positions(60, 60, cal['step'], cal['theta'], dx) + 1
m0 = view_mask(pos0, tz['t0'].shape[1:])
warm0 = crop(tz['t0'].sum(0), m0)
warm130 = crop(tz['t130'].sum(0), m0)
R['warm0_sites'], _ = sites(warm0, dx)
R['warm130_sites'], avg130 = sites(warm130, dx)
R['thick_real'] = json.load(open(os.path.join(RUNS, 'thick15_real_ns4.json')))
R['thick_synth'] = json.load(open(os.path.join(RUNS, 'thick15_synth8_ns4.json')))
np.savez(os.path.join(RUNS, 'fig_thick_real.npz'), cold=cold, warm0=warm0, warm130=warm130, avg130=avg130,
         slices130=np.array([crop(s, m0) for s in tz['t130']]))

# ---- 합성 반-수렴 (abTEM 1.2 nm, 실측 선량)
ti = 1
nc = S.CELLS[ti]
pos = scan_positions(60, 60, S.STEP, 0.0, dx) + 1
shape = (int(pos[:, 0].max()) + 64 + 3, int(pos[:, 1].max()) + 64 + 3)
ms = view_mask(pos, shape)
tr = S.truth_phase(shape, pos[0], nc, 0.0)
A0, _, _ = probe_k(64, 20.2e-3 / lam, lam, {})
P0 = np.fft.fftshift(np.fft.ifft2(A0))
semi = {}
imgs = {}
for key, beta, seed in [('b1', 1.0, ti), ('b03', 0.3, ti), ('b03_nf', 0.3, None)]:
    I = S.make_4d(ti, seed=seed)
    P0s = P0 * np.sqrt(float(I.sum((2, 3)).mean()) / (np.abs(np.fft.fft2(P0)) ** 2).sum())
    p = Ptycho(I.reshape(-1, 64, 64), pos, P0s, shape, dx, lam=lam, xp=cp, det_mask=S.FRAME)
    h = []
    for it in range(60):
        p.epoch(batch=64, reg=1.0, beta=beta, update_probe=it >= 5)
        h.append(S.corr(p.phase(0), tr, ms))
        if key == 'b03' and it == 19:
            imgs['ptycho20'] = crop(p.phase(0), ms)
    semi[key] = h
I = S.make_4d(ti, seed=ti)
ssb = SSB(I, (32.0, 32.0), 20.2e-3 / lam, xp=cp).phase(S.STEP, 0.0, {}, lam)
cy_, cx_ = com(I, (32.0, 32.0))
icm = icom(cy_, cx_)
pp = pos + 32
from scipy.ndimage import map_coordinates
tr_scan = map_coordinates(tr, [pp[:, 0], pp[:, 1]], order=1).reshape(60, 60)
one = np.ones((60, 60), bool)
R['semi'] = semi
R['semi_ssb'] = S.corr(ssb, tr_scan, one)
R['semi_icom'] = S.corr(icm, tr_scan, one)
R['semi_cells'] = float(nc)
np.savez(os.path.join(RUNS, 'fig_semi.npz'), truth=crop(tr, ms), ssb=ssb, icom=icm, truth_scan=tr_scan, **imgs)

# ---- 합성 두께 계열과 다층 (앞 단계 결과 모으기)
R['series'] = json.load(open(os.path.join(RUNS, 'synth_series15.json')))
R['ms24'] = {k: dict(slope=v['slope'], last=v['hist'][-1], best=max(v['hist'])) for k, v in
             json.load(open(os.path.join(RUNS, 'ms15_24.json'))).items()}
R['ms39'] = {k: dict(slope=v['slope'], last=v['hist'][-1], best=max(v['hist'])) for k, v in
             json.load(open(os.path.join(RUNS, 'ms15_39.json'))).items()}
# 투영 퍼텐셜: Sr 과 TiO 기둥 (0.15 Å 번짐)
from scipy.ndimage import gaussian_filter
v = S.Z['vproj']
vs = float(S.Z['vsamp'][0])
i = int(round(A_STO / 2 / vs))
vb = gaussian_filter(v, 0.15 / vs, mode='wrap')
R['vproj_fine'] = dict(Sr=float(v[0, 0]), TiO=float(v[i, i]), O=float(v[i, 0]))
R['vproj_blur015'] = dict(Sr=float(vb[0, 0]), TiO=float(vb[i, i]), O=float(vb[i, 0]))

json.dump(R, open(os.path.join(RUNS, 'results15.json'), 'w'), indent=1, default=float)
print(json.dumps({k: R[k] for k in ['step', 'theta', 'dose_e_per_A2', 'real_sites', 'ssb_sites', 'icom_sites', 'ptylab_corr',
                                    'ptylab_sites', 'probe_ab', 'A2_phase_at_alpha', 'cold_sites', 'warm0_sites',
                                    'warm130_sites', 'semi_ssb', 'semi_icom']}, indent=1, default=float))
print('semi best', {k: (round(max(v), 3), int(np.argmax(v))) for k, v in semi.items()}, 'b1 it2/4/60',
      [round(semi['b1'][i], 3) for i in (1, 3, 59)], 'b03 it20/60', [round(semi['b03'][i], 3) for i in (19, 59)])
