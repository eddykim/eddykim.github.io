"""계산 이미징과 타이코그래피 17편 그림 (한국어판·영문판). 캡션은 본문에 둔다.

입력: PTY17_RUNS 의 results17.json, fig17.npz (results17.py 가 만든다). GPU 는 쓰지 않는다.
돌리는 법(winpc, 코드 폴더에서):
  set PTY17_RUNS=E:/repo_ptycho/runs17&& E:\\repo_ptycho\\.venv\\Scripts\\python.exe generate_figures.py
"""
import json
import os
import sys

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker
from matplotlib import font_manager
from matplotlib.patches import Rectangle, FancyArrowPatch, Ellipse, Arc, Polygon

if "PTY17_RUNS" not in os.environ:
    sys.exit("PTY17_RUNS 를 주세요")
RUNS = os.environ["PTY17_RUNS"]
SLUG = "ptycho-near-field-tomography-bragg"
BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "img", "posts", SLUG)
_have = {f.name for f in font_manager.fontManager.ttflist}
KNAME = next((n for n in ("AppleGothic", "Malgun Gothic", "NanumGothic") if n in _have), None)
BLUE, RED, GREY, GREEN, ORANGE, PURPLE = "#2f6690", "#c8553d", "#555555", "#6a994e", "#dd8a2c", "#7b5ea7"
plt.rcParams["axes.unicode_minus"] = False

L10N = {
    "ko": dict(
        dir=BASE, font=KNAME,
        s_far="(가) 먼 장 (앞 편들)", s_near="(나) 근접장", s_tomo="(다) 타이코-토모그래피", s_bragg="(라) 브래그",
        beam="빔", obj="시편", det="검출기", diff="확산판", fft="먼 거리: 푸리에 변환", fres="가까이: 거리 z 만큼 전파",
        rot="각도마다 투영", crys="결정", gu="위상 = G·u", far_note="얇은 시편, 이차원 투과",
        I_plane="평면파 조명의 패턴 한 장", I_strong="확산판 조명의 패턴 한 장", P_amp="시편에 닿는 확산판 조명 (진폭)",
        npos="주사 위치 수", err="시편 오차", plane="평면파", diffuser="확산판", res="데이터 잔차",
        band_x="공간 주파수 (화소$^{-1}$)", band_y="띠별 오차 (위치 16개)",
        truth="참값 (위상)", rk_plane="평면파, 프로브 앎", rk_diff="확산판, 프로브 앎",
        ru_flat="프로브 모름, 평평한 출발", ru_05="프로브 모름, 참값 + 0.5 rad 섞음",
        start="출발 프로브", starts=["참값\n+0.25", "+0.5", "+1.0", "+1.5", "+2.0", "빈 빔", "평평"],
        e_lab="오차 {e:.3f}",
        side="팬텀 세로 단면", tz="참값 (패드 층)", t_raw="보정 없음", t_fixed="상수·기울기 제거",
        t_al="+ 질량 중심 정렬", t_id="참 투영", nang="각도 수", vol_err="부피 오차", crowther="크라우더 기준",
        ramp="공기로 잰 시편 기울기 (rad/화소)", tilt="빔 기울기 (rad/화소)", ang="각도 (°)", perr="투영 오차 (정렬 뒤)",
        b_t1="참값 위상, G ∥ x", b_r1="복원 위상, G ∥ x", b_t2="참값 위상, G ∥ y", b_r2="복원 위상, G ∥ y",
        rows=["참값", "프로브 앎", "프로브 모름\n(기준 영역 가정)"], strain=[r"$\varepsilon_{xx}$", r"$\varepsilon_{yy}$", r"$\varepsilon_{xy}$"], e4=r"$\times 10^{-4}$",
        w_proj="두꺼운 시편의 투영 (펼친 값)", w_wrap="측정되는 위상 (감김)", w_true="참값 조각",
        w_rec="감긴 투영으로 역투영", w_g1="전위 둘레, G ∥ b", w_g2="전위 둘레, G ⊥ b", turn="감김 수 {n}",
        near_lo=0.0, rad="rad"),
    "en": dict(
        dir=os.path.join(BASE, "en"), font=None,
        s_far="(a) Far field (earlier posts)", s_near="(b) Near field", s_tomo="(c) Ptycho-tomography", s_bragg="(d) Bragg",
        beam="Beam", obj="Specimen", det="Detector", diff="Diffuser", fft="far: Fourier transform", fres="close: propagate by z",
        rot="projection per angle", crys="Crystal", gu="phase = G·u", far_note="thin specimen, 2D transmission",
        I_plane="One pattern, plane-wave illumination", I_strong="One pattern, diffuser illumination", P_amp="Diffuser illumination at the specimen (amplitude)",
        npos="Scan positions", err="Specimen error", plane="Plane wave", diffuser="Diffuser", res="Data residual",
        band_x="Spatial frequency (pixel$^{-1}$)", band_y="Error per band (16 positions)",
        truth="Truth (phase)", rk_plane="Plane wave, probe known", rk_diff="Diffuser, probe known",
        ru_flat="Probe unknown, flat start", ru_05="Probe unknown, truth + 0.5 rad",
        start="Starting probe", starts=["truth\n+0.25", "+0.5", "+1.0", "+1.5", "+2.0", "empty\nbeam", "flat"],
        e_lab="error {e:.3f}",
        side="Phantom, vertical section", tz="Truth (pad layer)", t_raw="No correction", t_fixed="Offset, ramp removed",
        t_al="+ alignment", t_id="True projections", nang="Number of angles", vol_err="Volume error", crowther="Crowther criterion",
        ramp="Specimen ramp measured in air (rad/pixel)", tilt="Beam tilt (rad/pixel)", ang="Angle (°)", perr="Projection error (after alignment)",
        b_t1="True phase, G ∥ x", b_r1="Recovered phase, G ∥ x", b_t2="True phase, G ∥ y", b_r2="Recovered phase, G ∥ y",
        rows=["Truth", "Probe known", "Probe unknown\n(reference region)"], strain=[r"$\varepsilon_{xx}$", r"$\varepsilon_{yy}$", r"$\varepsilon_{xy}$"], e4=r"$\times 10^{-4}$",
        w_proj="Projection of a thick specimen (unwrapped)", w_wrap="Measured phase (wrapped)", w_true="True slice",
        w_rec="Back-projected from wrapped phase", w_g1="Around the dislocation, G ∥ b", w_g2="Around the dislocation, G ⊥ b", turn="winding number {n}",
        near_lo=0.5, rad="rad"),  # (b) 영문 라벨이 길어 시편·검출기 글자가 붙지 않게 확산판·검출기 라벨을 내린다
}


