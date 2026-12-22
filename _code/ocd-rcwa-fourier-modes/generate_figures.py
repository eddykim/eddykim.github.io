"""OCD 2편 그림(한국어판·영문판). 캡션은 본문에 둔다.

입력: study.py 가 만든 results.npz. 그림은 모두 계산이나 개념도다.
실행: python study.py && python generate_figures.py
"""
import os

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import FancyArrowPatch, Rectangle

from materials import eps_si, nk_si
from rcwa_te import conv_matrix, fourier_coeffs
from study import AOI, FILL, HT, PITCH

SLUG = "ocd-rcwa-fourier-modes"
HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.join(HERE, "..", "..", "assets", "img", "posts", SLUG)
_have = {f.name for f in font_manager.fontManager.ttflist}
KNAME = next((n for n in ("AppleGothic", "Malgun Gothic", "NanumGothic") if n in _have), None)
BLUE, RED, GREY, GREEN, ORANGE = "#2f6690", "#c8553d", "#555555", "#6a994e", "#dd8a2c"
SI_C, LINE_C = "#c9c9c9", "#8a8fa3"
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["mathtext.fontset"] = "dejavusans"
S0 = np.sin(np.deg2rad(AOI))

L10N = {
    "ko": dict(
        dir=BASE, font=KNAME,
        f1a="(a) 박막: 층마다 평면파 한 쌍", f1b="(b) 격자층: 차수마다 평면파", f1c="(c) 가로 파수의 사다리",
        air="공기", film="박막", sub="기판", grat="격자층", si="Si",
        down="내려가는 파", up="올라오는 파", kxsame="모든 층에서 가로 파수가 같다",
        prop="전파", evan="감쇠", cone_air="공기에서 전파", cone_si="Si에서 전파", kx="$k_m = k_x/k_0$",
        spacing="간격 $\\lambda/P$",
        f2a="(a) 몇 항으로 합성한 $\\mathrm{Re}\\,\\varepsilon(x)$ (600 nm)", f2b="(b) 계수의 크기 $|\\varepsilon_p|$",
        f2c="(c) 합성곱 행렬 $|[\\![\\varepsilon]\\!]_{mn}|$, $M = 10$",
        x="$x$ (nm)", p="$p$", mm="$m$", nn="$n$", exact="계단(참값)", terms="{}개 항",
        f3a="(a) 격자층 모드의 $q^2$", f3b="(b) 모드의 가로 꼴 $|E_y(x)|$", f3c="(c) 기본 모드와 유효 매질의 차",
        rcwa="RCWA 고유값", closed="닫힌 분산식의 근", ema="유효 매질", line="선",
        re="$\\mathrm{Re}\\,q^2$", im="$\\mathrm{Im}\\,q^2$", mode="{} nm, 모드 {}",
        pitch="피치 (nm)", qdiff="$|q_0^2 - q^2_\\mathrm{EMA}|$", slope2="기울기 2",
        f4a="(a) 기판에서 위로 접어 올리기", f4b="(b) 차수에 따른 반사계수 오차",
        stable="접어 올리기", transfer="전달 행렬", morder="한쪽 차수 $M$", rerr="$|r_s(M) - r_s(200)|$",
        inc="입사", refl="반사 $r$", ysub="$Y = \\mathrm{diag}(q_\\mathrm{sub})$", ylay="$Y \\leftarrow$ 한 층 접기",
        ytop="$r = (Q_\\mathrm{inc} + Y)^{-1}(Q_\\mathrm{inc} - Y)\\,\\delta$", decay="감쇠하는 지수만 쓴다",
        f5a="(a) 피치 400 nm 무손실 격자의 반사 효율", f5b="(b) 기준 대상의 반사계수 크기",
        wl="파장 (nm)", eff="회절 효율", r0="0차 반사", rp1="+1차 반사", thr="+1차 문턱 762.5 nm",
        rs_own="$|r_s|$ (이 코드)", rp_ref="$|r_p|$ (1편 코드)", shade="Si 안에서 1차가 전파",
        f6a="(a) $r_s$의 수렴", f6b="(b) 기본 모드 고유값의 수렴",
        rect="직사각 선", trap="기준 대상(32 슬랩)", m3="$M^{-3}$", qerr="$|q_0^2(M) - q_0^2|$",
        f7="$|E_y|$", ord0="0차만 ($M = 0$)", ord1="3개 ($M = 1$)", ord30="61개 ($M = 30$)",
        z="깊이 $z$ (nm)", wlrow="{} nm",
    ),
    "en": dict(
        dir=os.path.join(BASE, "en"), font=None,
        f1a="(a) Thin film: one pair of plane waves per layer", f1b="(b) Grating layer: a plane wave per order",
        f1c="(c) The ladder of transverse wavenumbers",
        air="Air", film="Film", sub="Substrate", grat="Grating", si="Si",
        down="down-going", up="up-going", kxsame="same transverse wavenumber in every layer",
        prop="propagating", evan="evanescent", cone_air="propagates in air", cone_si="propagates in Si",
        kx="$k_m = k_x/k_0$", spacing="spacing $\\lambda/P$",
        f2a="(a) $\\mathrm{Re}\\,\\varepsilon(x)$ from a few terms (600 nm)", f2b="(b) Coefficient size $|\\varepsilon_p|$",
        f2c="(c) Convolution matrix $|[\\![\\varepsilon]\\!]_{mn}|$, $M = 10$",
        x="$x$ (nm)", p="$p$", mm="$m$", nn="$n$", exact="step (exact)", terms="{} terms",
        f3a="(a) $q^2$ of the grating-layer modes", f3b="(b) Transverse shape $|E_y(x)|$",
        f3c="(c) Fundamental mode minus effective medium",
        rcwa="RCWA eigenvalues", closed="roots of the closed-form dispersion", ema="effective medium", line="line",
        re="$\\mathrm{Re}\\,q^2$", im="$\\mathrm{Im}\\,q^2$", mode="{} nm, mode {}",
        pitch="Pitch (nm)", qdiff="$|q_0^2 - q^2_\\mathrm{EMA}|$", slope2="slope 2",
        f4a="(a) Folding up from the substrate", f4b="(b) Reflection error vs number of orders",
        stable="folding up", transfer="transfer matrix", morder="Orders each side $M$", rerr="$|r_s(M) - r_s(200)|$",
        inc="incident", refl="reflected $r$", ysub="$Y = \\mathrm{diag}(q_\\mathrm{sub})$", ylay="$Y \\leftarrow$ fold one layer",
        ytop="$r = (Q_\\mathrm{inc} + Y)^{-1}(Q_\\mathrm{inc} - Y)\\,\\delta$", decay="only decaying exponentials",
        f5a="(a) Reflection efficiency, lossless grating, pitch 400 nm", f5b="(b) Reflection amplitudes of the reference target",
        wl="Wavelength (nm)", eff="Diffraction efficiency", r0="0th-order reflection", rp1="+1st-order reflection",
        thr="+1st-order threshold 762.5 nm",
        rs_own="$|r_s|$ (this code)", rp_ref="$|r_p|$ (part-1 code)", shade="1st order propagates in Si",
        f6a="(a) Convergence of $r_s$", f6b="(b) Convergence of the fundamental eigenvalue",
        rect="rectangular line", trap="reference target (32 slabs)", m3="$M^{-3}$", qerr="$|q_0^2(M) - q_0^2|$",
        f7="$|E_y|$", ord0="0th order only ($M = 0$)", ord1="3 orders ($M = 1$)", ord30="61 orders ($M = 30$)",
        z="Depth $z$ (nm)", wlrow="{} nm",
    ),
}


