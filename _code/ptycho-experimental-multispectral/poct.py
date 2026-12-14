"""14편 4·5절: 파장 축의 푸리에 변환이 깊이가 되는 과정(타이코그래피 광간섭 단층촬영, POCT).

반사 배치에서 깊이 z 의 면이 돌려보내는 장은 왕복 위상 exp(i 2π k · 2 n z) 를 진다(k = 1/λ).
면이 여럿이면 파수마다 그 합을 재고, k 축으로 푸리에 변환하면 광경로 2nz 자리에 봉우리가 선다.

  depth_profile(lams, layers, n)  파장 목록에서 깊이 단면 |S(z)| (비균등 k 그대로 직접 DFT)
  resolution(l1, lN, n)           깊이 분해능 Δz = λ1 λN / |λ1 − λN| / (2n)  (Du 2021 식)
  unambiguous_range(lams, n)      헷갈림 없는 깊이 = 1 / (2n δk), δk 는 이웃 파수 간격의 평균
                                  (간격이 고르지 않으면 겹침이 정확한 주기가 아니라 근사가 된다)
  fwhm(z, p)                      봉우리 반높이 너비
"""
import numpy as np


def k_of(lams_nm):
    return 1e3 / np.asarray(lams_nm, float)  # 1/µm


def field(lams_nm, layers, n):
    """layers: [(물리 깊이 µm, 반사 진폭)], 파수마다의 복소 신호."""
    k = k_of(lams_nm)
    return sum(a * np.exp(2j * np.pi * k * 2 * n * z) for z, a in layers)


def depth_profile(lams_nm, sig, n, z=None, window=False):
    """S(z) = Σ_i w_i s(k_i) exp(−i 2π k_i 2 n z). 비균등 k 에서도 보간 없이 그대로 쓴다."""
    k = k_of(lams_nm)
    if z is None:
        z = np.linspace(-40, 40, 8001)
    w = np.hanning(len(k) + 2)[1:-1] if window else np.ones(len(k))
    S = np.exp(-2j * np.pi * np.outer(2 * n * z, k)) @ (w * sig)
    return z, np.abs(S) / np.abs(S).max()


def resolution(l1, lN, n):
    return l1 * lN / abs(lN - l1) / 1e3 / (2 * n)


def unambiguous_range(lams_nm, n):
    dk = np.abs(np.diff(k_of(lams_nm))).mean()
    return 1 / dk / (2 * n)


def fwhm(z, p):
    i = int(np.argmax(p))
    h = p[i] / 2
    l = i
    while l > 0 and p[l] > h:
        l -= 1
    r = i
    while r < len(p) - 1 and p[r] > h:
        r += 1
    # 선형 보간으로 반높이 지점
    zl = np.interp(h, [p[l], p[l + 1]], [z[l], z[l + 1]])
    zr = np.interp(h, [p[r], p[r - 1]], [z[r], z[r - 1]])
    return zr - zl


def uniform_k(l1, lN, N):
    """주파수 등간격 파장 목록(POCT 실험처럼)."""
    return 1e3 / np.linspace(1e3 / l1, 1e3 / lN, N)


BRAIN7 = np.array([709.0, 732.0, 755.4, 779.0, 802.8, 827.0, 851.3])  # Brain 파일의 spectralDensity

if __name__ == "__main__":
    from scipy.signal import find_peaks
    cases = [("TwoLayer 51 (708.8–802.8 nm, n 1.5)", uniform_k(708.8, 802.8, 51), 1.5),
             ("Brain 49 (708.8–851.3 nm, n 1.38)", uniform_k(708.8, 851.3, 49), 1.38),
             ("Brain file 7 (709–851.3 nm, n 1.38)", BRAIN7, 1.38)]
    for name, lams, n in cases:
        z, p = depth_profile(lams, field(lams, [(0, 1.0)], n), n)
        print(f"{name}: 식 {resolution(lams[0], lams[-1], n):.2f} µm, 단면 FWHM {fwhm(z, p):.2f} µm, "
              f"헷갈림 없는 깊이 {unambiguous_range(lams, n):.1f} µm")
    lams, n = BRAIN7, 1.38
    for layers in ([(0, 1.0), (20, 0.7)], [(0, 1.0), (5, 0.7)]):
        z, p = depth_profile(lams, field(lams, layers, n), n, z=np.linspace(-4.6, 4.6, 1841))
        pk, _ = find_peaks(p, height=0.3)
        print(f"  7파장, 층 {layers}: 봉우리 z = {np.round(z[pk], 2).tolist()} (높이 {np.round(p[pk], 2).tolist()})")
