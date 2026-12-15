"""학습·시험용 4D-STEM 합성 (PyTorch, GPU): 원자 기둥 목록 → 위상 물체 → 프로브 주사 → 포아송 세기.

좌표 규약(stitch16.make_sets 와 맞춘다): 시편 (Y, X), 파일 축 0 = X 주사, 축 1 = Y 주사, 검출기 축 (kY, kX), 중심 n//2.
위상 = sigma × 투영 퍼텐셜. 원자마다 abTEM 투영 산란 인자 f(k²) × 열진동 감쇠 × 위치 위상 인자를 더하고
역푸리에 변환한다(atoms16.py). 대역은 검출기 끝 |k| ≤ 1/(2 dx) 로 자른다. 위상 물체 근사(얇은 시편) 하나뿐이다.
"""
import math
import os
import numpy as np
import torch
import common16  # noqa: F401  (15편 코드 경로)
from stem_core import wavelength, sigma, E0, DK, det_frame
from forward import probe_k

n = 64
DX = 1.0 / (n * DK)
LAM = wavelength(E0)
SIG = sigma(E0)
KA = 20.2e-3 / LAM
A_STO = 3.905
U_RMS = 0.08                  # 열진동 rms 변위 [Å] (축마다)
FRAME = torch.as_tensor(det_frame(), dtype=torch.float32)


class Atoms:
    def __init__(self, path, dev='cuda'):
        z = np.load(path)
        self.el = [str(e) for e in z['elements']]
        self.k2 = float(z['k2'][1] - z['k2'][0])
        self.tab = torch.as_tensor(np.stack([z['f_' + e] for e in self.el]), dtype=torch.float32, device=dev)
        self.dev = dev
        self.cache = {}

    def idx(self, e):
        return self.el.index(e)

    def grids(self, H, W):
        if (H, W) not in self.cache:
            ky = torch.fft.fftfreq(H, d=DX, device=self.dev)
            kx = torch.fft.fftfreq(W, d=DX, device=self.dev)
            KY, KX = torch.meshgrid(ky, kx, indexing='ij')
            K2 = KY ** 2 + KX ** 2
            band = (K2 <= (1 / (2 * DX)) ** 2).float()
            dw = torch.exp(-2 * math.pi ** 2 * U_RMS ** 2 * K2)
            # 원소마다 f(k²) 선형 보간
            t = (K2 / self.k2).clamp(max=self.tab.shape[1] - 2)
            i0 = t.floor().long()
            w = t - i0
            F = self.tab[:, i0] * (1 - w) + self.tab[:, i0 + 1] * w      # (n_el, H, W)
            self.cache[(H, W)] = (KY, KX, F * (dw * band)[None])
        return self.cache[(H, W)]

    def render(self, cols, H, W):
        """cols: (B, M, 4) [y Å, x Å, 원소 색인, 원자 수] (원자 수 0 = 빈칸). 반환 위상 (B, H, W) [rad]."""
        KY, KX, F = self.grids(H, W)
        y, x, e, c = cols.unbind(-1)
        out = torch.zeros((cols.shape[0], H, W), dtype=torch.complex64, device=self.dev)
        for b0 in range(0, cols.shape[1], 64):                         # 기둥 64 개씩 더한다 (메모리)
            sl = slice(b0, b0 + 64)
            ph = torch.exp(-2j * math.pi * (KY[None, None] * y[:, sl, None, None] + KX[None, None] * x[:, sl, None, None]))
            amp = F[e[:, sl].long()] * c[:, sl, None, None]                   # (B, m, H, W)
            out += (amp * ph).sum(1)
        return SIG * torch.fft.ifft2(out).real / DX ** 2


def probe(c1=0.0, dev='cuda'):
    """실공간 프로브 (n, n) 복소, Σ|P|² = 1, 중심 n//2. c1: 초점 어긋남 [Å]."""
    A, _, _ = probe_k(n, KA, LAM, {'C1': float(c1)} if c1 else {})
    P = np.fft.fftshift(np.fft.ifft2(A))
    P = P / np.sqrt((np.abs(P) ** 2).sum())
    return torch.as_tensor(P, dtype=torch.complex64, device=dev)


def diffract(T, P, fy, fx, dose, frame=True, gen=None):
    """T: (B, n, n) 투과 함수 창, P: (B, n, n) 프로브, (fy, fx): (B,) 프로브 이동 [화소].
    반환 세기 (B, n, n), 패턴당 평균 dose 개 전자의 포아송 표본 (dose=None 이면 잡음 없는 기댓값)."""
    k = torch.fft.fftfreq(n, device=T.device)
    Pk = torch.fft.fft2(torch.fft.ifftshift(P, dim=(-2, -1)))
    Pk = Pk * torch.exp(-2j * math.pi * (k[None, :, None] * fy[:, None, None] + k[None, None, :] * fx[:, None, None]))
    Ps = torch.fft.fftshift(torch.fft.ifft2(Pk), dim=(-2, -1))
    I = torch.fft.fftshift(torch.fft.fft2(Ps * T).abs() ** 2, dim=(-2, -1)) / n ** 2     # Σ I = Σ|P|² = 1
    if frame:
        I = I * FRAME.to(T.device)
    if dose is None:
        return I
    d = torch.as_tensor(dose, dtype=torch.float32, device=T.device)
    d = d.reshape(-1, 1, 1) if d.dim() else d
    return torch.poisson(I * d, generator=gen)