def fp(L, size=9):
    return {"family": L["font"], "size": size} if L["font"] else {"size": size}


def save(fig, L, name, dpi=110):
    os.makedirs(L["dir"], exist_ok=True)
    path = os.path.join(L["dir"], name)
    fig.savefig(path, dpi=dpi, bbox_inches="tight", pad_inches=0.1)
    plt.close(fig)
    print("  ", path)


def img(ax, a, title, L, cmap="gray", vmin=None, vmax=None, size=9):
    h = ax.imshow(a, cmap=cmap, vmin=vmin, vmax=vmax, interpolation="nearest")
    ax.set_title(title, **fp(L, size))
    ax.set_xticks([])
    ax.set_yticks([])
    return h


def txt(ax, x, y, s, L, size=8.5, **kw):
    ax.text(x, y, s, **fp(L, size), **kw)


def arrow(ax, x0, y0, x1, y1, color=GREY, lw=1.4):
    ax.add_patch(FancyArrowPatch((x0, y0), (x1, y1), arrowstyle="-|>", mutation_scale=11, color=color, lw=lw))


# ---------------------------------------------------------------- 그림 1: 세 배치
def fig1(L):
    fig, axs = plt.subplots(1, 4, figsize=(11, 2.9))
    for ax in axs:
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 6)
        ax.set_aspect("equal")
        ax.axis("off")

    def beam(ax, x0, x1, y=3, w=0.9):
        ax.add_patch(Rectangle((x0, y - w / 2), x1 - x0, w, fc="#cfe3f3", ec="none"))

    def plate(ax, x, label, color="#888888", h=2.6, y=3, w=0.22, ldy=0.0):
        ax.add_patch(Rectangle((x - w / 2, y - h / 2), w, h, fc=color, ec="none"))
        txt(ax, x, y - h / 2 - 0.45 - ldy, label, L, ha="center", va="top", size=8)

    # (가) 먼 장
    ax = axs[0]
    beam(ax, 0.3, 2.6)
    ax.add_patch(Polygon([[2.6, 3.45], [9.0, 5.0], [9.0, 1.0], [2.6, 2.55]], fc="#e6f0f8", ec="none"))
    plate(ax, 2.6, L["obj"], "#555555")
    plate(ax, 9.2, L["det"], "#222222", h=4.2)
    arrow(ax, 3.2, 3.0, 8.6, 3.0)
    txt(ax, 5.9, 3.25, L["fft"], L, ha="center", va="bottom", size=8)
    txt(ax, 5.0, 5.65, L["far_note"], L, ha="center", size=8, color=GREY)
    ax.set_title(L["s_far"], **fp(L, 10))
    # (나) 근접장
    ax = axs[1]
    beam(ax, 0.3, 5.0, w=1.6)
    for k in range(9):
        yy = 2.2 + 0.2 * k
        ax.plot([1.6, 1.85, 1.6], [yy, yy + 0.1, yy + 0.2], color=PURPLE, lw=1.2)
    txt(ax, 1.7, 1.1 - L["near_lo"], L["diff"], L, ha="center", va="top", size=8, color=PURPLE)
    plate(ax, 3.2, L["obj"], "#555555")
    plate(ax, 5.0, L["det"], "#222222", ldy=L["near_lo"])
    ax.annotate("", xy=(5.0, 4.6), xytext=(3.2, 4.6), arrowprops=dict(arrowstyle="<->", color=RED, lw=1.4))
    txt(ax, 4.1, 4.85, L["fres"], L, ha="center", va="bottom", size=8, color=RED)
    ax.set_title(L["s_near"], **fp(L, 10))
    # (다) 타이코-토모
    ax = axs[2]
    beam(ax, 0.3, 2.4)
    ax.add_patch(Polygon([[3.8, 3.45], [9.0, 5.0], [9.0, 1.0], [3.8, 2.55]], fc="#e6f0f8", ec="none"))
    ax.add_patch(Rectangle((2.6, 1.6), 1.2, 2.8, fc="#bbbbbb", ec=GREY))
    ax.add_patch(Ellipse((3.2, 4.4), 1.2, 0.45, fc="#d5d5d5", ec=GREY))
    ax.add_patch(Ellipse((3.2, 1.6), 1.2, 0.45, fc="#bbbbbb", ec=GREY))
    ax.add_patch(Arc((3.2, 5.05), 1.9, 0.7, theta1=200, theta2=340, color=RED, lw=1.6))
    arrow(ax, 4.0, 4.82, 4.12, 4.98, color=RED)
    txt(ax, 3.2, 5.45, "θ", L, ha="center", size=10, color=RED)
    txt(ax, 3.2, 1.05, L["obj"], L, ha="center", va="top", size=8)
    plate(ax, 9.2, L["det"], "#222222", h=4.2)
    txt(ax, 6.5, 3.2, L["rot"], L, ha="center", va="bottom", size=8, color=RED)
    ax.set_title(L["s_tomo"], **fp(L, 10))
    # (라) 브래그
    ax = axs[3]
    th = np.deg2rad(22)
    ax.add_patch(Rectangle((2.6, 1.2), 3.2, 0.9, fc="#d8c9a3", ec=GREY))
    for k in range(1, 8):
        ax.plot([2.6 + 0.4 * k] * 2, [1.2, 2.1], color="#9c8a5c", lw=0.6)
    for k in range(1, 3):
        ax.plot([2.6, 5.8], [1.2 + 0.3 * k] * 2, color="#9c8a5c", lw=0.6)
    txt(ax, 4.2, 0.95, L["crys"], L, ha="center", va="top", size=8)
    x0, y0 = 4.2, 2.1
    arrow(ax, x0 - 3.6 * np.cos(th), y0 + 3.6 * np.sin(th), x0 - 0.1, y0 + 0.05, color="#5d9bd0", lw=2.2)
    arrow(ax, x0 + 0.1, y0 + 0.05, x0 + 3.6 * np.cos(th), y0 + 3.6 * np.sin(th), color="#5d9bd0", lw=2.2)
    xd, yd = x0 + 4.1 * np.cos(th), y0 + 4.1 * np.sin(th)
    ax.add_patch(Polygon([[xd - 0.9 * np.sin(th) - 0.1, yd + 0.9 * np.cos(th)], [xd + 0.9 * np.sin(th) - 0.1, yd - 0.9 * np.cos(th)],
                          [xd + 0.9 * np.sin(th) + 0.1, yd - 0.9 * np.cos(th)], [xd - 0.9 * np.sin(th) + 0.1, yd + 0.9 * np.cos(th)]],
                         fc="#222222", ec="none"))
    txt(ax, xd + 0.3, yd - 1.25, L["det"], L, ha="center", va="top", size=8)
    txt(ax, 4.2, 4.6, L["gu"], L, ha="center", size=9, color=RED)
    ax.set_title(L["s_bragg"], **fp(L, 10))
    fig.tight_layout(w_pad=0.4)
    save(fig, L, "fig1-setups.png")


