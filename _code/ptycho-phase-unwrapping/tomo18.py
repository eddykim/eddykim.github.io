"""18편 2절: 두꺼운 시편(17편 팬텀의 위상 ×4)을 각도마다 실제로 타이코 복원하고 펼친다.

1) 17편 tomo17의 T1과 같은 난수 순서(흔들림, 빔 기울기, 위치, 노이즈)로 각도 180개를 먼 장 타이코로 복원(CuPy 묶음).
2) 각도마다 공기로 상수·기울기를 복소 상태에서 뺀다(17편 remove_offset_ramp, 펼치기 전에 할 수 있다).
3) 펼치기: 접힌 채 / 행별 1차원 / 2차원 신뢰도 / 최소자승 / 행별 + 재투영 되풀이 / 참값으로 정한 2π(이 데이터의 한계).
4) 질량 중심 정렬(17편 align_com) → 여과 역투영 → 부피 오차(부피 전체 평행 이동 맞춤, 17편 vol_error_reg).
결과 $PTY18_RUNS/tomo18.json, 영상 tomo18_images.npz.
돌리는 법(winpc): set PTY18_RUNS=E:/repo_ptycho/runs18 & E:/repo_ptycho/.venv/Scripts/python tomo18.py
"""
import json
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "ptycho-near-field-tomography-bragg"))
os.environ.setdefault("PTY17_RUNS", os.environ.get("PTY18_RUNS", "runs18"))

import tomo17 as T                                   # noqa: E402
from core17 import ptycho_far_batch, far_simulate, align_error   # noqa: E402
from unwrap18 import wrap, residues, unwrap_rows, reliability, ls_dct  # noqa: E402

RUNS = os.environ.get("PTY18_RUNS", "runs18")
os.makedirs(RUNS, exist_ok=True)
SCALE = 4
N_REPROJ = 6


def canvases_phase(proj, shifts):
    """시료대 흔들림을 위상에서 옮긴 뒤 지수를 취한다: exp(i φ(x − s)).
    17편 T.canvases는 복소장 exp(iφ)를 푸리에로 옮긴다. 얇은 시편(×1)에서는 둘이 같지만(복소 오차 0.004),
    이웃 차가 π를 넘는 ×4 시편에서는 옮긴 복소장에 진폭 골짜기(최소 0.004)와 가짜 잔여점 844개가 생겨
    참 투영과 다른 물체가 된다(12-22 확인, 1차 실행의 타이코 오차 0.34 가운데 0.11이 이것)."""
    A = proj.shape[0]
    C = np.zeros((A, T.HC, T.WC))
    for a in range(A):       # 투영 틀에서 옮겨 놓는다: 비교 기준 proj_sh와 화소까지 같다
        C[a, T.OY:T.OY + T.NY, T.OX:T.OX + T.NX] = np.real(T.fourier_shift(proj[a], *shifts[a]))
    return np.exp(1j * C)


def remove_offset_ramp(O, air, pad=4):
    """공기에서 위상 = 0이 되게 상수와 선형 기울기를 뺀다. 기울기는 먼저 공기 영역의 FFT 봉우리로 잡고
    남은 것만 최소자승으로 다듬는다. 17편 함수는 감긴 공기 위상에 바로 최소자승을 맞추므로 보정 각도와의
    빔 기울기 차가 캔버스 반폭에서 π를 넘으면 틀린다(×4 진단 14각도 가운데 5개, 12-22).
    돌려주는 값: 고친 O, (상수, 기울기y, 기울기x) rad, rad/화소."""
    H, W = O.shape
    F = np.abs(np.fft.fft2(O * air, s=(H * pad, W * pad)))
    iy, ix = np.unravel_index(np.argmax(F), F.shape)
    ky = 2 * np.pi * np.fft.fftfreq(H * pad)[iy]
    kx = 2 * np.pi * np.fft.fftfreq(W * pad)[ix]
    yy, xx = np.indices(O.shape)
    O = O * np.exp(-1j * (ky * (yy - H / 2) + kx * (xx - W / 2)))
    O, (c, gy, gx) = T.remove_offset_ramp(O, air)
    return O, (c, gy + ky, gx + kx)


