"""논문 리뷰 1편 그림(한국어판·영문판). 캡션은 본문에 둔다.

입력: study.py 가 만든 results.npz. 그림은 모두 독자 계산이며 논문의 그림을 옮기지 않았다.
실행: python study.py && python generate_figures.py
"""
import os

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import Arc, FancyArrowPatch, Rectangle

from rcwa_conical import UPPER9
from study import metrics

SLUG = "paper-review-ocd-azimuth-rcwa"
HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.join(HERE, "..", "..", "assets", "img", "posts", SLUG)
_have = {f.name for f in font_manager.fontManager.ttflist}
KNAME = next((n for n in ("AppleGothic", "Malgun Gothic", "NanumGothic") if n in _have), None)
BLUE, RED, GREY, GREEN, ORANGE = "#2f6690", "#c8553d", "#555555", "#6a994e", "#dd8a2c"
SI_C, LINE_C = "#c9c9c9", "#8a8fa3"
plt.rcParams["axes.unicode_minus"] = False

L10N = {
    "ko": dict(
        dir=BASE, font=KNAME,
        sec="(a) 단면: 주기 $p$ = 100 nm, 선폭 CD = 30 nm, 높이 $h$ = 60 nm",
        top="(b) 위에서 본 모습: 방위각 $\\phi$",
        si="실리콘 기판", line="실리콘 선", air="공기", inc="입사광 $\\theta$ = 65°",
        plane="입사면", lines_dir="선 방향 ($y$)",
        p0="$\\phi$ = 0°: 입사면이 선에 수직", p90="$\\phi$ = 90°: 입사면이 선과 나란함",
        m0="$\\phi$ = 0°\n입사면 = 거울면", m45="$\\phi$ = 45°\n거울면 아님", m90="$\\phi$ = 90°\n입사면 = 거울면",
        offmax="비대각 블록 원소의 최댓값", phi="방위각 $\\phi$ (°)", absm="max |$m_{ij}$|",
        wl="파장 (nm)",
        sa="(a) 논문 식 (1)의 감도, 각자 최댓값으로 정규화", sb="(b) 선폭 감도를 두 블록으로 나눔",
        cd="선폭(CD)", ht="높이", pre="양산 기본값 45°",
        diag="대각 블록 원소 5개", off="비대각 블록 원소 4개", tot="합 (논문 식 (1))",
        sens="감도 (상대값)", sens_raw="감도",
        ra="(a) 선폭과 높이 신호의 닮음", rho="닮음 $\\rho$ (코사인)",
        rb_cd="(b) 선폭: 45° 대비 배율 (클수록 좋음)", rb_h="(c) 높이: 45° 대비 배율 (클수록 좋음)",
        gain="45° 대비 배율",
        gS="식 (1) 감도", g1="정밀도, 그 파라미터만 풀 때", g2="정밀도, 둘을 함께 풀 때",
    ),
    "en": dict(
        dir=os.path.join(BASE, "en"), font=None,
        sec="(a) Cross-section: pitch $p$ = 100 nm, CD = 30 nm, height $h$ = 60 nm",
        top="(b) Top view: azimuth $\\phi$",
        si="Silicon substrate", line="Silicon line", air="Air", inc="Incident $\\theta$ = 65°",
        plane="Plane of incidence", lines_dir="Line direction ($y$)",
        p0="$\\phi$ = 0°: plane normal to the lines", p90="$\\phi$ = 90°: plane along the lines",
        m0="$\\phi$ = 0°\nplane = mirror", m45="$\\phi$ = 45°\nnot a mirror", m90="$\\phi$ = 90°\nplane = mirror",
        offmax="Largest off-diagonal-block element", phi="Azimuth $\\phi$ (deg)", absm="max |$m_{ij}$|",
        wl="Wavelength (nm)",
        sa="(a) Sensitivity of Eq. (1), each scaled to its maximum", sb="(b) CD sensitivity split into two blocks",
        cd="CD", ht="Height", pre="Production default 45°",
        diag="5 diagonal-block elements", off="4 off-diagonal-block elements", tot="Sum (Eq. (1))",
        sens="Sensitivity (relative)", sens_raw="Sensitivity",
        ra="(a) Similarity of the CD and height signals", rho="Similarity $\\rho$ (cosine)",
        rb_cd="(b) CD: ratio to 45° (higher is better)", rb_h="(c) Height: ratio to 45° (higher is better)",
        gain="Ratio to 45°",
        gS="Eq. (1) sensitivity", g1="Precision, this parameter alone", g2="Precision, both fitted together",
    ),
}


