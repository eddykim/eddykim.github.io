"""16편 본문 수치와 그림 입력을 한곳에 모은다. 앞 단계 출력이 RUNS16 에 있어야 한다:
  airpi_official16.py 0.1818 / 0.359 (.venv-tf) → airpi_tf_step*.npz;  export_airpi16.py → airpi_weights.npz, airpi_tf_ref.npz
  airpi_port16.py (이식본 대조) ;  synth16.py series/orient/dose → synth/*.h5
  eval16.py dose / thick ;  extra16.py real / wrongstep / hidose / orient
  atoms16.py (abTEM venv) → fk16.npz ;  train16.py narrow / broad → net_*.pt, train_*.json
  defect16.py 30 281 3000 ;  hybrid16.py 30 100 281
이 스크립트는 실측 반복 복원 시간(20 회), 실측 AIRPI 의 단위 세포 평균, 합성 30 e 의 영상 예를 더 만들고
results16.json 과 fig16.npz 를 쓴다.
"""
import os, json, time
import numpy as np
import torch
import cupy as cp
from common16 import RUNS15, RUNS16, A_STO, align_origin_safe, band_truth, register
from cells15 import lattice_basis

J = lambda name: json.load(open(os.path.join(RUNS16, name)))
R, F = {}, {}
mean = lambda v: float(np.mean(v))


def fold_safe(img, pix, nb=24):
    """단위 세포 평균(원점 = 가장 밝은 기둥). cells15.fold 와 같되 경계 색인을 자른다."""
    im = img - img.mean()
    b1, b2 = lattice_basis(im, pix, A_STO)
    o = align_origin_safe(im, pix, b1, b2)
    yy, xx = np.indices(im.shape) * pix
    u = b1[0] * yy + b1[1] * xx - o[0]
    v = b2[0] * yy + b2[1] * xx - o[1]
    iu = np.minimum(np.floor((u % 1) * nb).astype(int), nb - 1).ravel()
    iv = np.minimum(np.floor((v % 1) * nb).astype(int), nb - 1).ravel()
    s, c = np.zeros((nb, nb)), np.zeros((nb, nb))
    np.add.at(s, (iu, iv), im.ravel())
    np.add.at(c, (iu, iv), 1)
    return s / np.maximum(c, 1)


# ---------- 1. 이식본 대조, 학습 ----------
ref = np.load(os.path.join(RUNS16, 'airpi_tf_ref.npz'))
from airpi_port16 import load_airpi, AirpiNet
net = load_airpi(os.path.join(RUNS16, 'airpi_weights.npz')).cuda()
R['n_params_airpi'] = int(sum(p.numel() for p in net.parameters()))
x = torch.from_numpy(np.transpose(ref['cbeds'].astype(np.float32), (0, 3, 1, 2))).cuda()
pr = torch.from_numpy(np.transpose(ref['probe'].astype(np.float32), (2, 0, 1))).cuda()
theirs = ref['pred']


def port_err():
    with torch.no_grad():
        mine = net.transmission(x, pr).cpu().numpy()
    return float(np.abs(mine - theirs).max() / np.abs(theirs).max()), float(np.abs(np.angle(mine * np.conj(theirs))).max())


def tf32(on):
    """GPU 합성곱의 TF32(가수 10 비트 곱셈)는 PyTorch 기본값이 켜짐이다. 대조할 때만 끈다."""
    torch.backends.cudnn.allow_tf32 = on
    torch.backends.cuda.matmul.allow_tf32 = on


tf32(False)
R['port_max_rel'], R['port_phase_diff'] = port_err()
tf32(True)
R['port_max_rel_tf32'], R['port_phase_diff_tf32'] = port_err()
tf359 = np.load(os.path.join(RUNS16, 'airpi_tf_step0359.npz'))
for k in ('narrow', 'broad'):
    t = J(f'train_{k}.json')
    R[f'train_{k}'] = dict(steps=t['steps'], train=t['log'][-1]['train'], val=t['log'][-1]['val'], sec=t['log'][-1]['sec'])

# ---------- 2. 실측 STO ----------
real = J('extra16_real.json')
r15 = json.load(open(os.path.join(RUNS15, 'results15.json')))
R['real'] = dict(airpi_calib=real['calib'], airpi_record=real['record'], tf_cpu=real['tf_cpu_seconds'],
                 iter=r15['real_sites'], ssb=r15['ssb_sites'], ptylab=r15['ptylab_sites'])