def ff(L):
    return {"fontfamily": L["font"]} if L["font"] else {}


def lp(L, size=8.5):
    return {"family": L["font"], "size": size} if L["font"] else {"size": size}


def save(fig, L, name, dpi=110):
    os.makedirs(L["dir"], exist_ok=True)
    fig.savefig(os.path.join(L["dir"], name), dpi=dpi, bbox_inches="tight")
    plt.close(fig)


def arrow(ax, p0, p1, color, ls="-", lw=1.6):
    ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle="-|>", mutation_scale=11, color=color, lw=lw, linestyle=ls))


# ---------------------------------------------------------------------------
def fig1(L):
    fig = plt.figure(figsize=(11, 3.9))
    gs = fig.add_gridspec(1, 3, width_ratios=[1, 1.15, 1.25], wspace=0.25)

    ax = fig.add_subplot(gs[0])
    ax.add_patch(Rectangle((0, 0), 4, 1.2, color="#e7edf3"))
    ax.add_patch(Rectangle((0, -1.2), 4, 1.2, color=SI_C))
    for y, t in ((1.9, L["air"]), (0.6, L["film"]), (-0.6, L["sub"])):
        ax.text(3.9, y, t, ha="right", va="center", fontsize=9, **ff(L))
    for y0, y1 in ((2.6, 1.25), (1.15, 0.05)):
        arrow(ax, (0.6, y0), (0.6 + 0.55 * (y0 - y1), y1), BLUE)
        arrow(ax, (2.1 - 0.55 * (y0 - y1), y1), (2.1, y0), RED)
    arrow(ax, (1.0, -0.05), (1.0 + 0.4, -1.1), BLUE)
    ax.text(0.15, 2.85, L["down"], color=BLUE, fontsize=8.5, **ff(L))
    ax.text(1.75, 2.85, L["up"], color=RED, fontsize=8.5, **ff(L))
    ax.text(2.0, -1.55, L["kxsame"], ha="center", fontsize=8.5, color=GREY, **ff(L))
    ax.set_xlim(0, 4); ax.set_ylim(-1.8, 3.2); ax.axis("off")
    ax.set_title(L["f1a"], fontsize=10, **ff(L))

    ax = fig.add_subplot(gs[1])
    for i in range(5):
        ax.add_patch(Rectangle((0.2 + i * 0.9, 0), 0.9 * FILL, 1.6, color=SI_C, ec=LINE_C))
    ax.add_patch(Rectangle((0, -1.2), 4.7, 1.2, color=SI_C))
    ax.text(4.6, 2.3, L["air"], ha="right", va="center", fontsize=9, **ff(L))
    ax.text(4.6, -0.6, L["sub"], ha="right", va="center", fontsize=9, **ff(L))
    arrow(ax, (1.0, 3.0), (2.25, 1.75), BLUE)
    x0, y0 = 2.35, 1.0
    for m, ang, ls, c in ((0, -62, "-", BLUE), (1, -118, "-", GREEN), (-1, -28, "-", GREEN),
                          (2, -160, ":", GREY), (-2, -2, ":", GREY)):
        a = np.deg2rad(ang)
        ln = 1.05 if ls == "-" else 0.75
        arrow(ax, (x0, y0), (x0 + ln * np.cos(a), y0 + ln * np.sin(a)), c, ls=ls, lw=1.3)
        lx, ly = x0 + (ln + 0.28) * np.cos(a), y0 + (ln + 0.22) * np.sin(a)
        ax.text(lx, ly, f"$m={m:+d}$" if m else "$m=0$", fontsize=8, ha="center", va="center", color=c,
                bbox=dict(fc="white", ec="none", pad=0.5, alpha=0.8))
    ax.text(0.05, 2.3, L["grat"], fontsize=9, **ff(L))
    ax.set_xlim(0, 4.7); ax.set_ylim(-1.8, 3.3); ax.axis("off")
    ax.set_title(L["f1b"], fontsize=10, **ff(L))

    ax = fig.add_subplot(gs[2])
    for row, wl in enumerate((600.0, 400.0)):
        y = 1 - row
        n = nk_si(wl)[0]
        ax.add_patch(Rectangle((-n, y - 0.18), 2 * n, 0.36, color="#f1e3c8"))
        ax.add_patch(Rectangle((-1, y - 0.18), 2, 0.36, color="#cfe0ee"))
        for m in range(-3, 4):
            k = S0 - m * wl / PITCH
            if abs(k) > 13.5:
                continue
            c = BLUE if abs(k) < 1 else (ORANGE if abs(k) < n else GREY)
            ax.plot(k, y, "o", color=c, ms=6)
            ax.text(k, y + 0.27, f"{m:+d}" if m else "0", ha="center", fontsize=7.5, color=c)
        ax.text(-14.6, y, f"{wl:.0f} nm", va="center", ha="right", fontsize=9)
    ax.add_patch(Rectangle((0, 0), 0, 0, color="#cfe0ee", label=L["cone_air"]))
    ax.add_patch(Rectangle((0, 0), 0, 0, color="#f1e3c8", label=L["cone_si"]))
    ax.annotate("", xy=(S0 - 6, 1.42), xytext=(S0, 1.42), arrowprops=dict(arrowstyle="<->", color=GREY, lw=0.8))
    ax.text(S0 - 3, 1.5, L["spacing"] + " (600 nm)", ha="center", fontsize=8, color=GREY, **ff(L))
    ax.set_xlim(-14, 14); ax.set_ylim(-0.6, 1.8); ax.set_yticks([])
    ax.set_xlabel(L["kx"], fontsize=9)
    for s in ("left", "right", "top"):
        ax.spines[s].set_visible(False)
    ax.legend(loc="lower center", ncol=2, prop=lp(L, 8), frameon=False, bbox_to_anchor=(0.5, -0.02))
    ax.set_title(L["f1c"], fontsize=10, **ff(L))
    save(fig, L, "fig1-orders-ladder.png")