def ff(L):
    return {"fontfamily": L["font"]} if L["font"] else {}


def lp(L, size=8.5):
    return {"family": L["font"], "size": size} if L["font"] else {"size": size}


def save(fig, L, name, dpi=110):
    os.makedirs(L["dir"], exist_ok=True)
    path = os.path.join(L["dir"], name)
    fig.savefig(path, dpi=dpi, bbox_inches="tight", pad_inches=0.1)
    plt.close(fig)
    print("  ", path)


def _topview(ax, phi_deg, L, title=None, mirror=None, big=False):
    """선(세로 띠)과 입사면 자취."""
    for xc in (-100, 0, 100):
        ax.add_patch(Rectangle((xc - 15, -140), 30, 280, color=LINE_C, lw=0))
    t = np.deg2rad(phi_deg)
    d = np.array([np.cos(t), np.sin(t)])
    ax.plot([-130 * d[0], 130 * d[0]], [-130 * d[1], 130 * d[1]], "--", color=RED, lw=1.6)
    ax.add_patch(FancyArrowPatch(tuple(-125 * d), tuple(-45 * d), arrowstyle="-|>", mutation_scale=14,
                                 color=RED, lw=2.0))
    ax.set_xlim(-150, 150)
    ax.set_ylim(-150, 150)
    ax.set_aspect("equal")
    ax.set_xticks([])
    ax.set_yticks([])
    if title:
        ax.set_title(title, fontsize=9.5, color=(GREEN if mirror else RED) if mirror is not None else "k", **ff(L))
    if big:
        ax.add_patch(Arc((0, 0), 120, 120, theta1=0, theta2=phi_deg, color="k", lw=1.0))
        ax.plot([0, 75], [0, 0], color="k", lw=0.8)
        ax.text(66 * np.cos(t / 2), 66 * np.sin(t / 2) + 4, "$\\phi$", fontsize=12)
        ax.annotate("", xy=(140, -132), xytext=(95, -132), arrowprops=dict(arrowstyle="->", lw=0.8))
        ax.text(142, -132, "x", fontsize=9, va="center")
        ax.annotate("", xy=(-138, -90), xytext=(-138, -135), arrowprops=dict(arrowstyle="->", lw=0.8))
        ax.text(-138, -86, "y", fontsize=9, ha="center", va="bottom")
        ax.text(118 * d[0] - 18, 118 * d[1] + 14, L["plane"], color=RED, fontsize=8.5, rotation=phi_deg,
                ha="center", va="bottom", **ff(L))


