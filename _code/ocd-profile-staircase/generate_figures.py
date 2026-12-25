"""OCD 4편 그림(한국어판·영문판). 캡션은 본문에 둔다.

입력: study.py 가 만든 results.npz. 그림1은 단면 도형, 나머지는 계산값이다.
실행: python study.py && python generate_figures.py
"""
import os

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.colors import LogNorm

from staircase import CD_MID, HT, SWA, half_width, slice_uniform

SLUG = "ocd-profile-staircase"
HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.join(HERE, "..", "..", "assets", "img", "posts", SLUG)
_have = {f.name for f in font_manager.fontManager.ttflist}
KNAME = next((n for n in ("AppleGothic", "Malgun Gothic", "NanumGothic") if n in _have), None)
BLUE, RED, GREY, GREEN, ORANGE, PURPLE = "#2f6690", "#c8553d", "#555555", "#6a994e", "#dd8a2c", "#7b4f9d"
SI_C = "#e3e3e3"
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["mathtext.fontset"] = "dejavusans"

L10N = {
    "ko": dict(
        dir=BASE, font=KNAME,
        f1a="(a) 사다리꼴과 네 숫자", f1b="(b) 라운딩과 풋팅", f1c="(c) 벽 한쪽과 슬랩의 폭",
        x="$x$ (nm)", z="높이 (nm)", round="윗모서리 라운딩, 반지름 6 nm", foot="풋팅, 높이 8 nm·한쪽 3 nm",
        mid="가운데 높이의 폭", top="윗면의 폭", bot="아랫면의 폭", wall="실제 벽",
        f2a="(a) 400 nm", f2b="(b) 600 nm", nslab="슬랩 수 $N$", serr="계단 오차 $|r_p(N) - r_p(\\infty)|$",
        n1="$N^{-1}$", n2="$N^{-2}$",
        f3a="(a) 차수를 올릴 때 남는 오차", f3b="(b) $M/N$으로 모은 계단 오차",
        morder="한쪽 차수 $M$", terr="기울어진 벽의 값에서 잰 $r_p$ 오차", ns="{} 슬랩", slant="벽의 법선을 따라 인수분해, 128 슬랩",
        mn="$M/N$", ne="$N \\times$ 계단 오차",
        f4a="(a) 400 nm (칸의 숫자는 $10^{-3}$)", f4b="(b) 600 nm (칸의 숫자는 $10^{-3}$)", cb="$r_p$ 오차", line="$N = M$",
        f5a="(a) 풋팅 높이와 440 nm의 $\\Delta$", f5b="(b) 풋팅 높이를 붙잡고 맞춘 비용",
        fh="풋팅 높이 (nm)", delta="$\\Delta$ (도)", free="매번 다시 나눔", fixed="한 번 정해 고정(2장)", refl="촘촘한 계단(96 슬랩)",
        cost="비용(잔차 제곱합의 절반)", nf1="풋팅 1장", nf2="풋팅 2장", end="다시 나누는 모형이 멈춘 곳", truth="참값",
        f6a="(a) 16 슬랩", f6b="(b) 32 슬랩", tr="참 풋팅 높이 (nm)", er="맞춘 값 $-$ 참값 (nm)",
        dn="시작점이 아래", up="시작점이 위", flip="장수가 바뀌는 높이",
    ),
    "en": dict(
        dir=os.path.join(BASE, "en"), font=None,
        f1a="(a) Trapezoid and its four numbers", f1b="(b) Rounding and footing", f1c="(c) One wall and the slab widths",
        x="$x$ (nm)", z="Height (nm)", round="top rounding, radius 6 nm", foot="footing, 8 nm high, 3 nm per side",
        mid="width at mid-height", top="width at the top face", bot="width at the bottom face", wall="actual wall",
        f2a="(a) 400 nm", f2b="(b) 600 nm", nslab="Number of slabs, $N$", serr="Staircase error $|r_p(N) - r_p(\\infty)|$",
        n1="$N^{-1}$", n2="$N^{-2}$",
        f3a="(a) Error left as the orders increase", f3b="(b) Staircase error against $M/N$",
        morder="Orders kept on each side, $M$", terr="Error of $r_p$ from the sloped-wall value", ns="{} slabs",
        slant="factorized along the wall normal, 128 slabs",
        mn="$M/N$", ne="$N \\times$ staircase error",
        f4a="(a) 400 nm (cells in $10^{-3}$)", f4b="(b) 600 nm (cells in $10^{-3}$)", cb="Error of $r_p$", line="$N = M$",
        f5a="(a) $\\Delta$ at 440 nm against the footing height", f5b="(b) Cost with the footing height held",
        fh="Footing height (nm)", delta="$\\Delta$ (deg)", free="reallocated every time", fixed="allocated once (2 slabs)",
        refl="fine staircase (96 slabs)",
        cost="Cost (half the sum of squared residuals)", nf1="1 footing slab", nf2="2 footing slabs",
        end="where the reallocating model stops", truth="true value",
        f6a="(a) 16 slabs", f6b="(b) 32 slabs", tr="True footing height (nm)", er="Fitted $-$ true (nm)",
        dn="start below", up="start above", flip="slab count changes",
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


def truth(r, wl):
    """기울어진 벽의 값: 256 슬랩에서 M 120·160 의 1/M 외삽(rcwa_slanted 로 확인, verify.py 4)."""
    m = r[f"map_{wl}"]
    return (160 * m[7, -1] - 120 * m[6, -1]) / 40


# ---------------------------------------------------------------------------
def fig1(L, r):
    fig, axs = plt.subplots(1, 3, figsize=(12, 4.3), gridspec_kw=dict(width_ratios=[1, 1, 1]))
    z = np.linspace(0, HT, 801)
    for ax in axs[:2]:
        ax.axhspan(-9, 0, color=SI_C)
        ax.set_xlim(-50, 50); ax.set_ylim(-9, 98)
        ax.set_aspect("equal")
        ax.set_xlabel(L["x"], fontsize=9); ax.set_ylabel(L["z"], fontsize=9, **ff(L))
    ax = axs[0]
    hw = half_width()
    ax.fill_betweenx(z, -hw(z), hw(z), color=SI_C, lw=0)
    ax.plot(hw(z), z, color=GREY, lw=1.2); ax.plot(-hw(z), z, color=GREY, lw=1.2)
    ax.plot([-hw(HT), hw(HT)], [HT, HT], color=GREY, lw=1.2)
    for zz, dy, name, c in ((HT, 6, "cd_top", BLUE), (HT / 2, 0, "cd_mid", RED), (0, -5, "cd_bot", BLUE)):
        h = float(hw(zz))
        ax.annotate("", (h, zz + dy), (-h, zz + dy), arrowprops=dict(arrowstyle="<->", color=c, lw=1.1))
        ax.text(0, zz + dy + (1.5 if dy >= 0 else 2.0), name, ha="center", va="bottom", fontsize=8.5, color=c)
    ax.annotate("", (36, 0), (36, HT), arrowprops=dict(arrowstyle="<->", color=GREEN, lw=1.1))
    ax.text(38, HT / 2, "ht", color=GREEN, fontsize=9)
    ax.plot([hw(0) - 14, hw(0)], [0, 0], color=PURPLE, lw=1.0)
    t = np.linspace(np.pi - np.deg2rad(SWA), np.pi, 40)
    ax.plot(hw(0) + 9 * np.cos(t), 9 * np.sin(t), color=PURPLE, lw=1.1)
    ax.text(hw(0) - 10, 9, "swa", color=PURPLE, fontsize=8.5, ha="center")
    ax.set_title(L["f1a"], fontsize=10, **ff(L))

    ax = axs[1]
    ax.plot(hw(z), z, color=GREY, lw=0.9, ls=":"); ax.plot(-hw(z), z, color=GREY, lw=0.9, ls=":")
    ax.plot([-hw(HT), hw(HT)], [HT, HT], color=GREY, lw=0.9, ls=":")
    h2 = half_width(r_top=6.0, foot_h=8.0, foot_w=3.0)(z)
    ax.fill_betweenx(z, -h2, h2, color=SI_C, lw=0)
    up = z > 72
    for s in (1, -1):
        ax.plot(s * h2, z, color=GREY, lw=1.2)
        ax.plot(s * h2[up], z[up], color=RED, lw=2.0, label=L["round"] if s == 1 else None)
        ax.plot(s * h2[z < 8], z[z < 8], color=BLUE, lw=2.0, label=L["foot"] if s == 1 else None)
    ax.plot([-h2[-1], h2[-1]], [HT, HT], color=GREY, lw=1.2)
    ax.legend(prop=lp(L, 8), frameon=False, loc="upper center")
    ax.set_title(L["f1b"], fontsize=10, **ff(L))

    ax = axs[2]
    N = 8
    dz = HT / N
    ax.plot(hw(z), z, color="black", lw=1.6, label=L["wall"], zorder=5)
    for where, c in (("top", ORANGE), ("bot", GREEN), ("mid", BLUE)):
        s = slice_uniform(hw, HT, N, where)
        xs, zs = [], []
        for i, (_, w) in enumerate(s):
            xs += [w / 2, w / 2]; zs += [HT - i * dz, HT - (i + 1) * dz]
        ax.plot(xs, zs, color=c, lw=2.0 if where == "mid" else 1.2, ls="-" if where == "mid" else "--", label=L[where])
    ax.set_ylim(0, HT); ax.set_xlim(19, 26)
    ax.set_xlabel(L["x"], fontsize=9); ax.set_ylabel(L["z"], fontsize=9, **ff(L))
    ax.legend(prop=lp(L, 8), frameon=False, loc="upper right")
    ax.set_title(L["f1c"], fontsize=10, **ff(L))
    fig.tight_layout()
    save(fig, L, "fig1-profile-staircase.png")


def fig2(L, r):
    N = r["rule_N"]
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.9), sharey=True)
    for ax, wl, t in ((axs[0], 400, "f2a"), (axs[1], 600, "f2b")):
        for k, c, m in (("top", ORANGE, "s"), ("bot", GREEN, "^"), ("mid", BLUE, "o")):
            ax.loglog(N, r[f"rule_{k}_{wl}"][:, 0], m + "-", ms=4, color=c, label=L[k])
        ax.loglog(N, 0.35 / N, ":", color=GREY, lw=0.9); ax.text(N[-1] * 1.1, 0.35 / N[-1], L["n1"], fontsize=8, color=GREY)
        b = r[f"rule_mid_{wl}"][-1, 0] * N[-1] ** 2 * 0.6
        ax.loglog(N[2:], b / N[2:] ** 2.0, ":", color=GREY, lw=0.9); ax.text(N[-1] * 1.1, b / N[-1] ** 2, L["n2"], fontsize=8, color=GREY)
        ax.set_xlim(1.7, 230)
        ax.set_xticks(N); ax.set_xticklabels([str(n) for n in N]); ax.minorticks_off()
        ax.set_xlabel(L["nslab"], fontsize=9, **ff(L)); ax.set_title(L[t], fontsize=10, **ff(L))
    axs[0].set_ylabel(L["serr"], fontsize=9, **ff(L))
    axs[0].legend(prop=lp(L), frameon=False, loc="lower left")
    fig.tight_layout()
    save(fig, L, "fig2-width-rule.png")


