"""Is the 5 times faster ageing fair? The same battery simulated cycle by cycle and with the short cut.

python sim/check_fast.py NAME charge discharge depth temp sei plating lam_n lam_p      (slow run is kept in data/sim/slow)
"""
import json, sys, time, warnings; sys.path.insert(0, "."); warnings.filterwarnings("ignore")
from pathlib import Path
import numpy as np
import pybamm; pybamm.set_logging_level("ERROR")
from sim.cell import run
from learn.data import life

name, *v = sys.argv[1:]
cell = dict(zip(("charge_c", "discharge_c", "depth", "temp_c", "sei", "plating", "lam_n", "lam_p"), map(float, v)))
slow = Path(f"data/sim/slow/{name}.npz"); t = time.time()
if not slow.exists():
    np.savez_compressed(slow, **run(cell, fast=1, max_efc=1600))
t1 = time.time() - t; t = time.time(); f = run(cell, max_efc=1600); t2 = time.time() - t
s = np.load(slow)
qs, qf = (d["curves"][:, 0] / d["curves"][0, 0] for d in (s, f))
e = [100, 200, 300]
r = dict(cell=cell, life_slow=life(s["efc"], qs.astype(float)), life_fast=life(f["efc"], qf.astype(float)), kept_slow=np.interp(e, s["efc"], qs).round(4).tolist(), kept_fast=np.interp(e, f["efc"], qf).round(4).tolist(), seconds=[round(t1), round(t2)])
Path(f"tools_check/fast_{name}.json").write_text(json.dumps(r, indent=1)); print(json.dumps(r))
