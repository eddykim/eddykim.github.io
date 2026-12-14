"""14편 2절: 합성 다파장 복원을 참값과 견준다(평가 함수는 common14.eval_synth).
사용: python eval_synth.py <truth_npz> <recon_npz>
"""
import sys

import numpy as np

from common14 import eval_synth

r = eval_synth(np.load(sys.argv[1]), np.load(sys.argv[2]))
np.set_printoptions(precision=2, suppress=True)
print("corr per wavelength:", np.round(r["corr"], 3))
print("leak matrix a_kj/0.6 (rows recovered λ, cols marker; truth = identity):\n", r["A"])
print(f"own marker {r['diag']:.2f}, nearest-neighbour leak {r['neighbour']:.2f}, "
      f"851−709 phase-difference error rms {r['dphi_err']:.2f} rad (truth rms {r['dphi_true']:.3f})")
print("shift vs truth per λ (px):", np.round(r["shift"], 2).tolist())
