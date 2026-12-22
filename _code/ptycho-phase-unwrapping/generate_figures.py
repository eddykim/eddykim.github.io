"""계산 이미징과 타이코그래피 18편 그림 (한국어판·영문판). 캡션은 본문에 둔다.

입력: PTY18_RUNS 의 results18.json, fig18.npz (results18.py 가 만든다). GPU 는 쓰지 않는다.
돌리는 법(코드 폴더에서): PTY18_RUNS=runs18 python3 generate_figures.py [그림 번호 ...] [--ko | --en]
"""
import json
import os
import sys

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import Circle

if "PTY18_RUNS" not in os.environ:
    sys.exit("PTY18_RUNS 를 주세요")
RUNS = os.environ["PTY18_RUNS"]
SLUG = "ptycho-phase-unwrapping"
BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "img", "posts", SLUG)
_have = {f.name for f in font_manager.fontManager.ttflist}
KNAME = next((n for n in ("Malgun Gothic", "AppleGothic", "NanumGothic") if n in _have), None)
BLUE, RED, GREY, GREEN, ORANGE, PURPLE = "#2f6690", "#c8553d", "#555555", "#6a994e", "#dd8a2c", "#7b5ea7"
plt.rcParams["axes.unicode_minus"] = False

L10N = {
    "ko": dict(
        dir=BASE, font=KNAME,
        f1_true="(가) 참 위상", f1_wrap="(나) 측정되는 접힌 위상", f1_amp="(다) 진폭",
        path_up="위로 돌아가면 {v:+.2f} rad", path_dn="아래로 돌아가면 {v:+.2f} rad",
        rad="rad", cut="Goldstein 절단",
        methods4=["Goldstein 분지 절단", "신뢰도 순서", "최소자승", "진폭 가중 최소자승"],
        noise_rows=["노이즈 없음", "노이즈 0.7 rad"], rms="rms {v:.2f} rad", rms0="rms {v:.0e} rad",
        err_rad="오차 (rad)",
        f3_ref="(가) 참 투영, 0° (펼친 값)", f3_w="(나) 타이코 복원 (접힌 값)",
        f3_k=["(다) 행별 1차원", "(라) 신뢰도 순서", "(마) 최소자승", "(바) 행별 + 재투영 + 정렬 되풀이"],
        wrong="틀린 화소 {n}개", k2pi="2π 배수",
        ang="각도 (°)", grad="이웃 차 최대 (rad/화소)", gx="가로 (행 방향)", gy="세로",
        bad="틀린 각도", mrows=["행별", "신뢰도", "최소자승", "행별 + 재투영", "재투영 + 정렬 되풀이"],
        s_titles=["참값", "접힌 채", "행별 1차원", "신뢰도 순서", "행별 + 재투영", "행별 + 재투영 + 정렬 되풀이", "참값으로 정한 2π"],
        vol="부피 {v:.3f}", vol_err="부피 오차", true_proj="참 투영",
        bars=["접힌 채", "행별", "신뢰도", "최소자승", "재투영", "재투영 + 정렬", "참값 2π", "참 투영"],
        b_wrap="접힌 위상 (G ∥ b)", b_disp=["Goldstein", "신뢰도 순서", "최소자승", "미끄럼면 절단"],
        b_strain=["복소 기울기 (펼치지 않음)", "Goldstein", "신뢰도 순서", "최소자승", "미끄럼면 절단"],
        row_disp="변위 오차\n(b 단위)", row_strain="$\\varepsilon_{xx}$ 오차\n($\\times 10^{-4}$)",
        v_true="(가) 참 시편과 실패한 다섯 시드의 잔여점", v_fail="(나) 실패한 복원 (평평한 출발)", v_ok="(다) 성공한 복원 (참값 + 0.5 rad)",
        seed="시드 {s}", v_fake_ph="(라) 가짜 쌍 위상", v_fake_amp="(마) 가짜 쌍 진폭",
        v_real_ph="(바) 전위 심부 위상", v_real_amp="(사) 전위 심부 진폭", res_lab="잔차 {r:.3f}"),
    "en": dict(
        dir=os.path.join(BASE, "en"), font=None,
        f1_true="(a) True phase", f1_wrap="(b) Measured wrapped phase", f1_amp="(c) Amplitude",
        path_up="around the top: {v:+.2f} rad", path_dn="around the bottom: {v:+.2f} rad",
        rad="rad", cut="Goldstein cut",
        methods4=["Goldstein branch cut", "Reliability order", "Least squares", "Amplitude-weighted LS"],
        noise_rows=["No noise", "Noise 0.7 rad"], rms="rms {v:.2f} rad", rms0="rms {v:.0e} rad",
        err_rad="Error (rad)",
        f3_ref="(a) True projection, 0° (unwrapped)", f3_w="(b) Ptychographic result (wrapped)",
        f3_k=["(c) Row-wise 1D", "(d) Reliability order", "(e) Least squares", "(f) Row-wise + reproj. + realignment"],
        wrong="{n} wrong pixels", k2pi="multiple of 2π",
        ang="Angle (°)", grad="Max neighbour difference (rad/pixel)", gx="horizontal (along rows)", gy="vertical",
        bad="Wrong angles", mrows=["Row-wise", "Reliability", "Least squares", "Row-wise + reproj.", "Reproj. + realignment"],
        s_titles=["Truth", "Left wrapped", "Row-wise 1D", "Reliability order", "Row-wise + reproj.", "Reproj. + realignment", "2π from truth"],
        vol="volume {v:.3f}", vol_err="Volume error", true_proj="true projections",
        bars=["wrapped", "row-wise", "reliability", "least\nsquares", "reproj.", "reproj. +\nrealign.", "2π from\ntruth", "true\nprojections"],
        b_wrap="Wrapped phase (G ∥ b)", b_disp=["Goldstein", "Reliability order", "Least squares", "Cut on glide plane"],
        b_strain=["Complex gradient (no unwrapping)", "Goldstein", "Reliability order", "Least squares", "Cut on glide plane"],
        row_disp="Displacement error\n(units of b)", row_strain="$\\varepsilon_{xx}$ error\n($\\times 10^{-4}$)",
        v_true="(a) True specimen and residues of five failed seeds", v_fail="(b) Failed reconstruction (flat start)",
        v_ok="(c) Successful reconstruction (truth + 0.5 rad)",
        seed="seed {s}", v_fake_ph="(d) Spurious pair, phase", v_fake_amp="(e) Spurious pair, amplitude",
        v_real_ph="(f) Dislocation core, phase", v_real_amp="(g) Dislocation core, amplitude", res_lab="residual {r:.3f}"),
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


def cbar(fig, h, ax, label, L, size=8):
    cb = fig.colorbar(h, ax=ax, fraction=0.046, pad=0.03)
    cb.set_label(label, **fp(L, size))
    cb.ax.tick_params(labelsize=7)
    return cb


def mark_residues(ax, res_map, dy=0.5, dx=0.5, ms=7):
    """잔여점(고리 왼쪽 위 화소 기준)을 고리 가운데에 표시: +1 빨강, −1 파랑."""
    for (i, j) in np.argwhere(res_map != 0):
        c = RED if res_map[i, j] > 0 else BLUE
        ax.plot(j + dx, i + dy, "o", mfc="none", mec=c, mew=1.8, ms=ms)


# ---------------------------------------------------------------- 그림 1: 잔여점과 경로
def fig1(L, R, F):
    truth, w, amp, res = F["t_truth"], F["t_n0_w"], F["t_amp"], F["t_n0_res"]
    up, dn = [tuple(p) for p in R["test"]["path_pts"]["up"]], [tuple(p) for p in R["test"]["path_pts"]["down"]]
    A, B = up[0], up[-1]
    v_up, v_dn = R["test"]["paths"]["up"], R["test"]["paths"]["down"]
    fig, axs = plt.subplots(1, 3, figsize=(11.2, 3.7))
    h = img(axs[0], truth, L["f1_true"], L, cmap="viridis")
    cbar(fig, h, axs[0], L["rad"], L)
    h = img(axs[1], w, L["f1_wrap"], L, cmap="twilight", vmin=-np.pi, vmax=np.pi)
    cbar(fig, h, axs[1], L["rad"], L)
    mark_residues(axs[1], res)
    for pts, c in ((up, "w"), (dn, "k")):
        ys, xs = zip(*pts)
        axs[1].plot(xs, ys, "-", color=c, lw=1.6)
    for p, s in ((A, "A"), (B, "B")):
        axs[1].plot(p[1], p[0], "s", color="k", mfc="w", ms=5)
        axs[1].text(p[1] + (-9 if s == "A" else 4), p[0] + 2, s, color="w", fontsize=10, fontweight="bold")
    axs[1].text(2, 155, L["path_up"].format(v=v_up) + "\n" + L["path_dn"].format(v=v_dn), color="w", va="bottom",
                **fp(L, 8), bbox=dict(fc="k", alpha=0.45, ec="none", pad=2))
    h = img(axs[2], amp, L["f1_amp"], L, vmin=0, vmax=1)
    cbar(fig, h, axs[2], "", L)
    cy, cx = np.nonzero(F["t_n0_cut"])
    axs[2].plot(cx, cy, ".", color=ORANGE, ms=2.5, label=L["cut"])
    mark_residues(axs[2], res)
    axs[2].legend(loc="lower right", prop=fp(L, 7.5), markerscale=3, framealpha=0.85)
    fig.tight_layout()
    save(fig, L, "fig1-residues-paths.png")
    return v_up, v_dn


# ---------------------------------------------------------------- 그림 2: 시험 장의 방법별 오차
def fig2(L, R, F):
    fig, axs = plt.subplots(2, 4, figsize=(11.4, 5.9))
    for r, (tag, key) in enumerate((("n0", "n0"), ("n7", "n7"))):
        T = R["test"][key]
        for c, m in enumerate(("goldstein", "reliability", "ls", "wls")):
            ax = axs[r, c]
            v = T[m]["rms"]
            lab = L["rms0"].format(v=v) if v < 1e-6 else L["rms"].format(v=v)
            h = img(ax, F[f"t_{tag}_{m}"], (L["methods4"][c] + "\n" if r == 0 else "") + lab, L, cmap="RdBu_r",
                    vmin=-np.pi, vmax=np.pi, size=8.5)
            if m == "goldstein":
                cy, cx = np.nonzero(F[f"t_{tag}_cut"])
                ax.plot(cx, cy, ".", color=ORANGE, ms=1.2)
            if c == 0:
                ax.set_ylabel(L["noise_rows"][r], **fp(L, 9))
    cax = fig.add_axes([0.92, 0.2, 0.012, 0.6])
    cb = fig.colorbar(h, cax=cax)
    cb.set_label(L["err_rad"], **fp(L, 8.5))
    fig.subplots_adjust(right=0.9, wspace=0.08, hspace=0.25)
    save(fig, L, "fig2-methods-test.png")


# ---------------------------------------------------------------- 그림 3: 두꺼운 토모 투영
def fig3(L, R, F):
    fig = plt.figure(figsize=(11.2, 7.6))
    gs = fig.add_gridspec(4, 3, height_ratios=[1, 1, 1.15, 0.68], hspace=0.42, wspace=0.12)
    ax = fig.add_subplot(gs[0, 0])
    h = img(ax, F["tomo_ref0"], L["f3_ref"], L, cmap="viridis", size=8.5)
    cbar(fig, h, ax, L["rad"], L, 7.5)
    ax = fig.add_subplot(gs[0, 1])
    h = img(ax, F["tomo_w0"], L["f3_w"], L, cmap="twilight", vmin=-np.pi, vmax=np.pi, size=8.5)
    cbar(fig, h, ax, L["rad"], L, 7.5)
    slots = [gs[0, 2], gs[1, 0], gs[1, 1], gs[1, 2]]
    for k, (m, title, sl) in enumerate(zip(("rows", "reliability", "ls", "drop"), L["f3_k"], slots)):
        ax = fig.add_subplot(sl)
        n = R["tomo"]["fig_wrong_px"][m]
        h = img(ax, F["tomo_k0_" + m], title + "\n" + L["wrong"].format(n=n), L, cmap="RdBu_r", vmin=-3, vmax=3, size=8.5)
        cb = cbar(fig, h, ax, L["k2pi"], L, 7.5)
        cb.set_ticks([-3, -2, -1, 0, 1, 2, 3])
    th = F["tomo_theta"]
    ax = fig.add_subplot(gs[2, :])
    ax.plot(th, F["tomo_gx"], "-", color=BLUE, lw=1.3, label=L["gx"])
    ax.plot(th, F["tomo_gy"], "-", color=GREY, lw=1.0, alpha=0.7, label=L["gy"])
    ax.axhline(np.pi, color=RED, ls="--", lw=1)
    ax.text(181, np.pi, "π", color=RED, va="center", fontsize=10)
    ax.set_xlim(-1, 180)
    ax.set_ylabel(L["grad"], **fp(L, 8.5))
    ax.legend(loc="upper left", bbox_to_anchor=(0.13, 1.0), prop=fp(L, 8), ncol=2)
    ax.tick_params(labelbottom=False, labelsize=8)
    ax = fig.add_subplot(gs[3, :])
    cols = [BLUE, ORANGE, PURPLE, GREEN, RED]
    for i, (m, lab) in enumerate(zip(("rows", "reliability", "ls", "rows_reproj", "drop"), L["mrows"])):
        bad = th[F["tomo_nwrong_" + m] > 0]
        ax.plot(bad, np.full(len(bad), i), "|", color=cols[i], ms=9, mew=2)
    ax.set_yticks(range(5))
    ax.set_yticklabels(L["mrows"], **fp(L, 7.5))
    ax.set_ylim(4.6, -0.6)
    ax.set_xlim(-1, 180)
    ax.set_xlabel(L["ang"], **fp(L, 8.5))
    ax.tick_params(labelsize=8)
    ax.set_title(L["bad"], loc="left", **fp(L, 8.5))
    save(fig, L, "fig3-tomo-projection.png")


# ---------------------------------------------------------------- 그림 4: 두꺼운 토모 단면
def fig4(L, R, F):
    M = R["tomo"]["methods"]
    keys = ("V", "wrapped", "rows", "reliability", "rows_reproj", "drop", "oracle")
    E = {k: M[k]["err"] for k in M}
    E["drop"] = R["tomo"]["extra"]["reproj"]["drop"][-1]["err"]
    fig = plt.figure(figsize=(11.4, 6.1))
    gs = fig.add_gridspec(2, 4, hspace=0.25, wspace=0.12)
    vmax = float(F["tomo_slice_V"].max())
    for i, k in enumerate(keys):
        ax = fig.add_subplot(gs[i // 4, i % 4])
        a = F["tomo_slice_V"] if k == "V" else F["tomo_slice_" + k]
        t = L["s_titles"][i] + ("" if k == "V" else "\n" + L["vol"].format(v=E[k]))
        img(ax, a, t, L, vmin=-0.3 * vmax, vmax=vmax, size=8.5)
    ax = fig.add_subplot(gs[1, 3])
    p = ax.get_position()
    ax.set_position([p.x0 + 0.055, p.y0, p.width - 0.055, p.height])
    vals = [E[k] for k in ("wrapped", "rows", "reliability", "ls", "rows_reproj", "drop", "oracle", "true_proj_shift_aligned")]
    cols = [GREY, BLUE, ORANGE, PURPLE, GREEN, RED, "#999999", "#bbbbbb"]
    ax.barh(range(len(vals)), vals, color=cols)
    for i, v in enumerate(vals):
        ax.text(v + 0.03, i, f"{v:.3f}", va="center", fontsize=7.5)
    ax.set_yticks(range(len(vals)))
    ax.set_yticklabels(L["bars"], **fp(L, 7))
    ax.invert_yaxis()
    ax.set_xlim(0, 1.9)
    ax.set_xlabel(L["vol_err"], **fp(L, 8))
    ax.tick_params(labelsize=7.5)
    save(fig, L, "fig4-tomo-slices.png")


# ---------------------------------------------------------------- 그림 5: 전위
def fig5(L, R, F):
    fig, axs = plt.subplots(2, 5, figsize=(13.2, 3.9))
    cy, cx = R["bragg"]["fig_core"]
    gr = R["bragg"]["fig_glide_row"]

    def deco(ax, glide=False, gold=False):
        ax.plot(cx - 0.5, cy - 0.5, "x", color="k", ms=6, mew=1.6)
        if glide:
            ax.plot([0, cx - 0.5], [gr - 0.5, gr - 0.5], "--", color="k", lw=1)
        if gold:
            yy, xx = np.nonzero(F["b_cut_goldstein"])
            ax.plot(xx, yy, ".", color=ORANGE, ms=1.5)

    ax = axs[0, 0]
    img(ax, F["b_wrapped"], L["b_wrap"], L, cmap="twilight", vmin=-np.pi, vmax=np.pi, size=8.5)
    deco(ax, glide=True, gold=True)
    for c, m in enumerate(("goldstein", "reliability", "ls", "glide")):
        ax = axs[0, c + 1]
        h1 = img(ax, F["b_disp_" + m], L["b_disp"][c], L, cmap="RdBu_r", vmin=-1, vmax=1, size=8.5)
        deco(ax, glide=(m == "glide"), gold=(m == "goldstein"))
    for c, m in enumerate(("complex", "goldstein", "reliability", "ls", "glide")):
        ax = axs[1, c]
        h2 = img(ax, F["b_strain_" + m] / 1e-4, L["b_strain"][c], L, cmap="RdBu_r", vmin=-3, vmax=3, size=8.5)
        deco(ax)
    fig.subplots_adjust(right=0.9, wspace=0.06, hspace=0.12)
    for h, row, lab in ((h1, 0, L["row_disp"]), (h2, 1, L["row_strain"])):
        p = axs[row, 4].get_position()
        cax = fig.add_axes([0.91, p.y0, 0.009, p.height])
        cb = fig.colorbar(h, cax=cax)
        cb.set_label(lab, **fp(L, 8))
        cb.ax.tick_params(labelsize=7)
    save(fig, L, "fig5-bragg-unwrap.png")


# ---------------------------------------------------------------- 그림 6: 가짜 소용돌이
def fig6(L, R, F):
    from unwrap18 import residues
    fig = plt.figure(figsize=(11.6, 7.4))
    gs = fig.add_gridspec(2, 12, height_ratios=[1.35, 1], hspace=0.28, wspace=0.5)
    V = R["vortex"]
    ax = fig.add_subplot(gs[0, 0:4])
    img(ax, F["v_ph_true"], L["v_true"], L, cmap="twilight", vmin=-np.pi, vmax=np.pi, size=8.5)
    cols = [RED, ORANGE, GREEN, BLUE, PURPLE]
    mk = ["o", "s", "^", "D", "v"]
    for s, rs in enumerate(V["flat"]["residues"]):
        p = np.array([[a, b] for a, b, _ in rs], float)
        ax.plot(p[:, 1] + 0.5, p[:, 0] + 0.5, mk[s], mfc="none", mec=cols[s], mew=1.5, ms=7, label=L["seed"].format(s=s))
    ax.legend(loc="center", prop=fp(L, 7.5), ncol=2, framealpha=0.85)
    for key, slot, title in (("flat_1", gs[0, 4:8], L["v_fail"]), ("0.5_1", gs[0, 8:12], L["v_ok"])):
        ax = fig.add_subplot(slot)
        img(ax, F["v_ph_" + key], title, L, cmap="twilight", vmin=-np.pi, vmax=np.pi, size=8.5)
        mark_residues(ax, residues(F["v_ph_" + key].astype(float)), ms=9)
    # 확대: 가짜 쌍(시드 1, (11, 32)–(11, 33)), 전위 심부
    y0, x0, h = 0, 21, 24
    zp, za = F["v_ph_flat_1"][y0:y0 + h, x0:x0 + h], F["v_amp_flat_1"][y0:y0 + h, x0:x0 + h]
    cy, cx = R["bragg"]["fig_core"]
    by, bx = int(cy - h / 2), int(cx - h / 2)
    bp = F["b_wrapped"][by:by + h, bx:bx + h]
    ba = F["b_amp"][by:by + h, bx:bx + h]
    for k, (a, title, cm, lim) in enumerate(((zp, L["v_fake_ph"], "twilight", (-np.pi, np.pi)),
                                              (za, L["v_fake_amp"], "gray", (0, 1.2)),
                                              (bp, L["v_real_ph"], "twilight", (-np.pi, np.pi)),
                                              (ba, L["v_real_amp"], "gray", (0, 1.2)))):
        ax = fig.add_subplot(gs[1, 3 * k:3 * k + 3])
        hh = img(ax, a, title, L, cmap=cm, vmin=lim[0], vmax=lim[1], size=8.5)
        if cm == "gray":
            cbar(fig, hh, ax, "", L)
        r = residues(np.nan_to_num((zp if k < 2 else bp).astype(float)))
        mark_residues(ax, r, ms=10)
    save(fig, L, "fig6-fake-vortex.png")


def main():
    R = json.load(open(os.path.join(RUNS, "results18.json"), encoding="utf-8"))
    F = dict(np.load(os.path.join(RUNS, "fig18.npz")))
    args = sys.argv[1:]
    langs = [l for l in ("ko", "en") if f"--{l}" in args] or ["ko", "en"]
    only = [a for a in args if not a.startswith("--")]
    for lang in langs:
        L = L10N[lang]
        print(lang)
        for name, fn in (("1", fig1), ("2", fig2), ("3", fig3), ("4", fig4), ("5", fig5), ("6", fig6)):
            if not only or name in only:
                out = fn(L, R, F)
                if name == "1":
                    print("   path up/down", out)


if __name__ == "__main__":
    main()
