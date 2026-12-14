"""14편 공통: 경로, 파장별 어긋남 재기, 합성 결과 평가.

경로
  PTY14_DATA  데이터 폴더(기본: 이 폴더의 data/). Brain_smoothBeam_poly_bin8.hdf5 와 합성 데이터 synth14/ 가 놓인다.
  PTY14_RUNS  복원 결과 폴더(기본: PTY14_DATA/runs14). run_ptylab14.py 의 출력 .npz 가 놓인다.

numpy·scipy 만 쓴다(PtyLab 없이 돈다).
"""
import os

import numpy as np
from scipy.ndimage import fourier_shift, gaussian_filter

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.environ.get("PTY14_DATA", os.path.join(HERE, "data"))
RUNS = os.environ.get("PTY14_RUNS", os.path.join(DATA, "runs14"))
BRAIN = os.path.join(DATA, "Brain_smoothBeam_poly_bin8.hdf5")
SYNTH = os.path.join(DATA, "synth14")


def run(name):
    """복원 결과 하나를 읽는다. 없으면 None."""
    path = os.path.join(RUNS, name + ".npz")
    if not os.path.exists(path):
        return None
    d = np.load(path)
    return {k: np.asarray(d[k]) for k in d.files}


# ── 파장별 시편의 평행 이동 ────────────────────────────────────────────────
# 위상 영상은 파장마다 상수 위상과 기울기가 달라 그대로 상관을 걸면 흔들린다.
# 복소 시편의 기울기 세기(경계 영상)는 그런 차이에 둔해서, 그것끼리 상호상관을 건다.

H = 256  # 가운데 512² 창(주사 영역 안)


def edge_image(O, h=H):
    c = O.shape[-1] // 2
    z = O[c - h:c + h, c - h:c + h]
    z = z * np.conj(np.mean(z)) / abs(np.mean(z))
    gy, gx = np.gradient(gaussian_filter(z.real, 2) + 1j * gaussian_filter(z.imag, 2))
    e = np.abs(gy) ** 2 + np.abs(gx) ** 2
    return (e - e.mean()) * np.hanning(2 * h)[:, None] * np.hanning(2 * h)[None]


def xcorr_shift(a, b, lim=10):
    """a 가 b 에 비해 (행, 열)로 얼마나 옮겨져 있는가. ±lim 화소 안에서 봉우리, 포물선 맞춤으로 화소 아래까지."""
    h = a.shape[0] // 2
    cc = np.fft.fftshift(np.real(np.fft.ifft2(np.fft.fft2(a) * np.conj(np.fft.fft2(b)))))
    m = cc[h - lim:h + lim + 1, h - lim:h + lim + 1]
    i = np.unravel_index(np.argmax(m), m.shape)
    ok = 0 < i[0] < 2 * lim and 0 < i[1] < 2 * lim

    def par(v):
        return 0.5 * (v[0] - v[2]) / (v[0] - 2 * v[1] + v[2]) if ok else 0.0

    return (i[0] - lim + par(m[i[0] - 1:i[0] + 2, i[1]]), i[1] - lim + par(m[i[0], i[1] - 1:i[1] + 2]))


def shifts_vs(O, ref=0):
    """파장마다 시편이 파장 ref 의 시편에 비해 옮겨진 양 (행, 열) [화소]."""
    E0 = edge_image(O[ref])
    return np.array([xcorr_shift(edge_image(O[k]), E0) for k in range(O.shape[0])])


def register(O, ref=0):
    """파장마다 평행 이동을 되돌려 파장 ref 에 맞춘 사본."""
    O = O.copy()
    for k, s in enumerate(shifts_vs(O, ref)):
        if k != ref:
            O[k] = np.fft.ifft2(fourier_shift(np.fft.fft2(O[k]), (-s[0], -s[1])))
    return O


# ── 합성 시험 평가 (2절) ───────────────────────────────────────────────────

def eval_synth(t, r):
    """t: 참값(synth_poly.py 의 _truth.npz), r: 복원 결과. 글의 2절 표에 들어가는 값을 돌려준다.

    corr   파장마다 주사 영역 안에서 참 시편과의 정규화 복소 상관
    A      새어 듦 행렬. 되찾은 파장 k 의 위상을 표지 일곱 개 + 공통 무늬 + 상수 + 기울기 둘로
           최소제곱 회귀했을 때 표지 j 의 계수 / 0.6 rad. 참값은 단위행렬.
    dphi   851 nm 와 709 nm 위상차의 오차 rms [rad]
    shift  파장마다 참값에 비한 평행 이동 [화소]
    """
    Ot, Or = t["object"], np.asarray(r["object"])
    nl, No = Ot.shape[0], Ot.shape[-1]
    mk = t["markers"]
    c = No // 2
    yy, xx = np.mgrid[:No, :No]
    scan = (np.abs(yy - c) < 300) & (np.abs(xx - c) < 300)
    # 무게중심 맞춤이 만든 전체 평행 이동을 709 nm 의 상호상관으로 되돌린다(정수 화소)
    a0 = Or[0] - Or[0][scan].mean()
    b0 = Ot[0] - Ot[0][scan].mean()
    cc = np.abs(np.fft.ifft2(np.fft.fft2(a0 * scan) * np.conj(np.fft.fft2(b0 * scan))))
    s = np.array(np.unravel_index(np.argmax(cc), cc.shape))
    s[s > No // 2] -= No
    Or = np.roll(Or, (-s[0], -s[1]), axis=(-2, -1))

    R = 15
    masks = [((yy - m[0]) ** 2 + (xx - m[1]) ** 2 < R ** 2) for m in mk]
    tex = np.angle(Ot[0] * np.exp(-1j * 0.6 * masks[0]))  # 709 nm 의 공통 무늬 위상
    lam = t["spectral"]
    corr, A = [], np.zeros((nl, nl))
    for k in range(nl):
        a, b = Or[k][scan], Ot[k][scan]
        g = np.vdot(b, a)
        corr.append(abs(g) / np.linalg.norm(a) / np.linalg.norm(b))
        ph = np.angle(Or[k] * np.conj(g / abs(g)))[scan]
        X = np.stack([m[scan].astype(float) for m in masks]
                     + [tex[scan] * lam[0] / lam[k], np.ones(scan.sum()),
                        (yy[scan] - c) / 300.0, (xx[scan] - c) / 300.0], 1)
        coef, *_ = np.linalg.lstsq(X, ph, rcond=None)
        A[k] = coef[:nl] / 0.6

    def rel(O1, O0):
        z = O1 * np.conj(O0)
        return np.angle(z * np.conj(np.mean(z[scan])) / abs(np.mean(z[scan])))

    dr, dt = rel(Or[-1], Or[0])[scan], rel(Ot[-1], Ot[0])[scan]
    shift = np.array([xcorr_shift(edge_image(Or[k]), edge_image(Ot[k])) for k in range(nl)])
    off = A[~np.eye(nl, dtype=bool)]
    nn = [A[k, k + 1] for k in range(nl - 1)] + [A[k + 1, k] for k in range(nl - 1)]
    return {"corr": np.array(corr), "A": A, "diag": float(np.mean(np.diag(A))),
            "neighbour": float(np.mean(nn)), "offrms": float(np.sqrt(np.mean(off ** 2))),
            "dphi_true": float(dt.std()), "dphi_err": float((dr - dt).std()), "shift": shift,
            "global_shift": s}
