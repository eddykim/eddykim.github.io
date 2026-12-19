"""17편 공통 부분: 전파, 시편·프로브 만들기, rPIE 엔진, 오차 재기.

CuPy가 있으면 GPU로, 없으면 NumPy로 돈다. 모든 배열은 복소수 complex64/128.
"""
import numpy as np

try:
    import cupy as cp
    xp = cp
    GPU = True
except Exception:  # pragma: no cover
    xp = np
    GPU = False


def to_np(a):
    return cp.asnumpy(a) if GPU and isinstance(a, cp.ndarray) else np.asarray(a)


# ---------------------------------------------------------------- 전파
def freqs(M, dx):
    f = np.fft.fftfreq(M, d=dx)
    return np.meshgrid(f, f, indexing="ij")


def transfer_as(M, dx, wl, z):
    """각스펙트럼 전달함수(축 위 위상 exp(ikz)는 뺀다). 소멸파는 0."""
    fy, fx = freqs(M, dx)
    arg = 1.0 / wl**2 - fx**2 - fy**2
    kz = np.sqrt(np.maximum(arg, 0.0))
    H = np.exp(2j * np.pi * z * (kz - 1.0 / wl)) * (arg > 0)
    return xp.asarray(H.astype(np.complex128))


def transfer_fresnel(M, dx, wl, z):
    """프레넬(근축) 전달함수, 교차검증용."""
    fy, fx = freqs(M, dx)
    H = np.exp(-1j * np.pi * wl * z * (fx**2 + fy**2))
    return xp.asarray(H.astype(np.complex128))


def prop(u, H):
    return xp.fft.ifft2(xp.fft.fft2(u) * H)


# ---------------------------------------------------------------- 시편·프로브
def test_object(L, amp_range=(0.6, 1.0), phase_max=1.5, seed=0):
    """scikit-image의 두 영상으로 진폭·위상이 다른 복소 시편을 만든다."""
    from skimage import data, transform
    a = transform.resize(data.camera().astype(float), (L, L), anti_aliasing=True)
    p = transform.resize(data.astronaut()[..., 1].astype(float), (L, L), anti_aliasing=True)
    a = (a - a.min()) / (a.max() - a.min())
    p = (p - p.min()) / (p.max() - p.min())
    amp = amp_range[0] + (amp_range[1] - amp_range[0]) * a
    return amp * np.exp(1j * phase_max * p)


def soft_window(M, flat, taper):
    """가운데 flat 화소는 1, 양 끝 taper 화소에서 코사인으로 0까지."""
    x = np.arange(M) - (M - 1) / 2
    r = np.abs(x)
    w = np.ones(M)
    h = flat / 2
    m = (r > h)
    w[m] = 0.5 * (1 + np.cos(np.pi * np.clip((r[m] - h) / taper, 0, 1)))
    return np.outer(w, w)


def smooth_noise(M, corr_px, rng):
    """상관 길이 corr_px 화소쯤의 매끈한 가우스 잡음(표준편차 1)."""
    n = rng.standard_normal((M, M))
    fy, fx = freqs(M, 1.0)
    g = np.exp(-2 * (np.pi * corr_px) ** 2 * (fx**2 + fy**2))
    s = np.real(np.fft.ifft2(np.fft.fft2(n) * g))
    return s / s.std()


# ---------------------------------------------------------------- 재기
def align_error(rec, true, ramp=True, mask=None):
    """rec을 true에 맞춘 뒤의 정규화 오차.

    맞추는 것: 복소 상수 하나(전역 위상·척도), ramp=True면 선형 위상 기울기도
    (프로브를 모를 때 시편 기울기와 프로브 반대 기울기는 데이터가 가르지 못한다).
    돌려주는 값: (오차, 맞춘 rec).
    """
    rec = np.asarray(rec, dtype=np.complex128)
    true = np.asarray(true, dtype=np.complex128)
    if mask is None:
        mask = np.ones(rec.shape, bool)
    if ramp:
        r = rec * np.conj(true) * mask
        pad = 8
        F = np.abs(np.fft.fft2(r, s=(r.shape[0] * pad, r.shape[1] * pad)))
        iy, ix = np.unravel_index(np.argmax(F), F.shape)
        fy = np.fft.fftfreq(F.shape[0])[iy]
        fx = np.fft.fftfreq(F.shape[1])[ix]
        yy, xx = np.indices(rec.shape)
        for _ in range(3):  # 남은 기울기를 최소자승으로 다듬는다
            ph = np.angle(r * np.exp(-2j * np.pi * (fy * yy + fx * xx)))
            w = np.abs(r)[mask]
            A = np.stack([yy[mask], xx[mask], np.ones(mask.sum())], 1) * w[:, None]
            c, *_ = np.linalg.lstsq(A, ph[mask] * w, rcond=None)
            fy += c[0] / (2 * np.pi)
            fx += c[1] / (2 * np.pi)
        rec = rec * np.exp(-2j * np.pi * (fy * yy + fx * xx))
    c = np.vdot(rec[mask], true[mask]) / np.vdot(rec[mask], rec[mask])
    rec = rec * c
    err = np.linalg.norm((rec - true)[mask]) / np.linalg.norm(true[mask])
    return float(err), rec


