"""OCD 3편 그림(한국어판·영문판). 캡션은 본문에 둔다.

입력: study.py 가 만든 results.npz. 그림은 모두 계산값이다.
실행: python study.py && python generate_figures.py
"""
import os

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

from study import FILL, PITCH

SLUG = "ocd-rcwa-tm-factorization"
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
        f1a="(a) $|E_x|$: 벽에서 뛴다", f1b="(b) $|D_x| = |\\varepsilon E_x|$: 이어진다", f1c="(c) $|E_z|$: 이어진다",
        x="$x$ (nm)", si="Si 선",
        f2a="(a) 끊긴 두 함수와 그 곱", f2b="(b) 벽 근처에서 복원한 곱", f2c="(c) 차수에 따른 오차",
        eps="$\\varepsilon(x)$", inv="$1/\\varepsilon(x)$", prod="곱 = 1",
        lau="로랑, $M = {}$", invr="역규칙(모든 $M$)", xp="$x/P$",
        e0="로랑: 0번 계수 오차", epk="로랑: 벽의 넘침", einv="역규칙", lim="넘침의 극한 $|\\hat f\\hat g|/8$",
        morder="한쪽 차수 $M$", m1="$M^{-1}$",
        f3a="(a) 400 nm", f3b="(b) 600 nm", te="s편광(TE)", li="p편광, Li 규칙", la="p편광, 로랑 규칙",
        rerr="반사계수 오차", m2="$M^{-2}$", m3="$M^{-3}$",
        f4a="(a) 슬랩 수에 따른 $r_p$ 오차(Li, 400 nm)", f4b="(b) $M$ = 10~40에서 잰 기울기",
        slab="{} 슬랩", te32="s편광, 32 슬랩", nslab="슬랩 수", slope="기울기", tm_li="p편광(Li)", te_s="s편광",
        f5a="(a) p편광(TM)", f5b="(b) s편광(TE)", wl="파장 (nm)", eff="효율",
        R0="0차 반사", T0="0차 투과", Tp="+1차 투과(뒤로 꺾임)", Tm="$-1$차 투과(앞으로 꺾임)",
        thr="$-1$차 문턱", dip="1편의 골(408 nm)",
        f6a="(a) 기준 대상의 $|r_p|$와 남긴 차수", f6b="(b) 골의 자리와 피치",
        ord="$M = {}$", rs="$|r_s|$ ($M = 30$)", pitch="피치 (nm)", dipwl="$|r_p|$ 최소",
        thrl="Si 안 $-1$차 문턱", cut="둘째 TM 모드 차단",
    ),
    "en": dict(
        dir=os.path.join(BASE, "en"), font=None,
        f1a="(a) $|E_x|$ jumps at the walls", f1b="(b) $|D_x| = |\\varepsilon E_x|$ is continuous",
        f1c="(c) $|E_z|$ is continuous",
        x="$x$ (nm)", si="Si line",
        f2a="(a) Two discontinuous functions and their product", f2b="(b) Product rebuilt near the wall",
        f2c="(c) Error against the orders",
        eps="$\\varepsilon(x)$", inv="$1/\\varepsilon(x)$", prod="product = 1",
        lau="Laurent, $M = {}$", invr="inverse rule (any $M$)", xp="$x/P$",
        e0="Laurent: error of coefficient 0", epk="Laurent: overshoot at the wall", einv="inverse rule",
        lim="overshoot limit $|\\hat f\\hat g|/8$",
        morder="Orders kept on each side, $M$", m1="$M^{-1}$",
        f3a="(a) 400 nm", f3b="(b) 600 nm", te="s (TE)", li="p, Li's rule", la="p, Laurent's rule",
        rerr="Error of the reflection coefficient", m2="$M^{-2}$", m3="$M^{-3}$",
        f4a="(a) Error of $r_p$ against the slab count (Li, 400 nm)", f4b="(b) Slope over $M$ = 10 to 40",
        slab="{} slabs", te32="s, 32 slabs", nslab="Number of slabs", slope="Slope", tm_li="p (Li)", te_s="s",
        f5a="(a) p polarization (TM)", f5b="(b) s polarization (TE)", wl="Wavelength (nm)", eff="Efficiency",
        R0="order 0, reflected", T0="order 0, transmitted", Tp="order +1, transmitted (bent back)",
        Tm="order $-1$, transmitted (bent forward)",
        thr="order $-1$ threshold", dip="the dip of part 1 (408 nm)",
        f6a="(a) $|r_p|$ of the reference target and the orders kept", f6b="(b) Position of the dip against the pitch",
        ord="$M = {}$", rs="$|r_s|$ ($M = 30$)", pitch="Pitch (nm)", dipwl="minimum of $|r_p|$",
        thrl="order $-1$ threshold in Si", cut="cutoff of the second TM mode",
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


def shade_line(ax):
    ax.axvspan(-FILL * PITCH / 2, FILL * PITCH / 2, color=SI_C, zorder=0)


# ---------------------------------------------------------------------------
def fig1(L, r):
    x = r["fld_x"]
    fig, axs = plt.subplots(1, 3, figsize=(11, 3.4), sharex=True)
    for ax, key, title, c in ((axs[0], "fld_Ex", "f1a", RED), (axs[1], "fld_D", "f1b", BLUE), (axs[2], "fld_Ez", "f1c", GREEN)):
        shade_line(ax)
        ax.plot(x, np.abs(r[key]), color=c, lw=1.4)
        ax.set_title(L[title], fontsize=10, **ff(L))
        ax.set_xlabel(L["x"], fontsize=9)
        ax.set_xlim(-PITCH / 2, PITCH / 2)
        ax.set_ylim(bottom=0)
    axs[0].text(0, axs[0].get_ylim()[1] * 0.9, L["si"], ha="center", fontsize=8.5, color=GREY, **ff(L))
    fig.tight_layout()
    save(fig, L, "fig1-wall-fields.png")


def fig2(L, r):
    xs = r["toy_x"]
    e_hi = float(r["toy_eps"])
    fig, axs = plt.subplots(1, 3, figsize=(11.5, 3.6))
    ax = axs[0]
    eps = np.where(np.abs(xs) < FILL / 2, e_hi, 1.0)
    # 로그 축 하나에 그린다: eps 는 벽에서 오르고 1/eps 는 같은 비로 내려가, 곱은 1 에 평평하다
    ax.semilogy(xs, eps, color=RED, lw=1.8, label=L["eps"])
    ax.semilogy(xs, 1 / eps, color=BLUE, lw=1.8, label=L["inv"])
    ax.semilogy(xs, eps * (1 / eps), color=GREY, lw=1.2, ls="--", label=L["prod"])
    ax.set_ylim(0.04, 40)
    ax.set_xlabel(L["xp"], fontsize=9)
    ax.legend(prop=lp(L, 8), frameon=False, loc="upper right", ncol=3, columnspacing=0.8, handlelength=1.6)
    ax.set_title(L["f2a"], fontsize=10, **ff(L))

    ax = axs[1]
    sel = (xs > FILL / 2 - 0.08) & (xs < FILL / 2 + 0.08)
    for M, c in ((20, ORANGE), (80, PURPLE), (320, RED)):
        ax.plot(xs[sel], r[f"toy_lau_{M}"][sel], color=c, lw=1.1, label=L["lau"].format(M))
    ax.plot(xs[sel], r["toy_inv_320"][sel], color=BLUE, lw=2.0, label=L["invr"])
    ax.axvline(FILL / 2, color=GREY, lw=0.6, ls=":")
    ax.set_xlabel(L["xp"], fontsize=9)
    ax.legend(prop=lp(L, 8), frameon=False, loc="upper right")
    ax.set_title(L["f2b"], fontsize=10, **ff(L))

    ax = axs[2]
    M = r["toy_M"]
    peaks = np.array([np.max(r[f"toy_lau_{m}"]) - 1.0 for m in M])
    inv = np.array([max(np.max(np.abs(r[f"toy_inv_{m}"] - 1.0)), 1e-16) for m in M])
    ax.loglog(M, r["toy_err0"], "o-", ms=3.5, color=RED, label=L["e0"])
    ax.loglog(M, peaks, "s-", ms=3.5, color=ORANGE, label=L["epk"])
    ax.loglog(M, inv, "^-", ms=3.5, color=BLUE, label=L["einv"])
    ax.axhline(float(r["toy_overshoot_limit"]), color=ORANGE, ls=":", lw=1.0, label=L["lim"])
    ax.loglog(M, 2.0 * r["toy_err0"][0] * M[0] / M, ":", color=GREY, label=L["m1"])
    ax.set_xlabel(L["morder"], fontsize=9, **ff(L))
    ax.legend(prop=lp(L, 7.5), frameon=False, loc="center right")
    ax.set_title(L["f2c"], fontsize=10, **ff(L))
    fig.tight_layout()
    save(fig, L, "fig2-factorization-toy.png")


def fig3(L, r):
    M = r["conv_M"]
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.9), sharey=True)
    for ax, wl, title in ((axs[0], 400, "f3a"), (axs[1], 600, "f3b")):
        ref_tm, ref_te = r[f"conv_ref_tm_{wl}"], r[f"conv_ref_te_{wl}"]
        ax.loglog(M, np.abs(r[f"conv_la_{wl}"] - ref_tm), "s-", ms=3.5, color=RED, label=L["la"])
        ax.loglog(M, np.abs(r[f"conv_li_{wl}"] - ref_tm), "o-", ms=3.5, color=BLUE, label=L["li"])
        ax.loglog(M, np.abs(r[f"conv_te_{wl}"] - ref_te), "^-", ms=3.5, color=GREEN, label=L["te"])
        ax.loglog(M, 0.15 / M, ":", color=RED, lw=0.9)
        ax.loglog(M, 0.05 / M ** 2, ":", color=BLUE, lw=0.9)
        ax.loglog(M, 0.02 / M ** 3, ":", color=GREEN, lw=0.9)
        ax.text(M[-1] * 1.1, 0.15 / M[-1], L["m1"], fontsize=8, color=RED, va="center")
        ax.text(M[-1] * 1.1, 0.05 / M[-1] ** 2, L["m2"], fontsize=8, color=BLUE, va="center")
        ax.text(M[-1] * 1.1, 0.02 / M[-1] ** 3, L["m3"], fontsize=8, color=GREEN, va="center")
        ax.set_xlabel(L["morder"], fontsize=9, **ff(L))
        ax.set_title(L[title], fontsize=10, **ff(L))
        ax.set_xlim(0.8, M[-1] * 2)
    axs[0].set_ylabel(L["rerr"], fontsize=9, **ff(L))
    axs[0].legend(prop=lp(L, 8), frameon=False, loc="lower left")
    fig.tight_layout()
    save(fig, L, "fig3-convergence.png")


