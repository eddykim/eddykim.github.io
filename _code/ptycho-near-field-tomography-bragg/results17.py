"""17편 본문 수치와 그림 입력을 한곳에 모은다.

앞 단계 출력이 PTY17_RUNS 에 있어야 한다: nearfield17.py, tomo17.py, bragg17.py 가 쓴 json 셋과 *_images.npz 셋.
이 스크립트는 시드 평균·범위를 내고, 교차검증 셋을 더 한다.
  1. 타이코-토모: 직접 쓴 여과 역투영 대 scikit-image iradon (같은 참 투영, 한 조각)
  2. 타이코-토모: 저장한 부피를 json 의 평행 이동만큼 옮겨 reg_* 오차를 다시 낸다
  3. 브래그: 복소장의 기울기로 낸 변형률 대 변위를 바로 미분한 변형률, 저장한 복원에서 다시 낸 err_oracle
결과 results17.json, 그림 입력 fig17.npz (둘 다 PTY17_RUNS).
돌리는 법(winpc, 코드 폴더에서):
  set PTY17_RUNS=E:/repo_ptycho/runs17&& set PYTHONDONTWRITEBYTECODE=1&& E:\\repo_ptycho\\.venv\\Scripts\\python.exe results17.py
"""
import json
import os
import sys

import numpy as np
from scipy import ndimage

if "PTY17_RUNS" not in os.environ:
    sys.exit("PTY17_RUNS 를 주세요 (예: E:/repo_ptycho/runs17)")
RUNS = os.environ["PTY17_RUNS"]

import tomo17 as T  # noqa: E402  (RUNS 를 먼저 확인한다)
import bragg17 as B  # noqa: E402

J = lambda name: json.load(open(os.path.join(RUNS, name), encoding="utf-8"))
NPZ = lambda name: np.load(os.path.join(RUNS, name))
R, F = {}, {}


def stats(v):
    v = np.asarray(v, float)
    return dict(mean=float(v.mean()), min=float(v.min()), max=float(v.max()))


f32 = lambda a: np.asarray(a, np.float32)

# ================================================================ 근접장
nf = J("nearfield17.json")
S = nf["setup"]
R["nf"] = dict(
    wl_um=S["wl"] * 1e6, dx_um=S["dx"] * 1e6, z_mm=S["z"] * 1e3, M=S["M"], N=S["N"], L=S["L"],
    step=S["step"], jit=S["jit"], photons=S["photons"], n_it=S["n_it"], n_seeds=len(S["seeds"]),
    fresnel_px=S["fresnel_px"],
    fresnel_det=(S["N"] * S["dx"] / 2) ** 2 / (S["wl"] * S["z"]),   # a = 검출기 반폭 (파동광학 3편의 정의)
    spread_px=S["wl"] * S["z"] / S["dx"] ** 2,          # 화소 하나가 남기는 흔적의 폭 λz/Δx (화소)
    zone_um=S["ctf_period_um"],                           # 첫 프레넬 띠의 반지름 √(λz)
    xcheck_smooth=nf["xcheck_as_fresnel_smooth"], xcheck_diffuser=nf["xcheck_as_fresnel_diffuser"])
A = {}
for probe in ("plane", "diffuser"):
    A[probe] = {}
    for n in (1, 4, 9, 16, 25):
        rows = [r for r in nf["A"] if r["probe"] == probe and r["n"] == n]
        A[probe][str(n)] = dict(err=stats([r["err"] for r in rows]), err_noramp=stats([r["err_noramp"] for r in rows]),
                                res=stats([r["res"] for r in rows]))
    band = next(r["band"] for r in nf["A"] if r["probe"] == probe and "band" in r)
    A[probe]["band_edges"], A[probe]["band"] = band
R["nf"]["A"] = A
Bn = {}
for start in ("flat", "empty", 0.25, 0.5, 1.0, 1.5, 2.0):
    rows = [r for r in nf["B"] if r["start"] == start]
    Bn[str(start)] = dict(err=stats([r["err"] for r in rows]), res=stats([r["res"] for r in rows]),
                          hist0=rows[0]["hist"])
