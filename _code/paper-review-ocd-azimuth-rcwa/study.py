"""방위각을 돌리며 선폭(CD)과 높이의 감도를 계산한다. 결과는 results.npz 에 저장.

실행: python study.py            (처음 한 번 1분 남짓)
      python study.py --summary  (저장된 결과로 요약만)

구조(독자 예제, 논문의 구조가 아니다)
    실리콘 기판 위 실리콘 직사각 선, 주기 100 nm, 선폭 30 nm, 높이 60 nm, 선 사이는 공기.
    입사각 65°, 파장 250~850 nm(5 nm 간격), 방위각 0~90°(5° 간격).
    주기 100 nm 이면 250 nm 에서도 0차만 반사로 전파한다(조건 lambda > p (1 + sin 65°) = 191 nm).

감도
    S      : 논문 식 (1)의 꼴. 파라미터를 nominal ± delta 로 바꾼 두 스펙트럼의 차이를
             위 삼각 9원소에 대해 |차이|/2 를 파장 평균하고 9개를 평균.
    sigma1 : 그 파라미터 하나만 푼다고 할 때 불확도(잡음이 원소·파장마다 같은 백색 잡음이라 놓고).
             sigma1 = sigma_noise / ||dM/dp||.
    sigma2 : 선폭과 높이를 함께 풀 때 불확도. sqrt([(J^T J)^-1]_pp) * sigma_noise.
    rho    : 두 파라미터의 신호 모양이 얼마나 닮았나(코사인). 1 에 가까우면 서로 구분이 어렵다.
"""

import sys

import numpy as np

from rcwa_conical import UPPER9, mueller_spectrum

PITCH, CD, HEIGHT = 100.0, 30.0, 60.0
THETA = 65.0
WLS = np.arange(250.0, 850.0 + 0.1, 5.0)
PHIS = np.arange(0.0, 90.0 + 0.1, 5.0)
DELTA = 1.0  # nm
OUT = "results.npz"


def compute():
    shape = (len(PHIS), len(WLS), 4, 4)
    M0, Mcp, Mcm, Mhp, Mhm = (np.empty(shape) for _ in range(5))
    for i, ph in enumerate(PHIS):
        M0[i] = mueller_spectrum(WLS, THETA, ph, PITCH, CD, HEIGHT)
        Mcp[i] = mueller_spectrum(WLS, THETA, ph, PITCH, CD + DELTA, HEIGHT)
        Mcm[i] = mueller_spectrum(WLS, THETA, ph, PITCH, CD - DELTA, HEIGHT)
        Mhp[i] = mueller_spectrum(WLS, THETA, ph, PITCH, CD, HEIGHT + DELTA)
        Mhm[i] = mueller_spectrum(WLS, THETA, ph, PITCH, CD, HEIGHT - DELTA)
        print(f"phi {ph:4.0f}° 끝", flush=True)
    np.savez(OUT, PHIS=PHIS, WLS=WLS, M0=M0, Mcp=Mcp, Mcm=Mcm, Mhp=Mhp, Mhm=Mhm,
             meta=np.array([PITCH, CD, HEIGHT, THETA, DELTA]))


def _vec(Mp, Mm):
    """9원소 × 파장을 한 줄로 편 중앙 차분 dM/dp (단위 1/nm)."""
    return np.concatenate([(Mp[:, i, j] - Mm[:, i, j]) / (2 * DELTA) for (i, j) in UPPER9])


def metrics(r):
    PH = r["PHIS"]
    S_cd, S_h, sig1_cd, sig1_h, sig2_cd, sig2_h, rho = ([] for _ in range(7))
    for k in range(len(PH)):
        Mcp, Mcm, Mhp, Mhm = r["Mcp"][k], r["Mcm"][k], r["Mhp"][k], r["Mhm"][k]
        S_cd.append(np.mean([np.mean(np.abs(Mcp[:, i, j] - Mcm[:, i, j])) / 2 for (i, j) in UPPER9]))
        S_h.append(np.mean([np.mean(np.abs(Mhp[:, i, j] - Mhm[:, i, j])) / 2 for (i, j) in UPPER9]))
        jc, jh = _vec(Mcp, Mcm), _vec(Mhp, Mhm)
        sig1_cd.append(1 / np.linalg.norm(jc))
        sig1_h.append(1 / np.linalg.norm(jh))
        Jm = np.stack([jc, jh], axis=1)
        C = np.linalg.inv(Jm.T @ Jm)
        sig2_cd.append(np.sqrt(C[0, 0]))
        sig2_h.append(np.sqrt(C[1, 1]))
        rho.append(jc @ jh / (np.linalg.norm(jc) * np.linalg.norm(jh)))
    return {k: np.array(v) for k, v in dict(S_cd=S_cd, S_h=S_h, sig1_cd=sig1_cd, sig1_h=sig1_h,
                                              sig2_cd=sig2_cd, sig2_h=sig2_h, rho=rho).items()}


def summary():
    r = np.load(OUT)
    m = metrics(r)
    PH = r["PHIS"]
    i45 = int(np.where(PH == 45)[0][0])
    print(" phi   S_cd     S_h      rho    sig1_cd  sig2_cd  sig1_h   sig2_h  (sigma 는 잡음 1 기준 nm)")
    for k, ph in enumerate(PH):
        print(f"{ph:4.0f}  {m['S_cd'][k]:.5f}  {m['S_h'][k]:.5f}  {m['rho'][k]:+.3f}  "
              f"{m['sig1_cd'][k]:.4f}  {m['sig2_cd'][k]:.4f}  {m['sig1_h'][k]:.4f}  {m['sig2_h'][k]:.4f}")
    for key, better in (("S_cd", max), ("S_h", max), ("sig2_cd", min), ("sig2_h", min), ("sig1_cd", min)):
        v = m[key]
        k = int(np.argmax(v) if better is max else np.argmin(v))
        gain = (v[k] / v[i45] - 1) * 100 if better is max else (1 - v[k] / v[i45]) * 100
        print(f"{key:8s}: 최적 {PH[k]:.0f}°, 45° 대비 {gain:+.1f} %")
    off = [(0, 2), (0, 3), (1, 2), (1, 3)]
    for ph in (0, 45, 90):
        k = int(np.where(PH == ph)[0][0])
        print(f"phi {ph}: 비대각 블록 최대 |m| = {max(np.max(np.abs(r['M0'][k][:, i, j])) for i, j in off):.2e}")
    return m


if __name__ == "__main__":
    if "--summary" not in sys.argv:
        compute()
    summary()
