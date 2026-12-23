"""OCD 3편 검증. 실패가 하나라도 있으면 종료 코드 1. results.npz(study.py)가 있어야 한다.

1. 균일막: 두 규칙 모두 박막의 r_p 와 같다
2. 에너지: 흡수 없는 격자에서 R + T = 1. 두 규칙 모두 통과한다(이 검사로는 규칙의 잘못을 못 잡는다)
3. 다른 구현: 1편 코드(rcwa_ref.py, Li 규칙, S-행렬·공학 규약)와 기준 대상 r_p
4. M = 0: Li 꼴은 1축 유효 매질 박막(<1/eps>^-1, <eps>), 로랑 꼴은 등방 <eps> 박막
5. opticore 대조(opticore_reference.json, repo_opticore 1740b0e): 규약, A·B·C·D 전부
6. 장난감: 역규칙은 곱을 정확히 복원하고, 로랑 규칙은 0번 계수가 1/M 로 틀리며 벽의 넘침이 |f^g^|/8 로 간다
7. 장: E_x 는 벽에서 eps 비만큼 뛰고 D = eps E_x, E_z 는 이어진다
8. 수렴: 로랑 꼴 기울기 -1, Li 꼴은 그보다 가파르고 TE 보다 완만하다. 두 꼴은 같은 값으로 간다
9. 슬랩이 늘면 Li 의 TM 수렴이 더뎌진다
10. 1편의 골: r_p 에만 있고, 차수가 있어야 생기고, 피치를 따라 문턱보다 짧은 쪽에 서고, 흡수를 끄면 빛이 실리콘 속 차수로 빠진다
"""
from __future__ import annotations

import json
import os
import sys
import warnings

import numpy as np

import rcwa_ref
from materials import eps_si, eps_si_rumpf, nk_si
from rcwa_te import solve_te
from rcwa_tm import rp_uniaxial_film, solve_tm
from study import AOI, FILL, PITCH, rect_layers, trap_layers, trapezoid_fills

warnings.filterwarnings("ignore", category=RuntimeWarning)
HERE = os.path.dirname(os.path.abspath(__file__))
FAIL = []


def check(name, ok, detail):
    print(("PASS " if ok else "FAIL ") + name + "  " + detail)
    if not ok:
        FAIL.append(name)


def slope(M, err):
    return np.polyfit(np.log(M), np.log(err), 1)[0]