def fig2(L):
    e = eps_si(600.0)
    fig, axs = plt.subplots(1, 3, figsize=(12, 3.5), gridspec_kw=dict(width_ratios=[1.5, 1, 0.9]))
    x = np.linspace(-PITCH, PITCH, 2001)
    ax = axs[0]
    step = np.where(np.abs(((x + PITCH / 2) % PITCH) - PITCH / 2) < FILL * PITCH / 2, e.real, 1.0)
    ax.plot(x, step, color="k", lw=1.2, label=L["exact"])
    for pm, c in ((1, ORANGE), (5, GREEN), (30, BLUE)):
        p, cp = fourier_coeffs(e, 1.0, FILL, pm)
        val = (np.exp(1j * 2 * np.pi * np.outer(x, p) / PITCH) @ cp).real
        ax.plot(x, val, color=c, lw=1.1, label=L["terms"].format(2 * pm + 1))
    ax.set_xlabel(L["x"], fontsize=9); ax.set_ylabel("$\\mathrm{Re}\\,\\varepsilon$", fontsize=9)
    ax.legend(prop=lp(L, 8), loc="upper right", ncol=2, frameon=False)
    ax.set_ylim(-1, 19.5)
    ax.set_title(L["f2a"], fontsize=10, **ff(L))
    ax = axs[1]
    p, cp = fourier_coeffs(e, 1.0, FILL, 12)
    ax.vlines(p, 0, np.abs(cp), color=BLUE, lw=1.4); ax.plot(p, np.abs(cp), "o", color=BLUE, ms=4)
    ax.set_xlabel(L["p"], fontsize=9); ax.set_yscale("log"); ax.set_ylim(1e-2, 20)
    ax.set_title(L["f2b"], fontsize=10, **ff(L))
    ax = axs[2]
    C = np.abs(conv_matrix(e, 1.0, FILL, 10))
    im = ax.imshow(np.log10(C + 1e-3), cmap="viridis", extent=(-10.5, 10.5, 10.5, -10.5))
    ax.set_xlabel(L["nn"], fontsize=9); ax.set_ylabel(L["mm"], fontsize=9)
    cb = fig.colorbar(im, ax=ax, fraction=0.046); cb.set_label("$\\log_{10}$", fontsize=8)
    ax.set_title(L["f2c"], fontsize=10, **ff(L))
    fig.tight_layout()
    save(fig, L, "fig2-fourier-series.png")


