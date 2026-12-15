"""전자 타이코그래피 반복 복원 (직접 구현, CuPy/NumPy).

- 진폭 투영 + 미니배치 병렬 갱신 (rPIE 꼴 분모). 겹치는 위치의 기여는 더하고 조명 세기 합으로 나눈다.
- 정수가 아닌 위치는 프로브에 푸리에 위상 기울기를 곱해 옮긴다(forward.py 와 같은 규약).
- nslices > 1 이면 다층(multislice): 층 사이를 프레넬 전파로 잇고 3PIE 처럼 뒤에서 앞으로 갱신한다.
- 데이터는 fftshift 된 세기 (M, n, n), 검출기 중심 n//2. 중심이 어긋난 만큼은 프로브의 기울기로 둔다.
"""
import numpy as np


class Ptycho:
    def __init__(self, I, pos, probe0, obj_shape, dx, lam=None, nslices=1, dz=0.0, xp=np, seed=0, det_mask=None):
        """det_mask: (n, n) 측정한 검출기 화소 True (fftshift 된 배치). 측정하지 않은 화소는 모형 진폭을 그대로 둔다."""
        self.xp = xp
        n = I.shape[-1]
        self.n = n
        self.amp = xp.asarray(np.sqrt(np.fft.ifftshift(I, axes=(1, 2))).astype(np.float32))  # FFT 순서
        self.pos = pos
        dm = np.ones((n, n), bool) if det_mask is None else det_mask
        self.dmask = xp.asarray(np.fft.ifftshift(dm))
        self.ipos = np.floor(pos).astype(int)
        f = np.fft.fftfreq(n, d=dx)
        ky, kx = np.meshgrid(f, f, indexing='ij')
        self.ky, self.kx = xp.asarray(ky), xp.asarray(kx)
        self.dx = dx
        frac = pos - self.ipos
        self.ramp = xp.exp(-2j * np.pi * (self.ky[None] * xp.asarray(frac[:, 0])[:, None, None]
                                          + self.kx[None] * xp.asarray(frac[:, 1])[:, None, None]) * dx
                           ).astype(xp.complex64)
        self.P = xp.asarray(probe0.astype(np.complex64))         # 실공간, 창 가운데 중심
        self.O = xp.ones((nslices,) + tuple(obj_shape), dtype=xp.complex64)
        self.ns = nslices
        if nslices > 1:
            self.prop = xp.exp(-1j * np.pi * lam * dz * (self.ky ** 2 + self.kx ** 2)).astype(xp.complex64)
        self.rng = np.random.default_rng(seed)
        yy, xx = np.indices((n, n))
        self.cy, self.cx = yy[None], xx[None]

    # 위치 j 들의 프로브(부분 화소 이동)
    def probes(self, idx):
        xp = self.xp
        Pk = xp.fft.fft2(xp.fft.ifftshift(self.P))
        return xp.fft.fftshift(xp.fft.ifft2(Pk[None] * self.ramp[idx]), axes=(1, 2))

    def unshift(self, g, idx):
        xp = self.xp
        gk = xp.fft.fft2(xp.fft.ifftshift(g, axes=(1, 2)))
        return xp.fft.fftshift(xp.fft.ifft2(gk * xp.conj(self.ramp[idx])), axes=(1, 2))

    def crops(self, s, idx):
        xp = self.xp
        iy = xp.asarray(self.ipos[idx, 0])[:, None, None] + xp.asarray(self.cy)
        ix = xp.asarray(self.ipos[idx, 1])[:, None, None] + xp.asarray(self.cx)
        return self.O[s][iy, ix], iy, ix

    def scatter(self, arr, iy, ix, val):
        xp = self.xp
        if xp is np:
            np.add.at(arr, (iy, ix), val)
        else:
            import cupyx
            cupyx.scatter_add(arr.real, (iy, ix), val.real)
            cupyx.scatter_add(arr.imag, (iy, ix), val.imag)

    def forward(self, idx):
        """층마다 입사파·투과 함수를 남기고 출사파 푸리에 변환을 돌려준다."""
        xp = self.xp
        psi = self.probes(idx)
        cache = []
        for s in range(self.ns):
            o, iy, ix = self.crops(s, idx)
            cache.append((psi, o, iy, ix))
            ex = psi * o
            if s < self.ns - 1:
                psi = xp.fft.ifft2(xp.fft.fft2(ex) * self.prop)
        return ex, cache

    def epoch(self, batch=64, alpha_o=1.0, alpha_p=1.0, reg=0.1, update_probe=True, fix_amp=False, beta=1.0):
        """beta < 1 은 푸리에 투영을 그만큼만 건다(잡음이 큰 저선량에서 잡음을 덜 맞춘다)."""
        xp = self.xp
        M = len(self.pos)
        order = self.rng.permutation(M)
        err = 0.0
        for b in range(0, M, batch):
            idx = order[b:b + batch]
            ex, cache = self.forward(idx)
            F = xp.fft.fft2(ex)
            aF = xp.abs(F)
            err += float((((aF - self.amp[idx]) ** 2) * self.dmask).sum())
            Fn = xp.where(self.dmask, self.amp[idx] * F / (aF + 1e-6), F)
            dex = beta * (xp.fft.ifft2(Fn) - ex)            # 마지막 층 출사파의 고칠 양
            for s in range(self.ns - 1, -1, -1):
                psi, o, iy, ix = cache[s]
                num = xp.zeros_like(self.O[s])
                den = xp.zeros(self.O[s].shape, dtype=xp.float32)
                self.scatter(num, iy, ix, xp.conj(psi) * dex)
                ap = xp.abs(psi) ** 2
                if xp is np:
                    np.add.at(den, (iy, ix), ap)
                else:
                    import cupyx
                    cupyx.scatter_add(den, (iy, ix), ap)
                upd_psi = xp.conj(o) * dex
                self.O[s] += alpha_o * num / (den + reg * den.max())
                if fix_amp:
                    self.O[s] /= xp.maximum(xp.abs(self.O[s]), 1e-6)
                if s > 0:
                    # 이 층 입사파의 고칠 양을 앞 층 출사파의 고칠 양으로 되돌려 보낸다
                    ao = (xp.abs(o) ** 2).max(axis=(1, 2), keepdims=True)
                    dpsi = upd_psi / ao
                    dex = xp.fft.ifft2(xp.fft.fft2(dpsi) * xp.conj(self.prop))
                elif update_probe:
                    g = self.unshift(upd_psi, idx).sum(0)
                    w = (xp.abs(o) ** 2).sum(0)
                    self.P += alpha_p * g / (w + reg * w.max())
        return err / float(((self.amp ** 2) * self.dmask).sum())

    def phase(self, s=None):
        xp = self.xp
        O = self.O.prod(0) if s is None else self.O[s]
        a = xp.angle(O)
        return a.get() if hasattr(a, 'get') else a

    def get(self, a):
        return a.get() if hasattr(a, 'get') else a