def fig4(L, r):
    Md = r["slab_M"]
    fig, axs = plt.subplots(1, 2, figsize=(10.5, 3.9), gridspec_kw=dict(width_ratios=[1.4, 1]))
    ax = axs[0]
    cols = {1: GREEN, 4: ORANGE, 8: PURPLE, 16: RED, 32: BLUE}
    for n in r["slab_n"]:
        ax.loglog(Md, np.abs(r[f"slab_li_{n}"] - r[f"slab_ref_{n}"]), "o-", ms=3.2, color=cols[int(n)],
                  label=L["slab"].format(int(n)))
    ax.loglog(Md, np.abs(r["slab_te32"] - r["slab_te32_ref"]), "^--", ms=3.2, color=GREY, label=L["te32"])
    ax.set_xlabel(L["morder"], fontsize=9, **ff(L))
    ax.set_ylabel(L["rerr"], fontsize=9, **ff(L))
    ax.legend(prop=lp(L, 8), frameon=False, ncol=2, loc="lower left")
    ax.set_title(L["f4a"], fontsize=10, **ff(L))
    ax = axs[1]
    sel = (Md >= 10) & (Md <= 40)
    sl = [np.polyfit(np.log(Md[sel]), np.log(np.abs(r[f"slab_li_{n}"] - r[f"slab_ref_{n}"])[sel]), 1)[0] for n in r["slab_n"]]
    ax.semilogx(r["slab_n"], sl, "o-", color=BLUE, label=L["tm_li"])
    ste = np.polyfit(np.log(Md[sel]), np.log(np.abs(r["slab_te32"] - r["slab_te32_ref"])[sel]), 1)[0]
    ax.semilogx([32], [ste], "^", color=GREY, label=L["te_s"])
    ax.axhline(-1, color=RED, ls=":", lw=0.9)
    ax.set_xticks(r["slab_n"]); ax.set_xticklabels([str(int(n)) for n in r["slab_n"]])
    ax.set_xlabel(L["nslab"], fontsize=9, **ff(L)); ax.set_ylabel(L["slope"], fontsize=9, **ff(L))
    ax.set_ylim(-3.3, -0.5)
    ax.legend(prop=lp(L, 8), frameon=False, loc="lower right")
    ax.set_title(L["f4b"], fontsize=10, **ff(L))
    fig.tight_layout()
    save(fig, L, "fig4-slabs.png")


