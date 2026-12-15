"""16편: AIRPI 공식 TF 경로를 STO 실측에 그대로 돌린다 (교차검증 기준).

사용: .venv-tf/Scripts/python.exe scripts/airpi_official16.py <step_A> <out.npz> [dose]
"""
import os, sys, time
os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")
AIRPI = os.environ.get("AIRPI_DIR", "E:/repo_ptycho/ext/airpi")
sys.path.insert(0, AIRPI)
sys.path.insert(0, os.environ.get("AIRPI_SHIM", os.path.join(os.path.dirname(os.path.abspath(__file__)), "shim16")))
import numpy as np
import matplotlib
matplotlib.use("Agg")
from ap_reconstruction.airpi_dataset import airpi_dataset
from ap_reconstruction.reconstruction_functions import retrieve_phase_from_generator, load_model
from ap_utils.file_ops import load_hparams

step = float(sys.argv[1])
out = sys.argv[2]
data = os.environ.get("STO", "E:/repo_ptycho/data/STO_small.h5")

rec_prms = {"E0": 300.0, "apeture": 20.0, "gmax": 1.6671, "cbed_size": 64,
            "step_size": step, "aberrations": [-1, 1e-3],
            "probe_estimation_method": "avrg", "oversample": 2.0, "order": ["rx", "ry"]}
options = {"threads": 1, "batch_size": 256}

ds_class = airpi_dataset(rec_prms, data, "ds")
cp_path = os.path.join(AIRPI, "Ckp", "Training", "V_32_D3_sk_r10")
prms_net = load_hparams(os.path.join(cp_path, "hyperparameters.pickle"))[1]
prms_net["cp_path"] = cp_path
model = load_model(prms_net, ds_class.ds._flat_shapes[0], options["batch_size"], ds_class.rec_prms["probe"])
t0 = time.time()
obj = retrieve_phase_from_generator(ds_class, options=options, model=model, live_update=False)
dt = time.time() - t0
obj = np.asarray(obj)
p = ds_class.rec_prms
np.savez(out, obj=obj, step=step, gmax=float(p["gmax"]), px_size=float(p["px_size"]),
         probe=p["probe"], seconds=dt)
print("saved", out, obj.shape, "px_size", p["px_size"], "gmax", p["gmax"], "time", round(dt, 1), "s")
