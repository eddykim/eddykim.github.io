"""박막 반사·타원계측 계산기(JS)의 기준표를 파이썬 쪽에서 뽑는다.

기준값은 _code/ellipsometry-thin-film-multilayer-reflectance/ 의 세 구현
(로아드·TMM·SMM)에서 가져온다. 세 구현은 verify_methods.py 에서 서로
3.6e-16 안에서 일치하는 것이 확인되어 있으므로, 여기서도 세 값이 모두
일치하는지 다시 보고 어긋나면 멈춘다.

부호 규약은 그 시리즈와 같다.
  · 복소굴절률 N = n - i k  (흡수는 허수부가 음수)
  · r_s = (N_a cos_a - N_b cos_b) / (N_a cos_a + N_b cos_b)
  · r_p = (N_b cos_a - N_a cos_b) / (N_b cos_a + N_a cos_b)   (Fresnel 규약)
  · rho = r_p / r_s,  Psi = atan|rho|,  Delta = arg(rho)

실행: python3.13 make_reference.py
출력: reference.json  (JS 테스트가 읽는다)
"""
import json
import os
import sys

import numpy as np

SERIES = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "..", "..", "ellipsometry-thin-film-multilayer-reflectance",
)
sys.path.insert(0, os.path.abspath(SERIES))

from rouard import rouard_r          # noqa: E402
from smm_tensor import smm_reflectance_tensor  # noqa: E402
from tmm import tmm_rt               # noqa: E402

TOL_METHODS = 1e-12   # 세 구현끼리 허용하는 차이


# ── 분산식 ───────────────────────────────────────────────────────────────
# 계산기가 품는 분산 모형. JS 쪽과 같은 식을 같은 계수로 쓴다.

def sellmeier(wl_nm, B, C):
    """n^2 - 1 = sum_i B_i L^2 / (L^2 - C_i),  L = 파장[um]."""
    L2 = (wl_nm / 1000.0) ** 2
    n2 = 1.0
    for b, c in zip(B, C):
        n2 += b * L2 / (L2 - c)
    return np.sqrt(n2)


# Malitson, J. Opt. Soc. Am. 55, 1205 (1965) — 용융실리카
FUSED_SILICA = {
    "B": [0.6961663, 0.4079426, 0.8974794],
    "C": [0.0684043 ** 2, 0.1162414 ** 2, 9.896161 ** 2],
}


def cauchy(wl_nm, A, B, C):
    """n(L) = A + B/L^2 + C/L^4,  L = 파장[um]."""
    L = wl_nm / 1000.0
    return A + B / L ** 2 + C / L ** 4


# ── 기준표에 담을 경우들 ─────────────────────────────────────────────────
# n_of: 파장[nm] -> 매질별 복소굴절률 리스트, d: 박막 두께 리스트

def const_stack(values):
    return lambda wl: [complex(v) for v in values]


CASES = [
    {
        "name": "bare-si",
        "note": "박막 없는 Si 기판. 층이 0개일 때를 본다",
        "n_of": const_stack([1.0, 3.88 - 0.02j]),
        "d": [],
        "wl": [400.0, 633.0, 1000.0],
        "aoi": [0.0, 45.0, 75.3, 85.0],
    },
    {
        "name": "sio2-300-on-si",
        "note": "엘립소메트리 3편 그림의 기본 구조",
        "n_of": const_stack([1.0, 1.46, 3.88 - 0.02j]),
        "d": [300.0],
        "wl": [400.0, 550.0, 633.0, 800.0, 1000.0],
        "aoi": [0.0, 30.0, 65.0, 70.0, 75.0, 85.0],
    },
    {
        "name": "absorbing-film-on-si",
        "note": "흡수성 박막. 복소 cos(theta)와 복소 beta를 함께 본다",
        "n_of": const_stack([1.0, 2.5 - 0.3j, 3.88 - 0.02j]),
        "d": [80.0],
        "wl": [450.0, 633.0, 900.0],
        "aoi": [0.0, 60.0, 80.0],
    },
    {
        "name": "three-layer",
        "note": "verify_methods.py 와 같은 3층 구조",
        "n_of": const_stack([1.0, 1.46, 2.35, 2.02, 3.88 - 0.02j]),
        "d": [120.0, 80.0, 45.0],
        "wl": [500.0, 633.0, 850.0],
        "aoi": [0.0, 65.0, 78.0],
    },
    {
        "name": "tir-glass-to-air",
        "note": "유리에서 공기로. 임계각을 넘겨 전반사가 되는 구간을 본다",
        "n_of": const_stack([1.5, 1.0]),
        "d": [],
        "wl": [633.0],
        "aoi": [0.0, 30.0, 41.0, 41.8103149, 45.0, 60.0, 85.0],
    },
    {
        "name": "fused-silica-film-dispersive",
        "note": "분산식(Malitson)으로 박막 굴절률을 파장마다 계산한다",
        "n_of": lambda wl: [
            1.0,
            complex(sellmeier(wl, FUSED_SILICA["B"], FUSED_SILICA["C"])),
            3.88 - 0.02j,
        ],
        "d": [500.0],
        "wl": [365.0, 400.0, 546.1, 633.0, 1064.0, 1550.0],
        "aoi": [0.0, 70.0],
    },
    {
        "name": "cauchy-film-dispersive",
        "note": "Cauchy 계수로 박막 굴절률을 파장마다 계산한다 (A=1.45, B=0.004, C=0)",
        "n_of": lambda wl: [
            1.0,
            complex(cauchy(wl, 1.45, 0.004, 0.0)),
            3.88 - 0.02j,
        ],
        "d": [250.0],
        "wl": [400.0, 550.0, 700.0, 900.0],
        "aoi": [0.0, 70.0],
    },
]


