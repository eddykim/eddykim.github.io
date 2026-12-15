"""rcwa_conical.py 를 RCWA 밖의 경로와 대조한다. 실행: python verify_rcwa.py

1. 균일막 극한   : 선과 빈자리를 같은 재료로 채우면 박막 한 층이다. Airy 식(TMM)과 비교.
2. 에너지 보존   : 손실 없는 재료에서 모든 차수의 반사 + 투과 = 1.
3. 유효매질 극한 : 주기가 파장보다 훨씬 짧으면 선격자는 일축 막처럼 군다.
                   전기장이 선을 따라가면 eps_par = f e1 + (1-f) e2,
                   선에 수직이면 eps_perp = 1 / (f/e1 + (1-f)/e2).
                   phi = 0 의 s, phi = 90 의 p 는 eps_par 막, phi = 90 의 s 는 eps_perp 막과 같아야 한다.
                   (phi = 90 의 s 는 Ex 만 가지므로 역규칙이 맞는지를 따로 본다.)
4. 대칭          : 실제 실리콘 격자에서 phi = 0, 90 이면 교차 편광(r_ps, r_sp)이 0.
5. 수렴          : 푸리에 차수 M 을 늘려도 뮬러 원소가 거의 바뀌지 않는다.
6. 상반성        : 좌우 대칭인 선격자의 0차 반사에서 |r_ps| = |r_sp|.
"""

import numpy as np

from rcwa_conical import eps_si, grating_layers, mueller, solve

FAIL = []


def check(name, ok, detail):
    print(f"[{'OK ' if ok else 'FAIL'}] {name}: {detail}")
    if not ok:
        FAIL.append(name)


def airy(wl, theta_deg, N0, N1, N2, d):
    """물리 규약(N = n + i k, exp(-i w t))의 단층막 rp, rs."""
    s0 = N0 * np.sin(np.deg2rad(theta_deg))
    c = [np.sqrt(N ** 2 - s0 ** 2 + 0j) for N in (N0, N1, N2)]  # N cos(theta)
    def rp(i, j):
        Ni, Nj = (N0, N1, N2)[i], (N0, N1, N2)[j]
        return (Nj ** 2 * c[i] - Ni ** 2 * c[j]) / (Nj ** 2 * c[i] + Ni ** 2 * c[j])
    def rs(i, j):
        return (c[i] - c[j]) / (c[i] + c[j])
    ph = np.exp(2j * 2 * np.pi * d * c[1] / wl)
    return ((rp(0, 1) + rp(1, 2) * ph) / (1 + rp(0, 1) * rp(1, 2) * ph),
            (rs(0, 1) + rs(1, 2) * ph) / (1 + rs(0, 1) * rs(1, 2) * ph))


# 1 ---------------------------------------------------------------------------
wl, th = 633.0, 65.0
N1, d = 1.46, 100.0
e2 = eps_si(wl)
N2 = np.conj(np.sqrt(e2))  # 물리 규약
rp_t, rs_t = airy(wl, th, 1.0, N1, N2, d)
worst = 0.0
for ph in (0.0, 30.0, 77.0):
    J = np.conj(solve(wl, th, ph, 200.0, [(d, N1 ** 2, N1 ** 2, 0.5)], e2, M=5))
    err = max(abs(J[0, 0] - rp_t), abs(J[1, 1] - rs_t), abs(J[0, 1]), abs(J[1, 0]))
    worst = max(worst, err)
check("균일막 극한(SiO2 100 nm / Si, 633 nm, 65°, phi 0·30·77°)", worst < 1e-10,
      f"최대 차이 {worst:.1e}, Airy rp = {rp_t:.5f}, rs = {rs_t:.5f}")

# 2 ---------------------------------------------------------------------------
worst = 0.0
for ph in (0.0, 40.0, 90.0):
    J, R, T = solve(500.0, 30.0, ph, 600.0, [(250.0, 4.0, 1.0, 0.4)], 2.25, M=20,
                    return_power=True)
    worst = max(worst, np.max(np.abs(R + T - 1.0)))
check("에너지 보존(손실 없는 격자, 주기 600 nm, 여러 차수 전파)", worst < 1e-8,
      f"|R+T-1| 최대 {worst:.1e}")

# 3 ---------------------------------------------------------------------------
# 전기장이 선의 벽이나 격자 윗면에 수직인 성분(Ex, Ez)을 가지면 윗면·아랫면 근처에
# 주기 크기의 근접장이 생겨, 유효매질 오차가 주기에 1차로 비례한다(두께에는 거의 무관).
# Ey 만 가진 phi=0 의 s 는 그런 경계층이 없어 2차로 줄어든다. 그래서 크기와 함께
# 주기를 반으로 줄였을 때 오차가 몇 분의 일이 되는지(1차면 2, 2차면 4)를 본다.
f, e_l, e_s = 0.4, 4.0, 1.0
e_par = f * e_l + (1 - f) * e_s
e_perp = 1.0 / (f / e_l + (1 - f) / e_s)
wl, h, esub = 4000.0, 200.0, 2.25


