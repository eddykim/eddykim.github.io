"""17편 3절: 타이코-토모그래피 합성 실험(두 단계 방식).

팬텀: 집적회로 기둥을 본뜬 원기둥(지름 112 화소, 재료 높이 40 화소, 배선층 셋 + 비아). 위아래 공기 12 화소씩.
값은 복셀 하나를 지날 때의 위상 지연(rad). 회전축은 세로(y).
1) 각도마다 먼 장 타이코(프로브 모름, 각도마다 따로)로 복소 투영을 복원한다 — 각도를 한 묶음으로 GPU에서.
2) 각도마다 상수 위상·선형 기울기를 공기 영역으로 없앤다.
3) 시료대 흔들림을 질량 중심으로 맞춘다(세로: 그대로, 가로: 사인 곡선 맞춤).
4) 조각마다 여과 역투영(scikit-image iradon).
결과 $PTY17_RUNS/tomo17.json, 영상 tomo17_images.npz.
"""
import json
import os
import time

import numpy as np
from scipy import ndimage
from skimage.transform import radon, iradon

from core17 import ptycho_far_batch, far_simulate

RUNS = os.environ.get("PTY17_RUNS", "runs17")
os.makedirs(RUNS, exist_ok=True)

NY, NX = 64, 128           # 투영 크기(세로, 가로) = 부피의 높이와 폭
R_CYL = 56
HC, WC = 128, 192          # 타이코 캔버스
OY, OX = 32, 32            # 캔버스에서 투영이 놓이는 자리
MW = 64                    # 프로브 창(검출기 화소)
STEP = 6
PHOTONS = 1e6              # 패턴 하나의 광자 수
N_IT = 150
ALPHA = 1.0               # 앞 시험에서 0.1은 발산, 1.0(ePIE 꼴)이 가장 안정
TILT = 0.02               # 빔 방향 흔들림, rad/화소


# ---------------------------------------------------------------- 팬텀
def phantom(scale=1.0):
    """(y, z, x) 부피. 바탕(산화막) 0.004, 금속 0.02 rad/복셀(scale배)."""
    z, x = np.meshgrid(np.arange(NX) - (NX - 1) / 2, np.arange(NX) - (NX - 1) / 2, indexing="ij")
    cyl = (z**2 + x**2) <= R_CYL**2
    V = np.zeros((NY, NX, NX))
    V[12:52] = 0.004 * cyl
    metal = np.zeros((NY, NX, NX), bool)
    # 층 1(y 14–19): x 방향 배선, 폭 4, 간격 12
    for zc in range(-48, 49, 12):
        metal[14:20, (np.abs(z - zc) < 2) & cyl] = True
    # 층 2(y 26–31): z 방향 배선, 폭 6, 간격 16
    for xc in range(-48, 49, 16):
        metal[26:32, (np.abs(x - xc) < 3) & cyl] = True
    # 층 3(y 38–43): 패드 격자 8×8, 간격 20
    for zc in range(-40, 41, 20):
        for xc in range(-40, 41, 20):
            metal[38:44, (np.abs(z - zc) < 4) & (np.abs(x - xc) < 4) & cyl] = True
    # 비아: 층 사이 기둥(지름 4)
    rng = np.random.default_rng(3)
    for _ in range(14):
        zc, xc = rng.integers(-44, 45, 2)
        y0 = rng.choice([20, 32])
        metal[y0:y0 + 6, ((z - zc) ** 2 + (x - xc) ** 2 <= 4) & cyl] = True
    V[metal] = 0.02
    return V * scale, cyl


def project(V, theta):
    """조각마다 radon. 돌려주는 값 (각도, y, x): 투영 위상."""
    S = np.stack([radon(V[k], theta=theta, circle=True) for k in range(V.shape[0])])  # (y, x, θ)
    return np.transpose(S, (2, 0, 1))


def fbp(proj, theta):
    """(각도, y, x) → (y, z, x) 부피."""
    return np.stack([iradon(proj[:, k, :].T, theta=theta, circle=True, filter_name="ramp")
                     for k in range(proj.shape[1])])


def vol_error_reg(rec, true, cyl):
    """부피 전체의 평행 이동을 맞춘 뒤의 오차. 세로 흔들림의 평균과 회전축의 자리는 어떤 데이터로도
    정해지지 않으므로(부피 전체가 옮겨질 뿐) 비교 전에 맞춘다. 돌려주는 값: (오차, 옮긴 양)."""
    from skimage.registration import phase_cross_correlation
    s = phase_cross_correlation(true, rec, upsample_factor=20, normalization=None)[0]
    r2 = np.real(np.fft.ifftn(ndimage.fourier_shift(np.fft.fftn(rec), s)))
    return vol_error(r2, true, cyl), [float(v) for v in s]


