"""15편 공통 함수: 전자 상수, 4D-STEM 보정, 가상 영상, iCoM, 단측파대(SSB) 위상 복원.

규약
- 4D 배열 축은 (주사 y, 주사 x, 검출기 y, 검출기 x).
- 푸리에 변환은 numpy 규약 F(k) = sum f(r) exp(-2 pi i k.r). 공간주파수 k 는 1/Å.
- 프로브 A(k) = 조리개(k) exp(-i chi(k)), 출사파 psi(r) = P(r - R) O(r), 세기 I(k, R) = |F[psi](k)|^2.
- 주사 축 푸리에 변환 G(k, Q) = sum_R I(k, R) exp(-2 pi i Q.R). 약한 위상 시편 O = 1 + i phi 에서
      G(k, Q) = i phi~(Q) [A(k-Q) A*(k) - A(k) A*(k+Q)]        (Q != 0)
  첫 항은 원판이 +Q 로 옮겨 간 겹침(lune+), 둘째 항은 -Q 쪽 겹침(lune-).
- 검출기 좌표 = R(-theta) * 주사 좌표. theta 는 무게중심(CoM) 벡터를 주사 축에 맞추는 회전각.

경로: 환경 변수 PTY15_DATA(기본 E:/repo_ptycho/data), PTY15_RUNS(기본 E:/repo_ptycho/runs15).
"""
import os
import numpy as np

DATA = os.environ.get('PTY15_DATA', 'E:/repo_ptycho/data')
RUNS = os.environ.get('PTY15_RUNS', 'E:/repo_ptycho/runs15')

# ---------------------------------------------------------------- 전자 상수
M0C2 = 510998.95       # eV
HC = 12398.4198        # eV·Å


def wavelength(E):
    """상대론 보정한 전자 파장 [Å], E 는 가속 전압 [V]."""
    return HC / np.sqrt(E * (2 * M0C2 + E))


def sigma(E):
    """상호작용 상수 [rad/(V·Å)]: 위상 = sigma × 투영 퍼텐셜."""
    lam = wavelength(E)
    return 2 * np.pi / (lam * E) * (M0C2 + E) / (2 * M0C2 + E)


# ---------------------------------------------------------------- STO 데이터
E0 = 300e3
DK = 2 * 1.6671 / 64          # 검출기 화소 [1/Å] (해석 A: 끝이 ±1.6671 Å⁻¹)
A_STO = 3.905                 # Å


def load_sto():
    import h5py
    with h5py.File(os.path.join(DATA, 'STO_small.h5'), 'r') as f:
        return f['ds'][()].astype(np.float32)


def det_frame(d=None):
    """실측 검출기에서 측정한 화소: 64×64 창 가운데 4–59 행·열(나머지는 0 으로 채운 틀), 늘 0 인 화소 넷은 뺀다."""
    m = np.zeros((64, 64), bool)
    m[4:60, 4:60] = True
    if d is not None:
        m &= d.sum((0, 1)) > 0
    return m


def det_center(d):
    """평균 회절 무늬(PACBED)의 무게중심 [px]."""
    p = d.mean((0, 1))
    ky, kx = np.indices(p.shape)
    s = p.sum()
    return (p * ky).sum() / s, (p * kx).sum() / s


def bf_radius(d, c):
    """명시야 원판 반지름 [px]: 원판 고원의 절반 문턱을 넘는 면적에서."""
    p = d.mean((0, 1))
    plateau = np.median(p[p > 0.5 * p.max()])
    return np.sqrt((p > 0.5 * plateau).sum() / np.pi)


def com(d, c):
    """패턴마다 무게중심 [px, 검출기 축], 평균을 뺀 값."""
    ky, kx = np.indices(d.shape[2:])
    I = d.sum((2, 3))
    cy = (d * (ky - c[0])).sum((2, 3)) / I
    cx = (d * (kx - c[1])).sum((2, 3)) / I
    return cy - cy.mean(), cx - cx.mean()


def rotate(vy, vx, theta_deg):
    t = np.deg2rad(theta_deg)
    return np.cos(t) * vy - np.sin(t) * vx, np.sin(t) * vy + np.cos(t) * vx


def dft2_at(a, qy, qx):
    """주사 축 (0, 1) 의 이산 푸리에 성분을 정수가 아닌 주파수 (주기/전체 걸음 수) 에서."""
    ny, nx = a.shape[:2]
    ey = np.exp(-2j * np.pi * qy * np.arange(ny) / ny)
    ex = np.exp(-2j * np.pi * qx * np.arange(nx) / nx)
    return np.einsum('i,j,ij...->...', ey, ex, a)


