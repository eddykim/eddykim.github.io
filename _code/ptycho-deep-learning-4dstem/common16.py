"""16편 공통: 경로, 15편 코드 불러오기, 참값 만들기, 정합(평행 이동·대칭), 자리 통계.

15편 코드(_code/ptycho-electron-4dstem)를 그대로 불러 쓴다. 환경 변수:
  PTY15_CODE  15편 코드 폴더 (기본: 이 폴더 옆)
  PTY14_DATA  데이터 폴더 (STO_small.h5)        — 15편과 같다
  PTY15_RUNS  15편 결과 폴더 (synth15.npz 등)
  PTY16_RUNS  16편 결과 폴더
"""
import os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
P15 = os.environ.get('PTY15_CODE', os.path.join(HERE, '..', 'ptycho-electron-4dstem'))
sys.path.insert(0, P15)
RUNS15 = os.environ.get('PTY15_RUNS', 'E:/repo_ptycho/runs15')
RUNS16 = os.environ.get('PTY16_RUNS', 'E:/repo_ptycho/runs16')
os.makedirs(RUNS16, exist_ok=True)

A_STO = 3.905


def band_truth(vproj, vsamp, ncells, sig, pix, shape, band_pix=0.30, offset=(0.0, 0.0)):
    """참값 sigma × 투영 퍼텐셜(셀 ncells 개)을 화소 pix [Å] 격자 shape 에. 주기 경계, 대역은 1/(2 band_pix)."""
    v = vproj * sig * ncells
    L = v.shape[0] * vsamp
    vf = np.fft.fft2(v)
    f = np.fft.fftfreq(v.shape[0], d=vsamp)
    FY, FX = np.meshgrid(f, f, indexing='ij')
    vf[(np.abs(FY) > 1 / (2 * band_pix)) | (np.abs(FX) > 1 / (2 * band_pix))] = 0
    vb = np.real(np.fft.ifft2(vf))
    from scipy.ndimage import map_coordinates
    yy, xx = np.indices(shape).astype(float)
    py = ((yy * pix + offset[0]) % L) / vsamp
    px = ((xx * pix + offset[1]) % L) / vsamp
    return map_coordinates(vb, [py, px], order=1, mode='grid-wrap')


DIHEDRAL = {
    'id': lambda a: a, 'r90': lambda a: np.rot90(a, 1), 'r180': lambda a: np.rot90(a, 2), 'r270': lambda a: np.rot90(a, 3),
    'T': lambda a: a.T, 'Tr90': lambda a: np.rot90(a.T, 1), 'Tr180': lambda a: np.rot90(a.T, 2), 'Tr270': lambda a: np.rot90(a.T, 3),
}


def register(img, truth_big, ops=('id',)):
    """img (작은 영상) 를 truth_big (큰 주기 참값) 안에서 정규화 상관이 가장 큰 자리·대칭으로 맞춘다.
    반환 (상관, 기울기, 대칭 이름, 맞춘 참값 조각)."""
    best = None
    for name in ops:
        a = DIHEDRAL[name](img)
        h, w = a.shape
        H, W = truth_big.shape
        a0 = a - a.mean()
        na = np.sqrt((a0 * a0).sum())
        for dy in range(H - h + 1):
            for dxx in range(W - w + 1):
                b = truth_big[dy:dy + h, dxx:dxx + w]
                b0 = b - b.mean()
                c = float((a0 * b0).sum() / (na * np.sqrt((b0 * b0).sum())))
                if best is None or c > best[0]:
                    best = (c, float((a0 * b0).sum() / (b0 * b0).sum()), name, b)
    return best


def align_origin_safe(img, pix, b1, b2, nb=24):
    """15편 cells15.align_origin 과 같되, (u % 1) 이 부동소수 반올림으로 1.0 이 되는 경계에서 색인이 넘치지 않게 자른다."""
    from scipy.ndimage import gaussian_filter
    yy, xx = np.indices(img.shape) * pix
    u = b1[0] * yy + b1[1] * xx
    v = b2[0] * yy + b2[1] * xx
    iu = np.minimum(np.floor((u % 1) * nb).astype(int), nb - 1).ravel()
    iv = np.minimum(np.floor((v % 1) * nb).astype(int), nb - 1).ravel()
    s = np.zeros((nb, nb))
    c = np.zeros((nb, nb))
    np.add.at(s, (iu, iv), img.ravel())
    np.add.at(c, (iu, iv), 1)
    sm = gaussian_filter(s / np.maximum(c, 1), 1.0, mode='wrap')
    i, j = np.unravel_index(np.argmax(sm), sm.shape)
    return ((i + 0.5) / nb, (j + 0.5) / nb)


def sites(img, pix):
    """15편과 같은 자리 통계(반지름 0.4 Å). 산소 − 빈자리, 양이온 − 빈자리, Sr − TiO 와 표준오차 배수."""
    from cells15 import lattice_basis, site_stats
    im = img - img.mean()
    b1, b2 = lattice_basis(im, pix, A_STO)
    o = align_origin_safe(im, pix, b1, b2)
    st = site_stats(im, pix, b1, b2, o)
    cat = (st['A'][0] + st['B'][0]) / 2
    return dict(cat_empty=float(cat - st['empty'][0]), O_empty=float(st['O'][0] - st['empty'][0]),
                O_se=float((st['O'][0] - st['empty'][0]) / np.hypot(st['O'][1], st['empty'][1])),
                AB_se=float((st['A'][0] - st['B'][0]) / np.hypot(st['A'][1], st['B'][1])),
                a=[float(1 / np.linalg.norm(b1)), float(1 / np.linalg.norm(b2))])