def fig3(L, r):
    T = truth(r, 400)
    fig, axs = plt.subplots(1, 2, figsize=(11, 4.2), gridspec_kw=dict(width_ratios=[1.25, 1]))
    ax = axs[0]
    cols = {4: ORANGE, 8: PURPLE, 16: GREEN, 32: RED}
    for j, n in enumerate(r["high_N"]):
        ax.loglog(r["high_M"], abs(r["high_400"][:, j] - T), "o-", ms=3.2, color=cols[int(n)], label=L["ns"].format(int(n)))
    ax.loglog(r["map_M"], abs(r["map_400"][:, -1] - T), "o-", ms=3.2, color=BLUE, label=L["ns"].format(256))
    ax.loglog(r["slant_M"], abs(r["slant_slant_400"] - T), "^--", ms=4, color=GREY, label=L["slant"])
    ax.set_xlabel(L["morder"], fontsize=9, **ff(L)); ax.set_ylabel(L["terr"], fontsize=9, **ff(L))
    ax.set_ylim(bottom=1.5e-6)
    ax.legend(prop=lp(L, 8), frameon=False, loc="lower left")
    ax.set_title(L["f3a"], fontsize=10, **ff(L))
    ax = axs[1]
    m = r["map_400"]
    for j, (n, c) in enumerate(zip(r["map_N"], (None, ORANGE, PURPLE, GREEN, RED, BLUE, None, None))):
        if c:
            ax.loglog(r["map_M"] / n, n * abs(m[:, j] - m[:, -1]), "o-", ms=3.5, lw=0.9, color=c, label=L["ns"].format(int(n)))
    x = np.array([0.12, 1.0])
    ax.loglog(x, 0.012 * x, ":", color=GREY)
    ax.axhline(0.0225, color=GREY, ls=":")
    ax.axvline(1.0, color=GREY, lw=0.6)
    ax.set_xlabel(L["mn"], fontsize=9); ax.set_ylabel(L["ne"], fontsize=9, **ff(L))
    ax.legend(prop=lp(L, 8), frameon=False, loc="lower right")
    ax.set_title(L["f3b"], fontsize=10, **ff(L))
    fig.tight_layout()
    save(fig, L, "fig3-orders-and-slabs.png")


