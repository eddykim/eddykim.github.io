"""계산 이미징과 타이코그래피 14편 그림 (한국어판·영문판). 캡션은 본문에 둔다.

입력: PTY14_DATA 의 Brain_smoothBeam_poly_bin8.hdf5 와 synth14/poly7_s0_truth.npz,
      PTY14_RUNS 의 복원 결과(run_ptylab14.py 출력). 이름과 만든 명령은 RUNS_USED 에 있다.
입력이 없는 그림은 건너뛰고 알린다. POCT 그림(4, 5 위)은 poct.py 만으로 그린다.
"""
import os

import h5py
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib import font_manager  # noqa: E402
from matplotlib.patches import Circle  # noqa: E402

import common14 as C  # noqa: E402
import poct as P  # noqa: E402

RUNS_USED = {  # 이름: run_ptylab14.py 인자
    "fixed_nl7_100": "100 fixed_nl7_100 --fix",
    "fixed_nl1_100": "100 fixed_nl1_100 --nl 1",
    "official_nl7_100_gpu": "100 official_nl7_100_gpu",
    "probe_2step_30": "30 probe_2step_30 --setup first",
    "first_fixed_100": "100 first_fixed_100 --setup first --fix",
    "fixed_nl7_nocom": "100 fixed_nl7_nocom --fix --no-com",
    "synth_s0_fix": "100 synth_s0_fix --fix --data synth14/poly7_s0.hdf5",
    "synth_s0_nocoup": "100 synth_s0_nocoup --fix --no-coupling --data synth14/poly7_s0.hdf5",
    "synth_s0_trueprobe": "100 synth_s0_trueprobe --fix --true-probe synth14/poly7_s0_truth.npz --data synth14/poly7_s0.hdf5",
}

SLUG = "ptycho-experimental-multispectral"
BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "img", "posts", SLUG)
_have = {f.name for f in font_manager.fontManager.ttflist}
KNAME = next((n for n in ("AppleGothic", "Malgun Gothic", "NanumGothic") if n in _have), None)
KFONT = {"fontfamily": KNAME} if KNAME else {}
LFONT = {"family": KNAME} if KNAME else {}
BLUE, RED, GREY, GREEN, ORANGE, PURPLE = "#2f6690", "#c8553d", "#555555", "#6a994e", "#dd8a2c", "#7b5ea7"
LAMS = P.BRAIN7
LCOL = plt.cm.turbo(np.linspace(0.08, 0.92, 7))
plt.rcParams["axes.unicode_minus"] = False

