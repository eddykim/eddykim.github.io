"""14편 본문의 수치를 다시 낸다. 입력이 없는 절은 건너뛴다.

  python verify_post14.py          # 데이터·복원 결과·POCT 계산
수반 시험은 PtyLab 이 있어야 돈다(twostep_fix.py 를 따로 돌려도 같다).
"""
import os

import h5py
import numpy as np

import common14 as C
import poct as P


def sec(t):
    print("\n── " + t)


sec("1절 데이터와 한 파장 취급 조건")
lam = P.BRAIN7 * 1e-9
N, dd, z = 182, 36.32e-6, 26.5e-3
dxo = lam[0] * z / (N * dd)
print(f"시편면 화소 {dxo * 1e6:.3f} µm, 창 {N * dxo * 1e3:.3f} mm, 851/709 = {lam[-1] / lam[0]:.3f}, "
      f"상대 대역 {(lam[-1] - lam[0]) / np.mean(lam):.3f}, 이웃 간격 {np.diff(P.BRAIN7).min():.1f}–{np.diff(P.BRAIN7).max():.1f} nm")
lc = np.mean(lam) ** 2 / (lam[-1] - lam[0])
print(f"결맞음 길이 λ²/Δλ = {lc * 1e6:.2f} µm")
if os.path.exists(C.BRAIN):
    with h5py.File(C.BRAIN, "r") as f:
        Im = np.clip(f["ptychogram"][:].astype(float) - 10, 0, None).mean(0)
        print("패턴", f["ptychogram"].shape)
    cy = (Im.sum(1) * np.arange(N)).sum() / Im.sum()
    cx = (Im.sum(0) * np.arange(N)).sum() / Im.sum()
    yy, xx = np.mgrid[:N, :N]
    r = np.hypot(yy - cy, xx - cx)
    rmax = r[Im > 1].max()
    print(f"패턴 무게중심 (행 {cy:.1f}, 열 {cx:.1f}), 평균 세기 > 1 광자인 마지막 반지름 {rmax:.1f} px, "
          f"반지름 31 px 안 에너지 {Im[r < 31].sum() / Im.sum():.4f}")
    for R in (35, 40):
        th = R * dd / z
        print(f"  반지름 {R} px: 709→851 번짐 {R * (lam[-1] / lam[0] - 1):.1f} px, 이웃 파장 {R * 0.033:.1f} px, "
              f"한 파장 취급 조건 Δλ/λ < {1 / R:.3f}, θ {th:.4f} rad, 지름 0.23 mm 프로브 양끝 경로차 {0.23e-3 * th * 1e6:.1f} µm")
for n in ("fixed_nl1_100", "fixed_nl7_100"):
    d = C.run(n)
    if d is not None:
        print(f"{n}: 데이터 오차 {d['error'][0]:.2f} → {d['error'][-1]:.3f}")
        if d["probe"].ndim == 3:
            A = np.abs(d["probe"])
            dia = [2 * np.sqrt((a > a.max() / 2).sum() / np.pi) * d["dxo"] * 1e3 for a in A]
            pw = (A ** 2).sum(axis=(1, 2))
            print(f"  프로브 반치 지름 {min(dia):.3f}–{max(dia):.3f} mm, 세기 {pw[0]:.3g} → {pw[-1]:.3g} ({pw[-1] / pw[0] - 1:+.1%})")

sec("2절 합성 시험")
tpath = os.path.join(C.SYNTH, "poly7_s0_truth.npz")
if os.path.exists(tpath):
    t = dict(np.load(tpath))
    for n in ("synth_s0_fix", "synth_s0_fix_300", "synth_s0_nocoup", "synth_s0_trueprobe"):
        d = C.run(n)
        if d is None:
            continue
        r = C.eval_synth(t, d)
        rows = r["A"].sum(1)
        print(f"{n:20s} 오차 {d['error'][0]:.1f} → {d['error'][-1]:.2f} | 상관 {r['corr'].min():.2f}–{r['corr'].max():.2f} | "
              f"제 표지 {r['diag']:.2f} | 이웃 {r['neighbour']:.2f} | 위상차 오차 {r['dphi_err']:.2f} rad "
              f"(참 {r['dphi_true']:.3f}) | 행 합 {rows.min():.2f}–{rows.max():.2f} | 참값 대비 이동 ≤ {np.abs(r['shift']).max():.2f} px")
    # 표지 원판의 회절이 서는 자리: 반지름 15 px 원판의 첫 영점 공간주파수 0.61/15 [1/px] → 검출기 화소
    No = 1024
    for Np in (182,):
        f0 = 0.61 / 15
        print(f"표지 원판(반지름 15 px)의 회절 주엽 반지름 ≈ {f0 * Np:.1f} 검출기 화소, "
              f"이웃 파장의 배율 차 3 % → {f0 * Np * 0.033:.2f} px, 일곱 파장 20 % → {f0 * Np * 0.2:.1f} px")

