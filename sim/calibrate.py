"""Which ageing speeds make the virtual battery behave most like the real one? Compared on 7 DEVELOPMENT ways of use only.

python sim/calibrate.py            runs every candidate (resumable)
python sim/calibrate.py show       scores them
"""
import sys, time, warnings; sys.path.insert(0, ".")
from concurrent.futures import ProcessPoolExecutor
import json
import numpy as np
from pathlib import Path

OUT = Path("data/sim/calibration")
WAYS = [9, 55, 5, 10, 2]
TRY = dict(A=dict(sei=30, plating=10, lam_n=40, lam_p=40), B=dict(sei=100, plating=10, lam_n=30, lam_p=30), C=dict(sei=100, plating=10, lam_n=5, lam_p=60),
           D=dict(sei=200, plating=10, lam_n=10, lam_p=20), E=dict(sei=30, plating=100, lam_n=5, lam_p=30), G=dict(sei=100, plating=10, lam_n=3, lam_p=100))
GO_ON = "CG"         # A, B, D and E were dropped after two ways of use: A and B make fast discharge far too harmful, D and E far too gentle on fast charging


def one(job):
    name, way, cell = job
    path = OUT / f"{name}_{way}.npz"
    if path.exists():
        return path.stem, "had it"
    warnings.filterwarnings("ignore")
    import pybamm; pybamm.set_logging_level("ERROR")
    from sim.cell import run
    t = time.time()
    try:
        r = run(cell, max_efc=1600)
    except Exception as x:
        return path.stem, repr(x)[:150]
    np.savez_compressed(path, **r)
    return path.stem, f"{time.time() - t:.0f}s"


def jobs():
    from learn.data import real, split
    dev, _ = split(real())
    for w in WAYS:
        c = [c for c in dev if c["way"] == w]
        use = dict(charge_c=float(c[0]["charge_c"]), discharge_c=float(c[0]["discharge_c"]), temp_c=30., depth=min(1., round(float(np.mean([x["depth"] for x in c])), 3)))
        for n, s in TRY.items():
            yield (n, w, {**use, **s}), float(np.mean([x["life"] for x in c])), c


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    todo = list(jobs())
    if "show" not in sys.argv:
        with ProcessPoolExecutor(3, max_tasks_per_child=6) as pool:
            for r in pool.map(one, [t[0] for t in todo if t[0][0] in GO_ON]):
                print(*r, flush=True)
    from learn.data import life
    for n in TRY:
        row, err = [], []
        for (m, w, _), want, _ in todo:
            f = OUT / f"{m}_{w}.npz"
            if m == n and f.exists():
                d = np.load(f); q = d["curves"][:, 0].astype(float); L = life(d["efc"] / q[0], q)
                row.append(f"{w}: {L:.0f}/{want:.0f}"); err.append(np.log((L if L == L else 1600) / want))
        if err:
            print(n, TRY[n], " | ".join(row), f"| spread of log error {np.std(err):.2f}, mean {np.mean(err):+.2f}")