def rp_uniaxial(exx, ezz):
    """광축이 x 인 일축 막(phi=0 의 p): 계면 어드미턴스에 exx, 위상에 kz = sqrt(exx(1 - s^2/ezz))."""
    s0, kz0 = np.sin(np.deg2rad(th)), np.cos(np.deg2rad(th))
    kz1 = np.sqrt(exx * (1 - s0 ** 2 / ezz) + 0j)
    kz2 = np.sqrt(esub - s0 ** 2 + 0j)
    r01 = (exx * kz0 - kz1) / (exx * kz0 + kz1)
    r12 = (esub * kz1 - exx * kz2) / (esub * kz1 + exx * kz2)
    ph = np.exp(2j * 2 * np.pi * h * kz1 / wl)
    return (r01 + r12 * ph) / (1 + r01 * r12 * ph)


rp_par, rs_par = airy(wl, th, 1.0, np.sqrt(e_par), 1.5, h)
rp_perp, rs_perp = airy(wl, th, 1.0, np.sqrt(e_perp), 1.5, h)
cases = [  # 이름, phi, (행, 열), 기준값, 기대 차수
    ("phi=0 s ↔ eps_par 막", 0.0, (1, 1), rs_par, 2),
    ("phi=0 p ↔ 일축 막(exx=eps_perp, ezz=eps_par)", 0.0, (0, 0), rp_uniaxial(e_perp, e_par), 1),
    ("phi=90 p ↔ eps_par 막", 90.0, (0, 0), rp_par, 1),
    ("phi=90 s ↔ eps_perp 막(역규칙)", 90.0, (1, 1), rs_perp, 1),
]
for name, ph, ij, ref, order in cases:
    errs = []
    for pitch in (20.0, 10.0):
        J = np.conj(solve(wl, th, ph, pitch, [(h, e_l, e_s, f)], esub, M=30))
        errs.append(abs(J[ij] - ref))
    ratio = errs[0] / errs[1]
    ok = errs[0] < 2e-3 and abs(np.log2(ratio) - order) < 0.15
    check(f"유효매질 극한 {name}", ok,
          f"주기 20 nm 차이 {errs[0]:.1e}, 주기를 반으로 줄이면 1/{ratio:.2f} (기대 {order}차 → 1/{2**order})")
J90_laurent = np.conj(solve(wl, th, 90.0, 20.0, [(h, e_l, e_s, f)], esub, M=30, inverse_rule=False))
print(f"       참고: 역규칙을 끄면 phi=90 s 의 차이가 {abs(J90_laurent[1, 1] - rs_perp):.1e} 로 커진다")

# 4 ---------------------------------------------------------------------------
wl = 500.0
e = eps_si(wl)
lay = grating_layers(30.0, 60.0, 100.0, e)
off = {}
for ph in (0.0, 45.0, 90.0):
    J = solve(wl, 65.0, ph, 100.0, lay, e)
    off[ph] = max(abs(J[0, 1]), abs(J[1, 0])) / abs(J[1, 1])
check("대칭: phi=0, 90 에서 교차 편광 0", off[0.0] < 1e-10 and off[90.0] < 1e-10 and off[45.0] > 1e-3,
      f"|r_ps|/|r_ss| = {off[0.0]:.1e} (0°), {off[45.0]:.2e} (45°), {off[90.0]:.1e} (90°)")

# 5 ---------------------------------------------------------------------------
Ms = {}
for MM in (10, 15, 25, 40):
    Ms[MM] = mueller(np.conj(solve(wl, 65.0, 45.0, 100.0, lay, e, M=MM)))
d15 = np.max(np.abs(Ms[15] - Ms[40]))
d25 = np.max(np.abs(Ms[25] - Ms[40]))
check("수렴: M=15 와 M=40 의 뮬러 원소 차이", d15 < 2e-3,
      f"M=10 {np.max(np.abs(Ms[10]-Ms[40])):.1e}, M=15 {d15:.1e}, M=25 {d25:.1e}")

# 6 ---------------------------------------------------------------------------
worst = 0.0
for ph in (20.0, 45.0, 70.0):
    J = solve(wl, 65.0, ph, 100.0, lay, e)
    worst = max(worst, abs(abs(J[0, 1]) - abs(J[1, 0])) / abs(J[0, 1]))
check("상반성: |r_ps| = |r_sp| (대칭 선격자, phi 20·45·70°)", worst < 1e-9, f"상대 차이 최대 {worst:.1e}")

print()
print("모두 통과" if not FAIL else f"실패 {len(FAIL)}건: {FAIL}")
raise SystemExit(1 if FAIL else 0)
