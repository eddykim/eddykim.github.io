"""층상(직사각) 격자의 TE 모드를 닫힌 식으로 구한다. RCWA 고유값의 대조 기준.

선(유전율 e1, 폭 a = f P)과 빈틈(e2, 폭 b = (1 - f) P)이 번갈아 놓인 층에서, z 방향으로 exp(i k0 q z)로 가는 모드는
x 방향으로 블로흐 조건(한 주기 옮기면 exp(i k0 sin(theta) P))을 만족해야 한다. 경계에서 E_y 와 dE_y/dx 가 이어진다는
조건을 한 주기 전달 행렬로 쓰면 분산식이 나온다(결정 속 전자의 크로니히-페니 모형과 같은 꼴):

    cos(k0 sin(theta) P) = cos(b1 a) cos(b2 b) - (b1^2 + b2^2) / (2 b1 b2) sin(b1 a) sin(b2 b),
    b_i = k0 sqrt(e_i - q^2).

근 q^2 은 복소수다(실리콘이 흡수한다). RCWA 고유값을 시작점으로 뉴턴법으로 다듬는다.
"""
from __future__ import annotations

import numpy as np


def dispersion(q2, wl, theta_deg, pitch, e1, e2, f):
    k0 = 2 * np.pi / wl
    b1 = k0 * np.sqrt(e1 - q2 + 0j)
    b2 = k0 * np.sqrt(e2 - q2 + 0j)
    a, b = f * pitch, (1 - f) * pitch
    return (np.cos(b1 * a) * np.cos(b2 * b)
            - (b1 ** 2 + b2 ** 2) / (2 * b1 * b2) * np.sin(b1 * a) * np.sin(b2 * b)
            - np.cos(k0 * np.sin(np.deg2rad(theta_deg)) * pitch))


def refine(q2, *args, iters=80):
    """복소 뉴턴법(중앙 차분). 식은 sqrt 의 가지에 무관하다(b_i 의 짝수 함수)."""
    for _ in range(iters):
        h = 1e-6 * (1 + abs(q2))
        d = (dispersion(q2 + h, *args) - dispersion(q2 - h, *args)) / (2 * h)
        step = dispersion(q2, *args) / d
        q2 = q2 - step
        if abs(step) < 1e-14 * (1 + abs(q2)):
            break
    return q2