zr = np.load(os.path.join(RUNS16, 'extra16_real.npz'))
cal = json.load(open(os.path.join(RUNS15, 'calib15.json')))
F['real_airpi'], F['real_airpi_rec'] = zr['calib'], zr['record']
F['real_airpi_avg'] = fold_safe(zr['calib'], cal['step'] / 2)
F['real_airpi_rec_avg'] = fold_safe(zr['record'], cal['step'] / 2)
f15 = np.load(os.path.join(RUNS15, 'fig_real.npz'))
F['real_iter'], F['real_iter_avg'], F['real_ssb_avg'] = f15['phase'], f15['avg'], f15['avg_ssb']
F['real_ssb'] = np.load(os.path.join(RUNS15, 'ssb15.npz'))['ssb']
# 이어붙인 영상 대 공식 TF 영상
from stitch16 import reconstruct
import h5py
d = h5py.File(os.path.join(os.environ.get('PTY14_DATA', 'E:/repo_ptycho/data'), 'STO_small.h5'), 'r')['ds'][()]
o_tf = tf359['obj']
for tag, on in (('', False), ('_tf32', True)):
    tf32(on)
    obj, px = reconstruct(net, d, ref['probe'], float(ref['gmax']), float(tf359['step']))     # 공식 실행과 같은 걸음 값
    R['stitch_corr' + tag] = float(np.corrcoef(np.angle(obj).ravel(), np.angle(o_tf).ravel())[0, 1])
    R['stitch_phase_diff' + tag] = float(np.abs(np.angle(obj * np.conj(o_tf))).max())
R['airpi_px'] = float(px)
F['patch'] = np.angle(ref['pred'][128])
F['patch_w'] = ref['probe'][..., 0] ** 2
# 입력 예: 가운데 위치의 3×3 이웃 패턴
F['cbed9'] = np.stack([d[30 + i, 30 + j] for i in (-1, 0, 1) for j in (-1, 0, 1)])
x = d[30, 30].astype(np.float64) ** 0.1
F['cbed_in'] = (x - x.mean()) / x.std()
R['cbed_counts'] = float(d[30, 30].sum())
R['zero_frac_real'] = float((d == 0).mean())
# 반복 복원 20 회의 시간 (15편 설정, 같은 GPU)
from run_ptycho15 import setup, BATCH, REG, BETA
pt, _ = setup(d, cal['step'], cal['theta'], cal['ab'])
pt.epoch(batch=BATCH, reg=REG, beta=BETA, update_probe=False)              # 데우기
pt, _ = setup(d, cal['step'], cal['theta'], cal['ab'])
cp.cuda.Stream.null.synchronize()
t0 = time.time()
for it in range(20):
    pt.epoch(batch=BATCH, reg=REG, beta=BETA, update_probe=it >= 5)
cp.cuda.Stream.null.synchronize()
R['real']['iter_seconds'] = time.time() - t0
print('real: AIRPI %.2f s, iterative 20 its %.2f s' % (real['calib']['seconds'], R['real']['iter_seconds']))

# ---------- 3. 합성: 걸음·방향·선량·두께 ----------
ws = J('extra16_wrongstep.json')
R['wrongstep'] = {t: {k: mean([ws[f'{t}_{s}'][k] for s in (11, 12)]) for k in ('corr', 'slope', 'highfreq')} for t in ('true', 'half')}
R['orient'] = J('extra16_orient.json')
ed = J('eval16_dose.json')['rows']
R['dose'] = {}
for dose in (30, 100, 281, 1000, 3000, 10000, 100000):
    rows = [ed[f'{dose}_{s}'] for s in (11, 12)]
    R['dose'][str(dose)] = dict(airpi=mean([r['airpi'][0] for r in rows]), airpi_slope=mean([r['airpi'][1] for r in rows]),
                                iter=mean([r['iter_hist'][-1] for r in rows]), iter_slope=mean([r['iter_slope'] for r in rows]),
                                iter_best=mean([max(r['iter_hist']) for r in rows]),
                                ssb=mean([r['ssb'][0] for r in rows]), ssb_slope=mean([r['ssb'][1] for r in rows]))
hd = J('extra16_hidose.json')
R['hidose'] = {k: dict(zero=v['zero'], corr=v['airpi'][0], slope=v['airpi'][1], **({'dose': v['dose']} if 'dose' in v else {})) for k, v in hd.items()}
et = J('eval16_thick.json')['rows']
R['thick'] = {}
for ti, cells in ((1, '3'), (3, '9'), (5, '15'), (8, '24'), (13, '39')):
    rows = [et[f'{ti}_{s}'] for s in (11, 12)]
    s15 = r15['series'][cells]
    R['thick'][cells] = dict(nm=rows[0]['nm'], airpi=mean([r['airpi'][0] for r in rows]), airpi_slope=mean([r['airpi'][1] for r in rows]),
                             iter=s15['ptycho_hist'][-1], iter_slope=s15['ptycho_slope'], truth_range=s15['truth_range'])

