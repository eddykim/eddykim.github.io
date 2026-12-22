"""18편: 위상 펼치기 방법 모음(넘파이만).

wrap            (−π, π]로 접기
residues        2×2 고리의 감김 수(잔여점), 자리 (i, j)는 고리의 왼쪽 위 화소
unwrap_rows     행마다 1차원 Itoh(왼쪽 끝에서 출발)
integrate       막힌 변(절단)을 건너지 않고 너비 우선으로 접힌 차를 더한다
goldstein       Goldstein 분지 절단: 잔여점을 가까운 반대 부호나 테두리와 이어 절단선을 긋고 integrate
ls_dct          가중치 없는 최소자승(Ghiglia–Romero, DCT 한 번), 노이만 경계
ls_weighted     가중 최소자승(켤레 기울기, ls_dct를 전처리기로)
reliability     scikit-image unwrap_phase(Herráez 2002, 신뢰도 순서)
"""
from collections import deque

import numpy as np
from scipy.fft import dctn, idctn


def wrap(p):
    return np.angle(np.exp(1j * p))


def residues(w):
    a = wrap(w[:-1, 1:] - w[:-1, :-1])
    b = wrap(w[1:, 1:] - w[:-1, 1:])
    c = wrap(w[1:, :-1] - w[1:, 1:])
    d = wrap(w[:-1, :-1] - w[1:, :-1])
    return np.rint((a + b + c + d) / (2 * np.pi)).astype(int)


def unwrap_rows(w, n_air=3):
    """행마다 왼쪽에서 오른쪽으로 접힌 차를 더한다. 왼쪽 n_air 화소(공기)의 평균이 0 근처가 되게 2π 배수만 맞춘다."""
    u = np.unwrap(w, axis=-1)
    k = np.rint(u[..., :n_air].mean(axis=-1, keepdims=True) / (2 * np.pi))
    return u - 2 * np.pi * k


