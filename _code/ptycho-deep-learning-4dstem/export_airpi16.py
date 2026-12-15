"""AIRPI 공개 가중치를 npz 로 꺼내고, 공식 TF 경로의 입력·출력 한 묶음을 대조용으로 저장한다 (TF venv).

  .venv-tf/Scripts/python.exe export_airpi16.py
출력: RUNS16/airpi_weights.npz (블로그에 싣지 않는다), RUNS16/airpi_tf_ref.npz
"""
import os, sys
os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")
AIRPI = os.environ.get("AIRPI_DIR", "E:/repo_ptycho/ext/airpi")
sys.path.insert(0, AIRPI)
sys.path.insert(0, os.environ.get("AIRPI_SHIM", os.path.join(os.path.dirname(os.path.abspath(__file__)), "shim16")))
import numpy as np
import matplotlib
matplotlib.use("Agg")
import tensorflow as tf
from ap_reconstruction.airpi_dataset import airpi_dataset
from ap_reconstruction.reconstruction_functions import load_model
from ap_utils.file_ops import load_hparams

RUNS16 = os.environ.get('PTY16_RUNS', 'E:/repo_ptycho/runs16')
cp_path = os.path.join(AIRPI, "Ckp", "Training", "V_32_D3_sk_r10")
r = tf.train.load_checkpoint(os.path.join(cp_path, "cp-best.ckpt"))
W = {}
for k in r.get_variable_to_shape_map():
    if 'OPTIMIZER' in k.upper() or not k.endswith('.ATTRIBUTES/VARIABLE_VALUE'):
        continue
    name = k.replace('/.ATTRIBUTES/VARIABLE_VALUE', '')
    if name.startswith(('save_counter', 'keras_api')):
        continue
    W[name] = r.get_tensor(k)
np.savez(os.path.join(RUNS16, 'airpi_weights.npz'), **W)
print('weights', len(W))

rec_prms = {"E0": 300.0, "apeture": 20.0, "gmax": 1.6671, "cbed_size": 64, "step_size": 0.359,
            "aberrations": [-1, 1e-3], "probe_estimation_method": "avrg", "oversample": 2.0, "order": ["rx", "ry"]}
ds = airpi_dataset(rec_prms, os.environ.get("STO", "E:/repo_ptycho/data/STO_small.h5"), "ds")
prms_net = load_hparams(os.path.join(cp_path, "hyperparameters.pickle"))[1]
prms_net["cp_path"] = cp_path
model = load_model(prms_net, ds.ds._flat_shapes[0], 256, ds.rec_prms["probe"])
batch = next(iter(ds.ds.batch(256)))
pred = model.predict_on_batch(batch['cbeds'])
np.savez(os.path.join(RUNS16, 'airpi_tf_ref.npz'), cbeds=batch['cbeds'].numpy(), pos=batch['pos'].numpy(),
         pred=np.asarray(pred), probe=ds.rec_prms['probe'], gmax=float(ds.rec_prms['gmax']))
print('ref', batch['cbeds'].shape, np.asarray(pred).shape)
