"""AIRPI 의 입력 묶음 만들기와 패치 이어붙이기를 PyTorch(GPU)로. 규약은 공식 코드(tf_generator, ReconstructionWorker)를 따른다.

입력 묶음: 파일 축 (x, y, d0, d1) 기준(공식 예제의 order ['rx','ry']), 위치 (행 r = y, 열 c = x) 의 묶음 채널
xn*3 + yn = data[c+xn-1, r+yn-1] (가장자리는 복제), 검출기는 전치 후 두 축 뒤집기.
이어붙이기: 패치 × |P|² 가중 → 푸리에 0 채움으로 화소 px = 걸음/oversample 에 다시 표본 → 0.1 화소 단위 이동 →
프로브 세기 > 최대의 10 % 인 화소만 복소 합.
"""
import math
import numpy as np
import torch


def make_sets(data, rows=None, dev='cuda'):
    """data (Nx, Ny, 64, 64) → 묶음 (Ny*Nx, 9, 64, 64) 과 0 기준 위치 (r, c). rows 로 일부 행만."""
    d = torch.as_tensor(np.asarray(data, np.float32), device=dev)
    d = torch.flip(d.transpose(2, 3), (2, 3))             # 검출기 전치 후 뒤집기
    nx, ny = d.shape[:2]
    rows = range(ny) if rows is None else rows
    sets, pos = [], []
    xi = torch.arange(nx, device=dev)
    for r in rows:
        chans = []
        for xn in range(3):
            for yn in range(3):
                cx = (xi + xn - 1).clamp(0, nx - 1)
                ry = min(max(r + yn - 1, 0), ny - 1)
                chans.append(d[cx, ry])
        sets.append(torch.stack(chans, 1))
        pos += [(r, c) for c in range(nx)]
    return torch.cat(sets), np.array(pos)


class Stitcher:
    def __init__(self, probe, gmax, step, ny, nx, oversample=2.0, n=64, dev='cuda'):
        """probe: 복소 (n, n) 실공간 프로브(공식 경로가 쓴 것). gmax [1/Å]: 검출기 반폭."""
        self.dev, self.n = dev, n
        space = n / (2 * gmax)
        scale = oversample * space / n / step
        self.ns = int(math.ceil(n * scale)) if scale > 1 else n
        self.px = space / self.ns
        self.st = step / self.px
        P = torch.as_tensor(probe, dtype=torch.complex64, device=dev)
        w = P.abs() ** 2
        self.w = (w / w.sum()).to(torch.complex64)
        # 이어붙일 영역: 같은 프로브를 ns 격자로 다시 표본했을 때 세기 > 최대의 10 %
        Ps = self.resample(P[None])[0]
        I = Ps.abs() ** 2
        self.mask = I > 0.1 * I.max()
        self.my, self.mx = torch.nonzero(self.mask, as_tuple=True)
        k = torch.arange(n, device=dev, dtype=torch.float32)
        self.k = k - n // 2                                    # 가운데(n//2)에서 위상 0
        self.ly = int(round(ny * self.st) + self.ns - 1)
        self.lx = int(round(nx * self.st) + self.ns - 1)
        self.obj = torch.zeros((self.ly, self.lx), dtype=torch.complex64, device=dev)

    def fft(self, x):
        return torch.fft.fftshift(torch.fft.fft2(torch.fft.ifftshift(x, dim=(-2, -1))), dim=(-2, -1)) / self.n

    def resample(self, x, fy=None, fx=None):
        F = self.fft(x)
        if fy is not None:                                     # 0.1 화소 단위 이동 (ns 격자 화소)
            ry = torch.exp(-2j * math.pi * self.k[None, :, None] * (fy[:, None, None] * 0.1) / self.ns)
            rx = torch.exp(-2j * math.pi * self.k[None, None, :] * (fx[:, None, None] * 0.1) / self.ns)
            F = F * ry * rx
        p = (self.ns - self.n) // 2
        q = self.ns - self.n - p
        F = torch.nn.functional.pad(F, (p, q, p, q))
        return torch.fft.fftshift(torch.fft.ifft2(torch.fft.ifftshift(F, dim=(-2, -1))), dim=(-2, -1)) * self.ns

    def add(self, T, pos):
        """T: (B, n, n) 복소 투과 패치, pos: (B, 2) 0 기준 (r, c)."""
        pos = torch.as_tensor(pos, dtype=torch.float32, device=self.dev)
        yy = torch.round(pos[:, 0] * self.st * 10.0)
        xx = torch.round(pos[:, 1] * self.st * 10.0)
        yi, yf = torch.floor(yy / 10.0).long(), (yy % 10)
        xi, xf = torch.floor(xx / 10.0).long(), (xx % 10)
        patches = self.resample(T * self.w, yf, xf)[:, self.my, self.mx]
        iy = (self.my[None] + yi[:, None]).reshape(-1)
        ix = (self.mx[None] + xi[:, None]).reshape(-1)
        self.obj.index_put_((iy, ix), patches.reshape(-1), accumulate=True)

    def result(self):
        h = self.ns // 2
        return self.obj[h:-h, h:-h].cpu().numpy()


def reconstruct(net, data, probe, gmax, step, batch=512, dev='cuda'):
    """망 net(airpi_port16.AirpiNet 꼴, transmission 메서드)으로 4D 데이터 전체를 복원. probe: (n, n, 2) 진폭·위상."""
    nx, ny = data.shape[:2]
    pr = torch.as_tensor(np.transpose(probe, (2, 0, 1)).astype(np.float32), device=dev)
    Pc = probe[..., 0] * np.exp(1j * probe[..., 1])
    S = Stitcher(Pc, gmax, step, ny, nx, dev=dev)
    sets, pos = make_sets(data, dev=dev)
    with torch.no_grad():
        for i in range(0, len(sets), batch):
            S.add(net.transmission(sets[i:i + batch], pr), pos[i:i + batch])
    return S.result(), S.px