def fig3(L, r):
    fig, axs = plt.subplots(1, 3, figsize=(12.5, 3.7), gridspec_kw=dict(width_ratios=[1.3, 1.2, 0.9]))
    ax = axs[0]
    for wl, c, mk in ((600, BLUE, "o"), (400, RED, "s")):
        q2, ex = r[f"B_q2_{wl}"], r[f"B_exact_{wl}"]
        ax.plot(q2.real, q2.imag, mk, color=c, ms=4, label=f"{wl} nm, " + L["rcwa"])
        ax.plot(ex.real, ex.imag, "o", mfc="none", mec="k", ms=10, mew=0.8)
        em = r[f"B_ema_{wl}"]
        ax.plot(em.real, em.imag, "x", color=c, ms=9, mew=1.8)
    ax.plot([], [], "o", mfc="none", mec="k", ms=9, label=L["closed"])
    ax.plot([], [], "x", color=GREY, ms=9, mew=1.8, label=L["ema"])
    ax.axvline(0, color=GREY, lw=0.8, ls="--")
    ax.text(2, 4.95, L["prop"] + " →", fontsize=8.5, **ff(L)); ax.text(-2, 4.95, "← " + L["evan"], ha="right", fontsize=8.5, **ff(L))
    ax.set_xlim(-130, 30); ax.set_ylim(-0.2, 5.3)
    ax.set_xlabel(L["re"], fontsize=9); ax.set_ylabel(L["im"], fontsize=9)
    ax.legend(prop=lp(L, 7.5), loc="upper left", frameon=False)
    ax.set_title(L["f3a"], fontsize=10, **ff(L))
    ax = axs[1]
    x = r["C_x"]
    ax.axvspan(-FILL * PITCH / 2, FILL * PITCH / 2, color=SI_C, alpha=0.6, lw=0)
    ax.text(0, 1.07, L["line"], ha="center", fontsize=8.5, **ff(L))
    for wl, j, c, ls in ((600, 0, BLUE, "-"), (400, 0, RED, "-"), (400, 1, RED, "--")):
        ax.plot(x, np.abs(r[f"C_prof_{wl}"][j]), color=c, ls=ls, lw=1.5, label=L["mode"].format(wl, j + 1))
    ax.set_xlim(-PITCH / 2, PITCH / 2); ax.set_ylim(0, 1.15)
    ax.set_xlabel(L["x"], fontsize=9)
    ax.legend(prop=lp(L, 8), loc="lower center", frameon=False)
    ax.set_title(L["f3b"], fontsize=10, **ff(L))
    ax = axs[2]
    P, d = r["B_pitches"], np.abs(r["B_fund600"] - r["B_ema_600"])
    ax.loglog(P, d, "o-", color=BLUE)
    ax.loglog(P, d[0] * (P / P[0]) ** 2, ":", color=GREY, label=L["slope2"])
    ax.set_xlabel(L["pitch"], fontsize=9); ax.set_ylabel(L["qdiff"], fontsize=9)
    ax.legend(prop=lp(L, 8), frameon=False)
    ax.set_title(L["f3c"], fontsize=10, **ff(L))
    fig.tight_layout()
    save(fig, L, "fig3-modes.png")


