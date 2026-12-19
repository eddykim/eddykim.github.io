"""OCD 1편 그림(한국어판·영문판). 캡션은 본문에 둔다.

입력: study.py 가 만든 results.npz. 그림은 모두 계산이나 개념도다.
실행: python study.py && python generate_figures.py
"""
import os

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Polygon, Rectangle

from ema import AOI, CD_MID, HT, PITCH, SWA, ema_eps, psi_delta
from materials import eps_si, nk_si

SLUG = "ocd-subwavelength-grating"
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
        sec="(a) 기준 대상의 단면", pitch_lab="피치 100 nm", flow="(b) 측정 사슬",
        si="실리콘 기판", air="공기", inc="입사광 65°", r0="0차 반사",
        meas="측정\n$\\Psi(\\lambda)$, $\\Delta(\\lambda)$", model="모형 계산\n형상 → 스펙트럼",
        cmp="비교\n차이를 줄인다", shape="형상\nCD, SWA, 높이", guess="형상을 바꿔 다시",
        wl="파장 (nm)", ang="반사 회절각 (°)",
        oa="(a) 공기 쪽으로 반사되는 차수", ob="(b) 실리콘 안 차수의 가로 파수",
        p100="피치 100 nm", p400="피치 400 nm", m="$m$",
        nsi="Si의 $n$", kx="$|k_x| / k_0$", prop="전파", evan="감쇠",
        fa="(a) 전기장이 선을 따를 때", fb="(b) 전기장이 선을 가로지를 때",
        par="병렬: 산술 평균", ser="직렬: 조화 평균",
        fc="(c) 채움비에 따른 유효 굴절률 (600 nm)", fill="채움비 $f$",
        npar="$n_\\parallel$ (선을 따라)", nperp="$n_\\perp$ (선을 가로질러)",
        sa="(a) $\\Psi$", sb="(b) $\\Delta$", exact="엄밀해(RCWA)", ema="유효 매질 박막",
        shade="Si 안에서 1차가 전파",
        pitch="피치 (nm)", err="$|r_\\mathrm{RCWA} - r_\\mathrm{EMA}|$",
        sc600="600 nm", sc800="800 nm", slope1="기울기 1", slope2="기울기 2",
        dpsi="$\\delta\\Psi$ (°)", ddel="$\\delta\\Delta$ (°)",
        cd="CD +1 nm", swa="SWA +0.5°", ht="높이 +1 nm", cdema="CD +1 nm, 유효 매질",
    ),
    "en": dict(
        dir=os.path.join(BASE, "en"), font=None,
        sec="(a) Cross-section of the reference target", pitch_lab="pitch 100 nm", flow="(b) Measurement chain",
        si="Silicon substrate", air="Air", inc="Incident 65°", r0="0th-order reflection",
        meas="Measure\n$\\Psi(\\lambda)$, $\\Delta(\\lambda)$", model="Model\nshape → spectrum",
        cmp="Compare\nreduce the misfit", shape="Shape\nCD, SWA, height", guess="Change the shape, repeat",
        wl="Wavelength (nm)", ang="Reflected diffraction angle (deg)",
        oa="(a) Orders reflected into air", ob="(b) Transverse wavenumber of orders in silicon",
        p100="Pitch 100 nm", p400="Pitch 400 nm", m="$m$",
        nsi="$n$ of Si", kx="$|k_x| / k_0$", prop="propagating", evan="evanescent",
        fa="(a) Field along the lines", fb="(b) Field across the lines",
        par="Parallel: arithmetic mean", ser="Series: harmonic mean",
        fc="(c) Effective index vs fill factor (600 nm)", fill="Fill factor $f$",
        npar="$n_\\parallel$ (along the lines)", nperp="$n_\\perp$ (across the lines)",
        sa="(a) $\\Psi$", sb="(b) $\\Delta$", exact="Rigorous (RCWA)", ema="Effective-medium film",
        shade="1st order propagates in Si",
        pitch="Pitch (nm)", err="$|r_\\mathrm{RCWA} - r_\\mathrm{EMA}|$",
        sc600="600 nm", sc800="800 nm", slope1="slope 1", slope2="slope 2",
        dpsi="$\\delta\\Psi$ (deg)", ddel="$\\delta\\Delta$ (deg)",
        cd="CD +1 nm", swa="SWA +0.5°", ht="Height +1 nm", cdema="CD +1 nm, effective medium",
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
    print(path)


def trapezoid_xy(x0):
    half = HT / 2 / np.tan(np.deg2rad(SWA))
    return [(x0 - CD_MID / 2 - half, 0), (x0 + CD_MID / 2 + half, 0),
            (x0 + CD_MID / 2 - half, HT), (x0 - CD_MID / 2 + half, HT)]


def fig1(L):
    fig = plt.figure(figsize=(10.5, 3.6))
    ax = fig.add_axes([0.0, 0.05, 0.42, 0.85])
    ax.add_patch(Rectangle((-60, -45), 320, 45, color=SI_C, lw=0))
    for x0 in (0, 100, 200):
        ax.add_patch(Polygon(trapezoid_xy(x0), closed=True, color=SI_C, ec=GREY, lw=0.8))
    ax.text(100, -25, L["si"], ha="center", va="center", fontsize=9, **ff(L))
    ax.text(-45, 150, L["air"], fontsize=9, **ff(L))
    # 치수
    for xx in (100, 200):
        ax.plot([xx, xx], [-50, -62], color=BLUE, lw=0.7)
    ax.annotate("", (100, -57), (200, -57), arrowprops=dict(arrowstyle="<->", color=BLUE, lw=0.9))
    ax.text(150, -72, L["pitch_lab"], ha="center", va="center", fontsize=8.5, color=BLUE, **ff(L))
    ax.annotate("", (100 - CD_MID / 2, 40), (100 + CD_MID / 2, 40), arrowprops=dict(arrowstyle="<->", color=RED, lw=0.9))
    ax.text(100, 44, "CD 45", ha="center", fontsize=8.5, color=RED)
    ax.annotate("", (232, 0), (232, HT), arrowprops=dict(arrowstyle="<->", color=GREEN, lw=0.9))
    ax.text(236, 40, "80 nm", fontsize=8.5, color=GREEN, va="center")
    ax.text(-CD_MID / 2 - 8, 6, "SWA 86°", fontsize=8.5, color=ORANGE, ha="right")
    th = np.deg2rad(AOI)
    L0 = 120
    ax.add_patch(FancyArrowPatch((100 - L0 * np.sin(th), 82 + L0 * np.cos(th)), (100, 82),
                                 arrowstyle="-|>", mutation_scale=10, color=GREY, lw=1.2))
    ax.add_patch(FancyArrowPatch((100, 82), (100 + L0 * np.sin(th), 82 + L0 * np.cos(th)),
                                 arrowstyle="-|>", mutation_scale=10, color=BLUE, lw=1.2))
    ax.text(100 - L0 * np.sin(th) - 5, 82 + L0 * np.cos(th) + 6, L["inc"], fontsize=8.5, **ff(L))
    ax.text(100 + L0 * np.sin(th) - 40, 82 + L0 * np.cos(th) + 6, L["r0"], fontsize=8.5, color=BLUE, **ff(L))
    ax.set_xlim(-60, 260)
    ax.set_ylim(-80, 160)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(L["sec"], fontsize=10, **ff(L))

    bx = fig.add_axes([0.45, 0.0, 0.55, 1.0])
    bx.set_xlim(0, 10)
    bx.set_ylim(0, 6)
    bx.axis("off")
    bx.set_title(L["flow"], fontsize=10, **ff(L))
    boxes = {"meas": (0.3, 3.4), "model": (0.3, 0.6), "cmp": (3.9, 2.0), "shape": (7.4, 2.0)}
    cols = {"meas": BLUE, "model": GREEN, "cmp": GREY, "shape": RED}
    for key, (x, y) in boxes.items():
        bx.add_patch(FancyBboxPatch((x, y), 2.4, 1.7, boxstyle="round,pad=0.08", fc="white", ec=cols[key], lw=1.4))
        bx.text(x + 1.2, y + 0.85, L[key], ha="center", va="center", fontsize=9, **ff(L))
    arr = dict(arrowstyle="-|>", mutation_scale=11, color=GREY, lw=1.1)
    bx.add_patch(FancyArrowPatch((2.8, 4.2), (3.95, 3.3), **arr))
    bx.add_patch(FancyArrowPatch((2.8, 1.5), (3.95, 2.4), **arr))
    bx.add_patch(FancyArrowPatch((6.4, 2.85), (7.35, 2.85), **arr))
    bx.add_patch(FancyArrowPatch((5.1, 1.95), (1.5, 0.4), connectionstyle="arc3,rad=-0.35",
                                 arrowstyle="-|>", mutation_scale=11, color=GREEN, lw=1.0, ls="--"))
    bx.text(3.6, 0.05, L["guess"], ha="center", fontsize=8.5, color=GREEN, **ff(L))
    save(fig, L, "fig1-chain.png")


def fig2(L, r):
    wl = np.linspace(200, 850, 1301)
    s = np.sin(np.deg2rad(AOI))
    fig, axs = plt.subplots(1, 2, figsize=(10.5, 3.8))
    ax = axs[0]
    for P, ls, lab in ((100.0, "-", L["p100"]), (400.0, "--", L["p400"])):
        for m, c in ((0, GREY), (1, BLUE), (-1, RED), (2, GREEN)):
            sm = s - m * wl / P
            ok = np.abs(sm) <= 1
            if ok.any():
                ax.plot(wl[ok], np.degrees(np.arcsin(sm[ok])), ls=ls, color=c, lw=1.4,
                        label=f"{lab}, $m$ = {m:+d}" if m else f"{lab}, $m$ = 0")
    ax.axvline(r["air_threshold"], color=GREY, lw=0.7, ls=":")
    ax.text(r["air_threshold"] + 6, 80, f"{r['air_threshold']:.1f} nm", fontsize=8, color=GREY)
    ax.set_xlabel(L["wl"], **ff(L))
    ax.set_ylabel(L["ang"], **ff(L))
    ax.set_title(L["oa"], fontsize=10, **ff(L))
    ax.set_ylim(-90, 90)
    ax.legend(prop=lp(L, 7.5), loc="center right", ncol=1, frameon=False)

    ax = axs[1]
    w2 = np.linspace(300, 800, 501)
    n, _ = nk_si(w2)
    ax.plot(w2, n, color="black", lw=1.6, label=L["nsi"])
    for m, c in ((1, BLUE), (-1, RED)):
        ax.plot(w2, np.abs(s - m * w2 / PITCH), color=c, lw=1.3, label=f"{L['kx']}, $m$ = {m:+d}")
    ax.axhline(s, color=GREY, lw=0.8, ls="--")
    ax.text(305, s + 0.15, "$m$ = 0", fontsize=8, color=GREY)
    for xc, c in ((r["si_cross_plus"][0], BLUE), (r["si_cross_minus"][0], RED)):
        ax.axvline(xc, color=c, lw=0.7, ls=":")
        ax.text(xc + 4, 9.3, f"{xc:.0f} nm", fontsize=8, color=c)
    ax.set_xlabel(L["wl"], **ff(L))
    ax.set_title(L["ob"], fontsize=10, **ff(L))
    ax.set_ylim(0, 10)
    ax.legend(prop=lp(L, 8), loc="center right", frameon=False)
    fig.tight_layout()
    save(fig, L, "fig2-orders.png")


def fig3(L):
    fig = plt.figure(figsize=(10.5, 3.4))
    for k, (title, horiz) in enumerate(((L["fa"], False), (L["fb"], True))):
        ax = fig.add_axes([0.01 + 0.25 * k, 0.05, 0.22, 0.78])
        for x0 in range(4):
            ax.add_patch(Rectangle((x0 * 1.0, 0), 0.45, 1.6, color=SI_C, ec=GREY, lw=0.6))
        if horiz:
            for yy in (0.4, 0.8, 1.2):
                ax.add_patch(FancyArrowPatch((-0.3, yy), (4.0, yy), arrowstyle="-|>", mutation_scale=10, color=RED, lw=1.2))
            lab = L["ser"]
        else:
            for xx in (0.22, 0.72, 1.22, 1.72, 2.22, 2.72, 3.22):
                ax.add_patch(FancyArrowPatch((xx, -0.25), (xx, 1.85), arrowstyle="-|>", mutation_scale=9, color=BLUE, lw=1.1))
            lab = L["par"]
        ax.text(1.85, -0.55, lab, ha="center", fontsize=9, **ff(L))
        ax.set_xlim(-0.4, 4.1)
        ax.set_ylim(-0.75, 2.0)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.set_title(title, fontsize=10, **ff(L))
    ax = fig.add_axes([0.6, 0.17, 0.38, 0.68])
    f = np.linspace(0, 1, 201)
    e1 = eps_si(600.0)
    par, perp = ema_eps(f, e1)
    ax.plot(f, np.sqrt(par).real, color=BLUE, lw=1.6, label=L["npar"])
    ax.plot(f, np.sqrt(perp).real, color=RED, lw=1.6, label=L["nperp"])
    ax.axvline(0.45, color=GREY, lw=0.7, ls=":")
    ax.set_xlabel(L["fill"], **ff(L))
    ax.set_ylabel("Re $n$")
    ax.set_title(L["fc"], fontsize=10, **ff(L))
    ax.legend(prop=lp(L, 8.5), frameon=False, loc="upper left")
    save(fig, L, "fig3-form-birefringence.png")


def fig4(L, r):
    wl = r["wl_m"]
    pr, dr = psi_delta(*r["fit"].T)
    pe, de = psi_delta(*r["ema"].T)
    fig, axs = plt.subplots(1, 2, figsize=(10.5, 3.7))
    for ax, a, b, t, yl in ((axs[0], pr, pe, L["sa"], "$\\Psi$ (°)"), (axs[1], dr, de, L["sb"], "$\\Delta$ (°)")):
        ax.axvspan(wl[0], r["si_cross_plus"][0], color="#eeeeee", lw=0)
        ax.plot(wl, a, color="black", lw=1.6, label=L["exact"])
        ax.plot(wl, b, color=ORANGE, lw=1.5, ls="--", label=L["ema"])
        ax.set_xlabel(L["wl"], **ff(L))
        ax.set_ylabel(yl)
        ax.set_title(t, fontsize=10, **ff(L))
        ax.set_xlim(wl[0], wl[-1])
    axs[0].text(305, axs[0].get_ylim()[1] - 3, L["shade"], fontsize=8, color=GREY, va="top", **ff(L))
    axs[0].legend(prop=lp(L, 8.5), frameon=False, loc="lower right")
    fig.tight_layout()
    save(fig, L, "fig4-spectra.png")


def fig5(L, r):
    P = r["scale_pitch"]
    fig, ax = plt.subplots(figsize=(6.2, 4.2))
    for w, mk, lab in (("600", "o", L["sc600"]), ("800", "s", L["sc800"])):
        ex, em = r["scale_ex40_" + w], r["scale_ema_" + w]
        ax.loglog(P, np.abs(ex[:, 1] - em[:, 1]), marker=mk, color=BLUE, lw=1.2, ms=5, label=f"s, {lab}")
        ax.loglog(P, np.abs(ex[:, 0] - em[:, 0]), marker=mk, color=RED, lw=1.2, ms=5, label=f"p, {lab}")
    lo_p = min(np.abs(r["scale_ex40_" + w][-1, 0] - r["scale_ema_" + w][-1, 0]) for w in ("600", "800"))
    lo_s = min(np.abs(r["scale_ex40_" + w][-1, 1] - r["scale_ema_" + w][-1, 1]) for w in ("600", "800"))
    g = np.array([P[-1], P[0]])
    ax.loglog(g, 0.5 * lo_p * (g / P[-1]), color=GREY, ls=":", lw=1.0)
    ax.loglog(g, 0.5 * lo_s * (g / P[-1]) ** 2, color=GREY, ls="--", lw=1.0)
    ax.text(P[-1] * 1.1, 0.5 * lo_p * 0.6, L["slope1"], fontsize=8.5, color=GREY, va="top", **ff(L))
    ax.text(P[-1] * 1.1, 0.5 * lo_s * 0.6, L["slope2"], fontsize=8.5, color=GREY, va="top", **ff(L))
    ax.set_xlabel(L["pitch"], **ff(L))
    ax.set_ylabel(L["err"])
    ax.legend(prop=lp(L, 8), frameon=False, loc="lower right")
    fig.tight_layout()
    save(fig, L, "fig5-scaling.png")


def fig6(L, r):
    wl = r["wl_m"]
    pf, df = psi_delta(*r["fit"].T)
    pe, de = psi_delta(*r["ema"].T)
    fig, axs = plt.subplots(1, 2, figsize=(10.5, 3.7))
    for key, c, lab in (("cd+1", RED, L["cd"]), ("swa+0.5", ORANGE, L["swa"]), ("ht+1", GREEN, L["ht"])):
        p1, d1 = psi_delta(*r["fit_" + key].T)
        axs[0].plot(wl, p1 - pf, color=c, lw=1.5, label=lab)
        axs[1].plot(wl, (d1 - df + 180) % 360 - 180, color=c, lw=1.5, label=lab)
    q1, e1 = psi_delta(*r["ema_cd+1"].T)
    axs[0].plot(wl, q1 - pe, color=RED, lw=1.2, ls="--", label=L["cdema"])
    axs[1].plot(wl, (e1 - de + 180) % 360 - 180, color=RED, lw=1.2, ls="--", label=L["cdema"])
    for ax, yl in ((axs[0], L["dpsi"]), (axs[1], L["ddel"])):
        ax.axhline(0, color=GREY, lw=0.6)
        ax.set_xlabel(L["wl"], **ff(L))
        ax.set_ylabel(yl, **ff(L))
        ax.set_xlim(wl[0], wl[-1])
    axs[0].set_title(L["sa"], fontsize=10, **ff(L))
    axs[1].set_title(L["sb"], fontsize=10, **ff(L))
    axs[1].legend(prop=lp(L, 8), frameon=False, loc="lower right")
    fig.tight_layout()
    save(fig, L, "fig6-sensitivity.png")


def merged(r):
    """study.py(10 nm)와 study_fine.py(370–460 nm, 2 nm)를 합친다."""
    fine = np.load(os.path.join(HERE, "results_fine.npz"))
    out = {k: r[k] for k in r.files}
    wl = np.concatenate([r["wl"], fine["wl"]])
    wl, idx = np.unique(wl, return_index=True)
    for k in ("fit", "ema", "fit_cd+1", "ema_cd+1", "fit_swa+0.5", "ema_swa+0.5", "fit_ht+1", "ema_ht+1"):
        out[k] = np.concatenate([r[k], fine[k]])[idx]
    out["wl_m"] = wl
    return out


def main():
    r = merged(np.load(os.path.join(HERE, "results.npz")))
    for lang, L in L10N.items():
        print(lang)
        fig1(L)
        fig2(L, r)
        fig3(L)
        fig4(L, r)
        fig5(L, r)
        fig6(L, r)


if __name__ == "__main__":
    main()