def main():
    R = np.load(os.path.join(HERE, "results.npz"))
    op = json.load(open(os.path.join(HERE, "opticore_reference.json"), encoding="utf-8"))
    cj = lambda v: complex(v[0], -v[1])          # opticore 는 n - ik 쪽: 켤레가 이 글의 값

    # 1. 균일막
    worst = 0.0
    for wl in (300.0, 400.0, 600.0, 800.0):
        e = eps_si(wl)
        ref = rp_uniaxial_film(wl, [(80.0, e, e)], 2.1, AOI)
        for rule in ("li", "laurent"):
            worst = max(worst, abs(solve_tm(wl, AOI, PITCH, [(80.0, e, e, FILL)], 2.1, M=5, rule=rule) - ref))
    check("1 균일막", worst < 1e-13, f"max {worst:.1e}")

    # 2. 에너지
    worst = {"li": 0.0, "laurent": 0.0}
    for P in (100.0, 400.0, 700.0):
        for rule in worst:
            s = solve_tm(600.0, AOI, P, [(80.0, 4.0, 1.0, FILL)], 2.25, M=30, rule=rule, full=True)
            worst[rule] = max(worst[rule], abs(s["R"].sum() + s["T"].sum() - 1.0))
    check("2 에너지(두 규칙)", max(worst.values()) < 1e-12, f"li {worst['li']:.1e}, 로랑 {worst['laurent']:.1e}")

    # 3. 1편 코드
    worst = 0.0
    dz, fills = trapezoid_fills(32)
    for wl in (300.0, 408.0, 500.0, 600.0, 800.0):
        e, er = eps_si(wl), eps_si_rumpf(wl)
        mine = solve_tm(wl, AOI, PITCH, trap_layers(e), e, M=30)
        J = rcwa_ref.solve(wl, AOI, 0.0, PITCH, [(dz, er, 1.0, f) for f in fills], er, M=30)
        worst = max(worst, abs(mine - np.conj(J[0, 0])))
    check("3 1편 코드 r_p", worst < 1e-11, f"max {worst:.1e}")

    # 4. M = 0
    w4 = [0.0, 0.0]
    for wl in (400.0, 600.0):
        e = eps_si(wl)
        li = solve_tm(wl, AOI, PITCH, trap_layers(e), e, M=0, rule="li")
        la = solve_tm(wl, AOI, PITCH, trap_layers(e), e, M=0, rule="laurent")
        uni = rp_uniaxial_film(wl, [(dz, 1.0 / (f / e + 1 - f), f * e + 1 - f) for f in fills], e, AOI)
        iso = rp_uniaxial_film(wl, [(dz, f * e + 1 - f, f * e + 1 - f) for f in fills], e, AOI)
        w4 = [max(w4[0], abs(li - uni)), max(w4[1], abs(la - iso))]
    check("4 M = 0 극한", max(w4) < 1e-13, f"Li-1축 {w4[0]:.1e}, 로랑-등방 {w4[1]:.1e}")

    # 5. opticore
    E = op["E_conventions"]["fresnel_check_bare_si_400nm"]["by_aoi_deg"]
    d = max(abs(rp_uniaxial_film(400.0, [], eps_si(400.0), float(a)) - cj(E[a]["r_p_opticore"])) for a in E)
    check("5E 맨 Si r_p(규약)", d < 1e-9, f"{d:.1e}")
    A = op["A_nominal"]
    wl = np.array(A["wavelength_nm"])
    for name, M, ns in (("fit", 30, 32), ("synthetic", 60, 64)):
        s = A["settings"][name]
        ref = np.array(s["r_p_real"]) - 1j * np.array(s["r_p_imag"])
        mine = np.array([solve_tm(w, AOI, PITCH, trap_layers(eps_si(w), ns), eps_si(w), M=M) for w in wl])
        dd = np.max(np.abs(mine - ref))
        check(f"5A {name}({M}, {ns}) 51 파장", dd < 1e-9, f"max {dd:.1e}")
    B = op["B_li_vs_classical"]["wavelengths"]
    for w in B:
        e = eps_si(float(w))
        for rule, key in (("li", "li"), ("laurent", "classical")):
            dd = max(abs(solve_tm(float(w), AOI, PITCH, rect_layers(e), e, M=r["N"], rule=rule) - cj(r["r_p"])) for r in B[w][key])
            check(f"5B {w} nm {key} N 2~200", dd < 1e-9, f"max {dd:.1e}")
    e = eps_si(400.0)
    dd = max(abs(solve_tm(400.0, AOI, PITCH, trap_layers(e), e, M=r["N"]) - cj(r["r_p"])) for r in op["C_ocd_line_orders"]["by_orders"])
    check("5C 기준 대상 N 10~160", dd < 1e-9, f"max {dd:.1e}")
    de, dr = 0.0, 0.0
    for row in op["D_lossless_efficiencies"]["rows"]:
        w = row["wavelength_nm"]
        e = nk_si(w)[0] ** 2 + 0j
        for pol, f in (("TM", solve_tm), ("TE", solve_te)):
            s = f(w, AOI, PITCH, trap_layers(e), e, M=30, full=True)
            kx = np.sin(np.deg2rad(AOI)) - s["m"] * w / PITCH
            for side, arr, key in (("reflected", s["R"], "R"), ("transmitted", s["T"], "T")):
                for o in row[pol][side]:
                    j = np.argmin(abs(kx - o["kx_over_k0"]))
                    de = max(de, abs(arr[j] - o[key]))
            dr = max(dr, abs(s["r"][30] - cj(row[pol]["zeroth_order_r"])))
    check("5D 무손실 차수별 효율", de < 1e-10 and dr < 1e-9, f"효율 {de:.1e}, 0차 r {dr:.1e}")

    # 6. 장난감
    Ms = R["toy_M"]
    err0 = R["toy_err0"]
    inv_worst = max(np.max(np.abs(R[f"toy_inv_{M}"] - 1.0)) for M in Ms)
    s0 = slope(Ms, err0)
    lim = float(R["toy_overshoot_limit"])
    peak = np.max(R[f"toy_lau_{Ms[-1]}"]) - 1.0
    check("6 장난감", inv_worst < 1e-10 and -1.1 < s0 < -0.9 and abs(peak / lim - 1) < 0.1,
          f"역규칙 {inv_worst:.1e}, 로랑 0번 계수 기울기 {s0:.2f}, 넘침 {peak:.3f} 대 극한 {lim:.3f}(M {Ms[-1]})")

    # 7. 장
    x = R["fld_x"]
    eps = complex(R["fld_eps"])
    w = FILL * PITCH / 2
    i_in = np.argmin(abs(x - (w - 0.5)))
    i_out = np.argmin(abs(x - (w + 0.5)))
    dj = abs(R["fld_D"][i_out] / R["fld_D"][i_in])
    zj = abs(R["fld_Ez"][i_out] / R["fld_Ez"][i_in])
    epsx = np.where(np.abs(x) < w, eps, 1.0)
    away = np.abs(np.abs(x) - w) > 3.0   # E_x 자신은 끊겨서 벽 근처에 깁스 출렁임이 남는다
    rel = np.max(np.abs(R["fld_Ex"] - R["fld_D"] / epsx)[away]) / np.max(np.abs(R["fld_Ex"]))
    check("7 벽의 장(400 nm, 벽 양쪽 0.5 nm)", abs(dj - 1) < 0.15 and abs(zj - 1) < 0.05 and rel < 0.05,
          f"|D| 비 {dj:.2f}, |E_z| 비 {zj:.2f}, 벽 3 nm 밖에서 |E_x - D/eps| / max|E_x| {rel:.3f} (|eps| {abs(eps):.1f})")

    # 8. 수렴
    M = R["conv_M"]
    sel = (M >= 10) & (M <= 80)
    for wl in (400, 600):
        eli = np.abs(R[f"conv_li_{wl}"] - R[f"conv_ref_tm_{wl}"])
        ela = np.abs(R[f"conv_la_{wl}"] - R[f"conv_ref_tm_{wl}"])
        ete = np.abs(R[f"conv_te_{wl}"] - R[f"conv_ref_te_{wl}"])
        sl, sa, st = slope(M[sel], eli[sel]), slope(M[sel], ela[sel]), slope(M[sel], ete[sel])
        gap = abs(R[f"conv_la500_{wl}"] - R[f"conv_ref_tm_{wl}"])
        check(f"8 수렴 {wl} nm", -1.15 < sa < -0.85 and sl < -1.3 and st < sl and gap < 1e-3,
              f"기울기 로랑 {sa:.2f}, Li {sl:.2f}, TE {st:.2f}; M 500 두 꼴의 차 {gap:.1e}")

    # 9. 슬랩
    Md = R["slab_M"]
    sel = (Md >= 10) & (Md <= 40)
    sl = {int(n): slope(Md[sel], np.abs(R[f"slab_li_{n}"] - R[f"slab_ref_{n}"])[sel]) for n in R["slab_n"]}
    check("9 슬랩 수", sl[1] < sl[8] < sl[32], ", ".join(f"{n}: {v:.2f}" for n, v in sl.items()))

    # 10. 골
    wf = R["dip_wl"]
    ap, as_ = np.abs(R["dip_rp"]), np.abs(R["dip_rs"])
    dip = wf[np.argmin(ap)]
    smooth = np.max(np.abs(np.diff(as_, 2)))
    m0 = R["dip_li_M0"]
    no_dip0 = np.argmin(m0) in (0, len(m0) - 1)
    gaps = R["pitch_thr"] - R["pitch_dip"]
    TM = R["eff_TM"]
    i404 = np.argmin(abs(R["eff_wl"] - 404.0))
    check("10 골", 400 <= dip <= 420 and smooth < 5e-3 and no_dip0 and np.all((gaps > 0) & (gaps < 25))
          and TM[0, i404] < 0.05 and TM[2, i404] > 0.6,
          f"|r_p| 최소 {dip:.0f} nm, |r_s| 2계 차분 {smooth:.1e}, M 0 골 없음 {no_dip0}, 문턱-골 {np.round(gaps, 1)}, "
          f"404 nm TM R0 {TM[0, i404]:.3f} T(+1) {TM[2, i404]:.3f}")

    print("\n" + ("모두 맞음" if not FAIL else f"실패 {len(FAIL)}: {FAIL}"))
    sys.exit(1 if FAIL else 0)


if __name__ == "__main__":
    main()