def fig1(L):
    fig, ax = plt.subplots(1, 2, figsize=(10.5, 4.2), gridspec_kw=dict(width_ratios=[1.35, 1]))
    a = ax[0]
    a.add_patch(Rectangle((-160, -40), 320, 40, color=SI_C, lw=0))
    for xc in (-100, 0, 100):
        a.add_patch(Rectangle((xc - 15, 0), 30, 60, color=LINE_C, lw=0))
    a.text(0, -22, L["si"], ha="center", va="center", fontsize=9, **ff(L))
    a.text(100, 30, L["line"], ha="center", va="center", fontsize=8, rotation=90, color="w", **ff(L))
    a.text(50, 70, L["air"], ha="center", fontsize=8.5, color=GREY, **ff(L))
    a.annotate("", xy=(-100, 86), xytext=(0, 86), arrowprops=dict(arrowstyle="<->", lw=0.9))
    a.text(-50, 90, "$p$", ha="center", va="bottom", fontsize=10)
    a.annotate("", xy=(-15, 66), xytext=(15, 66), arrowprops=dict(arrowstyle="<->", lw=0.9))
    a.text(0, 70, "CD", ha="center", va="bottom", fontsize=9)
    a.annotate("", xy=(22, 0), xytext=(22, 60), arrowprops=dict(arrowstyle="<->", lw=0.9))
    a.text(26, 30, "$h$", va="center", fontsize=10)
    th = np.deg2rad(65)
    a.add_patch(FancyArrowPatch((-150 * np.sin(th) - 60, 150 * np.cos(th) + 60), (-60, 62),
                                arrowstyle="-|>", mutation_scale=14, color=RED, lw=2))
    a.plot([-60, -60], [62, 150], ":", color=GREY, lw=0.9)
    a.text(-118, 118, L["inc"], color=RED, fontsize=9, **ff(L))
    a.set_xlim(-160, 160)
    a.set_ylim(-40, 150)
    a.set_aspect("equal")
    a.axis("off")
    a.set_title(L["sec"], fontsize=10, **ff(L))
    _topview(ax[1], 30, L, big=True)
    ax[1].set_title(L["top"], fontsize=10, **ff(L))
    ax[1].text(0, -168, L["p0"] + "\n" + L["p90"], ha="center", va="top", fontsize=8.5, **ff(L))
    save(fig, L, "fig1-geometry.png")


def fig2(L, r):
    fig = plt.figure(figsize=(11, 3.4))
    gs = fig.add_gridspec(1, 4, width_ratios=[1, 1, 1, 1.45], wspace=0.32)
    for k, (ph, key, mir) in enumerate(((0, "m0", True), (45, "m45", False), (90, "m90", True))):
        a = fig.add_subplot(gs[0, k])
        _topview(a, ph, L, title=L[key], mirror=mir)
    a = fig.add_subplot(gs[0, 3])
    off = [(0, 2), (0, 3), (1, 2), (1, 3)]
    mx = [max(np.max(np.abs(r["M0"][k][:, i, j])) for i, j in off) for k in range(len(r["PHIS"]))]
    a.plot(r["PHIS"], mx, "o-", color=BLUE, ms=4)
    a.set_xlabel(L["phi"], **ff(L))
    a.set_ylabel(L["absm"])
    a.set_xticks([0, 15, 30, 45, 60, 75, 90])
    a.grid(alpha=0.3)
    a.set_title(L["offmax"], fontsize=10, **ff(L))
    save(fig, L, "fig2-mirror.png")


def fig3(L, r):
    names = {(0, 1): "$m_{12}$", (0, 2): "$m_{13}$", (0, 3): "$m_{14}$", (1, 1): "$m_{22}$",
             (1, 2): "$m_{23}$", (1, 3): "$m_{24}$", (2, 2): "$m_{33}$", (2, 3): "$m_{34}$", (3, 3): "$m_{44}$"}
    fig, axs = plt.subplots(3, 3, figsize=(10, 7.4), sharex=True)
    cmap = plt.get_cmap("viridis")
    PH, W = r["PHIS"], r["WLS"]
    for (i, j), a in zip(UPPER9, axs.ravel()):
        for k, ph in enumerate(PH):
            a.plot(W, r["M0"][k][:, i, j], color=cmap(ph / 90), lw=1.0)
        a.set_title(names[(i, j)], fontsize=10)
        a.set_ylim(-1.05, 1.05)
        a.grid(alpha=0.25)
        bg = "#eef3f8" if (i, j) in [(0, 2), (0, 3), (1, 2), (1, 3)] else "white"
        a.set_facecolor(bg)
    for a in axs[-1]:
        a.set_xlabel(L["wl"], **ff(L))
    sm = plt.cm.ScalarMappable(cmap=cmap, norm=plt.Normalize(0, 90))
    cb = fig.colorbar(sm, ax=axs, shrink=0.8, pad=0.02)
    cb.set_label(L["phi"], **ff(L))
    cb.set_ticks([0, 15, 30, 45, 60, 75, 90])
    save(fig, L, "fig3-mueller.png")


