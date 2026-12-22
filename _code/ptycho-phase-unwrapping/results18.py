"""18편 본문 수치와 그림 입력을 한곳에 모은다.

앞 단계 출력이 PTY18_RUNS 에 있어야 한다.
  test18.json, test18_images.npz      (test18.py, 맥에서도 1초)
  tomo18.json, tomo18_images.npz      (tomo18.py, winpc GPU)
  bragg18.json, bragg18_images.npz    (bragg18.py, winpc GPU)
  vortex18.json, vortex18_images.npz  (vortex18.py, winpc GPU)
이 스크립트는 시드 범위를 내고, 저장한 영상에서 숫자를 다시 내어 json 과 견준다(교차검증).
  1. 토모: 저장한 부피 여섯 개의 부피 오차를 다시 낸다 / 행별 펼치기를 접힌 투영에서 다시 한다 /
     펼친 투영을 다시 접으면 측정과 같은가(접힘 일치) / 틀린 각도를 다시 센다
  2. 브래그: 저장한 복원(시드 0, 프로브 앎, G ∥ b)으로 방법 여섯의 변형률 오차를 다시 낸다
  3. 소용돌이: 저장한 복원 넷의 잔여점을 다시 센다
결과 results18.json, 그림 입력 fig18.npz (둘 다 PTY18_RUNS).
돌리는 법(맥, 코드 폴더에서):
  PTY18_RUNS=runs18 PYTHONDONTWRITEBYTECODE=1 nice -n 10 /usr/local/bin/python3 results18.py
"""
import json
import os
import sys

import numpy as np
from scipy import ndimage

if "PTY18_RUNS" not in os.environ:
    sys.exit("PTY18_RUNS 를 주세요 (예: runs18)")
RUNS = os.environ["PTY18_RUNS"]
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "ptycho-near-field-tomography-bragg"))
os.environ.setdefault("PTY17_RUNS", RUNS)

import tomo17 as T           # noqa: E402
import bragg18 as BR         # noqa: E402
from unwrap18 import wrap, residues, unwrap_rows  # noqa: E402

J = lambda name: json.load(open(os.path.join(RUNS, name), encoding="utf-8"))
NPZ = lambda name: np.load(os.path.join(RUNS, name))
f32 = lambda a: np.asarray(a, np.float32)
R, F, X = {}, {}, {}


def rng_(v):
    v = np.asarray(v, float)
    return dict(min=float(v.min()), max=float(v.max()), mean=float(v.mean()))


# ================================================================ 1절 시험 장
t = J("test18.json")
R["test"] = dict(setup=t["setup"], n0=t["noise_0.0"], n7=t["noise_0.7"], xcheck_wls_ones_vs_dct=t["xcheck_wls_ones_vs_dct"])
zt = NPZ("test18_images.npz")
for k in zt.files:
    F["t_" + k] = f32(zt[k])


def path_integral(w, pts):
    """꼭짓점을 잇는 가로·세로 경로를 따라 접힌 차를 더한다(그림1의 두 길)."""
    tot = 0.0
    for (y0, x0), (y1, x1) in zip(pts[:-1], pts[1:]):
        n = max(abs(y1 - y0), abs(x1 - x0))
        v = w[np.rint(np.linspace(y0, y1, n + 1)).astype(int), np.rint(np.linspace(x0, x1, n + 1)).astype(int)]
        tot += float(np.sum(wrap(np.diff(v))))
    return tot


PA, PB = (80, 36), (80, 84)
PATHS = dict(up=[PA, (56, 36), (56, 84), PB], down=[PA, (104, 36), (104, 84), PB])
R["test"]["paths"] = {k: path_integral(zt["n0_w"].astype(float), v) for k, v in PATHS.items()}
R["test"]["path_pts"] = PATHS

# ================================================================ 2절 토모
tj = J("tomo18.json")
S, M = tj["setup"], tj["methods"]
R["tomo"] = dict(setup=S, methods=M, xcheck_gradient_cumsum_vs_rows=tj["xcheck_gradient_cumsum_vs_rows"],
                 n_angles=180, scale=4, n_reproj=len(M["rows_reproj"]["hist"]) - 1)