def vol_error(rec, true, cyl):
    m = np.broadcast_to(cyl, true.shape) & (np.arange(NY)[:, None, None] >= 0)
    return float(np.linalg.norm((rec - true)[m]) / np.linalg.norm(true[m]))


# ---------------------------------------------------------------- 각도별 타이코(묶음)
def probe_true():
    y, x = np.indices((MW, MW)) - (MW - 1) / 2
    ap = (np.hypot(y, x) <= 10).astype(complex)
    f = np.fft.fftfreq(MW)
    fy, fx = np.meshgrid(f, f, indexing="ij")
    # 초점에서 조금 벗어난 조명: 2차 위상(무차원)
    P = np.fft.ifft2(np.fft.fft2(ap) * np.exp(-1j * np.pi * 40 * (fx**2 + fy**2)))
    return P


def positions(seed):
    rng = np.random.default_rng(seed)
    ys = np.arange(0, HC - MW + 1, STEP)
    xs = np.arange(0, WC - MW + 1, STEP)
    pos = [(int(np.clip(y + rng.integers(-1, 2), 0, HC - MW)), int(np.clip(x + rng.integers(-1, 2), 0, WC - MW)))
           for y in ys for x in xs]
    return pos


def fourier_shift(a, dy, dx):
    fy = np.fft.fftfreq(a.shape[-2])[:, None]
    fx = np.fft.fftfreq(a.shape[-1])[None, :]
    return np.fft.ifft2(np.fft.fft2(a) * np.exp(-2j * np.pi * (fy * dy + fx * dx)))


def canvases(proj_phase, shifts):
    """투영 위상(진폭 1로 둔 위상 물체)을 캔버스에 놓고 시료대 흔들림만큼 옮긴다."""
    A = proj_phase.shape[0]
    C = np.zeros((A, HC, WC))
    C[:, OY:OY + NY, OX:OX + NX] = proj_phase
    out = np.empty((A, HC, WC), complex)
    for a in range(A):
        out[a] = np.exp(1j * C[a])
        if shifts is not None:
            out[a] = fourier_shift(out[a], *shifts[a])
    return out


def ptycho_res_one(I, pos, O, P):
    A = np.sqrt(I)
    num = sum(np.sum((np.abs(np.fft.fft2(P * O[y:y + MW, x:x + MW])) - A[j]) ** 2) for j, (y, x) in enumerate(pos))
    return float(np.sqrt(num / I.sum()))


# ---------------------------------------------------------------- 보정
def illuminated(pos, P):
    c = np.zeros((HC, WC))
    w = np.abs(P) ** 2 > 0.05 * np.abs(P).max() ** 2
    for (y, x) in pos:
        c[y:y + MW, x:x + MW] += w
    return c > 0


def air_mask(pos, P, margin=6):
    m = illuminated(pos, P)
    yy, xx = np.indices((HC, WC))
    cx = OX + (NX - 1) / 2
    inside = (yy >= OY + 12 - margin) & (yy < OY + 52 + margin) & (np.abs(xx - cx) <= R_CYL + margin)
    return m & ~inside


def remove_offset_ramp(O, air):
    """공기에서 위상 = 0이 되게 상수와 선형 기울기를 뺀다. 돌려주는 값: 고친 O, (상수, 기울기y, 기울기x)."""
    yy, xx = np.indices(O.shape)
    # 먼저 공기 평균 위상으로 감김을 피한 뒤 남은 기울기를 최소자승으로
    c0 = np.angle(np.sum(O[air]))
    O = O * np.exp(-1j * c0)
    ph = np.angle(O[air])
    Am = np.stack([np.ones(air.sum()), yy[air] - HC / 2, xx[air] - WC / 2], 1)
    c, *_ = np.linalg.lstsq(Am, ph, rcond=None)
    O = O * np.exp(-1j * (c[0] + c[1] * (yy - HC / 2) + c[2] * (xx - WC / 2)))
    return O, (float(c0 + c[0]), float(c[1]), float(c[2]))


def crop_proj(O):
    return np.angle(O[OY:OY + NY, OX:OX + NX])