def fig4(L, r):
    fig, axs = plt.subplots(1, 2, figsize=(11, 4.3))
    M, N = r["map_M"], r["map_N"]
    for ax, wl, t in ((axs[0], 400, "f4a"), (axs[1], 600, "f4b")):
        e = abs(r[f"map_{wl}"] - truth(r, wl)).T
        im = ax.imshow(e, origin="lower", aspect="auto", cmap="YlGnBu_r", norm=LogNorm(5e-5, 2e-2))
        for i in range(len(N)):
            for j in range(len(M)):
                ax.text(j, i, f"{e[i, j] * 1e3:.2g}", ha="center", va="center", fontsize=7.5,
                        color="white" if e[i, j] < 1.1e-3 else "black")
        xs = np.linspace(0, len(M) - 1, 100)
        ms = 2 ** np.interp(xs, np.arange(len(M)), np.log2(M))
        ax.plot(xs, np.interp(np.log2(ms), np.log2(N), np.arange(len(N))), color=RED, lw=1.6, ls="--")
        ax.text(7.55, 6.32, L["line"], color=RED, fontsize=9, ha="left", va="center")
        ax.set_xticks(range(len(M))); ax.set_xticklabels(M); ax.set_yticks(range(len(N))); ax.set_yticklabels(N)
        ax.set_xlabel(L["morder"], fontsize=9, **ff(L)); ax.set_ylabel(L["nslab"], fontsize=9, **ff(L))
        ax.set_title(L[t], fontsize=10, **ff(L))
        cb = fig.colorbar(im, ax=ax, pad=0.12); cb.set_label(L["cb"], fontsize=9, **ff(L))
    fig.tight_layout()
    save(fig, L, "fig4-error-map.png")


