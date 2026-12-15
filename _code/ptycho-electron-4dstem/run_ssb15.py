"""STO 실측: 보정(중심·원판·격자 걸음·회전) → 가상 영상·iCoM → 수차를 맞춘 SSB. 결과는 RUNS/ssb15.npz."""
import os, json, time
import numpy as np
from scipy.optimize import minimize
from scipy.stats import skew
from stem_core import *

try:
    import cupy as cp
    xp = cp
except ImportError:
    xp = np

os.makedirs(RUNS, exist_ok=True)
lam = wavelength(E0)
d = load_sto()
c = det_center(d)
r_bf = bf_radius(d, c)
ka = r_bf * DK
print('centre (%.2f, %.2f) px, BF radius %.2f px = %.3f 1/A = %.1f mrad' % (c[0], c[1], r_bf, ka, ka * lam * 1e3))

# 가상 영상과 CoM
v = virtual_images(d, c, r_bf)
cy, cx = com(d, c)

# 격자 반사 -> 주사 걸음 (STO a = 3.905 Å 를 자로 쓴다)
pk = lattice_peaks(v['BF'] + 0.0, n_peaks=12)
fam = {}
for qy, qx, amp in pk:
    q = np.hypot(qy, qx)
    key = 'A' if 7 < q < 9 else 'B' if 10 < q < 12 else 'C' if 5 < q < 6.5 else None
    if key:
        fam.setdefault(key, []).append((qy, qx, q))
n = d.shape[0]
a_px = []
for key, mult in [('A', np.sqrt(2)), ('B', 2.0)]:
    for qy, qx, q in fam.get(key, []):
        a_px.append(n * mult / q)
a_px = float(np.mean(a_px))
step = A_STO / a_px
print('lattice a = %.2f scan px -> step %.4f A (record 0.1818)' % (a_px, step))

# 회전: 격자 반사에서 CoM 성분이 Q 와 나란한 각, 180° 모호성은 iCoM 비대칭도로
peaks4 = [(qy, qx) for qy, qx, _ in fam['A'][:2] + fam['B'][:2]]
rot = rotation_from_com(cy, cx, peaks4)
rot_t = rotation_from_com(cy, cx, peaks4, transpose=True)
th0 = rot[0][1]
cands = [th0, th0 + 180 if th0 < 0 else th0 - 180]
sk = [skew(icom(*rotate(cy, cx, t)).ravel()) for t in cands]
theta = cands[int(np.argmax(sk))]
print('rotation %.1f deg (perp/para %.3f; transposed best %.3f); iCoM skew %s' %
      (theta, rot[0][0], rot_t[0][0], np.round(sk, 3)))
ic = icom(*rotate(cy, cx, theta))

# SSB: 기하를 고정하고 수차를 맞춘다
t0 = time.time()
s = SSB(d, c, ka, xp=xp)
geom = s.masks(step, theta)
keys = ['C1', 'A1a', 'A1b', 'B2a', 'B2b', 'A2a', 'A2b']


def f(p, ks):
    return -s.score(step, theta, dict(zip(ks, p)), lam, geom)


grid = [(C1, f([C1], ['C1'])) for C1 in np.arange(-400, 401, 20)]
C1_0 = max(grid, key=lambda g: -g[1])[0]
print('C1 grid best %.0f A' % C1_0, 'score(no ab) %.4g' % -f([0], ['C1']))
best = None
for ks, p0 in [(keys[:3], [C1_0, 0, 0]), (keys, None)]:
    if p0 is None:
        p0 = list(best.x) + [0, 0, 0, 0]
    r = minimize(f, p0, args=(ks,), method='Nelder-Mead',
                 options=dict(xatol=0.5, fatol=1e-3, maxiter=3000, initial_simplex=None))
    best = r
    print(dict(zip(ks, np.round(r.x, 1))), 'score %.5g' % -r.fun)
ab = dict(zip(keys, best.x))
# 초점 어긋남 단면: 점수가 얼마나 날카로운가
prof = [(C1, -f([C1] + list(best.x[1:]), keys)) for C1 in np.arange(ab['C1'] - 200, ab['C1'] + 201, 10)]
ph = s.phase(step, theta, ab, lam, geom)
ph0 = s.phase(step, theta, {}, lam, geom)
print('SSB done %.1fs; phase std %.3f rad (no-ab %.3f)' % (time.time() - t0, ph.std(), ph0.std()))
np.savez(os.path.join(RUNS, 'ssb15.npz'), BF=v['BF'], ABF=v['ABF'], ADF=v['ADF'], comy=cy, comx=cx, icom=ic,
         ssb=ph, ssb_noab=ph0, pacbed=d.mean((0, 1)), prof=np.array(prof))
json.dump(dict(center=c, r_bf=r_bf, k_alpha=ka, a_px=a_px, step=step, theta=theta, ab=ab,
               rot_ratio=rot[0][0], rot_ratio_T=rot_t[0][0], skew=sk, fam={k: [list(map(float, x)) for x in v_]
                                                                              for k, v_ in fam.items()}),
          open(os.path.join(RUNS, 'calib15.json'), 'w'), indent=1, default=float)