def fig5(L, r):
    wl = r["eff_wl"]
    fig, axs = plt.subplots(1, 2, figsize=(10.5, 3.9), sharey=True)
    for ax, key, title in ((axs[0], "eff_TM", "f5a"), (axs[1], "eff_TE", "f5b")):
        d = r[key]
        ax.plot(wl, d[0], "o-", ms=2.5, color=RED, label=L["R0"])
        ax.plot(wl, d[1], "s-", ms=2.5, color=GREY, label=L["T0"])
        ax.plot(wl, d[2], "^-", ms=2.5, color=BLUE, label=L["Tp"])
        ax.plot(wl, d[3], "v-", ms=2.5, color=GREEN, label=L["Tm"])
        ax.axvline(float(r["pitch_thr"][2]), color=GREEN, ls=":", lw=1.0)
        ax.axvline(408.0, color=RED, ls=":", lw=1.0)
        ax.set_xlabel(L["wl"], fontsize=9, **ff(L))
        ax.set_title(L[title], fontsize=10, **ff(L))
        ax.set_ylim(0, 1.0)
    axs[0].set_ylabel(L["eff"], fontsize=9, **ff(L))
    axs[0].text(float(r["pitch_thr"][2]) + 0.8, 0.93, L["thr"], fontsize=8, color=GREEN, **ff(L))
    axs[0].text(408.0 - 0.8, 0.93, L["dip"], fontsize=8, color=RED, ha="right", **ff(L))
    axs[1].legend(prop=lp(L, 8), frameon=False, loc="upper right")
    fig.tight_layout()
    save(fig, L, "fig6-order-efficiency.png")