def three_methods(n_list, d_list, wl, th, pol):
    """세 구현의 r 을 구하고, 서로 어긋나면 멈춘다."""
    r_rou = rouard_r(n_list, d_list, wl, th, pol)
    r_tmm = tmm_rt(n_list, d_list, wl, th, pol)[0]
    r_smm = smm_reflectance_tensor(
        n_list, d_list, np.array([th]), np.array([wl]), pol
    ).ravel()[0]
    gap = max(abs(r_rou - r_tmm), abs(r_smm - r_tmm))
    if gap > TOL_METHODS:
        raise SystemExit(
            f"파이썬 세 구현이 어긋났다: {gap:.3e} "
            f"(n={n_list}, d={d_list}, wl={wl}, th={np.degrees(th):.4f}, pol={pol})"
        )
    return r_rou, gap


def main():
    out = {
        "generated_by": "_code/tools/thin-film-calculator/make_reference.py",
        "convention": {
            "refractive_index": "N = n - i k",
            "r_s": "(Na cosa - Nb cosb) / (Na cosa + Nb cosb)",
            "r_p": "(Nb cosa - Na cosb) / (Nb cosa + Na cosb)",
            "rho": "r_p / r_s",
            "psi_deg": "degrees(atan(abs(rho)))",
            "delta_deg": "degrees(angle(rho)), (-180, 180]",
        },
        "dispersion": {
            "fused_silica_sellmeier": FUSED_SILICA,
            "cauchy_example": {"A": 1.45, "B": 0.004, "C": 0.0},
        },
        "cases": [],
    }

    worst = 0.0
    n_points = 0
    for case in CASES:
        rows = []
        for wl in case["wl"]:
            n_list = case["n_of"](wl)
            for aoi in case["aoi"]:
                th = np.radians(aoi)
                r_s, g1 = three_methods(n_list, case["d"], wl, th, "s")
                r_p, g2 = three_methods(n_list, case["d"], wl, th, "p")
                worst = max(worst, g1, g2)
                rho = r_p / r_s
                rows.append({
                    "wl": wl,
                    "aoi": aoi,
                    "n": [[z.real, z.imag] for z in n_list],
                    "rs": [r_s.real, r_s.imag],
                    "rp": [r_p.real, r_p.imag],
                    "Rs": float(abs(r_s) ** 2),
                    "Rp": float(abs(r_p) ** 2),
                    "psi_deg": float(np.degrees(np.arctan(np.abs(rho)))),
                    "delta_deg": float(np.degrees(np.angle(rho))),
                })
                n_points += 1
        out["cases"].append({
            "name": case["name"],
            "note": case["note"],
            "d": case["d"],
            "rows": rows,
        })

    out["python_method_agreement"] = worst
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "reference.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
        f.write("\n")

    print(f"경우 {len(CASES)}개, 점 {n_points}개를 reference.json 에 썼다.")
    print(f"파이썬 세 구현의 최대 불일치: {worst:.3e}  (한계 {TOL_METHODS:.0e})")


if __name__ == "__main__":
    main()
