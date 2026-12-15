"""AIRPI 망(Friedrich 등 2023)의 추론 경로를 PyTorch 로 다시 쓴 것. 구조는 논문과 가중치 이름에서 옮겼다.

입력: 이웃 3×3 CBED (B, 64, 64, 9) 세기, 프로브 (64, 64, 2) = (진폭, 위상).
출력: 가운데 주사 위치의 출사파를 프로브로 나눈 복소 패치 (B, 64, 64) — 위상 물체 근사의 투과 함수.

  세기 x → x^0.1 → 표본마다 평균 0·분산 1 → [9 패턴, 표준화한 프로브 진폭·위상] 11 채널
  → U-Net(필터 32, 깊이 3, 단마다 3×3 합성곱 3 개, 배치 정규화, swish)
  → 진폭 = (합성곱 × s_a + |P|^0.2)^5, 위상 = 합성곱 × s_p + arg P → 출사파 / P

가중치(AIRPI 저장소, GPL-3.0)는 export_airpi16.py 로 꺼낸 npz 를 읽는다. 블로그에는 싣지 않는다.
학습(train16.py)에서도 같은 구조를 쓰므로 nn.Module 로 짠다.
"""
import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

BN_EPS = 1e-3          # Keras BatchNormalization 기본값


class ConvBlock(nn.Module):
    def __init__(self, cin, cout, stride=1, transpose=False):
        super().__init__()
        self.stride, self.transpose = stride, transpose
        if transpose:
            self.conv = nn.ConvTranspose2d(cin, cout, 3, stride=stride, padding=0)
        else:
            self.conv = nn.Conv2d(cin, cout, 3, stride=stride, padding=0)
        self.bn = nn.BatchNorm2d(cout, eps=BN_EPS, momentum=0.01)
        self.drop = nn.Dropout(0.05)

    def forward(self, x):
        if self.transpose:                       # TF 'same' 전치 합성곱: 출력 2n, 앞쪽 정렬
            n = x.shape[-1]
            x = self.conv(x)[..., :2 * n, :2 * n]
        elif self.stride == 2:                   # TF 'same' 보폭 2: 짝수 입력이면 뒤쪽에만 1 칸 채움
            x = self.conv(F.pad(x, (0, 1, 0, 1)))
        else:
            x = self.conv(F.pad(x, (1, 1, 1, 1)))
        x = self.bn(x)
        x = x * torch.sigmoid(x)                 # swish
        return self.drop(x)


class Stack(nn.Module):
    def __init__(self, cin, cout, n=3):
        super().__init__()
        self.blocks = nn.ModuleList([ConvBlock(cin if i == 0 else cout, cout) for i in range(n)])

    def forward(self, x):
        for b in self.blocks:
            x = b(x)
        return x