def fig6(L, r):
    wf = r["dip_wl"]
    fig, axs = plt.subplots(1, 2, figsize=(10.5, 3.9))
    ax = axs[0]
    for M, c in ((0, GREY), (1, ORANGE), (2, PURPLE), (3, GREEN), (5, RED)):
        ax.plot(wf, r[f"dip_li_M{M}"], color=c, lw=1.1, label=L["ord"].format(M))
    ax.plot(wf, np.abs(r["dip_rp"]), color=BLUE, lw=2.0, label=L["ord"].format(30))
    ax.plot(wf, np.abs(r["dip_rs"]), color=BLUE, lw=1.0, ls="--", label=L["rs"])
    ax.set_xlabel(L["wl"], fontsize=9, **ff(L))
    ax.set_ylim(0, 1.0)
    ax.legend(prop=lp(L, 7.5), frameon=False, ncol=2, loc="lower right")
    ax.set_title(L["f6a"], fontsize=10, **ff(L))
    ax = axs[1]
    P = r["pitch_P"]
    ax.plot(P, r["pitch_thr"], "s--", color=GREEN, ms=4, label=L["thrl"])
    ax.plot(P, r["pitch_cut"], "^:", color=PURPLE, ms=4, label=L["cut"])
    ax.plot(P, r["pitch_dip"], "o-", color=RED, ms=4, label=L["dipwl"])
    ax.set_xlabel(L["pitch"], fontsize=9, **ff(L)); ax.set_ylabel(L["wl"], fontsize=9, **ff(L))
    ax.legend(prop=lp(L, 8), frameon=False, loc="upper left")
    ax.set_title(L["f6b"], fontsize=10, **ff(L))
    fig.tight_layout()
    save(fig, L, "fig5-dip-vs-pitch.png")


def main():
    r = np.load(os.path.join(HERE, "results.npz"))
    for L in L10N.values():
        plt.rcParams["font.family"] = ["DejaVu Sans", L["font"]] if L["font"] else ["DejaVu Sans"]
        fig1(L, r); fig2(L, r); fig3(L, r); fig4(L, r); fig5(L, r); fig6(L, r)
    print("figures written to", os.path.normpath(BASE))


if __name__ == "__main__":
    main()
