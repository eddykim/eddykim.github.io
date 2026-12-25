"""OCD 4편 검증. 실패가 하나라도 있으면 종료 코드 1. results.npz(study.py)가 있어야 한다. 1분 안쪽.

1. opticore 대조(opticore_reference.json A, repo_opticore 1740b0e): 차수 x 슬랩 칸마다 r_s, r_p
2. 닫힌 식: 가운데 폭이면 슬랩 면적의 합이 단면의 면적과 같다. 윗면 폭은 CD 를 dz/tan(swa) 줄인 가운데 폭과 같다
3. 기울어진 벽의 솔버(rcwa_slanted.py): swa = 90 이면 rcwa_tm 의 Li 꼴과 같다
4. 참값: 256 슬랩에서 1/M 로 외삽한 값과 3의 솔버가 같은 값으로 간다
5. 계단 오차의 기울기: 차수가 낮으면 -2, 차수를 끝까지 올리면 -1, 윗면·아랫면 폭은 -1
6. N = M 이면 전체 오차가 256 슬랩의 1.3 배 안쪽이다(400·600 nm)
7. 풋팅: 다시 나누면 튀고 고정하면 매끈하다
8. opticore C(Si/SiGe 핀): 매끄러움 지표를 걸음 자료에서 다시 계산한다(값 자체는 재현하지 않는다)
9. 높이와 피치를 바꿔도 슬랩 두께가 P/2M 이면 촘촘한 계단의 1.25 배 안쪽이다. N = M 은 높은 선에서 두 배를 넘는다
"""
from __future__ import annotations

import json
import os
import sys
import warnings

import numpy as np

from generate_figures import truth
from materials import eps_si
from rcwa_slanted import solve_slanted
from rcwa_tm import solve_tm
from staircase import AOI, CD_MID, HT, PITCH, SWA, half_width, slice_sections, slice_uniform, to_layers
from study import r_p, r_s, trap

warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__))
FAIL = []


def check(name, ok, detail):
    print(("PASS " if ok else "FAIL ") + name + "  " + detail, flush=True)
    if not ok:
        FAIL.append(name)


def slope(x, y):
    return np.polyfit(np.log(x), np.log(y), 1)[0]