L10N = {
    "ko": {"dir": BASE, "font": KFONT, "legend": LFONT,
           "pattern": "평균 회절 패턴 ($\\log_{10}$ 세기)", "streak": "반지름 35 px 의 한 점이 파장마다 서는 자리",
           "nl1": "한 파장(709 nm)으로 풂: 시편 위상", "nl7": "일곱 파장으로 풂: 709 nm 시편 위상",
           "err_fmt": "데이터 오차 {e:.1f}",
           "truth": "참 시편 위상 (709 nm)", "rec_fmt": "되찾은 {l:.0f} nm 위상에서 공통 무늬를 뺀 것",
           "case_default": "기본 (100 반복)", "case_nocoup": "결합 끔", "case_true": "참 프로브 고정",
           "mat_x": "표지 (어느 파장의 원판인가)", "mat_y": "되찾은 파장",
           "iter": "반복", "err": "데이터 오차",
           "c_bug": "공식 설정, 설치판(버그)", "c_fix": "공식 설정, 고친 판", "c_first_bug": "처음 설정, 설치판",
           "c_first_fix": "처음 설정, 고친 판", "c_nl1": "한 파장(709 nm), 공식 설정",
           "bug_obj": "설치판 100 반복: 709 nm 프로브 진폭", "fix_obj": "고친 판 100 반복: 709 nm 위상",
           "probe_fmt": "{l:.0f} nm",
           "k": "파수 1/λ (1/µm)", "re": "신호의 실수부", "sig": "두 면(0, 10 µm)이 주는 파수 축 신호 (51 파장)",
           "z": "깊이 z (µm)", "prof": "깊이 단면 |S(z)| (정규화)", "two": "푸리에 변환: 두 면이 갈린다",
           "single": "면 하나의 깊이 단면",
           "c51": "51 파장 708.8–802.8 nm, n 1.5 (반치폭 {w:.2f} µm)",
           "c49": "49 파장 708.8–851.3 nm, n 1.38 (반치폭 {w:.2f} µm)",
           "c7": "7 파장 (이 파일), n 1.38 (반치폭 {w:.2f} µm)",
           "fold5": "면 둘: 0 µm 와 5 µm", "fold20": "면 둘: 0 µm 와 20 µm",
           "true_pos": "참 깊이", "range_fmt": "7 파장의 헷갈림 없는 깊이 ±{r:.1f} µm",
           "shift_t": "파장별 시편의 평행 이동 (709 nm 기준, 열 방향)", "lam": "파장 (nm)", "shift": "이동 (화소)",
           "s_real": "실측", "s_nocom": "실측, 무게중심 맞춤 끔", "s_syn": "합성",
           "dphi": "정합 뒤 851 nm 와 709 nm 의 위상차 (rad)"},
    "en": {"dir": os.path.join(BASE, "en"), "font": {}, "legend": {},
           "pattern": "Mean diffraction pattern ($\\log_{10}$ intensity)", "streak": "Where a point at radius 35 px lands for each wavelength",
           "nl1": "Solved with one wavelength (709 nm): object phase", "nl7": "Solved with seven wavelengths: object phase at 709 nm",
           "err_fmt": "Data error {e:.1f}",
           "truth": "True object phase (709 nm)", "rec_fmt": "Recovered {l:.0f} nm phase minus common texture",
           "case_default": "Default (100 iterations)", "case_nocoup": "Coupling off", "case_true": "True probe fixed",
           "mat_x": "Marker (which wavelength's disc)", "mat_y": "Recovered wavelength",
           "iter": "Iteration", "err": "Data error",
           "c_bug": "Official settings, installed (bug)", "c_fix": "Official settings, patched", "c_first_bug": "First settings, installed",
           "c_first_fix": "First settings, patched", "c_nl1": "One wavelength (709 nm), official settings",
           "bug_obj": "Installed, 100 iterations: probe amplitude at 709 nm", "fix_obj": "Patched, 100 iterations: phase at 709 nm",
           "probe_fmt": "{l:.0f} nm",
           "k": "Wavenumber 1/λ (1/µm)", "re": "Real part of the signal", "sig": "Signal along wavenumber from two surfaces (0, 10 µm), 51 wavelengths",
           "z": "Depth z (µm)", "prof": "Depth profile |S(z)| (normalised)", "two": "Fourier transform: the two surfaces separate",
           "single": "Depth profile of a single surface",
           "c51": "51 wavelengths 708.8–802.8 nm, n 1.5 (FWHM {w:.2f} µm)",
           "c49": "49 wavelengths 708.8–851.3 nm, n 1.38 (FWHM {w:.2f} µm)",
           "c7": "7 wavelengths (this file), n 1.38 (FWHM {w:.2f} µm)",
           "fold5": "Two surfaces: 0 µm and 5 µm", "fold20": "Two surfaces: 0 µm and 20 µm",
           "true_pos": "True depth", "range_fmt": "Unambiguous depth of 7 wavelengths ±{r:.1f} µm",
           "shift_t": "Lateral shift of each wavelength's object (vs 709 nm, columns)", "lam": "Wavelength (nm)", "shift": "Shift (pixels)",
           "s_real": "Measured", "s_nocom": "Measured, centring off", "s_syn": "Synthetic",
           "dphi": "Phase difference between 851 nm and 709 nm after registration (rad)"},
}


def save(fig, L, name, dpi=110):
    os.makedirs(L["dir"], exist_ok=True)
    path = os.path.join(L["dir"], name)
    fig.savefig(path, dpi=dpi, bbox_inches="tight", pad_inches=0.1)
    plt.close(fig)
    print("  ", path)