class AirpiNet(nn.Module):
    def __init__(self, filters=32, depth=3, n_in=11, clamp=True):
        super().__init__()
        self.clamp = clamp            # 공개 가중치는 AIRPI 의 눈금 제약(진폭 1e-6–1, 위상 ±0.01)을 따른다
        self.first = ConvBlock(n_in, filters)
        self.c_stack, self.c_down, self.e_up, self.e_stack = (nn.ModuleList() for _ in range(4))
        f = filters
        for _ in range(depth):
            self.c_stack.append(Stack(f, f))
            self.c_down.append(ConvBlock(f, 2 * f, stride=2))
            f *= 2
        for _ in range(depth):
            self.e_up.append(ConvBlock(f, f // 2, stride=2, transpose=True))
            self.e_stack.append(Stack(f, f // 2))
            f //= 2
        self.amp_conv = nn.Conv2d(filters, 1, 3, padding=1)
        self.ph_conv = nn.Conv2d(filters, 1, 3, padding=1)
        self.amp_scale = nn.Parameter(torch.tensor(1e-4 if clamp else 1e-2))
        self.ph_scale = nn.Parameter(torch.tensor(-1e-4 if clamp else 0.1))

    @staticmethod
    def standardize(x, dims):
        m = x.mean(dims, keepdim=True)
        s = torch.sqrt(((x - m) ** 2).mean(dims, keepdim=True)).clamp_min(1e-8)
        return (x - m) / s

    def features(self, cbeds, probe):
        """cbeds (B, 9, 64, 64) 세기, probe (2, 64, 64) 또는 표본마다 (B, 2, 64, 64) → 망 입력 11 채널."""
        x = self.standardize(cbeds.clamp_min(0) ** 0.1, (1, 2, 3))
        pb = probe[None].expand(x.shape[0], -1, -1, -1) if probe.dim() == 3 else probe
        p = torch.cat([self.standardize(pb[:, :1], (1, 2, 3)), self.standardize(pb[:, 1:], (1, 2, 3))], 1)
        return torch.cat([x, p], 1)

    def forward(self, cbeds, probe):
        """반환: 진폭(=출력^5 전 값), 위상 (B, 64, 64) — 프로브를 나누기 전 출사파."""
        x = self.first(self.features(cbeds, probe))
        skips = []
        for st, dn in zip(self.c_stack, self.c_down):
            c = st(x)
            skips.append(c)
            x = dn(c)
        for up, st in zip(self.e_up, self.e_stack):
            x = st(torch.cat([up(x), skips.pop()], 1))
        pb = probe[None] if probe.dim() == 3 else probe
        sa = self.amp_scale.clamp(1e-6, 1) if self.clamp else self.amp_scale
        sp = self.ph_scale.clamp(-1e-2, 1e-2) if self.clamp else self.ph_scale
        a = self.amp_conv(x)[:, 0] * sa + pb[:, 0] ** 0.2
        ph = self.ph_conv(x)[:, 0] * sp + pb[:, 1]
        return a, ph

    def transmission(self, cbeds, probe):
        a, ph = self.forward(cbeds, probe)
        ew = torch.polar(a.clamp_min(0) ** 5, ph)
        pb = probe[None] if probe.dim() == 3 else probe
        return ew / torch.polar(pb[:, 0], pb[:, 1])


def _conv_w(k):          # TF [kh, kw, in, out] → torch [out, in, kh, kw]
    return torch.from_numpy(np.ascontiguousarray(np.transpose(k, (3, 2, 0, 1))))


def _convT_w(k):         # TF 전치 [kh, kw, out, in] → torch ConvTranspose2d [in, out, kh, kw]
    return torch.from_numpy(np.ascontiguousarray(np.transpose(k, (3, 2, 0, 1))))


def _load_block(blk, W, pre):
    k = W[pre + '/conv2d/kernel']
    blk.conv.weight.data = _convT_w(k) if blk.transpose else _conv_w(k)
    blk.conv.bias.data = torch.from_numpy(W[pre + '/conv2d/bias'])
    n = pre + '/normalization_layer/'
    blk.bn.weight.data = torch.from_numpy(W[n + 'gamma'])
    blk.bn.bias.data = torch.from_numpy(W[n + 'beta'])
    blk.bn.running_mean.data = torch.from_numpy(W[n + 'moving_mean'])
    blk.bn.running_var.data = torch.from_numpy(W[n + 'moving_variance'])


def load_airpi(path):
    W = dict(np.load(path))
    net = AirpiNet()
    _load_block(net.first, W, 'Convolution_Block')
    for i in range(3):
        for j in range(3):
            _load_block(net.c_stack[i].blocks[j], W, f'Contraction_Block/{i}/conv_stack/conv_blocks/{j}')
            _load_block(net.e_stack[i].blocks[j], W, f'Expansion_Block/{i}/conv_stack/conv_blocks/{j}')
        _load_block(net.c_down[i], W, f'Contraction_Block/{i}/contraction')
        _load_block(net.e_up[i], W, f'Expansion_Block/{i}/expansion')
    net.amp_conv.weight.data = _conv_w(W['Amplitude_Output/conv/kernel'])
    net.amp_conv.bias.data = torch.from_numpy(W['Amplitude_Output/conv/bias'])
    net.ph_conv.weight.data = _conv_w(W['Phase_Output/conv_s/kernel'])
    net.ph_conv.bias.data = torch.from_numpy(W['Phase_Output/conv_s/bias'])
    net.amp_scale.data = torch.tensor(float(W['Amplitude_Output/scale']))
    net.ph_scale.data = torch.tensor(float(W['Phase_Output/scale']))
    return net.eval()


if __name__ == '__main__':          # 공식 TF 출력과 대조
    import os
    from common16 import RUNS16
    net = load_airpi(os.path.join(RUNS16, 'airpi_weights.npz'))
    ref = np.load(os.path.join(RUNS16, 'airpi_tf_ref.npz'))
    cb = torch.from_numpy(np.transpose(ref['cbeds'].astype(np.float32), (0, 3, 1, 2)))
    pr = torch.from_numpy(np.transpose(ref['probe'].astype(np.float32), (2, 0, 1)))
    with torch.no_grad():
        out = net.transmission(cb, pr).numpy()
    tf_out = ref['pred']
    err = np.abs(out - tf_out).max() / np.abs(tf_out).max()
    perr = np.abs(np.angle(out * np.conj(tf_out))).max()
    print(f'최대 상대 오차 {err:.2e}, 최대 위상 차 {perr:.2e} rad')