def main():
    R = np.load(os.path.join(HERE, "results.npz"))
    op = json.load(open(os.path.join(HERE, "opticore_reference.json"), encoding="utf-8"))
    cj = lambda v: complex(v[0], -v[1])

    # 1. opticore. p편광은 지도(B) 전체, s편광은 차수 40 까지
    A = op["A_orders_and_slabs"]["by_wavelength"]
    dp = ds = 0.0
    for wl in (400, 500, 600, 700):
        rows = {(q["N"], q["slabs"]): q for q in A[str(wl)]["rows"]}
        for i, M in enumerate(R["map_M"]):
            for j, n in enumerate(R["map_N"]):
                dp = max(dp, abs(R[f"map_{wl}"][i, j] - cj(rows[(M, n)]["r_p"])))
                if M <= 40 and n <= 64:
                    ds = max(ds, abs(r_s(float(wl), trap(int(n)), int(M)) - cj(rows[(M, n)]["r_s"])))
    check("1 opticore A", max(dp, ds) < 1e-9, f"r_p 256칸 {dp:.1e}, r_s 96칸 {ds:.1e}")

    # 2. 닫힌 식
    hw = half_width()
    d_area = max(abs(sum(d * w for d, w in slice_uniform(hw, HT, n)) - CD_MID * HT) for n in (1, 3, 8, 32))
    f = half_width(foot_h=8.0, foot_w=3.0)
    d_area = max(d_area, abs(sum(d * w for d, w in slice_sections(f, [8.0, HT - 8.0], [2, 5])) - CD_MID * HT - 8.0 * 3.0))
    shift = HT / 32 / np.tan(np.deg2rad(SWA))
    a = np.array(trap(32, where="top"))[:, 1]
    b = np.array(trap(32, cd=CD_MID - shift))[:, 1]
    check("2 면적과 윗면 폭", d_area < 1e-9 and np.abs(a - b).max() < 1e-12, f"면적 {d_area:.1e} nm^2, 윗면 폭 = CD - {shift:.3f} nm")

    # 3, 4. 기울어진 벽
    e = eps_si(400.0)
    lay = to_layers(trap(16), e)
    d = abs(solve_slanted(400.0, AOI, PITCH, lay, e, 90.0, M=10) - solve_tm(400.0, AOI, PITCH, lay, e, M=10))
    check("3 swa 90 극한", d < 1e-12, f"{d:.1e}")
    d = [abs(R[f"slant_slant_{wl}"][-1] - truth(R, wl)) for wl in (400, 600)]
    check("4 참값", max(d) < 3e-5, f"400 nm {d[0]:.1e}, 600 nm {d[1]:.1e} (법선 인수분해 60차, 128 슬랩 대 외삽)")

    # 5. 기울기
    N = R["rule_N"]
    s_mid = [slope(N[3:], R[f"rule_mid_{wl}"][3:, k]) for wl in (400, 600) for k in (0, 1)]
    s_edge = [slope(N[3:], R[f"rule_{w}_{wl}"][3:, k]) for w in ("top", "bot") for wl in (400, 600) for k in (0, 1)]
    hi = abs(R["high_400"][-1] - truth(R, 400))
    s_hi = slope(R["high_N"], hi)
    check("5 기울기", all(-2.1 < s < -1.85 for s in s_mid) and all(-1.12 < s < -0.88 for s in s_edge) and -1.15 < s_hi < -0.9,
          f"가운데(20차) {np.round(s_mid, 2)}, 윗면·아랫면 {np.round(s_edge, 2)}, 400차의 가운데 폭 {s_hi:.2f} {np.array2string(hi, precision=1)}")

    # 6. N = M
    worst = 0.0
    for wl in (400, 600):
        err = abs(R[f"map_{wl}"] - truth(R, wl))
        for M, n in ((30, 32), (60, 64), (120, 128)):
            i, j = list(R["map_M"]).index(M), list(R["map_N"]).index(n)
            worst = max(worst, err[i, j] / err[i, -1])
    check("6 N = M", worst < 1.3, f"256 슬랩 대비 최대 {worst:.2f} 배")

    # 7. 풋팅
    st = lambda k: np.abs(np.diff(R["foot_" + k] - R["foot_ref"], axis=0)).max()
    v = {k: st(k) for k in ("free16", "fixed16", "free32", "fixed32")}
    F, X = R["fit_free16"], R["fit_fixed16"]
    gap = lambda f: max(abs(f[::2, 0] + f[::2, 5] - f[1::2, 0] - f[1::2, 5]))
    check("7 풋팅", v["free16"] > 30 * v["fixed16"] and v["free32"] > 5 * v["fixed32"] and gap(X) < 0.01,
          "기준을 뺀 최대 걸음(도) " + ", ".join(f"{k} {x:.3f}" for k, x in v.items())
          + f"; 두 시작점의 답 차이 다시 나눔 {gap(F):.2f} nm, 고정 {gap(X):.4f} nm")

    # 8. opticore C
    C = op["C_fin_allocation"]
    v = {k: np.array([[q[k]["psi_deg"], q[k]["delta_deg"]] for q in C["steps"]]) for k in ("rechosen", "held")}
    rough = {k: np.abs(np.diff(a, 2, axis=0)).max(0) / np.abs(np.diff(a, axis=0)).max(0) for k, a in v.items()}
    given = {k: np.array([C["roughness"]["values"][k][q] for q in ("psi", "delta")]) for k in v}
    d8 = max(np.abs(rough[k] - given[k]).max() for k in v)
    alloc = [tuple(q["allocation_rechosen"]) for q in C["steps"]]
    flips = sum(a != b for a, b in zip(alloc, alloc[1:]))
    jump = np.abs(v["rechosen"] - v["held"]).max(0)
    step = np.abs(np.diff(v["held"], axis=0)).max(0)
    check("8 opticore C", d8 < 2e-4 and len(set(alloc)) == 2,
          f"매끄러움 지표 차 {d8:.1e}, {len(alloc)}걸음에서 배분이 {flips}번 바뀜, 튀는 크기 Psi {jump[0]:.4f} Delta {jump[1]:.4f} 도, "
          f"고정했을 때 걸음 Psi {step[0]:.4f} Delta {step[1]:.4f} 도")

    # 9. 옮겨 쓰는 규칙. 열: N = M, 두께 P/2M
    q = R["scale_ratio"]
    s_s = [slope([8, 16, 32], x) for x in R["scale_s"]]
    check("9 슬랩 두께 P/2M", q[..., 1].max() < 1.25 and q[:, 2, :, 0].max() > 2 and all(-2.1 < x < -1.85 for x in s_s),
          f"두께 P/2M 최대 {q[..., 1].max():.2f} 배, N = M 최대 {q[..., 0].max():.2f} 배, s편광 기울기(20·80차) {np.round(s_s, 2)}")
    print("\n" + ("모두 맞음" if not FAIL else f"실패 {len(FAIL)}: {FAIL}"))
    sys.exit(1 if FAIL else 0)


if __name__ == "__main__":
    main()
