"""17편 2절: 근접장 타이코그래피 합성 실험.

배치: 파장 0.5 µm, 화소 1 µm, 시편–검출기 0.1 mm(화소 하나의 프레넬 수 0.02).
계산 격자 384², 검출기 가운데 256², 시편 640².
실험
  A  프로브를 알 때: 평면파 대 확산판, 위치 1·4·9·16·25개
  B  프로브를 모를 때: 출발 프로브(평평함, 빈 빔, 참값+섞음 0.25–2 rad), 위치 16개
  C  확산판 세기: 위상 진폭 0.5·1·π rad, 프로브를 알 때와 모를 때
각 조건은 시드 셋(위치 흔들림과 갱신 순서). 결과는 $PTY17_RUNS/nearfield17.json.
돌리는 법: python nearfield17.py   (E:/repo_ptycho/.venv, CuPy)
"""
import json
import os
import time

import numpy as np

from core17 import (xp, to_np, transfer_as, transfer_fresnel, prop, test_object,
                    soft_window, smooth_noise, align_error, Ptycho)

RUNS = os.environ.get("PTY17_RUNS", "runs17")
os.makedirs(RUNS, exist_ok=True)

WL, DX, Z = 0.5e-6, 1e-6, 0.1e-3
M, N, L = 384, 256, 640
STEP, JIT = 48, 4
PHOTONS = 1e4          # 프로브 세기 1(시편 없음)인 화소당 광자 수
N_IT = 400
SEEDS = (0, 1, 2)

H = transfer_as(M, DX, WL, Z)
HB = xp.conj(H)
WIN = soft_window(M, 320, 32)
OBJ = test_object(L)
C0 = (L - N) // 2
MASK = np.zeros((L, L), bool)
MASK[C0:C0 + N, C0:C0 + N] = True


def fw(e):
    return prop(e, H)


def bw(d):
    return prop(d, HB)


def diffuser(amp, corr=2.0, seed=1, z_d=30e-6):
    """위상 진폭 amp rad, 상관 corr 화소인 확산판을 z_d 지나 시편에 닿은 조명."""
    rng = np.random.default_rng(seed)
    ph = smooth_noise(M, corr, rng)
    P = prop(xp.asarray(WIN * np.exp(1j * amp * ph)), transfer_as(M, DX, WL, z_d))
    return to_np(P) * WIN


def scan(n, seed):
    rng = np.random.default_rng(100 + seed)
    c = (L - M) // 2
    if n == 1:
        return [(c, c)]
    offs = (np.arange(n) - (n - 1) / 2) * STEP
    return [(int(round(c + oy)) + int(rng.integers(-JIT, JIT + 1)),
             int(round(c + ox)) + int(rng.integers(-JIT, JIT + 1)))
            for oy in offs for ox in offs]


def measure(P, pos, seed):
    rng = np.random.default_rng(200 + seed)
    s = (M - N) // 2
    Pg, Og = xp.asarray(P), xp.asarray(OBJ)
    I = np.array([to_np(xp.abs(fw(Pg * Og[y:y + M, x:x + M])[s:s + N, s:s + N]) ** 2)
                  for (y, x) in pos])
    return rng.poisson(I * PHOTONS) / PHOTONS


def crop(O):
    return to_np(O)[MASK].reshape(N, N)


def band_error(rec, true):
    """맞춘 복원의 오차를 공간 주파수 띠별로(반지름 10개 띠, 화소⁻¹)."""
    D = np.fft.fft2(rec - true)
    T = np.fft.fft2(true - true.mean())
    f = np.hypot(*np.meshgrid(np.fft.fftfreq(N), np.fft.fftfreq(N), indexing="ij"))
    edges = np.linspace(0, 0.5, 11)
    out = []
    for a, b in zip(edges[:-1], edges[1:]):
        m = (f >= a) & (f < b)
        out.append(float(np.sqrt(np.sum(np.abs(D[m]) ** 2) / np.sum(np.abs(T[m]) ** 2))))
    return edges.tolist(), out


def one(P_true, n, seed, P0=None, n_it=N_IT, probe_from=5, keep=False):
    """P0가 없으면 프로브를 안다(갱신 안 함). 있으면 P0에서 출발해 함께 푼다."""
    pos = scan(n, seed)
    I = measure(P_true, pos, seed)
    eng = Ptycho(I, pos, M, N, fw, bw)
    hist = []

    def rec(it, O, P):
        if (it + 1) % 50 == 0:
            hist.append(round(eng.residual(O, P), 5))

    known = P0 is None
    t = time.time()
    O, P = eng.run(np.ones((L, L), complex), P_true if known else P0, n_it,
                   np.random.default_rng(seed), alpha=0.1, update_probe=not known,
                   probe_from=probe_from, record=rec)
    e_ramp, Oa = align_error(crop(O), crop(OBJ), ramp=True)
    e_flat, _ = align_error(crop(O), crop(OBJ), ramp=False)
    r = dict(n=n * n if n > 1 else 1, seed=seed, err=e_ramp, err_noramp=e_flat,
             res=eng.residual(O, P), hist=hist, sec=round(time.time() - t, 1))
    if keep:
        r["_O"], r["_P"] = Oa, to_np(P)
    return r


