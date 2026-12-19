"""17편 4절: 브래그 투영 타이코그래피 합성 실험(운동학 근사, 이차원).

결정 섬(모양 s)에 변위 u(r)를 준다: 팽창 중심 하나(매끈한 변형) + 칼날 전위 하나(버거스 벡터 b ∥ x).
반사 G의 출사파는 s·exp(i G·u). 반사 둘(G ∥ x, G ∥ y)을 따로 타이코로 복원(프로브 모름)한다.
변형률은 위상을 펼치지 않고 복소장의 기울기로 구한다: ∂φ = Im(conj(O)∂O)/|O|².
결과 $PTY17_RUNS/bragg17.json, 영상 bragg17_images.npz.
"""
import json
import os

import numpy as np

from core17 import ptycho_far_batch, far_simulate

RUNS = os.environ.get("PTY17_RUNS", "runs17")
os.makedirs(RUNS, exist_ok=True)

H, W = 160, 224            # 캔버스
CY, CX = 80, 112           # 섬 가운데
HY, HX = 48, 84            # 섬 반폭(세로, 가로)
D_PX = 0.03                # 격자면 간격 / 화소 (예: 화소 10 nm, d = 0.3 nm)
NU = 0.3                   # 푸아송 비
CORE = (80, 140)           # 전위 심부 (y, x) — 화소 사이에 두지 않으려 0.5 어긋남은 아래에서
INCL = (80, 80)            # 팽창 중심
MW, STEP = 64, 6
PHOTONS = 1e6
N_IT = 200
N_IT_UNKNOWN = 600
SEEDS = (0, 1, 2)


def shape_fn():
    yy, xx = np.indices((H, W))
    sy = 0.5 * (1 - np.tanh((np.abs(yy - CY) - HY) / 1.5))
    sx = 0.5 * (1 - np.tanh((np.abs(xx - CX) - HX) / 1.5))
    return sy * sx


def displacement():
    """(u_x, u_y) 화소 단위."""
    yy, xx = np.indices((H, W)).astype(float)
    # 팽창 중심: u_r = A r / (r² + a²)
    A, a = 0.15, 12.0     # 최대 변위 A/2a = 0.006 화소(위상 약 1.3 rad), 최대 변형률 약 1e-3
    dy, dx = yy - INCL[0], xx - INCL[1]
    r2 = dx**2 + dy**2
    ux = A * dx / (r2 + a**2)
    uy = A * dy / (r2 + a**2)
    # 칼날 전위(등방 탄성), b = d ∥ x. 심부는 화소 중심에서 반 화소 비켜 둔다
    b = D_PX
    x = xx - (CORE[1] + 0.5)
    y = yy - (CORE[0] + 0.5)
    r2 = x**2 + y**2
    th = np.arctan2(y, x)
    ux += b / (2 * np.pi) * (th + x * y / (2 * (1 - NU) * r2))
    uy += -b / (2 * np.pi) * ((1 - 2 * NU) / (4 * (1 - NU)) * np.log(r2) + (x**2 - y**2) / (4 * (1 - NU) * r2))
    return ux, uy


def phase_grad(O):
    """감긴 위상을 펼치지 않고 기울기: (∂φ/∂y, ∂φ/∂x), 가운데 차분."""
    gy = np.angle(np.roll(O, -1, 0) * np.conj(np.roll(O, 1, 0))) / 2
    gx = np.angle(np.roll(O, -1, 1) * np.conj(np.roll(O, 1, 1))) / 2
    return gy, gx


def winding(O, center, rad):
    """center 둘레 반지름 rad 정사각 고리를 따라 위상 차를 더한 값 / 2π."""
    cy, cx = center
    ys = list(range(cy - rad, cy + rad)) + [cy + rad] * (2 * rad) + list(range(cy + rad, cy - rad, -1)) + [cy - rad] * (2 * rad)
    xs = [cx - rad] * (2 * rad) + list(range(cx - rad, cx + rad)) + [cx + rad] * (2 * rad) + list(range(cx + rad, cx - rad, -1))
    v = O[ys, xs]
    d = np.angle(np.roll(v, -1) * np.conj(v))
    return float(np.sum(d) / (2 * np.pi))


def strains(O1, O2):
    """O1: G ∥ x, O2: G ∥ y. ε_xx, ε_yy, ε_xy (u = d φ / 2π)."""
    k = D_PX / (2 * np.pi)
    g1y, g1x = phase_grad(O1)
    g2y, g2x = phase_grad(O2)
    return k * g1x, k * g2y, 0.5 * k * (g1y + g2x)


def remove_ramp_ref(O, ref):
    """기준 영역에서 위상 평균 0, 기울기 0이 되게. 공기가 없으니 '이 영역은 변형이 없다'는 가정이다."""
    yy, xx = np.indices(O.shape)
    O = O * np.exp(-1j * np.angle(np.sum(O[ref])))
    ph = np.angle(O[ref])
    Am = np.stack([np.ones(ref.sum()), yy[ref], xx[ref]], 1)
    c, *_ = np.linalg.lstsq(Am, ph, rcond=None)
    return O * np.exp(-1j * (c[0] + c[1] * yy + c[2] * xx)), c


def oracle(O, T, m):
    """참값과의 상수·기울기 차를 다 뺀다(모호성이 없을 때 남는 오차를 보려는 기준)."""
    yy, xx = np.indices(O.shape)
    r = O * np.conj(T)
    c0 = np.angle(np.sum(r[m]))
    ph = np.angle(r * np.exp(-1j * c0))
    A = np.stack([np.ones(m.sum()), yy[m], xx[m]], 1)
    c, *_ = np.linalg.lstsq(A, ph[m], rcond=None)
    return O * np.exp(-1j * (c0 + c[0] + c[1] * yy + c[2] * xx))