# 합성 영상 예 (1.2 nm, 30 e 와 281 e, 시드 11)
import eval16 as E
import synth_recon15 as S
from synth16 import make
nc = float(S.CELLS[1])
tr = S.truth_phase(E.SHAPE, E.POS[0], nc, E.TH)
ys, xs = np.nonzero(E.MASK)
box = (slice(ys.min(), ys.max()), slice(xs.min(), xs.max()))
F['syn_truth'] = tr[box]
b180, b0 = make(1, 'inf', 'r180'), make(1, 'inf', 'r0')
for dose in (30, 281):
    I = E.noisy(b180, dose, 11)
    ph = np.angle(E.airpi(I)[0])[12:-12, 12:-12]
    F[f'syn_airpi_{dose}'] = ph
    A0, _, _ = E.probe_k(E.n, E.KA, E.lam, {})
    P0 = np.fft.fftshift(np.fft.ifft2(A0))
    I0 = E.noisy(b0, dose, 11)
    P0 *= np.sqrt(float(I0.sum((2, 3)).mean()) / (np.abs(np.fft.fft2(P0)) ** 2).sum())
    pt = E.Ptycho(I0.reshape(-1, E.n, E.n), E.POS, P0, E.SHAPE, E.dx, lam=E.lam, xp=cp, det_mask=S.FRAME)
    for it in range(20):
        pt.epoch(batch=64, reg=1.0, beta=0.3, update_probe=it >= 5)
    F[f'syn_iter_{dose}'] = pt.phase(0)[box]
    R.setdefault('syn_example', {})[str(dose)] = dict(iter=S.corr(pt.phase(0), tr, E.MASK), airpi=E.airpi_score(E.airpi(I)[0], nc)[0])
# AIRPI 합성 영상의 산소 자리 (15편 잣대)
from common16 import sites
R['syn_sites'] = {str(dose): sites(F[f'syn_airpi_{dose}'].astype(np.float64), S.STEP / 2) for dose in (30, 281)}
# 입력 눈금: 명시야·암시야 화소의 기댓값과 0.1 제곱
yy, xx = np.indices((64, 64))
rr = np.hypot(yy - 32, xx - 32)
frame = np.asarray(S.FRAME).astype(bool)
bf, dfm = rr < 18, frame & (rr > 22)
b64 = b180.astype(np.float64)
bf281, df281 = float(b64.mean((0, 1))[bf].mean()), float(np.median(b64[:, :, dfm]))
R['input_scale'] = dict(bf_281=bf281, df_281=df281, bf_1e6=bf281 * 1e6 / S.DOSE, df_1e6=df281 * 1e6 / S.DOSE,
                        bf_1e6_pow=(bf281 * 1e6 / S.DOSE) ** 0.1, df_1e6_pow=(df281 * 1e6 / S.DOSE) ** 0.1,
                        ratio=bf281 / df281, df_frac=float((b64[:, :, dfm].sum(-1) / b64.sum((2, 3))).mean()),
                        seven_pow=7 ** 0.1)
I = E.noisy(make(3, 'inf', 'r180'), S.DOSE, 11)
F['syn_airpi_thick'] = np.angle(E.airpi(I)[0])[12:-12, 12:-12]
T = band_truth(S.Z['vproj'], float(S.Z['vsamp'][0]), float(S.CELLS[3]), E.SIG, S.STEP / 2, (F['syn_airpi_thick'].shape[0] + 24,) * 2)
F['syn_truth_thick'] = register(F['syn_airpi_thick'], T, ops=('id',))[3]

# ---------- 4. 결함·혼합 ----------
df = J('defect16.json')
R['defect'] = {dose: {k: {kk: vv for kk, vv in v.items() if kk != 'runs'} for k, v in res.items()} for dose, res in df.items()}
R['empty_n'] = {k: df['281'][k]['runs'][0]['empty']['n'] for k in df['281']}
for dose, res in df.items():
    for k, v in res.items():
        R['defect'][dose][k]['t_net_or_iter'] = v['t_recon']
z = np.load(os.path.join(RUNS16, 'defect16_281.npz'))
for k in z.files:
    F['def_' + k] = z[k]
import defect16 as D
R['defect_list'] = [dict(name=n_, y=float(D.ORG[0] + ij[0] * D.A), x=float(D.ORG[1] + ij[1] * D.A), kind=k_) for n_, ij, k_ in D.DEFECTS]
R['defect_setup'] = dict(step=D.STEP, ns=D.NS, cells=D.CELLS, c1=D.C1, seeds=[5, 6, 7], dx=float(D.M.DX))
phi, phi_perf = D.specimen()
F['def_phi'] = phi.cpu().numpy()
R['defect_contrast'] = {}
pn, pp = F['def_phi'], phi_perf.cpu().numpy()
for n_, ij, k_ in D.DEFECTS:
    R['defect_contrast'][n_] = float(D.site_mean(pn, 0.0, 0.0, D.M.DX, ij) - D.site_mean(pp, 0.0, 0.0, D.M.DX, ij))
gen = torch.Generator(device=D.DEV)
gen.manual_seed(5)
Pd = D.M.probe(D.C1, D.DEV)
Id = D.M.scan4d(torch.polar(torch.ones_like(phi), phi), Pd, D.NS, D.NS, D.STEP, D.START_PX, 281.0, gen=gen)
D0 = D.deviance_map(phi, Pd, Id)
R['deviance_truth'] = dict(mean=float(D0.mean()), sd=float(D0.std()), n_pix=int(D.M.FRAME.sum()))
hy = J('hybrid16.json')
R['hybrid'] = {dose: {k: {kk: vv for kk, vv in v.items() if kk != 'runs'} for k, v in res.items()} for dose, res in hy.items()}

json.dump(R, open(os.path.join(RUNS16, 'results16.json'), 'w'), indent=1)
np.savez(os.path.join(RUNS16, 'fig16.npz'), **F)
print('wrote results16.json, fig16.npz')
