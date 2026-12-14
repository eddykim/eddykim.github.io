"""14편: PtyLab 0.3.7~0.4.5 의 twoStepPolychrome 역전파 버그를 덧대어 고친다.

상류 수정은 PtyLab/PtyLab.py PR #172(2026-12-11 병합)이고, PyPI 0.4.5(12-08)에는 아직 없다.
  1) 역전파가 정방향의 수반이 되려면 검출면 장에 ifft2c를 먼저 걸어야 하는데 빠져 있었다.
  2) _inv가 그대로 둬야 할 출사파(esw) 대신 ESW를 역전파한 값을 돌려줘
     엔진의 갱신량 DELTA = eswUpdate - esw 가 틀어졌다.

apply()       : PtyLab의 전파 사전에서 twosteppolychrome 항목을 고친 함수로 바꾼다.
adjoint_gap() : Brain 과 같은 격자에서 정방향 A와 역전파 B로 |<Au,v> - <u,Bv>| / |<Au,v>| 를 잰다(수반이면 0).
사용: python twostep_fix.py  → 고치기 전·후의 수반 오차를 찍는다.
"""
import types
import numpy as np
from PtyLab.Operators import Operators as O

_cache = getattr(O, "__make_cache_twoStepPolychrome")
_orig_fwd = O.propagate_twoStepPolychrome
_orig_inv = O.propagate_twoStepPolychrome_inv


def _tf(fields, params, rec, z):
    return _cache(params.fftshiftSwitch, rec.nlambda, rec.nosm, rec.npsm, rec.Np,
                  rec.zo if z is None else z, tuple(rec.spectralDensity), rec.Lp, rec.dxp,
                  O.isGpuArray(fields))


def fixed_inv(fields, params, rec, z=None):
    H, Q = _tf(fields, params, rec, z)
    out = O.ifft2c(O.fft2c(O.ifft2c(fields) * Q.conj()) * H.conj())
    return rec.esw, out


def apply():
    O.reverse_lookup_dictionary["twosteppolychrome"] = fixed_inv
    O.propagate_twoStepPolychrome_inv = fixed_inv


def adjoint_gap(inv, seed=0, Np=182, nlambda=7):
    """수반 오차를 잰다. inv는 (fields, params, rec) -> (esw, back) 꼴."""
    rng = np.random.default_rng(seed)
    lam = np.array([709.0, 732.0, 755.4, 779.0, 802.8, 827.0, 851.3])[:nlambda] * 1e-9  # Brain 파일의 일곱 파장
    rec = types.SimpleNamespace(nlambda=nlambda, nosm=1, npsm=1, Np=Np, zo=0.0265,
                                spectralDensity=lam, dxp=2.842e-6, esw=None, ESW=None)
    rec.Lp = rec.Np * rec.dxp
    params = types.SimpleNamespace(fftshiftSwitch=False)
    shape = (nlambda, 1, 1, 1, Np, Np)
    u = rng.standard_normal(shape) + 1j * rng.standard_normal(shape)
    v = rng.standard_normal(shape) + 1j * rng.standard_normal(shape)
    Au = _orig_fwd(u, params, rec)[1]
    rec.ESW = v  # 버그판 _inv가 쓰는 자리
    res = inv(v, params, rec)
    # 버그판은 (G, F)에서 F가 역전파된 입력, 고친 판은 (esw, back)
    Bv = res[1]
    lhs = np.vdot(v, Au)
    rhs = np.vdot(Bv, u)
    return abs(lhs - rhs) / abs(lhs)


if __name__ == "__main__":
    for name, inv in (("PtyLab as installed", _orig_inv), ("patched", fixed_inv)):
        g = [adjoint_gap(inv, seed=s) for s in range(5)]
        print(f"adjoint gap, {name:20s}: {min(g):.2g} – {max(g):.2g}  (random pairs, 182², seven wavelengths)")