def fig4(L, r):
    fig, axs = plt.subplots(1, 2, figsize=(11, 3.9), gridspec_kw=dict(width_ratios=[1, 1.2]))
    ax = axs[0]
    ax.add_patch(Rectangle((0, 0), 4, 1.0, color="#e7edf3"))
    for i in range(4):
        ax.add_patch(Rectangle((0.3 + i * 1.0, 0), 0.45, 1.0, color=SI_C, ec=LINE_C))
    ax.add_patch(Rectangle((0, -1.0), 4, 1.0, color=SI_C))
    ax.text(4.1, -0.5, L["ysub"], va="center", fontsize=9)
    ax.text(4.1, 0.5, L["ylay"], va="center", fontsize=9, **ff(L))
    ax.text(4.1, 1.5, L["ytop"], va="center", fontsize=8.5)
    for y0, y1 in ((-0.55, 0.0), (0.45, 1.0)):
        arrow(ax, (3.6, y0), (3.6, y1 + 0.05), GREEN, lw=2.0)
    arrow(ax, (0.7, 2.4), (1.3, 1.1), BLUE); arrow(ax, (1.7, 1.1), (2.3, 2.4), RED)
    ax.text(0.4, 2.55, L["inc"], color=BLUE, fontsize=8.5, **ff(L)); ax.text(2.0, 2.55, L["refl"], color=RED, fontsize=8.5, **ff(L))
    ax.text(2.0, -1.4, L["decay"], ha="center", fontsize=8.5, color=GREY, **ff(L))
    ax.set_xlim(0, 7.8); ax.set_ylim(-1.7, 2.9); ax.axis("off")
    ax.set_title(L["f4a"], fontsize=10, **ff(L))
    ax = axs[1]
    M = r["D_M"]
    for wl, c in ((600, BLUE), (400, RED)):
        ax.semilogy(M, r[f"D_stable_{wl}"], "-", color=c, lw=1.5, label=f"{wl} nm, " + L["stable"])
        ax.semilogy(M, r[f"D_transfer_{wl}"], "--", marker="o", ms=3, color=c, lw=1.0, label=f"{wl} nm, " + L["transfer"])
    ax.set_xlabel(L["morder"], fontsize=9, **ff(L)); ax.set_ylabel(L["rerr"], fontsize=9)
    ax.set_ylim(1e-8, 10)
    ax.legend(prop=lp(L, 8), frameon=False, loc="lower left")
    ax.set_title(L["f4b"], fontsize=10, **ff(L))
    fig.tight_layout()
    save(fig, L, "fig4-folding.png")


