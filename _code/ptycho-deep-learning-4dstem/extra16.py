"""16편 부가 시험. 결과는 RUNS16/extra16_<mode>.json.

  python extra16.py real       # 실측 STO: 공식 걸음 0.1818 대 보정 0.359 — 자리 통계(15편 잣대)와 GPU 시간
  python extra16.py wrongstep  # 합성 1.2 nm: 걸음을 절반으로 주면 참값 상관·기울기·고주파 비율
  python extra16.py hidose     # 합성 1.2 nm: 포아송 1e5–3e9 e/패턴과 잡음 없음, 작은 값을 0 으로 자르기
  python extra16.py orient     # sim16 합성(결함 없는 STO): 검출기 방향 8 가지에 대한 공개 AIRPI 상관
"""
import os, sys, json, time
import numpy as np
import torch
from common16 import RUNS16, RUNS15, sites, band_truth, register
from stitch16 import reconstruct


def save(mode, out):
    json.dump(out, open(os.path.join(RUNS16, f'extra16_{mode}.json'), 'w'), indent=1)
    print(json.dumps(out, indent=1)[:3000])


def mode_real():
    import h5py
    from airpi_port16 import load_airpi
    net = load_airpi(os.path.join(RUNS16, 'airpi_weights.npz')).cuda()
    ref = np.load(os.path.join(RUNS16, 'airpi_tf_ref.npz'))
    d = h5py.File(os.path.join(os.environ.get('PTY14_DATA', 'E:/repo_ptycho/data'), 'STO_small.h5'), 'r')['ds'][()]
    cal = json.load(open(os.path.join(RUNS15, 'calib15.json')))
    out = {}
    imgs = {}
    for name, st in (('record', 0.1818), ('calib', cal['step'])):
        reconstruct(net, d, ref['probe'], float(ref['gmax']), st)                 # 데우기
        torch.cuda.synchronize()
        t0 = time.time()
        obj, px = reconstruct(net, d, ref['probe'], float(ref['gmax']), st)
        torch.cuda.synchronize()
        dt = time.time() - t0
        ph = np.angle(obj)[10:-10, 10:-10].astype(np.float64)
        out[name] = dict(step=st, seconds=dt, sites=sites(ph, cal['step'] / 2))   # 화소는 실제 걸음의 절반
        imgs[name] = ph
    tf = {k: float(np.load(os.path.join(RUNS16, f'airpi_tf_step{k}.npz'))['seconds']) for k in ('01818', '0359')}
    out['tf_cpu_seconds'] = tf
    np.savez(os.path.join(RUNS16, 'extra16_real.npz'), **imgs)
    save('real', out)


def mode_wrongstep():
    import eval16 as E
    import synth_recon15 as S
    from synth16 import make
    from stem_core import sigma, E0
    nc = float(S.CELLS[1])
    b = make(1, 'inf', 'r180')
    out = {}
    for seed in (11, 12):
        I = E.noisy(b, S.DOSE, seed)
        for tag, st in (('true', S.STEP), ('half', S.STEP / 2)):
            obj, px = reconstruct(E.NET, I, E.REF['probe'], float(E.REF['gmax']), st)
            ph = np.angle(obj)[12:-12, 12:-12]
            T = band_truth(S.Z['vproj'], float(S.Z['vsamp'][0]), nc, sigma(E0), S.STEP / 2, (ph.shape[0] + 24, ph.shape[1] + 24))
            c, sl, _, _ = register(ph, T, ops=('id',))
            F = np.abs(np.fft.fft2(ph - ph.mean())) ** 2
            f = np.fft.fftfreq(ph.shape[0])
            FY, FX = np.meshgrid(f, f, indexing='ij')
            hi = np.hypot(FY, FX) > 0.25
            out[f'{tag}_{seed}'] = dict(corr=c, slope=sl, highfreq=float(F[hi].sum() / F.sum()))
    save('wrongstep', out)


def mode_hidose():
    import eval16 as E
    import synth_recon15 as S
    from synth16 import make
    nc = float(S.CELLS[1])
    b = make(1, 'inf', 'r180').astype(np.float64)
    out = {}
    for d in (1e3, 1e4, 1e5, 1e6, 1e7, 1e8, 3e9):
        I = np.random.default_rng(3).poisson(b * d / S.DOSE).astype(np.float32)
        out[f'poisson_{d:.0e}'] = dict(dose=d, zero=float((I == 0).mean()), airpi=E.airpi_score(E.airpi(I)[0], nc))
    nf = (b * 1e5 / S.DOSE).astype(np.float32)
    out['noisefree'] = dict(zero=float((nf == 0).mean()), airpi=E.airpi_score(E.airpi(nf)[0], nc))
    for thr in (0.1, 0.5, 1.0, 3.0):
        I = nf.copy()
        I[I < thr] = 0
        out[f'noisefree_cut{thr}'] = dict(zero=float((I == 0).mean()), airpi=E.airpi_score(E.airpi(I)[0], nc))
    save('hidose', out)


def mode_orient():
    import defect16 as D
    import sim16 as M
    from airpi_port16 import load_airpi
    _, perf = D.specimen()
    pn = perf.cpu().numpy()
    P = M.probe(D.C1)
    T = torch.polar(torch.ones_like(perf), perf)
    g = torch.Generator(device='cuda')
    g.manual_seed(5)
    I = M.scan4d(T, P, D.NS, D.NS, D.STEP, D.START_PX, 281.0, gen=g).cpu().numpy()
    net = load_airpi(os.path.join(RUNS16, 'airpi_weights.npz')).cuda()
    idx = (64 - np.arange(64)) % 64                                   # 중심 32 둘레로 뒤집기
    flip = lambda a: a[:, :, idx][:, :, :, idx]
    rot90 = lambda a: np.swapaxes(a, 2, 3)[:, :, :, idx]              # 중심 둘레 90°
    ops = {'id': lambda a: a}
    ops['r90'] = rot90
    ops['r180'] = flip
    ops['r270'] = lambda a: rot90(flip(a))
    ops['T'] = lambda a: np.swapaxes(a, 2, 3)
    ops['Tr90'] = lambda a: rot90(np.swapaxes(a, 2, 3))
    ops['Tr180'] = lambda a: flip(np.swapaxes(a, 2, 3))
    ops['Tr270'] = lambda a: rot90(flip(np.swapaxes(a, 2, 3)))
    Pn = P.cpu().numpy()
    probe = np.stack([np.abs(Pn), np.angle(Pn)], -1)
    out = {}
    for k, f in ops.items():
        obj, px = reconstruct(net, np.ascontiguousarray(f(I)), probe, 32 * M.DK, D.STEP)
        _, (c, _, _, _) = D.align(np.angle(obj), pn, px)
        out[k] = c
    save('orient', out)


if __name__ == '__main__':
    dict(real=mode_real, wrongstep=mode_wrongstep, hidose=mode_hidose, orient=mode_orient)[sys.argv[1]]()