# ---------------------------------------------------------------- 그림 2: 근접장 패턴과 위치 수
def fig2(L, R, F):
    fig = plt.figure(figsize=(10, 6.6))
    gs = fig.add_gridspec(2, 6, height_ratios=[1, 0.95], hspace=0.35, wspace=0.9)
    for k, (key, title, cmap) in enumerate([("nf_I_plane", L["I_plane"], "magma"), ("nf_I_strong", L["I_strong"], "magma"),
                                            ("nf_P_strong_amp", L["P_amp"], "gray")]):
        ax = fig.add_subplot(gs[0, 2 * k:2 * k + 2])
        a = F[key]
        img(ax, a, title, L, cmap=cmap, vmin=0, vmax=np.percentile(a, 99.5), size=8.5)
    ax = fig.add_subplot(gs[1, 0:3])
    A = R["nf"]["A"]
    ns = [1, 4, 9, 16, 25]
    for probe, col, lab in (("plane", GREY, L["plane"]), ("diffuser", PURPLE, L["diffuser"])):
        ax.plot(ns, [A[probe][str(n)]["err"]["mean"] for n in ns], "o-", color=col, label=lab)
    ax.set_yscale("log")
    ax.set_xticks(ns)
    ax.set_xlabel(L["npos"], **fp(L))
    ax.set_ylabel(L["err"], **fp(L))
    ax.legend(prop=fp(L, 8.5), frameon=False)
    ax.grid(alpha=0.3, which="both")
    ax = fig.add_subplot(gs[1, 3:6])
    for probe, col, lab in (("plane", GREY, L["plane"]), ("diffuser", PURPLE, L["diffuser"])):
        e = np.array(A[probe]["band_edges"])
        ax.plot(0.5 * (e[1:] + e[:-1]), A[probe]["band"], "o-", color=col, label=lab)
    ax.set_yscale("log")
    ax.set_xlabel(L["band_x"], **fp(L))
    ax.set_ylabel(L["band_y"], **fp(L))
    ax.legend(prop=fp(L, 8.5), frameon=False)
    ax.grid(alpha=0.3, which="both")
    save(fig, L, "fig2-nearfield.png")