def ramp_vs_true(O, T, m):
    """두 반사 가운데 큰 쪽의 남은 위상 기울기 크기(rad/화소)."""
    yy, xx = np.indices(T.shape[1:])
    g = []
    for k in range(2):
        r = O[k] * np.conj(T[k])
        ph = np.angle(r * np.exp(-1j * np.angle(np.sum(r[m]))))
        A = np.stack([np.ones(m.sum()), yy[m], xx[m]], 1)
        c, *_ = np.linalg.lstsq(A, ph[m], rcond=None)
        g.append(np.hypot(c[1], c[2]))
    return max(g)


def probe():
    y, x = np.indices((MW, MW)) - (MW - 1) / 2
    ap = (np.hypot(y, x) <= 10).astype(complex)
    f = np.fft.fftfreq(MW)
    fy, fx = np.meshgrid(f, f, indexing="ij")
    return np.fft.ifft2(np.fft.fft2(ap) * np.exp(-1j * np.pi * 40 * (fx**2 + fy**2)))


def positions(seed):
    rng = np.random.default_rng(seed)
    ys = np.arange(0, H - MW + 1, STEP)
    xs = np.arange(0, W - MW + 1, STEP)
    return [(int(np.clip(y + rng.integers(-1, 2), 0, H - MW)), int(np.clip(x + rng.integers(-1, 2), 0, W - MW)))
            for y in ys for x in xs]


def main():
    s = shape_fn()
    ux, uy = displacement()
    G = 2 * np.pi / D_PX
    true = np.stack([s * np.exp(1j * G * ux), s * np.exp(1j * G * uy)])
    exx_t, eyy_t, exy_t = strains(true[0], true[1])
    yy, xx = np.indices((H, W))
    inner = (np.abs(yy - CY) < HY - 6) & (np.abs(xx - CX) < HX - 6)
    core = np.hypot(yy - CORE[0] - 0.5, xx - CORE[1] - 0.5) < 4
    evalm = inner & ~core
    # 기준 영역: 섬 왼쪽 위 모서리 안쪽(두 변형원에서 먼 곳)
    ref = (np.abs(yy - (CY - HY + 14)) < 8) & (np.abs(xx - (CX - HX + 14)) < 8)
    out = dict(setup=dict(H=H, W=W, d_px=D_PX, nu=NU, photons=PHOTONS, n_it=N_IT, step=STEP),
               true=dict(winding_G1=winding(true[0], CORE, 10), winding_G2=winding(true[1], CORE, 10),
                         max_phase_incl=float(np.max(np.abs(G * (ux - ux.mean())[inner & (xx < CX)]))),
                         exx_rms=float(np.std(exx_t[evalm])), eyy_rms=float(np.std(eyy_t[evalm])),
                         exy_rms=float(np.std(exy_t[evalm])),
                         ref_strain_true=float(np.max(np.abs(np.stack([exx_t, eyy_t, exy_t])[:, ref])))))
    P = probe()
    runs = []
    keep = None
    for sd in SEEDS:
        pos = positions(sd)
        I, scale = far_simulate(true, P, pos, PHOTONS, sd)
        y, x = np.indices((MW, MW)) - (MW - 1) / 2
        P0 = (np.hypot(y, x) <= 12).astype(complex)
        # 출발 세기: 결정 위에 놓인 패턴의 총광자(가장 밝은 패턴)에서
        P0 *= np.sqrt(I.sum(axis=(2, 3)).max() / MW**2 / np.sum(np.abs(P0) ** 2))
        cases = [("known", P * np.sqrt(scale), 10**9, N_IT), ("unknown", P0, 5, N_IT_UNKNOWN)]
        for name, Pst, pf, nit in cases:
            O, Pr, res = ptycho_far_batch(I, pos, Pst, (H, W), nit, sd, alpha=1.0, amp_max=1.0, probe_from=pf)
            O1, c1 = remove_ramp_ref(O[0], ref)
            O2, c2 = remove_ramp_ref(O[1], ref)
            Q1, Q2 = oracle(O[0], true[0], evalm), oracle(O[1], true[1], evalm)
            e_ref = strains(O1, O2)
            e_or = strains(Q1, Q2)
            r = dict(seed=sd, case=name, res=res,
                     winding_G1=winding(O[0], CORE, 10), winding_G2=winding(O[1], CORE, 10),
                     # 참값과 견준 남은 기울기(rad/화소) → 균일 변형으로 옮기면 d/2π 배
                     ramp_strain=float(D_PX / (2 * np.pi) * ramp_vs_true(O, true, evalm)),
                     err_ref=[float(np.sqrt(np.mean((a_ - b_)[evalm] ** 2))) for a_, b_ in zip(e_ref, (exx_t, eyy_t, exy_t))],
                     err_oracle=[float(np.sqrt(np.mean((a_ - b_)[evalm] ** 2))) for a_, b_ in zip(e_or, (exx_t, eyy_t, exy_t))])
            runs.append(r)
            print("B", json.dumps(r), flush=True)
            if sd == 0:
                keep = keep or {}
                keep.update({f"{name}_O1": O1, f"{name}_O2": O2, f"{name}_exx": e_ref[0],
                             f"{name}_eyy": e_ref[1], f"{name}_exy": e_ref[2], f"{name}_P": Pr[0]})
    out["runs"] = runs
    with open(os.path.join(RUNS, "bragg17.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1)
    np.savez_compressed(os.path.join(RUNS, "bragg17_images.npz"), s=s, ux=ux, uy=uy, true=true,
                        exx_t=exx_t, eyy_t=eyy_t, exy_t=exy_t, evalm=evalm, ref=ref, **keep)
    print("true", json.dumps(out["true"]))


if __name__ == "__main__":
    main()