def fig4(L, r, m):
    PH = r["PHIS"]
    fig, ax = plt.subplots(1, 2, figsize=(10.5, 3.9))
    a = ax[0]
    a.plot(PH, m["S_cd"] / m["S_cd"].max(), "o-", color=BLUE, ms=4, label=L["cd"])
    a.plot(PH, m["S_h"] / m["S_h"].max(), "s-", color=ORANGE, ms=4, label=L["ht"])
    a.axvline(45, color=GREY, ls=":", lw=1)
    a.text(46, 0.52, L["pre"], color=GREY, fontsize=8, **ff(L))
    a.set_ylim(0.4, 1.03)
    a.set_ylabel(L["sens"], **ff(L))
    a.set_title(L["sa"], fontsize=10, **ff(L))
    a.legend(prop=lp(L), loc="lower center")
    b = ax[1]
    off = [(0, 2), (0, 3), (1, 2), (1, 3)]
    sd, so = [], []
    for k in range(len(PH)):
        Mp, Mm = r["Mcp"][k], r["Mcm"][k]
        v = {(i, j): np.mean(np.abs(Mp[:, i, j] - Mm[:, i, j])) / 2 / 9 for (i, j) in UPPER9}
        so.append(sum(v[e] for e in off))
        sd.append(sum(v[e] for e in UPPER9 if e not in off))
    sd, so = np.array(sd), np.array(so)
    b.plot(PH, sd + so, "o-", color=BLUE, ms=4, label=L["tot"])
    b.plot(PH, sd, "--", color=GREEN, lw=1.6, label=L["diag"])
    b.plot(PH, so, "-.", color=RED, lw=1.6, label=L["off"])
    b.axvline(45, color=GREY, ls=":", lw=1)
    b.set_ylabel(L["sens_raw"], **ff(L))
    b.set_title(L["sb"], fontsize=10, **ff(L))
    b.legend(prop=lp(L), loc="upper left")
    for a in ax:
        a.set_xlabel(L["phi"], **ff(L))
        a.set_xticks([0, 15, 30, 45, 60, 75, 90])
        a.grid(alpha=0.3)
    save(fig, L, "fig4-sensitivity.png")


def fig5(L, r, m):
    PH = r["PHIS"]
    i45 = int(np.where(PH == 45)[0][0])
    fig, ax = plt.subplots(1, 3, figsize=(13, 3.9))
    a = ax[0]
    a.plot(PH, m["rho"], "o-", color=GREY, ms=4)
    a.set_ylim(0, 1)
    a.set_ylabel(L["rho"], **ff(L))
    a.set_title(L["ra"], fontsize=10, **ff(L))
    for a, key, col, title in ((ax[1], "cd", BLUE, L["rb_cd"]), (ax[2], "h", ORANGE, L["rb_h"])):
        a.plot(PH, m["S_" + key] / m["S_" + key][i45], "o-", color=col, ms=4, label=L["gS"])
        a.plot(PH, m["sig1_" + key][i45] / m["sig1_" + key], "--", color=col, lw=1.8, label=L["g1"])
        a.plot(PH, m["sig2_" + key][i45] / m["sig2_" + key], "-", color=col, lw=2.6, alpha=0.5, label=L["g2"])
        a.axhline(1, color=GREY, lw=0.8)
        a.set_ylim(0.4, 1.45)
        a.set_ylabel(L["gain"], **ff(L))
        a.set_title(title, fontsize=10, **ff(L))
        a.legend(prop=lp(L, 8), loc="lower center")
    for a in ax:
        a.axvline(45, color=GREY, ls=":", lw=1)
        a.set_xlabel(L["phi"], **ff(L))
        a.set_xticks([0, 15, 30, 45, 60, 75, 90])
        a.grid(alpha=0.3)
    fig.tight_layout()
    save(fig, L, "fig5-joint-fit.png")


if __name__ == "__main__":
    os.chdir(HERE)
    r = np.load("results.npz")
    m = metrics(r)
    for lang, L in L10N.items():
        print(lang)
        fig1(L)
        fig2(L, r)
        fig3(L, r)
        fig4(L, r, m)
        fig5(L, r, m)