def crop(O, h=300):
    c = O.shape[-1] // 2
    return O[..., c - h:c + h, c - h:c + h]


def deramp(z):
    """상수 위상과 선형 기울기(프로브·시편 사이의 모호성)를 뗀 위상."""
    n = z.shape[0]
    yy, xx = np.mgrid[:n, :n] / n
    z = z * np.exp(-1j * np.angle(z.sum()))
    F = np.fft.fftshift(np.fft.fft2(z))
    p = np.unravel_index(np.argmax(np.abs(F)), F.shape)
    z = z * np.exp(-2j * np.pi * ((p[0] - n // 2) * yy + (p[1] - n // 2) * xx))
    return np.angle(z * np.exp(-1j * np.angle(z.sum())))


def show_phase(ax, ph, title, Fk, lim=None):
    if lim is None:
        lim = np.percentile(np.abs(ph - np.median(ph)), 99.5)
    ax.imshow(ph - np.median(ph), cmap="gray", vmin=-lim, vmax=lim)
    ax.set_title(title, fontsize=10, **Fk)
    ax.set_xticks([]); ax.set_yticks([])


# ── 그림 1: 데이터 ───────────────────────────────────────────────────────

def fig1(L):
    a, b = C.run("fixed_nl1_100"), C.run("fixed_nl7_100")
    if a is None or b is None or not os.path.exists(C.BRAIN):
        print("  그림1: 입력 없음 — 건너뜀"); return
    Fk = L["font"]
    with h5py.File(C.BRAIN, "r") as f:
        Im = np.clip(f["ptychogram"][:].astype(float) - 10, 0, None).mean(0)
    N = Im.shape[0]
    cy = (Im.sum(1) * np.arange(N)).sum() / Im.sum()
    cx = (Im.sum(0) * np.arange(N)).sum() / Im.sum()
    fig, ax = plt.subplots(1, 3, figsize=(14, 4.9))
    w = 60
    ax[0].imshow(np.log10(np.clip(Im, 0.05, None)), cmap="magma", vmin=-1,
                 extent=[-cx - 0.5, N - cx - 0.5, N - cy - 0.5, -cy - 0.5])
    ax[0].set_xlim(-w, w); ax[0].set_ylim(w, -w)
    ang = np.deg2rad(-35)
    for k, lam in enumerate(LAMS):
        r = 35 * lam / LAMS[0]
        ax[0].plot(r * np.cos(ang), r * np.sin(ang), "o", ms=5, color=LCOL[k], mec="white", mew=0.6)
    ax[0].add_patch(Circle((0, 0), 35, fill=False, ls=":", color="white", lw=0.8))
    ax[0].text(-w + 3, w - 5, L["streak"], color="white", fontsize=8.5, **Fk)
    ax[0].set_title(L["pattern"], fontsize=10, **Fk)
    ax[0].set_xlabel("px", fontsize=9); ax[0].set_ylabel("px", fontsize=9)
    for i, (d, key) in enumerate(((a, "nl1"), (b, "nl7")), 1):
        O = d["object"] if d["object"].ndim == 2 else d["object"][0]
        ph = deramp(crop(O))
        show_phase(ax[i], ph, L[key] + "\n" + L["err_fmt"].format(e=d["error"][-1]), Fk, lim=0.35)
        ax[i].plot([30, 30 + 100e-6 / d["dxo"]], [570, 570], color="white", lw=3)
        ax[i].text(30, 555, "100 µm", color="white", fontsize=9)
    fig.tight_layout()
    save(fig, L, "fig1-data.png")


# ── 그림 2: 합성 — 파장마다 제 시편을 되찾는가 ─────────────────────────────

def residual_phase(t, r, k):
    """되찾은 파장 k 의 위상에서 공통 무늬·상수·기울기를 회귀로 뺀 나머지(표지만 남는다)."""
    Ot, Or = t["object"], np.asarray(r["object"])
    No = Ot.shape[-1]
    c = No // 2
    s = C.eval_synth(t, r)["global_shift"]
    Or = np.roll(Or, (-s[0], -s[1]), axis=(-2, -1))
    yy, xx = np.mgrid[:No, :No]
    m0 = ((yy - t["markers"][0][0]) ** 2 + (xx - t["markers"][0][1]) ** 2) < 15 ** 2
    tex = np.angle(Ot[0] * np.exp(-1j * 0.6 * m0)) * t["spectral"][0] / t["spectral"][k]
    sl = (slice(c - 300, c + 300),) * 2
    g = np.vdot(Ot[k][sl], Or[k][sl])
    ph = np.angle(Or[k] * np.conj(g / abs(g)))[sl]
    X = np.stack([tex[sl].ravel(), np.ones(ph.size), (yy[sl].ravel() - c) / 300, (xx[sl].ravel() - c) / 300], 1)
    coef, *_ = np.linalg.lstsq(X, ph.ravel(), rcond=None)
    return ph - (X @ coef).reshape(ph.shape)


def fig2(L):
    tpath = os.path.join(C.SYNTH, "poly7_s0_truth.npz")
    runs = [(n, C.run(n)) for n in ("synth_s0_fix", "synth_s0_nocoup", "synth_s0_trueprobe")]
    if not os.path.exists(tpath) or any(r is None for _, r in runs):
        print("  그림2: 입력 없음 — 건너뜀"); return
    t = dict(np.load(tpath))
    Fk = L["font"]
    fig = plt.figure(figsize=(14, 9.4))
    gs = fig.add_gridspec(2, 3, height_ratios=[1, 0.95])
    ax0 = fig.add_subplot(gs[0, 0])
    c = t["object"].shape[-1] // 2
    ph = np.angle(t["object"][0][c - 300:c + 300, c - 300:c + 300])
    ax0.imshow(ph, cmap="gray", vmin=-1.5, vmax=1.5)
    for k, (my, mx) in enumerate(t["markers"]):
        y, x = my - (c - 300), mx - (c - 300)
        ax0.add_patch(Circle((x, y), 24, fill=False, color=LCOL[k], lw=1.6))
        ax0.text(x + 27, y + 4, f"{LAMS[k]:.0f}", color=LCOL[k], fontsize=8.5, fontweight="bold")
    ax0.set_title(L["truth"], fontsize=10, **Fk); ax0.set_xticks([]); ax0.set_yticks([])
    tp = runs[2][1]
    for j, k in enumerate((0, 6), 1):
        ax = fig.add_subplot(gs[0, j])
        res = residual_phase(t, tp, k)
        ax.imshow(res, cmap="RdBu_r", vmin=-0.6, vmax=0.6)
        for kk, (my, mx) in enumerate(t["markers"]):
            ax.add_patch(Circle((mx - (c - 300), my - (c - 300)), 24, fill=False, color=LCOL[kk], lw=1.0, ls="--"))
        ax.set_title(L["rec_fmt"].format(l=LAMS[k]) + f"\n({L['case_true']})", fontsize=10, **Fk)
        ax.set_xticks([]); ax.set_yticks([])
    for j, ((name, r), key) in enumerate(zip(runs, ("case_default", "case_nocoup", "case_true"))):
        ax = fig.add_subplot(gs[1, j])
        A = C.eval_synth(t, r)["A"]
        im = ax.imshow(A, cmap="RdBu_r", vmin=-1, vmax=1)
        for (i, jj), v in np.ndenumerate(A):
            ax.text(jj, i, f"{v:.2f}", ha="center", va="center", fontsize=7, color="black")
        ax.set_xticks(range(7)); ax.set_xticklabels([f"{x:.0f}" for x in LAMS], fontsize=7.5, rotation=45)
        ax.set_yticks(range(7)); ax.set_yticklabels([f"{x:.0f}" for x in LAMS], fontsize=7.5)
        ax.set_xlabel(L["mat_x"], fontsize=9, **Fk)
        if j == 0:
            ax.set_ylabel(L["mat_y"], fontsize=9, **Fk)
        ax.set_title(L[key], fontsize=10, **Fk)
    fig.colorbar(im, ax=fig.axes[-3:], shrink=0.8, pad=0.02)
    save(fig, L, "fig2-synthetic.png")


# ── 그림 3: 버그 — 오차 곡선과 고친 결과 ───────────────────────────────────

def fig3(L):
    names = [("official_nl7_100_gpu", "c_bug", RED, "-"), ("fixed_nl7_100", "c_fix", BLUE, "-"),
             ("probe_2step_30", "c_first_bug", ORANGE, "--"), ("first_fixed_100", "c_first_fix", GREEN, "--"),
             ("fixed_nl1_100", "c_nl1", GREY, ":")]
    rs = {n: C.run(n) for n, *_ in names}
    if any(v is None for v in rs.values()):
        print("  그림3: 입력 없음 — 건너뜀", [n for n, v in rs.items() if v is None]); return
    Fk = L["font"]
    fig = plt.figure(figsize=(14, 8.6))
    gs = fig.add_gridspec(2, 7, height_ratios=[1.25, 0.7])
    ax = fig.add_subplot(gs[0, :3])
    for n, key, col, ls in names:
        e = rs[n]["error"]
        ax.semilogy(np.arange(1, len(e) + 1), e, ls, color=col, lw=1.8, label=L[key])
    ax.set_xlabel(L["iter"], **Fk); ax.set_ylabel(L["err"], **Fk)
    ax.legend(prop=L["legend"], fontsize=8.5, loc="center right", bbox_to_anchor=(1.0, 0.45))
    ax.grid(alpha=0.3, which="both")
    a2 = fig.add_subplot(gs[0, 3:5])
    a2.imshow(np.abs(rs["official_nl7_100_gpu"]["probe"][0]), cmap="magma")
    a2.set_title(L["bug_obj"], fontsize=10, **Fk); a2.set_xticks([]); a2.set_yticks([])
    a2 = fig.add_subplot(gs[0, 5:7])
    show_phase(a2, deramp(crop(rs["fixed_nl7_100"]["object"][0])), L["fix_obj"], Fk, lim=0.35)
    P7 = rs["fixed_nl7_100"]["probe"]
    vmax = np.abs(P7).max()
    for k in range(7):
        a3 = fig.add_subplot(gs[1, k])
        a3.imshow(np.abs(P7[k]), cmap="magma", vmax=vmax)
        a3.set_title(L["probe_fmt"].format(l=LAMS[k]), fontsize=9)
        a3.set_xticks([]); a3.set_yticks([])
    fig.tight_layout()
    save(fig, L, "fig3-bug.png")


# ── 그림 4: POCT 원리 ───────────────────────────────────────────────────

def fig4(L):
    Fk = L["font"]
    fig, ax = plt.subplots(1, 3, figsize=(15, 4.4))
    lam51 = P.uniform_k(708.8, 802.8, 51)
    layers = [(0, 1.0), (10, 0.7)]
    k = P.k_of(lam51)
    s = P.field(lam51, layers, 1.5)
    kk = np.linspace(k.min(), k.max(), 2000)
    lamf = 1e3 / kk
    ax[0].plot(kk, P.field(lamf, layers, 1.5).real, color=GREY, lw=0.8)
    ax[0].plot(k, s.real, "o", ms=3.5, color=BLUE)
    ax[0].set_xlabel(L["k"], **Fk); ax[0].set_ylabel(L["re"], **Fk); ax[0].set_title(L["sig"], fontsize=10, **Fk)
    z, p = P.depth_profile(lam51, s, 1.5, z=np.linspace(-10, 25, 3501))
    ax[1].plot(z, p, color=BLUE)
    for zz, _ in layers:
        ax[1].axvline(zz, color=RED, ls=":", lw=1)
    ax[1].set_xlabel(L["z"], **Fk); ax[1].set_ylabel(L["prof"], **Fk); ax[1].set_title(L["two"], fontsize=10, **Fk)
    zz = np.linspace(-6, 6, 4001)
    for lams, n, key, col in ((lam51, 1.5, "c51", BLUE), (P.uniform_k(708.8, 851.3, 49), 1.38, "c49", GREEN),
                              (P.BRAIN7, 1.38, "c7", ORANGE)):
        z, p = P.depth_profile(lams, P.field(lams, [(0, 1.0)], n), n, z=zz)
        ax[2].plot(z, p, color=col, lw=1.6, ls="--" if key == "c7" else "-", label=L[key].format(w=P.fwhm(z, p)))
    ax[2].set_xlabel(L["z"], **Fk); ax[2].set_title(L["single"], fontsize=10, **Fk)
    ax[2].legend(prop=L["legend"], fontsize=8, loc="upper right")
    for a in ax:
        a.grid(alpha=0.3)
    fig.tight_layout()
    save(fig, L, "fig4-poct.png")


# ── 그림 5: 일곱 파장의 깊이와 실측의 파장별 어긋남 ──────────────────────────

def fig5(L):
    Fk = L["font"]
    fig, ax = plt.subplots(2, 2, figsize=(13.5, 9))
    lam49 = P.uniform_k(708.8, 851.3, 49)
    rng = P.unambiguous_range(P.BRAIN7, 1.38)
    for a, d, key in ((ax[0, 0], 5, "fold5"), (ax[0, 1], 20, "fold20")):
        layers = [(0, 1.0), (d, 0.7)]
        zz = np.linspace(-15, 30, 4501)
        for lams, col, lab, ls in ((lam49, GREEN, "49", "-"), (P.BRAIN7, ORANGE, "7", "--")):
            z, p = P.depth_profile(lams, P.field(lams, layers, 1.38), 1.38, z=zz)
            a.plot(z, p, ls, color=col, lw=1.5, label=f"{lab} λ")
        for zz0, _ in layers:
            a.axvline(zz0, color=RED, ls=":", lw=1)
        a.axvspan(-rng / 2, rng / 2, color=ORANGE, alpha=0.08, label=L["range_fmt"].format(r=rng / 2))
        a.set_xlabel(L["z"], **Fk); a.set_title(L[key], fontsize=10, **Fk); a.grid(alpha=0.3)
        a.legend(prop=L["legend"], fontsize=8, loc="upper right")
    ax[0, 0].set_ylabel(L["prof"], **Fk)
    real, nocom, syn = C.run("fixed_nl7_100"), C.run("fixed_nl7_nocom"), C.run("synth_s0_fix")
    if real is None or nocom is None or syn is None:
        print("  그림5 아래: 입력 없음 — 위만 그림")
    else:
        for d, key, col, mk in ((real, "s_real", BLUE, "o"), (nocom, "s_nocom", PURPLE, "s"), (syn, "s_syn", GREY, "^")):
            s = C.shifts_vs(d["object"])
            ax[1, 0].plot(LAMS, s[:, 1], mk + "-", color=col, label=L[key])
        ax[1, 0].axhline(0, color="black", lw=0.6)
        ax[1, 0].set_xlabel(L["lam"], **Fk); ax[1, 0].set_ylabel(L["shift"], **Fk)
        ax[1, 0].set_title(L["shift_t"], fontsize=10, **Fk); ax[1, 0].grid(alpha=0.3)
        ax[1, 0].legend(prop=L["legend"], fontsize=8.5)
        O = C.register(real["object"])
        dp = deramp(crop(O[-1] * np.conj(O[0]), 250))
        im = ax[1, 1].imshow(dp, cmap="RdBu_r", vmin=-0.3, vmax=0.3)
        ax[1, 1].set_title(L["dphi"], fontsize=10, **Fk); ax[1, 1].set_xticks([]); ax[1, 1].set_yticks([])
        fig.colorbar(im, ax=ax[1, 1], shrink=0.85)
    fig.tight_layout()
    save(fig, L, "fig5-seven.png")


if __name__ == "__main__":
    for lang, L in L10N.items():
        print(f"[{lang}] {L['dir']}")
        for f in (fig1, fig2, fig3, fig4, fig5):
            f(L)