# ---------------------------------------------------------------- 그림 3: 근접장 복원
def fig3(L, R, F):
    fig, axs = plt.subplots(2, 3, figsize=(10, 7.6))
    fe = R["nf"]["fig_err"]
    vmax = float(F["nf_obj"].max())
    panels = [("nf_obj", L["truth"], None), ("nf_A_plane_16", L["rk_plane"], "A_plane_16"),
              ("nf_A_diffuser_16", L["rk_diff"], "A_diffuser_16"), ("nf_B_flat", L["ru_flat"], "B_flat"),
              ("nf_B_0.5", L["ru_05"], "B_0.5")]
    for ax, (key, title, ek) in zip(axs.ravel(), panels):
        t = title if ek is None else title + "\n" + L["e_lab"].format(e=fe[ek])
        img(ax, F[key], t, L, vmin=0, vmax=vmax, size=8.5)
    ax = axs[1, 2]
    B = R["nf"]["B"]
    keys = ["0.25", "0.5", "1.0", "1.5", "2.0", "empty", "flat"]
    x = np.arange(len(keys))
    ax.bar(x - 0.2, [B[k]["err"]["mean"] for k in keys], 0.4, color=PURPLE, label=L["err"])
    ax.bar(x + 0.2, [B[k]["res"]["mean"] for k in keys], 0.4, color=ORANGE, label=L["res"])
    ax.axhline(R["nf"]["A"]["diffuser"]["16"]["err"]["mean"], color=PURPLE, ls=":", lw=1)
    ax.set_xticks(x)
    ax.set_xticklabels(L["starts"], **fp(L, 7.5))
    ax.set_xlabel(L["start"], **fp(L, 8.5))
    ax.set_yscale("log")
    ax.legend(prop=fp(L, 8), frameon=False, loc="upper left")
    ax.grid(alpha=0.3, axis="y", which="both")
    fig.tight_layout(h_pad=2.2)
    save(fig, L, "fig3-nearfield-recon.png")