z = NPZ("tomo18_images.npz")
V, th, w, ref = z["V"], z["theta"], z["w"], z["ref"]
_, cyl = T.phantom(4)
na = len(th)
YS = 16                                   # 첫째 층(가로 배선): 가파른 각도의 펼치기 오류가 가장 크게 남는 층
keys = ("wrapped", "rows", "reliability", "ls", "rows_reproj", "oracle")
X["tomo_vol"] = {}
for k in keys:
    e, s = T.vol_error_reg(z["rec_" + k], V, cyl)
    X["tomo_vol"][k] = abs(e - M[k]["err"])
    r2 = np.real(np.fft.ifftn(ndimage.fourier_shift(np.fft.fftn(z["rec_" + k]), s)))
    F["tomo_slice_" + k] = f32(r2[YS])
    R["tomo"].setdefault("slice_err", {})[k] = float(np.linalg.norm((r2[YS] - V[YS])[cyl]) / np.linalg.norm(V[YS][cyl]))
F["tomo_slice_V"] = f32(V[YS])
R["tomo"]["slice_y"] = YS
# 행별 펼치기를 다시 하고, 접힘 일치와 틀린 각도를 다시 센다
X["tomo_rows_redo"] = float(np.abs(unwrap_rows(w.astype(float)) - z["U_rows"]).max())
X["tomo_congruence"] = {k: float(np.abs(wrap(z["U_" + k].astype(float) - w)).max()) for k in ("rows", "reliability", "rows_reproj", "oracle")}
X["tomo_congruence"]["ls"] = float(np.abs(wrap(z["U_ls"].astype(float) - w)).max())
per = {}
for k in ("rows", "reliability", "ls", "rows_reproj"):
    d = np.abs(z["U_" + k] - ref) > np.pi
    per[k] = d.sum(axis=(1, 2))
    bad = th[per[k] > 0]
    want = M[k]["bad_angles"] if k != "rows_reproj" else M[k]["bad_angles"]
    X.setdefault("tomo_bad_angles_same", {})[k] = bool(list(map(float, bad)) == want)
    F["tomo_nwrong_" + k] = per[k]
R["tomo"]["px_wrong_reproj"] = int(per["rows_reproj"].sum())
R["tomo"]["px_wrong_rows"] = int(per["rows"].sum())
R["tomo"]["px_per_proj"] = int(w.shape[1] * w.shape[2])
# 교차검증: 각도 일관성 없이 참 투영의 2π만 고친 기준(사전 계산의 0.082)과 같은 값은 json 의 true_proj_* 로
F["tomo_gx"], F["tomo_gy"], F["tomo_theta"], F["tomo_nres"] = f32(z["gx"]), f32(z["gy"]), f32(th), z["nres"]
A0 = 0                                     # 그림의 각도: 이웃 차가 가장 큰 0°
F["tomo_ref0"], F["tomo_w0"] = f32(ref[A0]), f32(w[A0])
for k in ("rows", "reliability", "ls", "rows_reproj"):
    F["tomo_k0_" + k] = f32(np.rint((z["U_" + k][A0] - ref[A0]) / (2 * np.pi)))
R["tomo"]["fig_angle"] = float(th[A0])
R["tomo"]["fig_wrong_px"] = {k: int(np.sum(F["tomo_k0_" + k] != 0)) for k in ("rows", "reliability", "ls", "rows_reproj")}
R["tomo"]["fig_gx"] = float(z["gx"][A0])

# 재투영 되풀이가 여섯 각도를 못 고치는 까닭(맥 30초). 각도 배열의 6은 행별이 틀린 각도(0, 1, 89, 90, 91, 179°)
from tomo18 import shift_back        # noqa: E402
bad6 = np.isin(th, M["rows"]["bad_angles"])
keep6 = ~bad6


def reproj_err(U, rec_angles):
    """U 로 정렬하고 rec_angles 의 각도만으로 재구성한 부피를 모든 각도로 다시 투영해 참값과 견준다."""
    al, dy, dx = T.align_com(U, th)
    rec = T.fbp(al[rec_angles], th[rec_angles])
    Rp = shift_back(T.project(rec, th), dy, dx)
    d = np.abs(Rp - ref)
    return d, rec, al, dy, dx


d_all, *_ = reproj_err(z["U_oracle"].astype(float), np.ones(na, bool))
d_drop, *_ = reproj_err(z["U_oracle"].astype(float), keep6)
ext = dict(oracle_reproj_max_at_bad=float(d_all[bad6].max()), oracle_reproj_px_over_pi=int((d_all > np.pi).sum()),
           oracle_drop6_reproj_max_at_bad=float(d_drop[bad6].max()),
           oracle_drop6_px_over_pi_at_bad=int((d_drop[bad6] > np.pi).sum()))