# ---------- 시편 만들기 ----------

def sto_columns(rng, L, cells, theta=None, origin=None, defects=None):
    """한 변 L [Å] 창을 덮는 STO [001] 기둥 목록 [(y, x, 원소, 수)]. defects: 자리별 (vac 확률, sub 확률, 원소 후보)."""
    theta = rng.uniform(0, 2 * np.pi) if theta is None else theta
    origin = rng.uniform(0, A_STO, 2) if origin is None else origin
    R = np.array([[np.cos(theta), -np.sin(theta)], [np.sin(theta), np.cos(theta)]])
    m = int(np.ceil(L * 1.5 / A_STO)) + 1
    out = []
    ij = np.stack(np.meshgrid(np.arange(-m, m + 1), np.arange(-m, m + 1), indexing='ij'), -1).reshape(-1, 2)
    kinds = (((0, 0), 'Sr'), ((.5, .5), 'TiO'), ((.5, 0), 'O'), ((0, .5), 'O'))
    for f, kind in kinds:
        p = origin + ((ij + np.array(f)) * A_STO) @ R.T
        p = p[(p[:, 0] >= 0) & (p[:, 0] < L) & (p[:, 1] >= 0) & (p[:, 1] < L)]
        u = rng.random(len(p)) if defects is not None else np.ones(len(p))
        for q, uq in zip(p, u):
            els = [('Ti', cells), ('O', cells)] if kind == 'TiO' else [(kind, cells)]
            if defects is not None:
                vac, sub, pool = defects
                if uq < vac:
                    continue
                if uq < vac + sub:
                    els = [(pool[rng.integers(len(pool))], int(rng.integers(1, 2 * cells + 1)))]
            for e, c in els:
                out.append((q[0], q[1], e, c))
    return out


def random_columns(rng, L, pool, dmin=1.2, density=None, cmax=10):
    """무작위 위치(최소 간격 dmin)·무작위 원소·무작위 원자 수의 기둥들."""
    density = rng.uniform(0.03, 0.12) if density is None else density      # 기둥 / Å²
    target = int(density * L * L)
    pts = []
    for _ in range(target * 20):
        if len(pts) >= target:
            break
        p = rng.uniform(0, L, 2)
        if all((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 >= dmin ** 2 for q in pts):
            pts.append(p)
    return [(p[0], p[1], pool[rng.integers(len(pool))], int(rng.integers(1, cmax + 1))) for p in pts]


def pack(col_lists, atoms, dev='cuda'):
    M = max(1, max(len(c) for c in col_lists))
    arr = np.zeros((len(col_lists), M, 4), np.float32)
    for b, cl in enumerate(col_lists):
        for m, (y, x, e, c) in enumerate(cl):
            arr[b, m] = (y, x, atoms.idx(e), c)
    return torch.as_tensor(arr, device=dev)


def sets_from_window(T, P, step_px, dose, gen=None):
    """창 가운데 위치와 이웃 8 곳(걸음 step_px 화소)에서 패턴을 만들어 make_sets 와 같은 규약의 묶음 (B, 9, n, n) 으로.
    파일 축 규약: 채널 xn*3 + yn ↔ 프로브 이동 (Y, X) = ((yn-1) s, (xn-1) s); 검출기는 전치 후 두 축 뒤집기."""
    B = T.shape[0]
    chans = []
    for xn in range(3):
        for yn in range(3):
            fy = torch.full((B,), (yn - 1) * step_px, device=T.device)
            fx = torch.full((B,), (xn - 1) * step_px, device=T.device)
            I = diffract(T, P, fy, fx, dose, gen=gen)
            chans.append(torch.flip(I.transpose(-2, -1), (-2, -1)))
    return torch.stack(chans, 1)


def scan4d(T_big, P, ny, nx, step, start_px, dose, gen=None, batch=600):
    """큰 투과 함수 T_big (H, W) 를 ny×nx 로 주사. 파일 축 (x, y, kY, kX) 의 4D 세기를 돌려준다.
    주사 (r, c) 의 프로브 중심 = start_px + (r, c) × step / DX [화소]."""
    H, W = T_big.shape
    rr, cc = np.meshgrid(np.arange(ny), np.arange(nx), indexing='ij')
    py = start_px[0] + rr.ravel() * step / DX
    px = start_px[1] + cc.ravel() * step / DX
    iy, ix = np.round(py).astype(int), np.round(px).astype(int)
    out = []
    for b0 in range(0, len(py), batch):
        sl = slice(b0, b0 + batch)
        win = torch.stack([T_big[y - n // 2:y - n // 2 + n, x - n // 2:x - n // 2 + n] for y, x in zip(iy[sl], ix[sl])])
        fy = torch.as_tensor(py[sl] - iy[sl], dtype=torch.float32, device=T_big.device)
        fx = torch.as_tensor(px[sl] - ix[sl], dtype=torch.float32, device=T_big.device)
        Pb = P[None].expand(len(fy), -1, -1)
        out.append(diffract(win, Pb, fy, fx, dose, gen=gen))
    I = torch.cat(out).reshape(ny, nx, n, n)
    return I.transpose(0, 1).contiguous()                                    # 파일 축 (x, y, ...)


def probe_channels(P):
    """망 입력용 프로브 (2, n, n) = (진폭, 위상) — AIRPI 와 같은 꼴."""
    return torch.stack([P.abs(), P.angle()])