R["nf"]["B"] = Bn
Cn = {}
for amp, key in ((0.5, "0.5"), (1.0, "1"), (np.pi, "pi")):
    rows = [r for r in nf["C"] if abs(r["amp"] - amp) < 1e-9]
    Cn[key] = {k: stats([r[k] for r in rows]) for k in ("known_err", "known_res", "unknown_err", "unknown_res")}
R["nf"]["C"] = Cn

z = NPZ("nearfield17_images.npz")
obj = z["obj"]
F["nf_obj"] = f32(np.angle(obj))
F["nf_obj_amp"] = f32(np.abs(obj))
s = (S["M"] - S["N"]) // 2
F["nf_I_plane"], F["nf_I_strong"] = f32(z["I_plane"]), f32(z["I_strong"])
F["nf_P_strong_amp"] = f32(np.abs(z["P_strong"][s:s + S["N"], s:s + S["N"]]))
F["nf_P_strong_ph"] = f32(np.angle(z["P_strong"][s:s + S["N"], s:s + S["N"]]))
for k in ("A_plane_16", "A_diffuser_16", "B_flat", "B_0.5"):
    F["nf_" + k] = f32(np.angle(z[k]))
for k in ("B_flat_P", "B_0.5_P"):
    F["nf_" + k] = f32(np.abs(z[k][s:s + S["N"], s:s + S["N"]]))
# 그림의 오차 값(시드 0)
R["nf"]["fig_err"] = {k: float(np.linalg.norm(z[k] - obj) / np.linalg.norm(obj)) for k in ("A_plane_16", "A_diffuser_16", "B_flat", "B_0.5")}

# ================================================================ 타이코-토모
tj = J("tomo17.json")
T1, T2 = tj["T1"], tj["T2"]
R["tomo"] = dict(
    NY=tj["setup"]["NY"], NX=tj["setup"]["NX"], D=2 * tj["setup"]["R_CYL"], crowther=tj["setup"]["crowther"],
    max_proj_phase=tj["setup"]["max_proj_phase"], photons=tj["setup"]["photons"], n_it=tj["setup"]["n_it"],
    step=tj["setup"]["step"], window=T.MW, tilt=T.TILT, n_angles=180,
    T0={str(r["n_angles"]): r["err"] for r in tj["T0"]},
    res_cal=T1["res_cal"], res=T1["res"], res_ang_med=T1["res_ang_med"], res_ang_max=T1["res_ang_max"],
    pty_err_med=T1["pty_err_med"], pty_err_max=T1["pty_err_max"],
    tilt_rms=T1["tilt_rms"], ramp_rms=T1["ramp_rms"], ramp_vs_tilt_corr=T1["ramp_vs_tilt_corr"],
    offset_std=T1["offset_std"], shift_rms_true=T1["shift_rms_true"], align_resid=T1["align_resid"],
    reg={k: T1["reg_" + k] for k in ("ideal", "raw", "fixed", "aligned", "raw_aligned", "shift_only", "shift_aligned")},
    unreg_aligned=T1["err_aligned"], regshift_aligned=T1["regshift_aligned"],
    n_fail=T1["n_fail"], fail_angles=T1["fail_angles"], max_edge_gradient=T1["max_edge_gradient"],
    perr_vs_tilt_corr=T1["perr_vs_tilt_corr"],
    thick=dict(scale=T2["scale"], max_proj_phase=T2["max_proj_phase"], frac_wrapped=T2["frac_wrapped"],
               reg_wrapped=T2["reg_wrapped"], err_wrapped=T2["err_wrapped"], err_unwrapped=T2["err_unwrapped_ideal"]))

zt = NPZ("tomo17_images.npz")
V, th = zt["V"], zt["theta"]
_, cyl = T.phantom()


def shift_vol(rec, s_):
    return np.real(np.fft.ifftn(ndimage.fourier_shift(np.fft.fftn(rec), s_)))


# 교차검증 2: 저장한 부피를 json 의 이동만큼 옮겨 reg 오차를 다시 낸다
regs = {}
YS = 40   # 패드 층(38–43)의 가운데
for k in ("raw", "fixed", "aligned", "ideal"):
    r2 = shift_vol(zt["rec_" + k], T1["regshift_" + k])
    regs[k] = T.vol_error(r2, V, cyl)
    F["tomo_" + k] = f32(r2[YS])