def fig5(L, r):
    fig, axs = plt.subplots(1, 2, figsize=(11, 4.0))
    ax = axs[0]
    fh = r["foot_fh"]
    j = 2 * int(np.argmin(abs(r["foot_wl"] - 440.0))) + 1
    ax.plot(fh, r["foot_ref"][:, j], color="black", lw=1.4, label=L["refl"])
    ax.plot(fh, r["foot_fixed16"][:, j], color=BLUE, lw=1.6, label=L["fixed"])
    v = r["foot_free16"][:, j]
    lo = fh < 7.45
    ax.plot(fh[lo], v[lo], color=RED, lw=1.6, ls="--", label=L["free"])
    ax.plot(fh[~lo], v[~lo], color=RED, lw=1.6, ls="--")
    ax.axvline(7.5, color=GREY, lw=0.7, ls=":")
    ax.set_xlabel(L["fh"], fontsize=9, **ff(L)); ax.set_ylabel(L["delta"], fontsize=9, **ff(L))
    ax.legend(prop=lp(L), frameon=False, loc="upper right")
    ax.set_title(L["f5a"], fontsize=10, **ff(L))
    ax = axs[1]
    g, c1, c2 = r["cost_fh"], r["cost_nf1"], r["cost_nf2"]
    ax.semilogy(g, c1, color=ORANGE, lw=1.0, ls=":"); ax.semilogy(g, c2, color=BLUE, lw=1.0, ls=":")
    a, b = g <= 7.5, g >= 7.5
    ax.semilogy(g[a], c1[a], color=ORANGE, lw=2.2, label=L["nf1"]); ax.semilogy(g[b], c2[b], color=BLUE, lw=2.2, label=L["nf2"])
    F = r["fit_free16"]
    s = F[np.isclose(F[:, 0], 7.0)]
    ax.semilogy(s[:, 0] + s[:, 5], s[:, 6], "v", color=RED, ms=8, label=L["end"], zorder=6)
    ax.axvline(7.0, color="black", lw=0.8, ls="--", label=L["truth"])
    ax.axvline(7.5, color=GREY, lw=0.7, ls=":")
    ax.set_xlabel(L["fh"], fontsize=9, **ff(L)); ax.set_ylabel(L["cost"], fontsize=9, **ff(L))
    ax.set_ylim(bottom=8e-4)
    ax.legend(prop=lp(L), frameon=False, loc="lower right", ncol=2)
    ax.set_title(L["f5b"], fontsize=10, **ff(L))
    fig.tight_layout()
    save(fig, L, "fig5-footing-jump.png")


