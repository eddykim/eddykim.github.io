"""단일 투과 함수 순방향 모형: 위상 시편을 주사해 4D 세기를 만든다 (stem_core 의 규약과 같다).

시편 격자 화소 dx = 1/(N dk) 는 검출기 창이 정한다. 주사 위치는 주사 좌표를 R(-theta) 로 돌려
시편(검출기) 좌표로 옮기고, 정수가 아닌 부분은 프로브에 위상 기울기를 곱해 옮긴다.
"""
import numpy as np
from stem_core import chi, aperture, rotate, DK


def probe_k(n, k_alpha, lam, ab, dk=DK, xp=np):
    f = np.fft.fftfreq(n, d=1.0 / (n * dk))      # FFT 순서의 k [1/Å]
    ky, kx = np.meshgrid(f, f, indexing='ij')
    A = aperture(ky, kx, k_alpha, dk=dk) * np.exp(-1j * chi(ky, kx, lam, ab))
    return xp.asarray(A.astype(np.complex64)), xp.asarray(ky), xp.asarray(kx)


def scan_positions(ny, nx, step, theta, dx):
    """주사 (i, j) -> 시편 좌표 [화소]. 반환 (ny*nx, 2) 실수 배열."""
    sy, sx = np.meshgrid(np.arange(ny) * step, np.arange(nx) * step, indexing='ij')
    py, px = rotate(sy, sx, -theta)
    pos = np.stack([py.ravel(), px.ravel()], 1) / dx
    return pos - pos.min(0)


def simulate(obj, A, ky, kx, pos, n, dk=DK, xp=np, batch=512):
    """obj: 복소 투과 함수 (시편 격자). 반환 세기 (len(pos), n, n), 검출기 중심이 n//2 에 오게 fftshift."""
    dx = 1.0 / (n * dk)
    out = []
    ipos = np.floor(pos).astype(int)
    frac = pos - ipos
    for b in range(0, len(pos), batch):
        fy = xp.asarray(frac[b:b + batch, 0])[:, None, None]
        fx = xp.asarray(frac[b:b + batch, 1])[:, None, None]
        # 프로브를 (fy, fx) 화소만큼 옮긴다: A(k) e^{-2 pi i k.(f dx)}
        P = xp.fft.fftshift(xp.fft.ifft2(A[None] * xp.exp(-2j * np.pi * (ky[None] * fy + kx[None] * fx) * dx)),
                            axes=(1, 2))          # 프로브 중심이 창 가운데 (n//2) 에 온다
        crops = xp.stack([obj[y:y + n, x:x + n] for y, x in ipos[b:b + batch]])
        I = xp.abs(xp.fft.fft2(P * crops)) ** 2
        out.append(xp.fft.fftshift(I, axes=(1, 2)))
    return xp.concatenate(out)


def column_phase(shape, dx, a, theta_lat, amps, width=0.35, origin=(0.0, 0.0)):
    """STO [001] 투영처럼 놓인 가우스 기둥들의 위상 [rad]. amps = (Sr, TiO, O)."""
    yy, xx = np.indices(shape) * dx
    t = np.deg2rad(theta_lat)
    u = np.cos(t) * (yy - origin[0]) + np.sin(t) * (xx - origin[1])
    v = -np.sin(t) * (yy - origin[0]) + np.cos(t) * (xx - origin[1])
    phi = np.zeros(shape)
    sites = [((0, 0), amps[0]), ((0.5, 0.5), amps[1]), ((0.5, 0), amps[2]), ((0, 0.5), amps[2])]
    for (fu, fv), amp in sites:
        du = (u / a - fu) - np.round(u / a - fu)
        dv = (v / a - fv) - np.round(v / a - fv)
        phi += amp * np.exp(-((du * a) ** 2 + (dv * a) ** 2) / (2 * width ** 2))
    return phi