R["tomo"]["xcheck_reg"] = {k: abs(regs[k] - T1["reg_" + k]) for k in regs}
F["tomo_V"] = f32(V[YS])
F["tomo_V_side"] = f32(V[:, V.shape[1] // 2, :])
F["tomo_T0_n"] = np.array([r["n_angles"] for r in tj["T0"]])
F["tomo_T0_err"] = np.array([r["err"] for r in tj["T0"]])
F["tomo_ramp_x"], F["tomo_tilt_x"] = f32(zt["prm"][:, 2]), f32(zt["tilt"][:, 1])
F["tomo_perr"], F["tomo_theta"] = f32(zt["perr"]), f32(th)

# 교차검증 1: 직접 쓴 여과 역투영(램프 필터 + 선형 보간 역투영) 대 iradon, 같은 조각
def ramp_filter(pad):
    """공간 영역에서 만든 램프 필터(Kak·Slaney 3장). 0 주파수 값이 0이 아니어서 평균이 살아남는다."""
    k = np.concatenate((np.arange(1, pad / 2 + 1, 2), np.arange(pad / 2 - 1, 0, -2)))
    h = np.zeros(pad)
    h[0] = 0.25
    h[1::2] = -1 / (np.pi * k) ** 2
    return 2 * np.real(np.fft.fft(h))


def my_fbp(sino, theta_deg):
    """sino (각도, x). 회전축은 n//2 화소(scikit-image radon 과 같은 자리). 돌려주는 값 (z, x) 조각."""
    na, n = sino.shape
    pad = max(64, int(2 ** np.ceil(np.log2(2 * n))))
    filt = np.real(np.fft.ifft(np.fft.fft(sino, pad, axis=1) * ramp_filter(pad), axis=1))[:, :n]
    c = n // 2
    zz, xx = np.indices((n, n)) - c
    out = np.zeros((n, n))
    for a, t in enumerate(np.deg2rad(theta_deg)):
        # radon(scikit-image) 의 좌표: 투영 좌표 = x cosθ − z sinθ (행 = z, 열 = x). 여덟 가지 짝을 시험해 골랐다
        tt = xx * np.cos(t) - zz * np.sin(t) + c
        out += np.interp(tt.ravel(), np.arange(n), filt[a], left=0, right=0).reshape(n, n)
    return out * np.pi / (2 * na)


proj = zt["proj"]
mine = my_fbp(proj[:, YS, :], th)
theirs = zt["rec_ideal"][YS]
m2 = cyl
R["tomo"]["xcheck_fbp"] = dict(
    mine_vs_iradon=float(np.linalg.norm((mine - theirs)[m2]) / np.linalg.norm(theirs[m2])),
    mine_vs_truth=float(np.linalg.norm((mine - V[YS])[m2]) / np.linalg.norm(V[YS][m2])),
    iradon_vs_truth=float(np.linalg.norm((theirs - V[YS])[m2]) / np.linalg.norm(V[YS][m2])))

# 두꺼운 시편: 감긴 투영 한 장과 감긴 채 역투영한 조각
V4 = zt["V4"]
a_max = int(np.argmax(proj.max(axis=(1, 2))))          # 위상이 가장 깊은 각도
F["thick_proj"] = f32(4 * proj[a_max])
F["thick_wrapped"] = f32(zt["wrapped"][a_max])
F["thick_rec"] = f32(zt["rec4"][YS])
F["thick_V"] = f32(V4[YS])
R["tomo"]["thick"]["fig_angle"] = float(th[a_max])

# ================================================================ 브래그
bj = J("bragg17.json")
runs = bj["runs"]
R["bragg"] = dict(setup=bj["setup"], true=bj["true"], island=[2 * B.HX, 2 * B.HY], canvas=[B.W, B.H],
                  A=0.15, a=12.0, n_it_known=B.N_IT, n_it_unknown=B.N_IT_UNKNOWN, window=B.MW)
for case in ("known", "unknown"):
    rows = [r for r in runs if r["case"] == case]
    R["bragg"][case] = dict(
        res=stats([r["res"] for r in rows]), ramp_strain=stats([r["ramp_strain"] for r in rows]),
        winding_G1=sorted({round(r["winding_G1"], 6) for r in rows}), winding_G2=sorted({round(r["winding_G2"], 6) + 0.0 for r in rows}),
        err_ref=[stats([r["err_ref"][i] for r in rows]) for i in range(3)],
        err_oracle=[stats([r["err_oracle"][i] for r in rows]) for i in range(3)])

zb = NPZ("bragg17_images.npz")
true, evalm = zb["true"], zb["evalm"]
# 교차검증 3a: 복소 기울기 변형률 대 변위의 직접 미분 (심부 둘레는 뺀 평가 영역)
ux, uy = zb["ux"], zb["uy"]
d_exx = (np.roll(ux, -1, 1) - np.roll(ux, 1, 1)) / 2
d_eyy = (np.roll(uy, -1, 0) - np.roll(uy, 1, 0)) / 2
d_exy = 0.5 * ((np.roll(ux, -1, 0) - np.roll(ux, 1, 0)) / 2 + (np.roll(uy, -1, 1) - np.roll(uy, 1, 1)) / 2)
# 전위를 한 바퀴 돌면 u_x 가 b 만큼 어긋나므로 arctan2 의 끊긴 선(심부 왼쪽 가로줄)에서 직접 미분은 튄다.
# 그 선을 뺀 곳에서 견주고, 선 위의 차이는 따로 남긴다(복소 기울기는 이 선을 모른다).
yy_, xx_ = np.indices(ux.shape)
cut = (np.abs(yy_ - (B.CORE[0] + 0.5)) < 2) & (xx_ < B.CORE[1] + 0.5)
R["bragg"]["xcheck_strain"] = [float(np.max(np.abs((a_ - b_)[evalm & ~cut]))) for a_, b_ in
                               zip((zb["exx_t"], zb["eyy_t"], zb["exy_t"]), (d_exx, d_eyy, d_exy))]
R["bragg"]["xcheck_strain_cut"] = float(np.max(np.abs((zb["exy_t"] - d_exy)[evalm & cut])))
# 교차검증 3b: 저장한 복원(시드 0, 프로브 앎)에서 err_oracle 을 다시 낸다
Q1, Q2 = B.oracle(zb["known_O1"], true[0], evalm), B.oracle(zb["known_O2"], true[1], evalm)
e_or = B.strains(Q1, Q2)
re_or = [float(np.sqrt(np.mean((a_ - b_)[evalm] ** 2))) for a_, b_ in zip(e_or, (zb["exx_t"], zb["eyy_t"], zb["exy_t"]))]
r0 = next(r for r in runs if r["case"] == "known" and r["seed"] == 0)
R["bragg"]["xcheck_oracle"] = [abs(a_ - b_) for a_, b_ in zip(re_or, r0["err_oracle"])]
F["br_s"] = f32(zb["s"])
F["br_ph1_t"], F["br_ph2_t"] = f32(np.angle(true[0])), f32(np.angle(true[1]))
F["br_ph1_k"], F["br_ph2_k"] = f32(np.angle(Q1)), f32(np.angle(Q2))
F["br_evalm"], F["br_ref"] = zb["evalm"], zb["ref"]
for nm, a_ in zip(("exx", "eyy", "exy"), (zb["exx_t"], zb["eyy_t"], zb["exy_t"])):
    F[f"br_{nm}_t"] = f32(a_)
for nm, a_ in zip(("exx", "eyy", "exy"), e_or):
    F[f"br_{nm}_k"] = f32(a_)
for nm in ("exx", "eyy", "exy"):
    F[f"br_{nm}_u"] = f32(zb[f"unknown_{nm}"])
R["bragg"]["core"] = [B.CORE[0] + 0.5, B.CORE[1] + 0.5]
R["bragg"]["incl"] = list(B.INCL)

json.dump(R, open(os.path.join(RUNS, "results17.json"), "w", encoding="utf-8"), indent=1)
np.savez_compressed(os.path.join(RUNS, "fig17.npz"), **F)
print("xcheck reg", R["tomo"]["xcheck_reg"])
print("xcheck fbp", R["tomo"]["xcheck_fbp"])
print("xcheck strain", R["bragg"]["xcheck_strain"], "oracle", R["bragg"]["xcheck_oracle"])
print("wrote results17.json, fig17.npz")