def fig5(L, r):
    fig, axs = plt.subplots(1, 2, figsize=(11, 3.6))
    ax = axs[0]
    w = r["E_wl"]
    ax.plot(w, r["E_R0"], color=BLUE, lw=1.6, label=L["r0"])
    ax.plot(w, r["E_Rp1"], color=GREEN, lw=1.6, label=L["rp1"])
    ax.axvline(float(r["E_threshold"]), color=GREY, ls="--", lw=0.9, label=L["thr"])
    ax.set_xlabel(L["wl"], fontsize=9); ax.set_ylabel(L["eff"], fontsize=9)
    ax.set_xlim(600, 900); ax.set_ylim(0, 0.36)
    ax.legend(prop=lp(L, 8), frameon=False, loc="center right")
    ax.set_title(L["f5a"], fontsize=10, **ff(L))
    ax = axs[1]
    wf = r["F_wl"]
    ax.axvspan(300, 513.6, color="#f1e3c8", lw=0, label=L["shade"])
    ax.plot(wf, np.abs(r["F_rs"]), color=BLUE, lw=1.6, label=L["rs_own"])
    ax.plot(wf, np.abs(r["F_rp_ref"]), color=GREY, lw=1.2, ls="--", label=L["rp_ref"])
    ax.set_xlabel(L["wl"], fontsize=9); ax.set_xlim(300, 800); ax.set_ylim(0, 1)
    ax.legend(prop=lp(L, 8), frameon=False, loc="lower right")
    ax.set_title(L["f5b"], fontsize=10, **ff(L))
    fig.tight_layout()
    save(fig, L, "fig5-checks.png")