def shift_back(R, dy, dx):
    """정렬한 틀의 투영을 원래(흔들린) 틀로 되돌린다."""
    return np.stack([np.real(T.fourier_shift(R[a], dy[a], dx[a])) for a in range(R.shape[0])])


def pipeline(U, th, V, cyl, dydx=None):
    """펼친 투영 → 정렬 → 역투영 → (평행 이동 맞춘 오차, 정렬량, 부피)."""
    if dydx is None:
        al, dy, dx = T.align_com(U, th)
    else:
        dy, dx = dydx
        al = np.stack([np.real(T.fourier_shift(U[a], -dy[a], -dx[a])) for a in range(U.shape[0])])
    rec = T.fbp(al, th)
    e, _ = T.vol_error_reg(rec, V, cyl)
    return e, (dy, dx), rec


def main():
    out = {}
    V, cyl = T.phantom(SCALE)
    na = 180
    th = np.linspace(0, 180, na, endpoint=False)
    proj = T.project(V, th)
    rng = np.random.default_rng(11)
    shifts = rng.normal(0, 1.5, (na, 2))
    P = T.probe_true()
    pos = T.positions(0)
    t0 = time.time()
    objs = canvases_phase(proj, shifts)
    yy, xx = np.indices((T.MW, T.MW)) - (T.MW - 1) / 2
    tilt = rng.normal(0, T.TILT, (na, 2))
    P_ang = P[None] * np.exp(1j * (tilt[:, 0, None, None] * yy + tilt[:, 1, None, None] * xx))
    I, scale = far_simulate(objs, P_ang, pos, T.PHOTONS, 0)
    P0 = (np.hypot(yy, xx) <= 12).astype(complex)
    P0 *= np.sqrt(I[0].sum(axis=(1, 2)).mean() / T.MW**2 / np.sum(np.abs(P0) ** 2))
    _, Pc, res_cal = ptycho_far_batch(I[:1], pos, P0, (T.HC, T.WC), 400, 0, alpha=T.ALPHA, amp_max=1.0)
    Pc = Pc[0]
    c0 = rng.uniform(0, 2 * np.pi, na)
    O, Pr, res = ptycho_far_batch(I, pos, Pc[None] * np.exp(1j * c0)[:, None, None], (T.HC, T.WC),
                                  T.N_IT, 0, alpha=T.ALPHA, amp_max=1.0)
    t_pty = time.time() - t0
    print("ptycho %.0fs res_cal %.4f res %.4f" % (t_pty, res_cal, res), flush=True)
    res_ang = np.array([T.ptycho_res_one(I[a], pos, O[a], Pr[a]) for a in range(na)])
    air = T.air_mask(pos, P)
    Fc, prm = [], []
    for a in range(na):
        Oa, c = remove_offset_ramp(O[a], air)
        Fc.append(Oa[T.OY:T.OY + T.NY, T.OX:T.OX + T.NX])
        prm.append(c)
    Fc = np.stack(Fc)
    prm = np.array(prm)
    w = np.angle(Fc)                                  # 접힌 투영(흔들린 틀)
    proj_sh = np.stack([np.real(T.fourier_shift(proj[a], *shifts[a])) for a in range(na)])
    # 프로브 모름 복원은 각도마다 물체 전체가 정수 화소만큼 옮겨질 수 있다(프로브와 물체의 이동 모호성; 2차 실행에서
    # 180각도 가운데 36개가 ±1화소). 토모 정렬이 시료대 흔들림과 함께 흡수하지만, 투영마다 참값과 견줄 때는
    # 참 투영을 복원의 틀로 옮겨 둔다(ref). 이것을 빼면 5·170·174°처럼 펼치기가 맞은 각도도 틀린 것으로 센다.
    from skimage.registration import phase_cross_correlation
    psh = np.array([phase_cross_correlation(np.exp(1j * proj_sh[a]), np.exp(1j * w[a]), normalization=None)[0]
                    for a in range(na)]).astype(int)
    ref = np.stack([np.roll(proj_sh[a], (-psh[a, 0], -psh[a, 1]), axis=(0, 1)) for a in range(na)])

    # 타이코 자체의 오차(접힘과 상관없이 복소로): |e^{iφ} − e^{iφ_true}|
    pty_err_c = np.linalg.norm((np.exp(1j * w) - np.exp(1j * ref)).reshape(na, -1), axis=1) / np.sqrt(T.NY * T.NX)
    # 기울기를 참값에 맞춘 뒤의 오차(복원 자체의 몫) — 위와 다르면 공기 기울기 제거가 틀린 것
    cropO = O[:, T.OY:T.OY + T.NY, T.OX:T.OX + T.NX]
    pty_err_best = np.array([align_error(cropO[a] / np.maximum(np.abs(cropO[a]), 1e-12), np.exp(1j * ref[a]))[0]
                             for a in range(na)])
    ref_err = float(np.abs(np.angle(objs[:, T.OY:T.OY + T.NY, T.OX:T.OX + T.NX] * np.exp(-1j * proj_sh))).max())
    gx = np.abs(np.diff(proj_sh, axis=2)).max(axis=(1, 2))
    gy = np.abs(np.diff(proj_sh, axis=1)).max(axis=(1, 2))
    nres = np.array([np.abs(residues(w[a])).sum() for a in range(na)])

    S = dict(res_cal=res_cal, res=res, t_ptycho_s=t_pty, res_ang_med=float(np.median(res_ang)), res_ang_max=float(res_ang.max()),
             max_proj_phase=float(proj.max()), frac_over_pi=float(np.mean(np.abs(proj) > np.pi)),
             max_grad_x=float(gx.max()), n_angles_gx_over_pi=int(np.sum(gx > np.pi)), angles_gx_over_pi=[float(v) for v in th[gx > np.pi]],
             max_grad_y=float(gy.max()), n_angles_gy_over_pi=int(np.sum(gy > np.pi)),
             n_proj_with_residues=int(np.sum(nres > 0)), n_residues=int(nres.sum()),
             pty_err_c_med=float(np.median(pty_err_c)), pty_err_c_max=float(pty_err_c.max()),
             pty_err_c_at_bad=[float(v) for v in pty_err_c[gx > np.pi]],
             pty_err_best_med=float(np.median(pty_err_best)), pty_err_best_max=float(pty_err_best.max()),
             n_ramp_fail=int(np.sum(pty_err_c > pty_err_best + 0.1)), object_vs_reference_max=ref_err,
             n_ptycho_shifted=int(np.sum(np.abs(psh).sum(1) > 0)), ptycho_shift_max=int(np.abs(psh).max()),
             ramp_vs_tilt_corr=float(np.corrcoef(prm[:, 2], tilt[:, 1])[0, 1]))
    out["setup"] = S
    print("setup", json.dumps(S), flush=True)

    # 펼치기 방법들(흔들린 틀에서). 참값으로 정한 2π: 이 타이코 데이터로 낼 수 있는 가장 좋은 펼치기
    U = {}
    U["wrapped"] = w
    U["rows"] = unwrap_rows(w)
    U["reliability"] = np.stack([reliability(w[a]) for a in range(na)])
    U["ls"] = np.stack([ls_dct(w[a]) for a in range(na)])
    for k in ("reliability", "ls"):          # 공기(왼쪽 세 열)를 0으로: 상수만 맞춘다
        U[k] = U[k] - U[k][:, :, :3].mean(axis=(1, 2))[:, None, None]
    U["oracle"] = w + 2 * np.pi * np.rint((ref - w) / (2 * np.pi))

    M = {}
    recs = {}
    for k, u in U.items():
        bad = np.abs(u - ref).max(axis=(1, 2)) > np.pi
        e, (dy, dx), rec = pipeline(u, th, V, cyl)
        M[k] = dict(err=e, n_bad_angles=int(bad.sum()), bad_angles=[float(v) for v in th[bad]],
                    frac_px_wrong=float(np.mean(np.abs(u - ref) > np.pi)))
        recs[k] = rec
        print(k, json.dumps(M[k]), flush=True)
    # 순서를 거꾸로: 접힌 투영으로 질량 중심 정렬(17편이 쓴 정렬을 그대로) 뒤에 그 정렬량으로 펼친 투영을 옮긴다
    _, dy_w, dx_w = T.align_com(w, th)
    e, _, rec = pipeline(U["rows"], th, V, cyl, dydx=(dy_w, dx_w))
    M["rows_aligned_on_wrapped"] = dict(err=e, align_dy_rms=float(np.std(dy_w - (shifts[:, 0] - shifts[:, 0].mean()))),
                                        align_dx_rms=float(np.std(dx_w - (shifts[:, 1] - shifts[:, 1].mean()))))
    print("order", json.dumps(M["rows_aligned_on_wrapped"]), flush=True)

    # 행별 + 재투영 되풀이: 정렬량은 처음 것으로 고정하고, 재투영을 흔들린 틀로 되돌려 2π를 다시 고른다
    u = U["rows"].copy()
    e, (dy, dx), rec = pipeline(u, th, V, cyl)
    hist = [dict(it=0, err=e, n_bad=M["rows"]["n_bad_angles"], px_wrong=int(np.sum(np.abs(u - ref) > np.pi)))]
    for it in range(1, N_REPROJ + 1):
        R = shift_back(T.project(rec, th), dy, dx)
        flag = np.abs(u - R).max(axis=(1, 2)) > np.pi       # 참값 없이 잡히는 틀린 각도
        u = R + wrap(w - R)
        e, _, rec = pipeline(u, th, V, cyl, dydx=(dy, dx))
        hist.append(dict(it=it, err=e, n_flagged=int(flag.sum()), flagged=[float(v) for v in th[flag]],
                         n_bad=int(np.sum(np.abs(u - ref).max(axis=(1, 2)) > np.pi)),
                         px_wrong=int(np.sum(np.abs(u - ref) > np.pi))))
        print("reproj", json.dumps(hist[-1]), flush=True)
    M["rows_reproj"] = dict(err=hist[-1]["err"], hist=hist,
                            bad_angles=[float(v) for v in th[np.abs(u - ref).max(axis=(1, 2)) > np.pi]])
    recs["rows_reproj"] = rec
    U["rows_reproj"] = u
    # 미분 역투영과 행별 Itoh가 같은 것인지: 복소 기울기를 누적
    g = np.angle(np.exp(1j * np.diff(w, axis=2)))
    cum = np.concatenate([w[:, :, :1], w[:, :, :1] + np.cumsum(g, axis=2)], axis=2)
    cum = cum - 2 * np.pi * np.rint(cum[:, :, :3].mean(axis=2, keepdims=True) / (2 * np.pi))
    out["xcheck_gradient_cumsum_vs_rows"] = float(np.abs(cum - U["rows"]).max())
    # 참 투영(타이코 없음)의 기준: 흔들림만, 정렬
    e_true, _, _ = pipeline(proj_sh, th, V, cyl)
    M["true_proj_shift_aligned"] = dict(err=e_true)
    e_ref, _, _ = pipeline(ref, th, V, cyl)          # 참 투영을 복원의 틀(흔들림 + 타이코 이동)에 둔 것
    M["true_proj_ptycho_frame"] = dict(err=e_ref)
    out["methods"] = M
    print("true_proj", e_true, flush=True)

    with open(os.path.join(RUNS, "tomo18.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1)
    np.savez_compressed(os.path.join(RUNS, "tomo18_images.npz"), V=V.astype(np.float32), theta=th,
                        proj_sh=proj_sh.astype(np.float32), ref=ref.astype(np.float32), psh=psh, w=w.astype(np.float32), shifts=shifts, tilt=tilt, prm=prm,
                        res_ang=res_ang, pty_err_c=pty_err_c, pty_err_best=pty_err_best, gx=gx, gy=gy, nres=nres,
                        **{"U_" + k: v.astype(np.float32) for k, v in U.items()},
                        **{"rec_" + k: v.astype(np.float32) for k, v in recs.items()})
    print("done %.0fs" % (time.time() - t0), flush=True)


if __name__ == "__main__":
    main()
