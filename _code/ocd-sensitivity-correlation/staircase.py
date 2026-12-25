"""선의 단면을 계단(슬랩 묶음)으로 바꾼다. OCD 4편.

높이 z 는 기판에서 위로 잰다(0 = 바닥, ht = 꼭대기). 길이는 nm, 각은 도.
단면은 '높이 z 의 반폭'을 주는 함수 하나로 나타낸다. 슬랩 목록은 솔버에 맞춰 위에서 아래로 적는다.
"""
from __future__ import annotations

import numpy as np

PITCH, CD_MID, HT, SWA, AOI = 100.0, 45.0, 80.0, 86.0, 65.0


def half_width(cd=CD_MID, swa=SWA, ht=HT, r_top=0.0, foot_h=0.0, foot_w=0.0):
    """사다리꼴에 윗모서리 라운딩(반지름 r_top)이나 바닥 풋팅(높이 foot_h, 한쪽 폭 foot_w)을 더한 반폭 함수."""
    t = 1.0 / np.tan(np.deg2rad(swa))
    if r_top > 0:
        corner = np.array([cd / 2.0 - ht * t / 2.0, ht])
        inner = np.deg2rad(180.0 - swa)                       # 윗모서리의 안쪽 각
        wall = np.array([t, -1.0]) / np.hypot(t, 1.0)         # 벽을 따라 내려가는 방향
        bis = np.array([-1.0, 0.0]) + wall
        bis /= np.linalg.norm(bis)
        c = corner + bis * r_top / np.sin(inner / 2.0)        # 원의 중심
        z_t = (corner + wall * r_top / np.tan(inner / 2.0))[1]  # 벽에 닿는 높이

    def hw(z):
        z = np.asarray(z, float)
        h = cd / 2.0 + (ht / 2.0 - z) * t
        if foot_h > 0:
            h = h + np.where(z < foot_h, foot_w * (1.0 - z / foot_h), 0.0)
        if r_top > 0:
            h = np.where(z > z_t, c[0] + np.sqrt(np.clip(r_top ** 2 - (z - c[1]) ** 2, 0, None)), h)
        return h
    return hw


def slice_uniform(hw, ht, n, where="mid"):
    """높이를 n 등분한다. 폭을 읽는 자리: 슬랩의 가운데(mid), 윗면(top), 아랫면(bot).
    돌려주는 값은 [(두께, 폭), ...] 위에서 아래로."""
    dz = ht / n
    off = {"mid": 0.5, "top": 0.0, "bot": 1.0}[where]
    z = ht - (np.arange(n) + off) * dz
    return [(dz, 2.0 * float(w)) for w in hw(z)]


def slice_sections(hw, heights, counts):
    """꺾이는 높이마다 슬랩 경계를 둔다. heights, counts 는 아래 구간부터 적는다."""
    out, z0 = [], 0.0
    for h, n in zip(heights, counts):
        dz = h / n
        z = z0 + (np.arange(n) + 0.5) * dz
        out += [(dz, 2.0 * float(w)) for w in hw(z)]
        z0 += h
    return out[::-1]


def foot_count(foot_h, n, ht=HT):
    """슬랩 n 장 가운데 풋팅 구간에 줄 장수: 높이에 비례해 반올림, 적어도 한 장."""
    return max(1, int(np.floor(n * foot_h / ht + 0.5)))


def to_layers(slabs, e, pitch=PITCH):
    return [(dz, e, 1.0, w / pitch) for dz, w in slabs]