# 재투영 되풀이의 세 갈래(참값을 쓰지 않는다. 6회씩).
#   fixed  : tomo18 그대로 — 정렬량을 처음 것으로 고정
#   realign: 되풀이마다 새로 펼친 투영으로 질량 중심 정렬을 다시 한다
#   drop   : realign + 재투영과 π 넘게 어긋난 각도를 빼고 재구성한 부피에서 2π를 고른다
def reproj_loop(realign, drop, n=6):
    U = z["U_rows"].astype(float)
    al, dy, dx = T.align_com(U, th)
    hist = []
    for it in range(n):
        if realign:
            al, dy, dx = T.align_com(U, th)
        else:
            al = np.stack([np.real(T.fourier_shift(U[a], -dy[a], -dx[a])) for a in range(na)])
        rec = T.fbp(al, th)
        Rp = shift_back(T.project(rec, th), dy, dx)
        flag = np.abs(U - Rp).max(axis=(1, 2)) > np.pi
        if drop and flag.any():
            Rp = shift_back(T.project(T.fbp(al[~flag], th[~flag]), th), dy, dx)
        U = Rp + wrap(w - Rp)
        if realign:
            al, _, _ = T.align_com(U, th)
        else:
            al = np.stack([np.real(T.fourier_shift(U[a], -dy[a], -dx[a])) for a in range(na)])
        rec = T.fbp(al, th)
        e, s_ = T.vol_error_reg(rec, V, cyl)
        hist.append(dict(it=it + 1, err=e, n_flagged=int(flag.sum()),
                         bad=[float(v) for v in th[np.abs(U - ref).max(axis=(1, 2)) > np.pi]],
                         px_wrong=int((np.abs(U - ref) > np.pi).sum())))
    return hist, U, rec, s_


ext["reproj"] = {}
for name, ra, dr in (("fixed", False, False), ("realign", True, False), ("drop", True, True)):
    h, U, rec, s_ = reproj_loop(ra, dr)
    ext["reproj"][name] = h
    print(name, json.dumps(h[-1]), flush=True)
    if name == "drop":
        F["tomo_nwrong_drop"] = (np.abs(U - ref) > np.pi).sum(axis=(1, 2))
        r2 = np.real(np.fft.ifftn(ndimage.fourier_shift(np.fft.fftn(rec), s_)))
        F["tomo_slice_drop"] = f32(r2[YS])
        R["tomo"]["slice_err"]["drop"] = float(np.linalg.norm((r2[YS] - V[YS])[cyl]) / np.linalg.norm(V[YS][cyl]))
        F["tomo_k0_drop"] = f32(np.rint((U[A0] - ref[A0]) / (2 * np.pi)))
        R["tomo"]["fig_wrong_px"]["drop"] = int(np.sum(F["tomo_k0_drop"] != 0))
X["tomo_reproj_fixed_vs_json"] = abs(ext["reproj"]["fixed"][-1]["err"] - M["rows_reproj"]["err"])
R["tomo"]["extra"] = ext
print("tomo extra", json.dumps(ext))

# ================================================================ 3절 브래그
bj = J("bragg18.json")
runs = bj["runs"]
MB = ("complex", "goldstein", "reliability", "ls", "wls", "glide")
R["bragg"] = dict(setup=bj["setup"], true_G1=bj["true_G1"], true_G2=bj["true_G2"])
for case in ("known", "unknown"):
    rows = [r for r in runs if r["case"] == case]
    agg = dict(res=rng_([r["res"] for r in rows]),
               cores_G1=[r["G1"]["residues"] for r in rows], n_res_G2=[r["G2"]["n_residues_support"] for r in rows],
               n_res_all=rng_([r["G1"]["n_residues_all"] for r in rows] + [r["G2"]["n_residues_all"] for r in rows]))
    for g in ("G1", "G2"):
        agg[g] = {}
        for m in MB:
            agg[g][m] = dict(strain=rng_([r[g][m]["strain_rms"] for r in rows]))
            if m != "complex":
                agg[g][m]["off_b"] = rng_([r[g][m]["frac_off_by_b"] for r in rows])
                agg[g][m]["congruence"] = rng_([r[g][m]["congruence"] for r in rows])
    R["bragg"][case] = agg