def fig6(L, r):
    fig, axs = plt.subplots(1, 2, figsize=(10.5, 3.7))
    ax = axs[0]
    M = r["A_M"]
    for k, c, ls, lab in (("rect_600", BLUE, "-", "rect"), ("rect_400", RED, "-", "rect"),
                          ("trap_600", BLUE, "--", "trap"), ("trap_400", RED, "--", "trap")):
        ax.loglog(M, r[f"A_{k}"], ls, marker="o", ms=3, color=c, label=f"{k[-3:]} nm, " + L[lab])
    ax.loglog(M, 2e-2 * M ** -3.0, ":", color=GREY, label=L["m3"])
    ax.set_xlabel(L["morder"], fontsize=9, **ff(L)); ax.set_ylabel("$|r_s(M) - r_s(\\mathrm{ref})|$", fontsize=9)
    ax.legend(prop=lp(L, 8), frameon=False)
    ax.set_title(L["f6a"], fontsize=10, **ff(L))
    ax = axs[1]
    Mb = r["B_M"]
    for wl, c in ((600, BLUE), (400, RED)):
        ax.loglog(Mb, r[f"B_err_{wl}"][:, 0], "o-", ms=3, color=c, label=f"{wl} nm")
    ax.loglog(Mb, 3 * Mb ** -3.0, ":", color=GREY, label=L["m3"])
    ax.set_xlabel(L["morder"], fontsize=9, **ff(L)); ax.set_ylabel(L["qerr"], fontsize=9)
    ax.legend(prop=lp(L, 8), frameon=False)
    ax.set_title(L["f6b"], fontsize=10, **ff(L))
    fig.tight_layout()
    save(fig, L, "fig6-convergence.png")


def fig7(L, r):
    x, z = r["G_x"], r["G_z"]
    zs = (z >= -40) & (z <= 160)
    fig, axs = plt.subplots(2, 3, figsize=(11, 7.4), sharex=True, sharey=True)
    for i, wl in enumerate((600, 400)):
        vmax = max(np.abs(r[f"G_{wl}_{M}"][zs]).max() for M in (0, 1, 30))
        for j, (M, key) in enumerate(((0, "ord0"), (1, "ord1"), (30, "ord30"))):
            ax = axs[i, j]
            im = ax.pcolormesh(x, z[zs], np.abs(r[f"G_{wl}_{M}"][zs]), cmap="magma", vmin=0, vmax=vmax, shading="auto")
            for xc in (-PITCH, 0.0, PITCH):
                ax.add_patch(Rectangle((xc - FILL * PITCH / 2, 0), FILL * PITCH, HT, fill=False, ec="w", lw=0.8))
            ax.axhline(HT, color="w", lw=0.8)
            ax.set_xlim(-PITCH, PITCH); ax.set_ylim(160, -40); ax.set_aspect("equal")
            if i == 0:
                ax.set_title(L[key], fontsize=10, **ff(L))
            if j == 0:
                ax.set_ylabel(L["wlrow"].format(wl) + "\n" + L["z"], fontsize=9, **ff(L))
            if i == 1:
                ax.set_xlabel(L["x"], fontsize=9)
        fig.colorbar(im, ax=axs[i, :].tolist(), fraction=0.02, pad=0.01).set_label(L["f7"], fontsize=9)
    save(fig, L, "fig7-fields.png")


def main():
    r = np.load(os.path.join(HERE, "results.npz"))
    for L in L10N.values():
        plt.rcParams["font.family"] = ["DejaVu Sans", L["font"]] if L["font"] else ["DejaVu Sans"]
        fig1(L); fig2(L); fig3(L, r); fig4(L, r); fig5(L, r); fig6(L, r); fig7(L, r)
    print("figures written to", os.path.normpath(BASE))


if __name__ == "__main__":
    main()