# ---------------------------------------------------------------- 엔진
class Ptycho:
    """하나의 전방 모델로 도는 rPIE.

    exit = P * O[y:y+M, x:x+M]
    det  = forward(exit)       (근접장: 각스펙트럼, 먼 장: FFT)
    측정은 det의 가운데 N×N 창의 세기. 창 밖은 갱신하지 않는다(15편의 검출기 마스크).
    """

    def __init__(self, I, pos, M, N, forward, backward):
        self.I = xp.asarray(np.asarray(I, dtype=np.float64))
        self.A = xp.sqrt(xp.maximum(self.I, 0))
        self.pos = [tuple(map(int, p)) for p in pos]
        self.M, self.N = M, N
        self.fw, self.bw = forward, backward
        s = (M - N) // 2
        self.win = (slice(s, s + N), slice(s, s + N))

    def residual(self, O, P):
        num = 0.0
        den = 0.0
        for j, (y, x) in enumerate(self.pos):
            d = self.fw(P * O[y:y + self.M, x:x + self.M])[self.win]
            num += float(xp.sum((xp.abs(d) - self.A[j]) ** 2))
            den += float(xp.sum(self.I[j]))
        return (num / den) ** 0.5

    def run(self, O, P, n_iter, rng, alpha=0.1, beta=1.0, probe_from=None,
            update_probe=True, power=None, record=None, probe_mode="seq", beta_p=None):
        """O, P를 고쳐 돌려준다. probe_from: 프로브 갱신을 시작할 반복.

        probe_mode: "seq"는 위치마다 rPIE로 프로브를 고친다.
                    "batch"는 한 반복 동안 모은 출사파로 프로브를 한 번에 푼다
                    (P = Σ conj(o)ψ' / Σ|o|², 차분 지도·ML의 프로브 갱신과 같은 꼴).
        beta_p: 프로브 걸음(seq일 때). 없으면 beta.
        power: 주면 매 반복 끝에 Σ|P|²를 이 값에 고정한다(12편).
        record: 반복마다 부를 함수 f(it, O, P).
        """
        O = xp.asarray(O, dtype=xp.complex128).copy()
        P = xp.asarray(P, dtype=xp.complex128).copy()
        M = self.M
        J = len(self.pos)
        bp = beta if beta_p is None else beta_p
        for it in range(n_iter):
            upd = update_probe and (probe_from is None or it >= probe_from)
            if upd and probe_mode == "batch":
                num = xp.zeros_like(P)
                den = xp.zeros(P.shape, dtype=xp.float64)
            for j in rng.permutation(J):
                y, x = self.pos[j]
                o = O[y:y + M, x:x + M]
                psi = P * o
                d = self.fw(psi)
                dw = d[self.win]
                d[self.win] = self.A[j] * xp.exp(1j * xp.angle(dw))
                dpsi = self.bw(d) - psi
                P2 = xp.abs(P) ** 2
                O[y:y + M, x:x + M] = o + beta * xp.conj(P) * dpsi / (
                    (1 - alpha) * P2 + alpha * P2.max())
                if upd and probe_mode == "seq":
                    o2 = xp.abs(o) ** 2
                    P = P + bp * xp.conj(o) * dpsi / ((1 - alpha) * o2 + alpha * o2.max())
                elif upd:
                    num += xp.conj(o) * (psi + dpsi)
                    den += xp.abs(o) ** 2
            if upd and probe_mode == "batch":
                P = num / (den + 1e-3 * den.max())
            if power is not None and upd:
                # 프로브 세기를 고정하되 시편을 반대로 키워 곱(데이터)은 그대로 둔다(척도 모호성, 4편)
                k = xp.sqrt(power / xp.sum(xp.abs(P) ** 2))
                P = P * k
                O = O / k
            if record is not None:
                record(it, O, P)
        return O, P