# ---------------------------------------------------------------- 그림 4: 타이코-토모
def fig4(L, R, F):
    fig = plt.figure(figsize=(11, 5.4))
    gs = fig.add_gridspec(2, 6, width_ratios=[1.6, 1, 1, 1, 1, 1], height_ratios=[0.8, 1.15], hspace=0.12, wspace=0.12)
    t = R["tomo"]
    vmax = float(F["tomo_V"].max())
    ax = fig.add_subplot(gs[0, 0])
    img(ax, F["tomo_V_side"], L["side"], L, vmin=0, vmax=vmax, size=8.5)
    ax.axhline(40, color=ORANGE, lw=0.8, ls="--")
    for k, (key, title, rk) in enumerate([("tomo_V", L["tz"], None), ("tomo_raw", L["t_raw"], "raw"),
                                          ("tomo_fixed", L["t_fixed"], "fixed"), ("tomo_aligned", L["t_al"], "aligned"),
                                          ("tomo_ideal", L["t_id"], "ideal")]):
        ax = fig.add_subplot(gs[0, k + 1])
        tt = title if rk is None else title + "\n" + L["e_lab"].format(e=t["reg"][rk])
        img(ax, F[key], tt, L, vmin=0, vmax=vmax, size=8)
    gs2 = gs[1, :].subgridspec(1, 3, wspace=0.45)
    ax = fig.add_subplot(gs2[0])
    ax.plot(F["tomo_T0_n"], F["tomo_T0_err"], "o-", color=BLUE)
    ax.axvline(t["crowther"], color=RED, ls="--", lw=1)
    ax.text(t["crowther"] * 0.94, 0.45, L["crowther"], color=RED, ha="right", **fp(L, 8))
    ax.set_xscale("log")
    ax.xaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
    ax.set_xticks([23, 45, 90, 180, 360])
    ax.set_xticklabels(["23", "45", "90", "180", "360"])
    ax.set_xlabel(L["nang"], **fp(L))
    ax.set_ylabel(L["vol_err"], **fp(L))
    ax.grid(alpha=0.3)
    ax = fig.add_subplot(gs2[1])
    ax.plot(F["tomo_tilt_x"], F["tomo_ramp_x"], ".", color=GREEN, ms=4)
    ax.set_xlabel(L["tilt"], **fp(L))
    ax.set_ylabel(L["ramp"], **fp(L))
    ax.grid(alpha=0.3)
    ax = fig.add_subplot(gs2[2])
    ax.plot(F["tomo_theta"], F["tomo_perr"], ".", color=GREY, ms=4)
    bad = F["tomo_perr"] > 0.1
    ax.plot(F["tomo_theta"][bad], F["tomo_perr"][bad], "o", color=RED, ms=5, mfc="none")
    ax.set_xlabel(L["ang"], **fp(L))
    ax.set_ylabel(L["perr"], **fp(L))
    ax.set_xticks([0, 45, 90, 135, 180])
    ax.grid(alpha=0.3)
    save(fig, L, "fig4-tomo.png")