# ---------------------------------------------------------------- 경로 적분
def integrate(w, mask=None, block_x=None, block_y=None, seed=None):
    """w: 접힌 위상. block_x[i, j] = True 면 (i, j)–(i, j+1) 변을 건너지 않는다(모양 (M, N−1)).
    block_y[i, j] = True 면 (i, j)–(i+1, j)(모양 (M−1, N)). mask 밖 화소는 쓰지 않는다.
    닿지 못한 화소는 nan."""
    M, N = w.shape
    mask = np.ones((M, N), bool) if mask is None else mask
    bx = np.zeros((M, N - 1), bool) if block_x is None else block_x
    by = np.zeros((M - 1, N), bool) if block_y is None else block_y
    u = np.full((M, N), np.nan)
    if seed is None:
        idx = np.argwhere(mask)
        seed = tuple(idx[len(idx) // 2])
    u[seed] = w[seed]
    q = deque([seed])
    while q:
        i, j = q.popleft()
        for di, dj in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            a, b = i + di, j + dj
            if not (0 <= a < M and 0 <= b < N) or not mask[a, b] or not np.isnan(u[a, b]):
                continue
            if dj == 1 and bx[i, j]:
                continue
            if dj == -1 and bx[i, b]:
                continue
            if di == 1 and by[i, j]:
                continue
            if di == -1 and by[a, j]:
                continue
            u[a, b] = u[i, j] + wrap(w[a, b] - w[i, j])
            q.append((a, b))
    return u


def _line(p, q):
    """두 점을 잇는 화소(브레젠햄)."""
    (y0, x0), (y1, x1) = p, q
    n = int(max(abs(y1 - y0), abs(x1 - x0))) + 1
    ys = np.rint(np.linspace(y0, y1, n)).astype(int)
    xs = np.rint(np.linspace(x0, x1, n)).astype(int)
    return ys, xs


def goldstein_cuts(w, mask=None, max_box=None):
    """Goldstein 분지 절단(1988)의 단순한 꼴: 잔여점마다 상자를 넓혀 가며 다른 잔여점이나 테두리(가림 밖)를 만나면
    선을 긋고, 상자 안 전하의 합이 0이 되거나 테두리에 닿으면 멈춘다. 돌려주는 값: 절단 화소 지도(bool)."""
    M, N = w.shape
    mask = np.ones((M, N), bool) if mask is None else mask
    r = residues(w)
    r[~(mask[:-1, :-1] & mask[1:, 1:] & mask[:-1, 1:] & mask[1:, :-1])] = 0
    cut = np.zeros((M, N), bool)
    used = np.zeros_like(r, bool)
    border = ~mask.copy()
    border[0, :] = border[-1, :] = border[:, 0] = border[:, -1] = True
    max_box = max_box or max(M, N)
    for (i, j) in np.argwhere(r != 0):
        if used[i, j]:
            continue
        used[i, j] = True
        charge = r[i, j]
        cut[i, j] = True
        active = [(i, j)]
        done = False
        for h in range(1, max_box):
            for (ci, cj) in list(active):
                i0, i1 = max(ci - h, 0), min(ci + h, r.shape[0] - 1)
                j0, j1 = max(cj - h, 0), min(cj + h, r.shape[1] - 1)
                # 테두리
                bb = border[i0:i1 + 2, j0:j1 + 2]
                if bb.any():
                    bi, bj = np.argwhere(bb)[np.argmin(np.hypot(*(np.argwhere(bb) + [i0, j0] - [ci, cj]).T))] + [i0, j0]
                    ys, xs = _line((ci, cj), (bi, bj))
                    cut[ys, xs] = True
                    done = True
                    break
                box = r[i0:i1 + 1, j0:j1 + 1]
                for (a, b) in np.argwhere(box != 0) + [i0, j0]:
                    if used[a, b]:
                        continue
                    used[a, b] = True
                    ys, xs = _line((ci, cj), (a, b))
                    cut[ys, xs] = True
                    charge += r[a, b]
                    active.append((a, b))
                    if charge == 0:
                        done = True
                        break
                if done:
                    break
            if done:
                break
    return cut


def goldstein(w, mask=None):
    """절단 화소를 피해 적분하고, 절단 화소는 끝에 이웃에서 채운다."""
    mask = np.ones(w.shape, bool) if mask is None else mask
    cut = goldstein_cuts(w, mask)
    u = integrate(w, mask & ~cut)
    # 절단 화소와 닿지 못한 화소: 이미 정해진 이웃 하나에서
    todo = mask & np.isnan(u)
    for _ in range(4):
        for (i, j) in np.argwhere(todo):
            for di, dj in ((0, 1), (0, -1), (1, 0), (-1, 0)):
                a, b = i + di, j + dj
                if 0 <= a < w.shape[0] and 0 <= b < w.shape[1] and not np.isnan(u[a, b]):
                    u[i, j] = u[a, b] + wrap(w[i, j] - w[a, b])
                    break
        todo = mask & np.isnan(u)
        if not todo.any():
            break
    return u, cut


# ---------------------------------------------------------------- 최소자승
def _wrapped_grads(w, mask=None):
    dx = wrap(np.diff(w, axis=1))
    dy = wrap(np.diff(w, axis=0))
    if mask is not None:
        dx[~(mask[:, 1:] & mask[:, :-1])] = 0
        dy[~(mask[1:, :] & mask[:-1, :])] = 0
    return dx, dy


def _div(dx, dy, shape):
    """노이만 경계의 이산 발산 = 라플라시안의 오른쪽 항."""
    rho = np.zeros(shape)
    rho[:, :-1] -= dx
    rho[:, 1:] += dx
    rho[:-1, :] -= dy
    rho[1:, :] += dy
    return -rho


def _poisson_dct(rho):
    M, N = rho.shape
    R = dctn(rho, norm="ortho")
    i = np.arange(M)[:, None]
    j = np.arange(N)[None, :]
    den = 2 * np.cos(np.pi * i / M) + 2 * np.cos(np.pi * j / N) - 4
    den[0, 0] = 1
    P = R / den
    P[0, 0] = 0
    return idctn(P, norm="ortho")


def ls_dct(w, mask=None):
    """가중치 없는 최소자승. mask가 있으면 가림 밖으로 가는 차를 0으로 둔다(가중 0/1의 근사)."""
    dx, dy = _wrapped_grads(w, mask)
    return _poisson_dct(_div(dx, dy, w.shape))


def ls_weighted(w, weight, n_it=200, tol=1e-9):
    """가중 최소자승(Ghiglia–Romero 1994 2절): Σ U (∇φ − 접힌 차)² 최소. U는 이웃 두 화소 무게 제곱의 작은 쪽.
    켤레 기울기 + DCT 푸아송 전처리. 돌려주는 값: (φ, 반복 수)."""
    W2 = weight ** 2
    Ux = np.minimum(W2[:, 1:], W2[:, :-1])
    Uy = np.minimum(W2[1:, :], W2[:-1, :])
    dx, dy = _wrapped_grads(w)

    def Q(p):
        gx = np.diff(p, axis=1) * Ux
        gy = np.diff(p, axis=0) * Uy
        return -_div(gx, gy, p.shape)

    b = -_div(dx * Ux, dy * Uy, w.shape)
    x = np.zeros_like(w)
    r = b - Q(x)
    z = -_poisson_dct(r)
    p = z.copy()
    rz = np.sum(r * z)
    b0 = np.linalg.norm(b)
    for k in range(n_it):
        Ap = Q(p)
        a = rz / np.sum(p * Ap)
        x += a * p
        r -= a * Ap
        if np.linalg.norm(r) < tol * b0:
            break
        z = -_poisson_dct(r)
        rz_new = np.sum(r * z)
        p = z + rz_new / rz * p
        rz = rz_new
    return x, k + 1


def reliability(w, mask=None):
    from skimage.restoration import unwrap_phase
    if mask is None:
        return unwrap_phase(w)
    return unwrap_phase(np.ma.masked_array(w, ~mask)).filled(np.nan)


def congruence(u, w, mask=None):
    """다시 접었을 때 측정과 다른 정도(최댓값, rad)."""
    d = np.abs(wrap(u - w))
    d = d if mask is None else d[mask]
    return float(np.nanmax(d)) if np.any(np.isfinite(d)) else float("nan")