sec("3절 버그")
try:
    import twostep_fix as T
    g0 = [T.adjoint_gap(T._orig_inv, seed=s) for s in range(5)]
    g1 = [T.adjoint_gap(T.fixed_inv, seed=s) for s in range(5)]
    print(f"수반 오차: 설치판 {min(g0):.2g}–{max(g0):.2g}, 고친 판 {min(g1):.2g}–{max(g1):.2g}")
except ImportError:
    print("PtyLab 없음 — 수반 시험 건너뜀")
for n in ("official_nl7_100_gpu", "fixed_nl7_100", "probe_2step_30", "first_fixed_100"):
    d = C.run(n)
    if d is None:
        continue
    O = d["object"][0]
    c = O.shape[-1] // 2
    w = O[c - 300:c + 300, c - 300:c + 300]
    print(f"{n:22s} 오차 {d['error'][0]:.4g} → {d['error'][-1]:.4g} ({len(d['error'])} 반복) | "
          f"시편 |O| 1–99 % {np.percentile(np.abs(w), 1):.4f}–{np.percentile(np.abs(w), 99):.4f}, "
          f"위상 1–99 % {np.percentile(np.angle(w * np.conj(w.mean())), [1, 99]).round(3).tolist()} | 프로브 |P| 최대 {np.abs(d['probe']).max():.1f}")

sec("4·5절 POCT")
for name, lams, n in (("51 파장 n 1.5", P.uniform_k(708.8, 802.8, 51), 1.5),
                      ("49 파장 n 1.38", P.uniform_k(708.8, 851.3, 49), 1.38),
                      ("7 파장 n 1.38", P.BRAIN7, 1.38)):
    zz, p = P.depth_profile(lams, P.field(lams, [(0, 1.0)], n), n, z=np.linspace(-6, 6, 4001))
    print(f"{name}: 식 {P.resolution(lams[0], lams[-1], n):.2f} µm, 반치폭 {P.fwhm(zz, p):.2f} µm, "
          f"헷갈림 없는 깊이 {P.unambiguous_range(lams, n):.1f} µm, 광학 단층 분해능 λ1λN/Δλ {P.resolution(lams[0], lams[-1], 0.5):.1f} µm")
from scipy.signal import find_peaks  # noqa: E402
for layers in ([(0, 1.0), (5, 0.7)], [(0, 1.0), (20, 0.7)]):
    zz, p = P.depth_profile(P.BRAIN7, P.field(P.BRAIN7, layers, 1.38), 1.38, z=np.linspace(-4.6, 4.6, 1841))
    pk, _ = find_peaks(p, height=0.3)
    print(f"7 파장 층 {layers}: ±4.6 µm 안 봉우리 {np.round(zz[pk], 2).tolist()} (높이 {np.round(p[pk], 2).tolist()})")

sec("5절 실측: 파장별 평행 이동과 위상차")
for n in ("fixed_nl7_100", "fixed_nl7_nocom", "synth_s0_fix"):
    d = C.run(n)
    if d is not None:
        s = C.shifts_vs(d["object"])
        print(f"{n:16s} 709 nm 기준 이동 열 {np.round(s[:, 1], 2).tolist()} 행 {np.round(s[:, 0], 2).tolist()}")
d = C.run("fixed_nl7_100")
if d is not None:
    s = C.shifts_vs(d["object"])
    print(f"최대 열 이동 {np.abs(s[:, 1]).max():.2f} px = {np.abs(s[:, 1]).max() * d['dxo'] * 1e6:.1f} µm")
    O = C.register(d["object"])
    c, h = O.shape[-1] // 2, 250
    W = O[:, c - h:c + h, c - h:c + h]
    from generate_figures import deramp  # noqa: E402
    p0, dp = deramp(W[0]), deramp(W[-1] * np.conj(W[0]))
    lamr = d["spectral"].ravel()
    exp = p0 * (lamr[0] / lamr[-1] - 1)
    print(f"709 nm 위상 rms {p0.std():.3f} rad, 분산 없는 시편이면 851−709 위상차 rms {exp.std():.3f}, "
          f"정합 뒤 잰 위상차 rms {dp.std():.3f}, 둘의 상관 {np.corrcoef(exp.ravel(), dp.ravel())[0, 1]:.2f}")