def lattice_peaks(img, n_peaks=8, pad=8, kmin=2.5):
    """영상 푸리에 크기의 국소 최댓값 (dy, dx) [주기/영상], 세기 순."""
    from scipy.ndimage import maximum_filter
    n = img.shape[0]
    w = np.hanning(n)
    N = n * pad
    F = np.abs(np.fft.fftshift(np.fft.fft2((img - img.mean()) * np.outer(w, w), s=(N, N))))
    yy, xx = np.indices(F.shape)
    F[np.hypot(yy - N // 2, xx - N // 2) < kmin * pad] = 0
    pk = (F == maximum_filter(F, size=2 * pad)) & (F > 0.2 * F.max())
    ys, xs = np.nonzero(pk)
    o = np.argsort(F[ys, xs])[::-1][:n_peaks]
    return [((ys[i] - N // 2) / pad, (xs[i] - N // 2) / pad, F[ys[i], xs[i]]) for i in o]


def rotation_from_com(cy, cx, peaks, transpose=False):
    """격자 반사에서 CoM 푸리에 성분이 Q 와 나란해지는 각. 반환 (각, 수직/나란 비) 목록, 좋은 순."""
    C = [(dft2_at(cy, qy, qx), dft2_at(cx, qy, qx)) for qy, qx in peaks]
    out = []
    for th in np.arange(-180, 180, 0.5):
        num = den = 0.0
        for (qy, qx), (Cy, Cx) in zip(peaks, C):
            if transpose:
                Cy, Cx = Cx, Cy
            ry, rx = rotate(Cy, Cx, th)
            q = np.hypot(qy, qx)
            para = (qy * ry + qx * rx) / q
            perp = (-qx * ry + qy * rx) / q
            num += abs(perp) ** 2
            den += abs(para) ** 2
        out.append((num / den, th))
    out.sort()
    return out


def icom(gy, gx):
    """기울기장 (gy, gx) 를 적분한 위상 [주사 화소 단위의 상수배]. 평균 0."""
    ny, nx = gy.shape
    QY, QX = np.meshgrid(np.fft.fftfreq(ny), np.fft.fftfreq(nx), indexing='ij')
    q2 = QY ** 2 + QX ** 2
    q2[0, 0] = 1
    F = (np.fft.fft2(gy) * QY + np.fft.fft2(gx) * QX) / (2j * np.pi * q2)
    F[0, 0] = 0
    return np.real(np.fft.ifft2(F))


def virtual_images(d, c, r_bf):
    ky, kx = np.indices(d.shape[2:])
    r = np.hypot(ky - c[0], kx - c[1])
    return dict(BF=d[..., r < r_bf].sum(-1),
                ABF=d[..., (r > 0.5 * r_bf) & (r < r_bf)].sum(-1),
                ADF=d[..., r > r_bf + 2.3].sum(-1))


# ---------------------------------------------------------------- 수차와 프로브
def chi(ky, kx, lam, ab):
    """수차 위상 [rad]. k 는 1/Å. ab 키: C1(초점 어긋남, Å), A1a·A1b(2회 비점, Å), B2a·B2b(코마, Å),
    A2a·A2b(3회 비점, Å), C3(구면, Å). C1 > 0 은 이 글의 규약에서 '과초점'."""
    k2 = ky ** 2 + kx ** 2
    out = np.pi * lam * k2 * ab.get('C1', 0.0)
    out = out + np.pi * lam * (ab.get('A1a', 0.0) * (kx ** 2 - ky ** 2) + ab.get('A1b', 0.0) * 2 * kx * ky)
    out = out + 2 * np.pi * lam ** 2 * k2 * (ab.get('B2a', 0.0) * kx + ab.get('B2b', 0.0) * ky)
    out = out + (2 * np.pi / 3) * lam ** 2 * (ab.get('A2a', 0.0) * (kx ** 3 - 3 * kx * ky ** 2)
                                             + ab.get('A2b', 0.0) * (3 * kx ** 2 * ky - ky ** 3))
    out = out + 0.5 * np.pi * lam ** 3 * k2 ** 2 * ab.get('C3', 0.0)
    return out


def aperture(ky, kx, k_alpha, soft=0.5, dk=DK):
    """부드러운 가장자리(soft 화소)를 가진 원형 조리개."""
    r = np.hypot(ky, kx)
    return np.clip((k_alpha - r) / (soft * dk) + 0.5, 0, 1)


def det_kgrid(n=64, c=(32.0, 32.0), dk=DK):
    ky, kx = np.indices((n, n)).astype(float)
    return (ky - c[0]) * dk, (kx - c[1]) * dk


# ---------------------------------------------------------------- SSB
class SSB:
    """주사 축 푸리에 변환 G(k, Q) 를 한 번 만들어 두고, 걸음·회전·수차를 바꿔 가며 위상을 구한다."""

    def __init__(self, d, c, k_alpha, dk=DK, xp=np):
        self.xp = xp
        self.ny, self.nx = d.shape[:2]
        norm = d.mean((0, 1))
        ky, kx = det_kgrid(d.shape[2], c, dk)
        self.ky, self.kx = xp.asarray(ky), xp.asarray(kx)
        self.k_alpha = k_alpha
        self.dk = dk
        # 원판 안 평균 세기로 나눠 G 의 단위를 '위상(rad) × 주사점 수' 로 맞춘다
        inside = np.hypot(ky, kx) < k_alpha
        scale = norm[inside].mean()
        dd = xp.asarray(d / scale)
        self.G = xp.fft.fft2(dd - dd.mean((0, 1)), axes=(0, 1)).astype(xp.complex64)
        self.qy_idx = np.fft.fftfreq(self.ny) * self.ny
        self.qx_idx = np.fft.fftfreq(self.nx) * self.nx

    def q_det(self, step, theta):
        """주사 주파수 격자 (ny, nx) 의 Q 를 검출기 좌표 [1/Å] 로."""
        QY, QX = np.meshgrid(self.qy_idx / (self.ny * step), self.qx_idx / (self.nx * step), indexing='ij')
        return rotate(QY, QX, -theta)

    def masks(self, step, theta, qmin_px=1.0):
        xp = self.xp
        qy, qx = self.q_det(step, theta)
        qy, qx = xp.asarray(qy)[..., None, None], xp.asarray(qx)[..., None, None]
        ky, kx = self.ky[None, None], self.kx[None, None]
        a = self.k_alpha
        d0 = xp.hypot(ky, kx) < a
        dp = xp.hypot(ky - qy, kx - qx) < a      # k - Q 가 원판 안 (lune+)
        dm = xp.hypot(ky + qy, kx + qx) < a      # k + Q 가 원판 안 (lune-)
        lp = d0 & dp & ~dm
        lm = d0 & dm & ~dp
        qn = xp.hypot(qy, qx)[..., 0, 0]
        valid = (qn > qmin_px * self.dk) & (qn < 2 * a)
        return qy, qx, lp, lm, valid

    def phase_spectrum(self, step, theta, ab, lam, geom=None):
        """phi~(Q) 추정과 겹침 화소 수. geom 은 masks() 결과를 재사용할 때."""
        xp = self.xp
        qy, qx, lp, lm, valid = geom if geom is not None else self.masks(step, theta)
        ky, kx = self.ky[None, None], self.kx[None, None]
        c0 = chi(ky, kx, lam, ab)
        cp = chi(ky - qy, kx - qx, lam, ab)
        cm = chi(ky + qy, kx + qx, lam, ab)
        # lune+: G = i phi~ e^{-i chi(k-Q)} e^{+i chi(k)}  ->  phi~ = -i G e^{i(chi(k-Q) - chi(k))}
        sp = (self.G * lp * xp.exp(1j * (cp - c0))).sum((2, 3)) * (-1j)
        # lune-: G = -i phi~ e^{-i chi(k)} e^{+i chi(k+Q)} ->  phi~ = i G e^{i(chi(k) - chi(k+Q))}
        sm = (self.G * lm * xp.exp(1j * (c0 - cm))).sum((2, 3)) * (1j)
        n = lp.sum((2, 3)) + lm.sum((2, 3))
        est = xp.where(valid & (n > 0), (sp + sm) / xp.maximum(n, 1), 0)
        return est, n, valid

    def score(self, step, theta, ab, lam, geom=None, qmax_frac=1.0):
        """잡음만 있으면 Q 마다 기댓값이 같은 정규화 일관 합: sum |sum G e^{i dchi}|^2 / n."""
        xp = self.xp
        est, n, valid = self.phase_spectrum(step, theta, ab, lam, geom)
        s = xp.abs(est) ** 2 * n
        return float(s[valid].sum() / valid.sum())

    def phase(self, step, theta, ab, lam, geom=None):
        est, n, valid = self.phase_spectrum(step, theta, ab, lam, geom)
        xp = self.xp
        img = xp.real(xp.fft.ifft2(est))
        return img.get() if hasattr(img, 'get') else img


def fit_probe_aberrations(P, dx, k_alpha, lam, center_k=(0.0, 0.0), keys=('C1', 'A1a', 'A1b', 'B2a', 'B2b', 'A2a', 'A2b')):
    """실공간 프로브 P (창 가운데 중심) 의 푸리에 위상에서 수차 계수를 가중 최소제곱으로 맞춘다.
    위상은 -chi 이고, 상수와 기울기(위치 이동)는 함께 맞춰 버린다."""
    n = P.shape[0]
    A = np.fft.fft2(np.fft.ifftshift(P))
    f = np.fft.fftfreq(n, d=dx)
    ky, kx = np.meshgrid(f, f, indexing='ij')
    ky, kx = ky - center_k[0], kx - center_k[1]
    w = np.abs(A) * (np.hypot(ky, kx) < 0.9 * k_alpha)
    # 위상 펼치기 대신: 이웃 화소 위상차를 쓰지 않고, 반복적으로 chi 를 빼 가며 남은 위상을 작게 만든다
    cols = [np.ones_like(ky), ky, kx]
    for k in keys:
        ab = {k: 1.0}
        cols.append(-chi(ky, kx, lam, ab))
    Mtx = np.stack([c[w > 0] for c in cols], 1)
    W = w[w > 0]
    coef = np.zeros(len(cols))
    ph_obs = A[w > 0]
    for _ in range(20):
        model = Mtx @ coef
        resid = np.angle(ph_obs * np.exp(-1j * model))
        dc, *_ = np.linalg.lstsq(Mtx * W[:, None], resid * W, rcond=None)
        coef += dc
        if np.abs(dc).max() < 1e-6:
            break
    rms = np.sqrt((W * resid ** 2).sum() / W.sum())
    return dict(zip(keys, coef[3:])), rms