def ptycho_far_batch(I, pos, P0, shape, n_it, seed, alpha=0.1, probe_from=5, O0=None,
                     fix_power=True, hist=None, amp_max=None):
    """먼 장 rPIE를 여러 데이터 묶음(각도·반사)에 한꺼번에. 묶음마다 시편·프로브가 따로다.

    I: (B, J, m, m) 세기, pos: 창 왼쪽 위 (y, x) J개, P0: (m, m) 출발 프로브,
    shape: 시편 캔버스 (H, W). 프로브 세기 Σ|P|²는 출발값에 고정한다(12편).
    P0이 (B, m, m)이면 묶음마다 다른 출발 프로브. amp_max: 시편 진폭 상한
    (투과 시편은 빛을 키우지 않는다 — 조명이 약한 가장자리에서 진폭이 불어나는 것을 막는다).
    돌려주는 값: O (B, H, W), P (B, m, m), 데이터 잔차.
    """
    rng = np.random.default_rng(seed)
    B, J, m, _ = I.shape
    Amp = xp.asarray(np.sqrt(I))
    O = xp.ones((B,) + tuple(shape), complex) if O0 is None else xp.asarray(O0, dtype=complex)
    P = xp.asarray(np.broadcast_to(P0, (B, m, m)).copy(), dtype=complex)
    power = xp.sum(xp.abs(P) ** 2, axis=(1, 2), keepdims=True)
    for it in range(n_it):
        for j in rng.permutation(J):
            y, x = pos[j]
            o = O[:, y:y + m, x:x + m]
            psi = P * o
            D = xp.fft.fft2(psi)
            D = Amp[:, j] * xp.exp(1j * xp.angle(D))
            dpsi = xp.fft.ifft2(D) - psi
            P2 = xp.abs(P) ** 2
            on = o + xp.conj(P) * dpsi / (
                (1 - alpha) * P2 + alpha * P2.max(axis=(1, 2), keepdims=True))
            if amp_max is not None:
                a = xp.abs(on)
                on = xp.where(a > amp_max, on * (amp_max / xp.maximum(a, 1e-30)), on)
            O[:, y:y + m, x:x + m] = on
            if it >= probe_from:
                o2 = xp.abs(o) ** 2
                P = P + xp.conj(o) * dpsi / ((1 - alpha) * o2 + alpha * o2.max(axis=(1, 2), keepdims=True))
        if fix_power and it >= probe_from:
            # 프로브 세기를 고정하되 시편을 반대로 키워 곱(데이터)은 그대로 둔다(척도 모호성, 4편)
            k = xp.sqrt(power / xp.sum(xp.abs(P) ** 2, axis=(1, 2), keepdims=True))
            P = P * k
            O = O / k
        if hist is not None and (it + 1) % 50 == 0:
            hist.append(_far_res(I, Amp, pos, O, P))
    return to_np(O), to_np(P), _far_res(I, Amp, pos, O, P)


def _far_res(I, Amp, pos, O, P):
    m = P.shape[-1]
    num = 0.0
    for j, (y, x) in enumerate(pos):
        D = xp.abs(xp.fft.fft2(P * O[:, y:y + m, x:x + m]))
        num += float(xp.sum((D - Amp[:, j]) ** 2))
    return (num / float(np.sum(I))) ** 0.5


def far_simulate(objs, P, pos, photons, seed):
    """objs (B, H, W) 복소, P (m, m) 또는 (B, m, m). 패턴 하나의 평균 광자 수가 photons가 되게 푸아송."""
    rng = np.random.default_rng(seed)
    m = P.shape[-1]
    Og, Pg = xp.asarray(objs), xp.asarray(P)
    I = to_np(xp.stack([xp.abs(xp.fft.fft2(Pg * Og[:, y:y + m, x:x + m])) ** 2 for (y, x) in pos], 1))
    scale = photons / I.sum(axis=(2, 3)).mean()
    return rng.poisson(I * scale).astype(np.float32), scale
