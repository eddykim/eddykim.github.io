"""OCD 6편 그림(한국어판·영문판). 캡션은 본문에 둔다.

입력: study.py 가 만든 results.npz. 그림2(a)의 화살표 사이 각은 계산한 값이고 길이는 1로 맞췄다.
실행: python study.py && python generate_figures.py
"""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

import uncertainty as U
import numpy as np

SLUG = "ocd-sensitivity-correlation"
HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.join(HERE, "..", "..", "assets", "img", "posts", SLUG)
_have = {f.name for f in font_manager.fontManager.ttflist}
KNAME = next((n for n in ("AppleGothic", "Malgun Gothic", "NanumGothic") if n in _have), None)
BLUE, RED, GREY, GREEN, ORANGE, PURPLE = "#2f6690", "#c8553d", "#555555", "#6a994e", "#dd8a2c", "#7b4f9d"
SI_C = "#e3e3e3"
MAG = 30
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["mathtext.fontset"] = "dejavusans"

L10N = {
    "ko": dict(
        dir=BASE, font=KNAME, wl="파장 (nm)", cd="CD +1 nm", swa="측벽각 +1°", swz="측벽각 +1.31°", ht="높이 +1 nm",
        f1=["(a) $N$의 변화", "(b) $C$의 변화", "(c) $S$의 변화"], f1z=["(d) $N$, 520 nm 이상", "(e) $C$, 520 nm 이상", "(f) $S$, 520 nm 이상"],
        change="신호",
        f2a="(a) 같은 잡음을 두 신호로 만들기", full="300~800 nm", long="520~800 nm", sh="높이 신호", ss="측벽각 신호", noise="잡음",
        f2b="(b) 다시 맞춘 300번", f2c="(c) (b)의 가운데를 넓힌 것", dswa="측벽각의 오차 (도)", dht="높이의 오차 (nm)", ell="예측한 타원(2σ)",
        f3a="(a) 두 단면의 오른쪽 벽", f3b="(b) 스펙트럼의 변화", x="$x$ (nm)", z="높이 (nm)", nom="기준 대상", comb="높이 +1 nm, 측벽각 $-$1.31°",
        onlyh="높이만 +1 nm", onlys="측벽각만 $-$1.31°", both="둘을 함께", rms="$N, C, S$ 변화의 제곱평균제곱근",
        f4a="(a) 짧은 쪽 끝을 옮길 때", f4b="(b) 520~800 nm에 파장 하나를 보탤 때", f4c="(c) 안 보이던 조합의 응답",
        lo="쓴 파장의 짧은 쪽 끝 (nm)", sht="높이의 σ (nm)", three="셋을 함께 맞출 때", one="높이 하나만 맞출 때", add="보탠 파장 (nm)", none="보태지 않은 값",
        resp="상대 변화의 크기", rp="$r_p$", rs="$r_s$", ratio="둘의 차(비 $r_p/r_s$의 변화)",
        f5a="(a) 높이마다 폭의 σ", sw="폭의 σ (nm)", u="높이 비율 (0 바닥, 1 윗면)", f5b="(b) 300~800 nm", f5c="(c) 520~800 nm",
        mag=f"기준 벽에서 벗어난 양을 {MAG}배로 키움",
    ),
    "en": dict(
        dir=os.path.join(BASE, "en"), font=None, wl="Wavelength (nm)", cd="CD +1 nm", swa="sidewall angle +1°", swz="sidewall angle +1.31°", ht="height +1 nm",
        f1=["(a) Change of $N$", "(b) Change of $C$", "(c) Change of $S$"], f1z=["(d) $N$ above 520 nm", "(e) $C$ above 520 nm", "(f) $S$ above 520 nm"],
        change="Signal",
        f2a="(a) Building the same noise from two signals", full="300–800 nm", long="520–800 nm", sh="height signal", ss="sidewall signal", noise="noise",
        f2b="(b) 300 refits", f2c="(c) Center of (b), enlarged", dswa="Sidewall angle error (deg)", dht="Height error (nm)", ell="predicted ellipse (2σ)",
        f3a="(a) Right wall of the two profiles", f3b="(b) Change of the spectrum", x="$x$ (nm)", z="Height (nm)", nom="reference target", comb="height +1 nm, sidewall $-$1.31°",
        onlyh="height only, +1 nm", onlys="sidewall only, $-$1.31°", both="both together", rms="RMS change of $N, C, S$",
        f4a="(a) Moving the short end of the band", f4b="(b) Adding one wavelength to 520–800 nm", f4c="(c) Response to the hidden combination",
        lo="Shortest wavelength used (nm)", sht="σ of the height (nm)", three="fitting all three", one="fitting the height alone", add="Added wavelength (nm)", none="nothing added",
        resp="Size of the relative change", rp="$r_p$", rs="$r_s$", ratio="their difference (change of $r_p/r_s$)",
        f5a="(a) σ of the width at each height", sw="σ of the width (nm)", u="Fraction of the height (0 bottom, 1 top)", f5b="(b) 300–800 nm", f5c="(c) 520–800 nm",
        mag=f"departure from the reference wall × {MAG}",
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


def base(r, aoi=65):
    i = int(np.argmin(abs(r["aoi"] - aoi)))
    return U.ncs_jacobian(r["base_r"][i], r["base_D"][i])


def labels(ax, L, x, y, t):
    ax.set_xlabel(x, fontsize=9, **ff(L)); ax.set_ylabel(y, fontsize=9, **ff(L)); ax.set_title(t, fontsize=10, **ff(L))


def fig1(L, r):
    J, wl = base(r), r["wl"]
    fig, axs = plt.subplots(2, 3, figsize=(12, 6.2))
    for j in range(3):
        for row, m, t in ((0, wl > 0, L["f1"][j]), (1, wl >= 520, L["f1z"][j])):
            ax = axs[row, j]
            for k, c, ls, n in ((0, BLUE, "-", "cd"), (1, ORANGE, "-", "swa"), (2, GREEN, "--", "ht")):
                q = -r["move_v"][1] if row == 1 and k == 1 else 1.0        # 아래 줄은 측벽각을 1.31도로
                ax.plot(wl[m], q * J[m, j, k], ls, color=c, lw=1.8, label=L["swz" if q != 1 else n])
            ax.axhline(0, color=GREY, lw=0.6)
            if row == 0:
                ax.axvspan(520, 800, color="#f0f0f0", lw=0)
            ax.set_xlim(wl[m][0], 800)
            labels(ax, L, L["wl"], L["change"] if j == 0 else "", t)
    axs[0, 0].legend(prop=lp(L), frameon=False, loc="best")
    axs[1, 0].legend(prop=lp(L), frameon=False, loc="center right", bbox_to_anchor=(1.0, 0.56))
    fig.tight_layout()
    save(fig, L, "fig1-signals.png")


def ellipse(C, k=2.0):
    w, V = np.linalg.eigh(C)
    t = np.linspace(0, 2 * np.pi, 200)
    return k * V @ (np.sqrt(w)[:, None] * np.array([np.cos(t), np.sin(t)]))


def fig2(L, r):
    J, wl = base(r), r["wl"]
    m = wl >= 520
    fig, axs = plt.subplots(1, 3, figsize=(13, 4.2))
    ax = axs[0]
    e = 0.1
    for y0, K, name in ((0.72, J, "full"), (0.0, J[m], "long")):
        half = np.arccos(U.cosine(K, 1, 2)) / 2
        h, s = np.array([np.cos(half), np.sin(half)]), np.array([np.cos(half), -np.sin(half)])
        kw = dict(arrowstyle="-|>", lw=1.0, alpha=0.35, shrinkA=0, shrinkB=0)
        o = np.array([0, y0])
        ax.annotate("", o + 1.35 * h, o, arrowprops=dict(color=GREEN, **kw)); ax.annotate("", o + 1.35 * s, o, arrowprops=dict(color=ORANGE, **kw))
        a = e / 2 / np.sin(half)
        kw = dict(arrowstyle="-|>", lw=2.2, shrinkA=0, shrinkB=0, mutation_scale=11)
        ax.annotate("", o + a * h, o, arrowprops=dict(color=GREEN, **kw))
        ax.annotate("", o + a * h - a * s, o + a * h, arrowprops=dict(color=ORANGE, **kw))
        ax.annotate("", o + [0, e], o, arrowprops=dict(color="black", **kw))
        ax.text(1.42, y0, f"{L[name]}\n{np.degrees(2 * half):.0f}°", fontsize=9, va="center", **ff(L))
    for c, n in ((GREEN, "sh"), (ORANGE, "ss"), ("black", "noise")):
        ax.plot([], [], color=c, lw=2.2, label=L[n])
    ax.set_xlim(-0.12, 1.95); ax.set_ylim(-0.42, 1.25); ax.set_aspect("equal"); ax.axis("off")
    ax.legend(prop=lp(L), frameon=False, loc="lower left", ncol=3, columnspacing=1.2)
    ax.set_title(L["f2a"], fontsize=10, **ff(L))
    for ax, sets, lim, t in ((axs[1], ("long", "full"), 0.68, "f2b"), (axs[2], ("full",), 0.047, "f2c")):
        for name in sets:
            K, c = (J[m], RED) if name == "long" else (J, BLUE)
            x = r[f"mc_{name}"]
            ax.plot(x[:, 1], x[:, 2], ".", ms=4, color=c, alpha=0.6, label=L[name])
            E = ellipse(U.covariance(K)[1:, 1:])
            ax.plot(E[0], E[1], color="black", lw=1.0, label=L["ell"] if name == sets[-1] else None)
        ax.set_xlim(-lim, lim); ax.set_ylim(-lim, lim)
        ax.legend(prop=lp(L), frameon=False, loc="upper right")
        labels(ax, L, L["dswa"], L["dht"], L[t])
    fig.tight_layout()
    save(fig, L, "fig2-ellipse.png")


def wall(p):
    u = np.linspace(0, 1, 101)
    return (p[0] + p[2] * (1 - 2 * u) / np.tan(np.radians(p[1]))) / 2, u * p[2]


def fig3(L, r):
    wl, x0 = r["wl"], np.array([45.0, 86.0, 80.0])
    fig, axs = plt.subplots(1, 2, figsize=(11, 4.3), gridspec_kw=dict(width_ratios=[1, 1.35]))
    ax = axs[0]
    for p, c, ls, n in ((x0, "black", "-", "nom"), (x0 + r["move_v"], RED, "--", "comb")):
        x, z = wall(p)
        ax.plot(np.append(x, 0), np.append(z, z[-1]), ls, color=c, lw=1.7, label=L[n])
    ax.set_xlim(18, 27.5); ax.set_ylim(0, 92)
    ax.legend(prop=lp(L), frameon=False, loc="upper right")
    labels(ax, L, L["x"], L["z"], L["f3a"])
    ax = axs[1]
    for k, c, ls, n in (("ht", GREEN, "-", "onlyh"), ("swa", ORANGE, "-", "onlys"), ("both", RED, "--", "both")):
        ax.semilogy(wl, np.sqrt((r[f"move_{k}"] ** 2).mean(1)), ls, color=c, lw=1.8, label=L[n])
    ax.axvspan(520, 800, color="#f0f0f0", lw=0); ax.set_xlim(300, 800)
    ax.legend(prop=lp(L), frameon=False, loc="lower left")
    labels(ax, L, L["wl"], L["rms"], L["f3b"])
    fig.tight_layout()
    save(fig, L, "fig3-hidden-combination.png")


def fig4(L, r):
    J, wl = base(r), r["wl"]
    m = wl >= 520
    fig, axs = plt.subplots(1, 3, figsize=(13.5, 4.1))
    ax = axs[0]
    lo = wl[wl <= 640]
    ax.semilogy(lo, [U.sigmas(U.covariance(J[wl >= a]))[2] for a in lo], "o-", ms=3.2, color=RED, label=L["three"])
    ax.semilogy(lo, [U.alone(J[wl >= a])[2] for a in lo], "s-", ms=2.8, color=GREY, label=L["one"])
    ax.legend(prop=lp(L), frameon=False, loc="upper left")
    ax.set_ylim(0.005, 0.6)
    labels(ax, L, L["lo"], L["sht"], L["f4a"])
    ax = axs[1]
    w = wl[~m]
    ax.semilogy(w, [U.sigmas(U.covariance(J[m | (wl == a)]))[2] for a in w], "o-", ms=3.2, color=RED)
    ax.axhline(U.sigmas(U.covariance(J[m]))[2], color=GREY, ls="--", lw=1.2, label=L["none"])
    ax.legend(prop=lp(L), frameon=False, loc="lower left"); ax.set_ylim(0.01, 0.22)
    labels(ax, L, L["add"], L["sht"], L["f4b"])
    ax = axs[2]
    i = int(np.argmin(abs(r["aoi"] - 65)))
    g = U.log_derivatives(r["base_r"][i], r["base_D"][i]) @ r["move_v"]
    ax.semilogy(wl, abs(g[:, 0]), color=BLUE, lw=1.8, label=L["rp"]); ax.semilogy(wl, abs(g[:, 1]), color=PURPLE, lw=1.8, label=L["rs"])
    ax.semilogy(wl, abs(g[:, 0] - g[:, 1]), "--", color=RED, lw=1.8, label=L["ratio"])
    ax.axvspan(520, 800, color="#f0f0f0", lw=0); ax.set_xlim(300, 800)
    ax.legend(prop=lp(L), frameon=False, loc="upper right")
    labels(ax, L, L["wl"], L["resp"], L["f4c"])
    fig.tight_layout()
    save(fig, L, "fig4-wavelengths.png")


def fig5(L, r):
    J, wl = base(r), r["wl"]
    Cs = {"full": U.covariance(J), "long": U.covariance(J[wl >= 520])}
    fig, axs = plt.subplots(1, 3, figsize=(13, 4.3))
    ax = axs[0]
    u = np.linspace(0, 1, 101)
    for n, c in (("full", BLUE), ("long", RED)):
        s = np.array([np.sqrt(U.width_row(a) @ Cs[n] @ U.width_row(a)) for a in u])
        ax.semilogx(s, u, color=c, lw=1.8, label=L[n]); ax.plot(s[[0, 50, 100]], u[[0, 50, 100]], "o", color=c, ms=5)
    for y, n in ((0.03, "cd_bot"), (0.53, "cd_mid"), (0.955, "cd_top")):
        ax.text(0.052, y, n, fontsize=8.5, color=GREY, ha="center")
    ax.legend(prop=lp(L), frameon=False, loc="upper left", bbox_to_anchor=(0.36, 0.86))
    labels(ax, L, L["sw"], L["u"], L["f5a"])
    x0 = np.array([45.0, 86.0, 80.0])
    X0, Z0 = wall(x0)
    rng = np.random.default_rng(6)
    for ax, n, c, t in ((axs[1], "full", BLUE, "f5b"), (axs[2], "long", RED, "f5c")):
        for d in rng.multivariate_normal(np.zeros(3), Cs[n], 40):
            X, Z = wall(x0 + d)
            X, Z = X0 + MAG * (X - X0), Z0 + MAG * (Z - Z0)
            ax.plot(np.append(X, 8), np.append(Z, Z[-1]), color=c, lw=0.6, alpha=0.55)
        ax.plot(np.append(X0, 8), np.append(Z0, Z0[-1]), color="black", lw=1.5)
        ax.set_xlim(8, 36); ax.set_ylim(0, 98)
        ax.text(35.4, 93, L["mag"], fontsize=8, color=GREY, ha="right", va="center", **ff(L))
        labels(ax, L, L["x"], L["z"], L[t])
    fig.tight_layout()
    save(fig, L, "fig5-width-band.png")


def main():
    r = np.load(os.path.join(HERE, "results.npz"))
    for L in L10N.values():
        plt.rcParams["font.family"] = ["DejaVu Sans", L["font"]] if L["font"] else ["DejaVu Sans"]
        for f in (fig1, fig2, fig3, fig4, fig5):
            f(L, r)
    print("figures written to", os.path.normpath(BASE))


if __name__ == "__main__":
    main()