def main():
    out = dict(setup=dict(wl=WL, dx=DX, z=Z, M=M, N=N, L=L, step=STEP, jit=JIT,
                          photons=PHOTONS, n_it=N_IT, seeds=list(SEEDS),
                          fresnel_px=DX**2 / (WL * Z),
                          ctf_period_um=float(np.sqrt(WL * Z) * 1e6)))
    # 전파 교차검증: 낮은 각도 장(상관 16 화소)에서 각스펙트럼 대 프레넬
    rng = np.random.default_rng(7)
    u = xp.asarray(WIN * np.exp(1j * smooth_noise(M, 16.0, rng)))
    a, b = prop(u, H), prop(u, transfer_fresnel(M, DX, WL, Z))
    out["xcheck_as_fresnel_smooth"] = float(xp.linalg.norm(a - b) / xp.linalg.norm(a))
    u = xp.asarray(diffuser(np.pi))
    a, b = prop(u, H), prop(u, transfer_fresnel(M, DX, WL, Z))
    out["xcheck_as_fresnel_diffuser"] = float(xp.linalg.norm(a - b) / xp.linalg.norm(a))

    P_plane = WIN.astype(complex)
    P_strong = diffuser(np.pi)
    keep = {}

    # A
    A = []
    for pname, P in [("plane", P_plane), ("diffuser", P_strong)]:
        for n in [1, 2, 3, 4, 5]:
            for sd in SEEDS:
                r = one(P, n, sd, keep=(sd == 0 and n == 4))
                if "_O" in r:
                    keep[f"A_{pname}_16"] = r.pop("_O")
                    r.pop("_P")
                    _, Ob = align_error(keep[f"A_{pname}_16"], crop(OBJ), ramp=False)
                    r["band"] = band_error(Ob, crop(OBJ))
                r["probe"] = pname
                A.append(r)
                print("A", pname, r["n"], sd, "%.4f %.4f %.4f" % (r["err"], r["err_noramp"], r["res"]), flush=True)
    out["A"] = A

    # B
    B = []
    s = (M - N) // 2
    flat = None
    for start in ["flat", "empty", 0.25, 0.5, 1.0, 1.5, 2.0]:
        for sd in SEEDS:
            pos = scan(4, sd)
            I = measure(P_strong, pos, sd)
            if start == "flat":
                P0 = WIN * np.sqrt(I.mean())
            elif start == "empty":
                Ie = to_np(xp.abs(fw(xp.asarray(P_strong))) ** 2)
                pe = np.zeros((M, M), complex)
                pe[s:s + N, s:s + N] = np.sqrt(Ie[s:s + N, s:s + N])
                P0 = to_np(bw(xp.asarray(pe)))
            else:
                ph = smooth_noise(M, 6.0, np.random.default_rng(300 + sd))
                P0 = P_strong * np.exp(1j * start * ph)
            r = one(P_strong, 4, sd, P0=P0, probe_from=0 if not isinstance(start, str) else 5,
                    keep=(sd == 0 and start in ("flat", 0.5)))
            if "_O" in r:
                keep[f"B_{start}"] = r.pop("_O")
                keep[f"B_{start}_P"] = r.pop("_P")
            r["start"] = start
            B.append(r)
            print("B", start, sd, "%.4f %.4f" % (r["err"], r["res"]), flush=True)
    out["B"] = B

    # C
    C = []
    for amp in [0.5, 1.0, np.pi]:
        P = diffuser(amp)
        for sd in SEEDS:
            rk = one(P, 4, sd)
            I = measure(P, scan(4, sd), sd)
            ru = one(P, 4, sd, P0=WIN * np.sqrt(I.mean()))
            C.append(dict(amp=amp, seed=sd, known_err=rk["err"], known_err_noramp=rk["err_noramp"],
                          known_res=rk["res"], unknown_err=ru["err"], unknown_res=ru["res"],
                          known_hist=rk["hist"], unknown_hist=ru["hist"]))
            print("C %.2f" % amp, sd, "known %.4f unknown %.4f res %.4f" % (rk["err"], ru["err"], ru["res"]), flush=True)
    out["C"] = C

    with open(os.path.join(RUNS, "nearfield17.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1)
    np.savez_compressed(os.path.join(RUNS, "nearfield17_images.npz"), obj=crop(OBJ),
                        P_plane=P_plane, P_strong=P_strong,
                        I_plane=measure(P_plane, scan(1, 0), 0)[0],
                        I_strong=measure(P_strong, scan(1, 0), 0)[0], **keep)


if __name__ == "__main__":
    main()
