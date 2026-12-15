"""단위 세포 평균: 영상의 격자 반사로 기저를 맞추고, 화소를 분수 좌표 (u, v) mod 1 로 접어 평균한다.

STO [001] 투영: Sr (0,0), TiO (½,½), O (½,0)·(0,½), 빈자리 (¼,¼) 꼴.
"""
import numpy as np
from stem_core import lattice_peaks


def lattice_basis(img, pix, a, pad=8):
    """(110) 꼴 두 반사 g1, g2 [주기/Å] 에서 (100) 역격자 기저 b1, b2 를 만든다. 반환 (b1, b2) 각 (y, x)."""
    n = img.shape[0]
    pk = lattice_peaks(img, n_peaks=16, pad=pad)
    want = np.sqrt(2) / a
    g = []
    for qy, qx, amp in pk:
        k = np.array([qy, qx]) / (n * pix)
        if abs(np.linalg.norm(k) / want - 1) < 0.08:
            if all(abs(abs(np.dot(k, h)) / (np.linalg.norm(k) * np.linalg.norm(h)) - 1) > 0.2 for h in g):
                g.append(k)
        if len(g) == 2:
            break
    if len(g) < 2:
        raise RuntimeError('(110) 반사 두 개를 못 찾았다')
    g1, g2 = g
    if np.dot(g1, g2) < 0:
        g2 = -g2
    # g1, g2 는 서로 수직: (1,1) 과 (1,-1) 로 두면 b1 = (g1+g2)/2, b2 = (g1-g2)/2
    return (g1 + g2) / 2, (g1 - g2) / 2


def fold(img, pix, b1, b2, mask=None, nb=24, origin=(0.0, 0.0)):
    yy, xx = np.indices(img.shape) * pix
    u = b1[0] * yy + b1[1] * xx - origin[0]
    v = b2[0] * yy + b2[1] * xx - origin[1]
    m = np.ones(img.shape, bool) if mask is None else mask
    iu = np.floor((u % 1) * nb).astype(int)[m]
    iv = np.floor((v % 1) * nb).astype(int)[m]
    cu = np.floor(u).astype(int)[m]
    cv = np.floor(v).astype(int)[m]
    val = img[m]
    s = np.zeros((nb, nb))
    c = np.zeros((nb, nb))
    np.add.at(s, (iu, iv), val)
    np.add.at(c, (iu, iv), 1)
    avg = s / np.maximum(c, 1)
    # 셀마다 평균을 내어 셀 사이 흩어짐으로 표준오차
    cells = {}
    for a_, b_, i_, j_, v_ in zip(cu, cv, iu, iv, val):
        cells.setdefault((a_, b_), [np.zeros((nb, nb)), np.zeros((nb, nb))])
        cells[(a_, b_)][0][i_, j_] += v_
        cells[(a_, b_)][1][i_, j_] += 1
    full = [s_ / c_ for s_, c_ in cells.values() if (c_ > 0).all()]
    se = np.std(full, axis=0) / np.sqrt(len(full)) if len(full) > 2 else np.full((nb, nb), np.nan)
    return avg, se, len(full)


def site_values(avg, se, r=1):
    """Sr·TiO·O·빈자리의 평균값(주변 (2r+1)² 칸)과 표준오차. 원점이 Sr 에 오게 맞춘 avg 를 받는다."""
    nb = avg.shape[0]
    sites = dict(Sr=[(0, 0)], TiO=[(.5, .5)], O=[(.5, 0), (0, .5)], empty=[(.25, .25), (.75, .25), (.25, .75), (.75, .75)])
    out = {}
    for k, lst in sites.items():
        vals, ses = [], []
        for fu, fv in lst:
            i, j = int(round(fu * nb)), int(round(fv * nb))
            idx = [((i + di) % nb, (j + dj) % nb) for di in range(-r, r + 1) for dj in range(-r, r + 1)]
            vals.append(np.mean([avg[p] for p in idx]))
            ses.append(np.mean([se[p] for p in idx]))
        out[k] = (float(np.mean(vals)), float(np.mean(ses)))
    return out


def align_origin(img, pix, b1, b2, mask=None, nb=24):
    """평균 셀에서 가장 밝은 자리를 원점으로, 그 대각선 자리와 비교해 더 밝은 쪽을 Sr 로 두지 않고 그대로 돌려준다.
    반환: 원점 (u0, v0) — 가장 밝은 기둥 자리."""
    avg, _, _ = fold(img, pix, b1, b2, mask, nb)
    from scipy.ndimage import gaussian_filter
    sm = gaussian_filter(avg, 1.0, mode='wrap')
    i, j = np.unravel_index(np.argmax(sm), sm.shape)
    return ((i + 0.5) / nb, (j + 0.5) / nb)


SITES = dict(A=[(0, 0)], B=[(.5, .5)], O=[(.5, 0), (0, .5)], empty=[(.25, .25), (.75, .25), (.25, .75), (.75, .75)])


def site_stats(img, pix, b1, b2, origin, mask=None, r0=0.4):
    """자리마다(격자 위 하나하나) 반지름 r0 [Å] 안의 평균을 내고, 종류별 평균·표준오차·개수를 돌려준다.
    A 는 원점(가장 밝은 기둥), B 는 대각선 자리."""
    B = np.array([b1, b2])                    # 분수 좌표 = B @ r
    Ainv = np.linalg.inv(B)                   # 실공간 격자 벡터 (열)
    yy, xx = np.indices(img.shape) * pix
    u = b1[0] * yy + b1[1] * xx - origin[0]
    v = b2[0] * yy + b2[1] * xx - origin[1]
    m = np.ones(img.shape, bool) if mask is None else mask
    out = {}
    for kind, lst in SITES.items():
        means = []
        for fu, fv in lst:
            du, dv = u - fu, v - fv
            iu, iv = np.round(du), np.round(dv)
            ru, rv = du - iu, dv - iv          # 가장 가까운 같은 자리까지의 분수 거리
            dy = Ainv[0, 0] * ru + Ainv[0, 1] * rv
            dx = Ainv[1, 0] * ru + Ainv[1, 1] * rv
            near = (np.hypot(dy, dx) < r0) & m
            keys = (iu[near] * 10007 + iv[near]).astype(np.int64)
            vals = img[near]
            for k in np.unique(keys):
                sel = keys == k
                if sel.sum() >= 3:
                    means.append(vals[sel].mean())
        means = np.array(means)
        out[kind] = (means.mean(), means.std(ddof=1) / np.sqrt(len(means)), len(means), means)
    return out