def align_com(proj, theta):
    """세로: 각 투영의 세로 질량 중심을 평균에 맞춘다. 가로: 질량 중심 x(θ)를
    a cosθ + b sinθ + c에 맞추고 남는 만큼 옮긴다(회전축은 가운데로)."""
    A = proj.shape[0]
    p = np.clip(proj, 0, None)
    yy = np.arange(NY)[:, None]
    xx = np.arange(NX)[None, :] - (NX - 1) / 2
    m = p.sum(axis=(1, 2))
    cy = (p * yy).sum(axis=(1, 2)) / m
    cx = (p * xx).sum(axis=(1, 2)) / m
    t = np.deg2rad(theta)
    Am = np.stack([np.cos(t), np.sin(t), np.ones(A)], 1)
    coef, *_ = np.linalg.lstsq(Am, cx, rcond=None)
    fit = Am[:, :2] @ coef[:2]
    dy = cy - cy.mean()
    dx = cx - fit
    out = np.stack([np.real(fourier_shift(proj[a], -dy[a], -dx[a])) for a in range(A)])
    return out, dy, dx


# ---------------------------------------------------------------- 실험
def main():
    out = {}
    V, cyl = phantom()
    cyl3 = np.broadcast_to(cyl, V.shape)
    out["setup"] = dict(NY=NY, NX=NX, R_CYL=R_CYL, step=STEP, photons=PHOTONS, n_it=N_IT,
                        max_proj_phase=None, crowther=float(np.pi * 2 * R_CYL / 2))
    # T0: 각도 수(참 투영)
    T0 = []
    for na in [23, 45, 90, 180, 360]:
        th = np.linspace(0, 180, na, endpoint=False)
        rec = fbp(project(V, th), th)
        T0.append(dict(n_angles=na, err=vol_error(rec, V, cyl)))
        print("T0", na, "%.4f" % T0[-1]["err"], flush=True)
    out["T0"] = T0

    # T1: 각도마다 타이코 → 보정 단계별
    na = 180
    th = np.linspace(0, 180, na, endpoint=False)
    proj = project(V, th)
    out["setup"]["max_proj_phase"] = float(proj.max())
    rng = np.random.default_rng(11)
    shifts = rng.normal(0, 1.5, (na, 2))
    P = probe_true()
    pos = positions(0)
    t = time.time()
    objs = canvases(proj, shifts)
    # 빔 방향 흔들림: 각도마다 프로브에 작은 위상 기울기(rad/화소)
    yy, xx = np.indices((MW, MW)) - (MW - 1) / 2
    tilt = rng.normal(0, TILT, (na, 2))
    P_ang = P[None] * np.exp(1j * (tilt[:, 0, None, None] * yy + tilt[:, 1, None, None] * xx))
    I, scale = far_simulate(objs, P_ang, pos, PHOTONS, 0)
    # 프로브 보정: 0° 하나를 평평한 원판에서 오래 푼다
    P0 = (np.hypot(yy, xx) <= 12).astype(complex)
    P0 *= np.sqrt(I[0].sum(axis=(1, 2)).mean() / MW**2 / np.sum(np.abs(P0) ** 2))
    _, Pc, res_cal = ptycho_far_batch(I[:1], pos, P0, (HC, WC), 400, 0, alpha=ALPHA, amp_max=1.0)
    Pc = Pc[0]
    # 모든 각도: 보정 프로브에서 출발. 위상 상수는 각도마다 임의(전역 위상은 데이터가 정하지 않는다)
    c0 = rng.uniform(0, 2 * np.pi, na)
    O, Pr, res = ptycho_far_batch(I, pos, Pc[None] * np.exp(1j * c0)[:, None, None], (HC, WC),
                                  N_IT, 0, alpha=ALPHA, amp_max=1.0)
    print("ptycho batch %.0fs res_cal %.4f res %.4f" % (time.time() - t, res_cal, res), flush=True)
    res_ang = np.array([ptycho_res_one(I[a], pos, O[a], Pr[a]) for a in range(na)])
    air = air_mask(pos, P)
    raw = np.stack([crop_proj(O[a]) for a in range(na)])
    fixed, prm = [], []
    for a in range(na):
        Oa, c = remove_offset_ramp(O[a], air)
        fixed.append(crop_proj(Oa))
        prm.append(c)
    fixed = np.stack(fixed)
    prm = np.array(prm)
    aligned, dy, dx = align_com(fixed, th)
    true_shift_err = dict(dy_rms=float(np.std(dy - (shifts[:, 0] - shifts[:, 0].mean()))),
                          dx_rms=float(np.std(dx - (shifts[:, 1] - shifts[:, 1].mean()))))
    # 투영마다 오차(정렬한 투영 대 참 투영)
    perr = np.linalg.norm((aligned - proj).reshape(na, -1), axis=1) / np.linalg.norm(proj.reshape(na, -1), axis=1)
    # 타이코만의 오차: 보정한 투영 대 흔들림만큼 옮긴 참 투영(정렬 오차를 빼고 본다)
    proj_sh = np.stack([np.real(fourier_shift(proj[a], *shifts[a])) for a in range(na)])
    pty_err = np.linalg.norm((fixed - proj_sh).reshape(na, -1), axis=1) / np.linalg.norm(proj_sh.reshape(na, -1), axis=1)
    rec_ideal = fbp(proj, th)
    rec_raw = fbp(raw, th)
    rec_fixed = fbp(fixed, th)
    rec_aligned = fbp(aligned, th)
    # 타이코 없이 흔들림만(참 투영을 옮긴 것)과 그것을 같은 방법으로 맞춘 것: 정렬의 몫만 따로
    proj_shift = np.stack([np.real(fourier_shift(proj[a], *shifts[a])) for a in range(na)])
    rec_shift = fbp(proj_shift, th)
    rec_shift_al = fbp(align_com(proj_shift, th)[0], th)
    T1 = dict(res_cal=res_cal, res=res, res_ang_max=float(res_ang.max()), res_ang_med=float(np.median(res_ang)),
              proj_err_med=float(np.median(perr)), proj_err_max=float(perr.max()), n_fail=int(np.sum(perr > 0.1)),
              tilt_rms=float(np.sqrt(np.mean(np.sum(tilt**2, 1)))),
              offset_std=float(np.std(np.angle(np.exp(1j * prm[:, 0])))), ramp_rms=float(np.sqrt(np.mean(prm[:, 1] ** 2 + prm[:, 2] ** 2))),
              ramp_vs_tilt_corr=float(np.corrcoef(prm[:, 2], tilt[:, 1])[0, 1]),
              shift_rms_true=float(np.sqrt(np.mean(np.sum(shifts**2, 1)))), align_resid=true_shift_err,
              err_ideal=vol_error(rec_ideal, V, cyl), err_raw=vol_error(rec_raw, V, cyl),
              err_fixed=vol_error(rec_fixed, V, cyl), err_aligned=vol_error(rec_aligned, V, cyl),
              err_shift_only=vol_error(rec_shift, V, cyl), err_shift_aligned=vol_error(rec_shift_al, V, cyl))
    rec_raw_al = fbp(align_com(raw, th)[0], th)
    for k, r in [("ideal", rec_ideal), ("raw", rec_raw), ("fixed", rec_fixed), ("aligned", rec_aligned),
                 ("raw_aligned", rec_raw_al), ("shift_only", rec_shift), ("shift_aligned", rec_shift_al)]:
        T1["reg_" + k], T1["regshift_" + k] = vol_error_reg(r, V, cyl)
    T1["pty_err_med"] = float(np.median(pty_err))
    T1["pty_err_max"] = float(pty_err.max())
    T1["max_edge_gradient"] = float(np.abs(np.diff(proj, axis=2)).max())
    T1["fail_angles"] = [float(v) for v in th[perr > 0.1]]
    T1["perr_vs_tilt_corr"] = float(np.corrcoef(perr, np.hypot(tilt[:, 0], tilt[:, 1]))[0, 1])
    T1["perr_vs_offset"] = [float(v) for v in np.angle(np.exp(1j * prm[perr > 0.1, 0]))]
    print("T1", json.dumps(T1), flush=True)
    out["T1"] = T1

    # T2: 두꺼운 시편(위상 ×4) — 감긴 위상을 그대로 역투영하면
    V4 = V * 4
    proj4 = project(V4, th)
    wrapped = np.angle(np.exp(1j * proj4))
    rec4 = fbp(wrapped, th)
    T2 = dict(scale=4, max_proj_phase=float(proj4.max()), frac_wrapped=float(np.mean(np.abs(proj4) > np.pi)),
              err_wrapped=vol_error(rec4, V4, cyl), err_unwrapped_ideal=vol_error(fbp(proj4, th), V4, cyl),
              reg_wrapped=vol_error_reg(rec4, V4, cyl)[0])
    print("T2", json.dumps(T2), flush=True)
    out["T2"] = T2

    with open(os.path.join(RUNS, "tomo17.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1)
    np.savez_compressed(os.path.join(RUNS, "tomo17_images.npz"), V=V, theta=th, proj=proj,
                        raw=raw, fixed=fixed, aligned=aligned, prm=prm, shifts=shifts,
                        rec_ideal=rec_ideal, rec_raw=rec_raw, rec_fixed=rec_fixed,
                        rec_aligned=rec_aligned, rec_shift=rec_shift, perr=perr, res_ang=res_ang, tilt=tilt, wrapped=wrapped, rec4=rec4,
                        V4=V4, P=Pr[0], O0=O[0])


if __name__ == "__main__":
    main()