def fig6(L, r):
    fig, axs = plt.subplots(1, 2, figsize=(10.5, 3.9))
    for ax, n, flip, t in ((axs[0], 16, 7.5, "f6a"), (axs[1], 32, 8.75, "f6b")):
        for k, c, name in (("free", RED, "free"), ("fixed", BLUE, "fixed")):
            F = r[f"fit_{k}{n}"]
            lo = F[:, 1] < F[:, 0]
            lab = L["free"] if k == "free" else L["fixed"].split("(")[0].strip()
            ax.plot(F[lo, 0], F[lo, 5], "^", color=c, ms=5.5, mfc="none", label=f"{lab}, {L['dn']}")
            ax.plot(F[~lo, 0], F[~lo, 5], "v", color=c, ms=5.5, label=f"{lab}, {L['up']}")
        ax.axhline(0, color=GREY, lw=0.7)
        ax.axvline(flip, color=GREY, lw=0.8, ls=":", label=L["flip"])
        ax.set_xlabel(L["tr"], fontsize=9, **ff(L)); ax.set_ylabel(L["er"], fontsize=9, **ff(L))
        ax.set_title(L[t], fontsize=10, **ff(L))
    axs[0].legend(prop=lp(L, 7.5), frameon=False, loc="best")
    fig.tight_layout()
    save(fig, L, "fig6-footing-fits.png")


def main():
    r = np.load(os.path.join(HERE, "results.npz"))
    for L in L10N.values():
        plt.rcParams["font.family"] = ["DejaVu Sans", L["font"]] if L["font"] else ["DejaVu Sans"]
        for f in (fig1, fig2, fig3, fig4, fig5, fig6):
            f(L, r)
    print("figures written to", os.path.normpath(BASE))


if __name__ == "__main__":
    main()
