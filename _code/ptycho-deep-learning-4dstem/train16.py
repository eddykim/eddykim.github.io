"""AIRPI 와 같은 구조의 망을 두 학습 분포로 처음부터 학습한다 (PyTorch, GPU). 데이터는 매 걸음 새로 합성한다(sim16).

  python train16.py narrow [steps]   # 결함 없는 STO 만 (2–8 셀, 무작위 회전·원점)
  python train16.py broad  [steps]   # STO + 빈자리·치환 (40 %) + 무작위 원소·위치 기둥 (60 %)
공통: 선량 50–3000 e/패턴(로그 균등), 걸음 0.25–0.5 Å, 초점 어긋남 ±50 Å, 실측과 같은 56×56 측정 틀, 포아송 잡음.
손실: 가운데 위치의 출사파 P·T 와 예측 출사파의 복소 제곱 오차(총세기로 나눔). AdamW, OneCycle 학습률, 배치 64.
출력: RUNS16/net_<kind>.pt, RUNS16/train_<kind>.json
"""
import os, sys, time, json, math
import numpy as np
import torch
from common16 import RUNS16
from airpi_port16 import AirpiNet
import sim16 as M

POOL = ['C', 'N', 'O', 'Mg', 'Al', 'Si', 'S', 'Ti', 'Mn', 'Fe', 'Cu', 'Zn', 'Ga', 'Sr', 'Zr', 'Ba', 'La', 'Hf', 'Pb']
C1_BANK = np.arange(-50, 51, 2.0)


class Data:
    def __init__(self, kind, seed, dev='cuda'):
        self.kind, self.dev = kind, dev
        self.rng = np.random.default_rng(seed)
        self.gen = torch.Generator(device=dev)
        self.gen.manual_seed(seed)
        self.atoms = M.Atoms(os.path.join(RUNS16, 'fk16.npz'), dev)
        self.P = torch.stack([M.probe(c, dev) for c in C1_BANK])
        self.L = M.n * M.DX

    def columns(self):
        r = self.rng
        if self.kind == 'narrow':
            return M.sto_columns(r, self.L, int(r.integers(2, 9)))
        if r.random() < 0.4:
            return M.sto_columns(r, self.L, int(r.integers(1, 11)), defects=(0.15, 0.15, POOL))
        return M.random_columns(r, self.L, POOL)

    def batch(self, B):
        cols = [self.columns() for _ in range(B)]
        phi = self.atoms.render(M.pack(cols, self.atoms, self.dev), M.n, M.n)
        T = torch.polar(torch.ones_like(phi), phi)
        P = self.P[torch.as_tensor(self.rng.integers(len(C1_BANK), size=B), device=self.dev)]
        dose = torch.as_tensor(np.exp(self.rng.uniform(np.log(50), np.log(3000), B)), dtype=torch.float32, device=self.dev)
        step_px = float(self.rng.uniform(0.25, 0.5)) / M.DX
        sets = M.sets_from_window(T, P, step_px, dose, gen=self.gen)
        probe = torch.stack([P.abs(), P.angle()], 1)
        return sets, probe, P * T


def loss_fn(net, sets, probe, target):
    a, ph = net(sets, probe)
    pred = torch.polar(a.clamp_min(0) ** 5, ph)
    return ((pred - target).abs() ** 2).sum((1, 2)).mean() / (target.abs() ** 2).sum((1, 2)).mean()


if __name__ == '__main__':
    kind = sys.argv[1]
    steps = int(sys.argv[2]) if len(sys.argv) > 2 else 6000
    torch.manual_seed(0)
    net = AirpiNet(clamp=False).cuda()
    opt = torch.optim.AdamW(net.parameters(), lr=1e-3, weight_decay=1e-4)
    sched = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=1e-3, total_steps=steps, pct_start=0.05)
    data = Data(kind, seed=1)
    val = Data(kind, seed=999)
    vb = [val.batch(64) for _ in range(4)]
    log = []
    t0 = time.time()
    for it in range(steps):
        net.train()
        sets, probe, target = data.batch(64)
        loss = loss_fn(net, sets, probe, target)
        opt.zero_grad()
        loss.backward()
        torch.nn.utils.clip_grad_norm_(net.parameters(), 1.0)
        opt.step()
        sched.step()
        if (it + 1) % 250 == 0 or it == 0:
            net.eval()
            with torch.no_grad():
                vl = float(np.mean([loss_fn(net, *b).item() for b in vb]))
            log.append(dict(step=it + 1, train=float(loss.item()), val=vl, sec=time.time() - t0))
            print(f'{kind} step {it + 1:5d} train {loss.item():.4f} val {vl:.4f} {time.time() - t0:.0f}s', flush=True)
    torch.save(net.state_dict(), os.path.join(RUNS16, f'net_{kind}.pt'))
    json.dump(dict(kind=kind, steps=steps, log=log), open(os.path.join(RUNS16, f'train_{kind}.json'), 'w'), indent=1)