# ---------------------------------------------------------------- 그림 5: 브래그
def fig5(L, R, F):
    fig = plt.figure(figsize=(10, 8.6))
    gs = fig.add_gridspec(4, 12, height_ratios=[1, 1, 1, 1], hspace=0.28, wspace=0.6)
    Y0, Y1, X0, X1 = 28, 133, 24, 201          # 섬(세로 32–128, 가로 28–196) 둘레만
    cut = lambda a: a[Y0:Y1, X0:X1]
    core = [R["bragg"]["core"][0] - Y0, R["bragg"]["core"][1] - X0]
    incl = [R["bragg"]["incl"][0] - Y0, R["bragg"]["incl"][1] - X0]
    for k, (key, title) in enumerate([("br_ph1_t", L["b_t1"]), ("br_ph1_k", L["b_r1"]), ("br_ph2_t", L["b_t2"]), ("br_ph2_k", L["b_r2"])]):
        ax = fig.add_subplot(gs[0, 3 * k:3 * k + 3])
        a = cut(np.where(F["br_s"] > 0.5, F[key], np.nan))
        img(ax, a, title, L, cmap="twilight", vmin=-np.pi, vmax=np.pi, size=8.5)
        ax.plot(core[1], core[0], "x", color="k", ms=6, mew=1.5)
        ax.plot(incl[1], incl[0], "+", color="k", ms=7, mew=1.2)
    lim = 3e-4
    m = F["br_evalm"]
    ref = F["br_ref"]
    for r, (suf, rlab) in enumerate(zip(("t", "k", "u"), L["rows"])):
        for c, nm in enumerate(("exx", "eyy", "exy")):
            ax = fig.add_subplot(gs[r + 1, 4 * c:4 * c + 4])
            a = cut(np.where(m, F[f"br_{nm}_{suf}"], np.nan))
            h = img(ax, a / 1e-4, L["strain"][c] if r == 0 else "", L, cmap="RdBu_r", vmin=-lim / 1e-4, vmax=lim / 1e-4)
            if c == 0:
                ax.set_ylabel(rlab, **fp(L, 9))
            if suf == "u":
                ys, xs = np.nonzero(cut(ref))
                ax.add_patch(Rectangle((xs.min() - 0.5, ys.min() - 0.5), np.ptp(xs) + 1, np.ptp(ys) + 1, fill=False, ec=GREEN, lw=1.3))
    cax = fig.add_axes([0.92, 0.13, 0.012, 0.52])
    cb = fig.colorbar(h, cax=cax)
    cb.set_label(L["e4"], **fp(L, 9))
    save(fig, L, "fig5-bragg.png")


# ---------------------------------------------------------------- 그림 6: 접힘
def fig6(L, R, F):
    fig = plt.figure(figsize=(10.5, 6.4))
    gs = fig.add_gridspec(2, 3, width_ratios=[1.5, 1, 1], hspace=0.3, wspace=0.18)
    ax = fig.add_subplot(gs[0, 0])
    h = img(ax, F["thick_proj"], L["w_proj"], L, cmap="viridis", size=8.5)
    fig.colorbar(h, ax=ax, fraction=0.03, pad=0.02).set_label(L["rad"], **fp(L, 8))
    ax = fig.add_subplot(gs[1, 0])
    h = img(ax, F["thick_wrapped"], L["w_wrap"], L, cmap="twilight", vmin=-np.pi, vmax=np.pi, size=8.5)
    fig.colorbar(h, ax=ax, fraction=0.03, pad=0.02).set_label(L["rad"], **fp(L, 8))
    vmax = float(F["thick_V"].max())
    ax = fig.add_subplot(gs[0, 1])
    img(ax, F["thick_V"], L["w_true"], L, vmin=0, vmax=vmax, size=8.5)
    ax = fig.add_subplot(gs[1, 1])
    img(ax, F["thick_rec"], L["w_rec"] + "\n" + L["e_lab"].format(e=R["tomo"]["thick"]["reg_wrapped"]), L,
        vmin=-vmax, vmax=vmax, size=8.5)
    cy, cx = R["bragg"]["core"]
    rr = 22
    y0, x0 = int(cy - rr), int(cx - rr)
    for row, (key, title, wn) in enumerate([("br_ph1_t", L["w_g1"], R["bragg"]["true"]["winding_G1"]),
                                            ("br_ph2_t", L["w_g2"], R["bragg"]["true"]["winding_G2"])]):
        ax = fig.add_subplot(gs[row, 2])
        a = F[key][y0:y0 + 2 * rr, x0:x0 + 2 * rr]
        img(ax, a, title + "\n" + L["turn"].format(n=int(round(wn))), L, cmap="twilight", vmin=-np.pi, vmax=np.pi, size=8.5)
        ax.add_patch(Rectangle((cx - 10 - x0 - 0.5, cy - 10 - y0 - 0.5), 20, 20, fill=False, ec="k", lw=1.2))
    save(fig, L, "fig6-wrapping.png")


def main():
    R = json.load(open(os.path.join(RUNS, "results17.json"), encoding="utf-8"))
    F = dict(np.load(os.path.join(RUNS, "fig17.npz")))
    only = sys.argv[1:]
    for lang, L in L10N.items():
        print(lang)
        for name, fn, args in (("1", fig1, (L,)), ("2", fig2, (L, R, F)), ("3", fig3, (L, R, F)),
                               ("4", fig4, (L, R, F)), ("5", fig5, (L, R, F)), ("6", fig6, (L, R, F))):
            if not only or name in only:
                fn(*args)


if __name__ == "__main__":
    main()