zb = NPZ("bragg18_images.npz")
evalm, ux, exx_t = zb["evalm"], zb["ux"], zb["exx_t"]
r0 = next(r for r in runs if r["case"] == "known" and r["seed"] == 0)
res0, U0, cut0, m0 = BR.evaluate(zb["known_O1"].astype(complex), ux, exx_t, 1, evalm)
X["bragg_redo"] = {k: abs(res0[k]["strain_rms"] - r0["G1"][k]["strain_rms"]) for k in MB}
X["bragg_redo_residues"] = res0["residues"] == r0["G1"]["residues"]
Y0, Y1, X0, X1 = 28, 133, 24, 201          # 섬(세로 32–128, 가로 28–196) 둘레
cut = lambda a: a[Y0:Y1, X0:X1]
O1 = zb["known_O1"]
F["b_wrapped"] = f32(cut(np.where(m0, np.angle(O1), np.nan)))
F["b_cut_goldstein"] = cut(zb["known_cut"])
G = 2 * np.pi / BR.B.D_PX
gy, gx = BR.B.phase_grad(O1.astype(complex))
for k in ("goldstein", "reliability", "ls", "glide"):
    u = zb["known_" + k].astype(float)
    d = (u - G * ux) / (2 * np.pi)                     # 변위 오차, b 단위
    ok = evalm & np.isfinite(d)
    d = d - np.median(d[ok])
    F["b_disp_" + k] = f32(cut(np.where(m0, d, np.nan)))
    e = BR.K * BR.grad_x(u) - exx_t
    F["b_strain_" + k] = f32(cut(np.where(evalm, e, np.nan)))
R["bragg"]["ls_disp_max"] = float(np.nanmax(np.abs(F["b_disp_ls"])))   # 시드 0, 프로브 앎, 결정 안
F["b_strain_complex"] = f32(cut(np.where(evalm, BR.K * gx - exx_t, np.nan)))
R["bragg"]["crop"] = [Y0, X0]
R["bragg"]["fig_core"] = [r0["G1"]["residues"][0][0] + 0.5 - Y0, r0["G1"]["residues"][0][1] + 0.5 - X0]
R["bragg"]["fig_glide_row"] = BR.B.CORE[0] + 0.5 - Y0
amp = np.abs(O1)
R["bragg"]["core_amp"] = float(amp[80:82, 140:142].min() / np.median(amp[m0]))
R["bragg"]["support_px"] = int(m0.sum())

# ================================================================ 4절 가짜 소용돌이
vj = J("vortex18.json")
fl = [r for r in vj["runs"] if r["start"] == "flat"]
ok = [r for r in vj["runs"] if r["start"] != "flat"]
pairs = []
for r in fl:            # 이웃한 반대 부호 쌍인지: 잔여점마다 3화소 안에 반대 부호가 있는가
    p = np.array([[a, b] for a, b, _ in r["residues"]])
    q = np.array([c for _, _, c in r["residues"]])
    pairs.append(all(np.any((np.abs(p - p[i]).max(1) <= 3) & (q == -q[i])) for i in range(len(p))))
edge = [min(a, b, 255 - a, 255 - b) for r in fl for a, b, _ in r["residues"]]
R["vortex"] = dict(true=vj["true"], flat=dict(n_res=[r["n_residues"] for r in fl], n_res_rng=rng_([r["n_residues"] for r in fl]),
                                              res=rng_([r["res"] for r in fl]), err=rng_([r["err"] for r in fl]),
                                              amp_at=rng_([a for r in fl for a in r["amp_at_residues"]]),
                                              phase_range=rng_([r["phase_range"] for r in fl]),
                                              net_charge=[int(sum(c for *_, c in r["residues"])) for r in fl],
                                              all_paired=all(pairs), edge_dist_max=int(max(edge)),
                                              residues=[r["residues"] for r in fl]),
                   ok=dict(n_res=[r["n_residues"] for r in ok], res=rng_([r["res"] for r in ok]), err=rng_([r["err"] for r in ok]),
                           amp_min=rng_([r["amp_min"] for r in ok])),
                   amp_true_min=fl[0]["amp_true_min"], n_seeds=len(fl))
zv = NPZ("vortex18_images.npz")
X["vortex_recount"] = {k: int(np.abs(residues(np.angle(zv[k]))).sum()) for k in ("true", "flat_0", "flat_1", "0.5_0", "0.5_1")}
want = dict(true=vj["true"]["n_residues"], flat_0=fl[0]["n_residues"], flat_1=fl[1]["n_residues"],
            **{"0.5_0": ok[0]["n_residues"], "0.5_1": ok[1]["n_residues"]})
X["vortex_recount_same"] = X["vortex_recount"] == want
for k in ("true", "flat_1", "0.5_1"):
    F["v_ph_" + k] = f32(np.angle(zv[k]))
    F["v_amp_" + k] = f32(np.abs(zv[k]) / np.median(np.abs(zv[k])))
F["b_amp"] = f32(cut(np.where(m0, amp / np.median(amp[m0]), np.nan)))

R["xcheck"] = X
json.dump(R, open(os.path.join(RUNS, "results18.json"), "w", encoding="utf-8"), indent=1, default=float)
np.savez_compressed(os.path.join(RUNS, "fig18.npz"), **F)
print(json.dumps(X, indent=1, default=float))
print("wrote results18.json, fig18.npz")
