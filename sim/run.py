"""Makes the set of virtual batteries, one file each. Stop it any time: it goes on where it was.

python sim/run.py            all of them, 3 at a time
python sim/run.py pack       puts the finished ones into data/sim_cells.npz

128 ways of using a battery (spread evenly by a Sobol sequence), three cells each.
The three differ only in small random production differences. The middle of the ageing speeds (CENTRE) was set by hand
so that life at 30 °C falls in the range of the real DEVELOPMENT batteries. The real test batteries were never used for this.
"""
import json, sys, time, warnings; sys.path.insert(0, ".")
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
import numpy as np
from scipy.stats import qmc

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data/sim"
SEED, WAYS, COPIES = 2026, 128, 3
LOW, HIGH = dict(charge_c=.3, discharge_c=.3, depth=.3, temp_c=10.), dict(charge_c=3., discharge_c=2.5, depth=1., temp_c=45.)
CENTRE = dict(sei=100., plating=10., lam_n=5., lam_p=60., thick_n=1., thick_p=1.)
SPREAD = dict(sei=.25, plating=.25, lam_n=.25, lam_p=.25, thick_n=.01, thick_p=.01)     # sigma of the log


def plan():
    u = qmc.Sobol(4, seed=SEED).random(WAYS)
    rng, cells = np.random.default_rng(SEED), []
    for w, row in enumerate(u):
        use = {k: round(float(LOW[k] + x * (HIGH[k] - LOW[k])), 3) for k, x in zip(LOW, row)}
        if w % 2:
            use["temp_c"] = 30.0             # every second way at 30 °C, the temperature of the real tests
        for c in range(COPIES):
            own = {k: round(float(CENTRE[k] * np.exp(rng.normal(0, SPREAD[k]))), 5) for k in CENTRE}
            cells.append(dict(name=f"W{w:03d}C{c + 1}", way=w, **use, **own))
    order = rng.permutation(WAYS)            # any part of the run is already a fair sample
    return sorted(cells, key=lambda x: (x["name"][-1], order[x["way"]]))


def one(cell):
    path = OUT / f"{cell['name']}.npz"
    if path.exists():
        return cell["name"], "had it", 0
    warnings.filterwarnings("ignore")
    import pybamm
    pybamm.set_logging_level("ERROR")
    from sim.cell import run
    t = time.time()
    try:
        r = run(cell, max_efc=2000)
        state = "ok"
    except Exception as x:
        r, state = dict(efc=np.zeros(0)), f"failed: {type(x).__name__} {str(x)[:150]}"
    tmp = path.with_suffix(".tmp.npz")
    np.savez_compressed(tmp, cell=json.dumps(cell), state=state, seconds=time.time() - t, **r)
    tmp.replace(path)
    return cell["name"], state, time.time() - t


def pack():
    out, bad = {}, 0
    for f in sorted(OUT.glob("W*.npz")):
        if ".tmp" in f.name:
            continue
        d = np.load(f)
        if str(d["state"]) != "ok":
            bad += 1; continue
        for k in ("curves", "efc", "cycles", "losses", "cell"):
            out[f"{f.stem}/{k}"] = d[k]
    np.savez_compressed(ROOT / "data/sim_cells.npz", **out)
    print(len(out) // 5, "packed,", bad, "failed")


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    if sys.argv[1:] == ["pack"]:
        pack(); sys.exit()
    todo = [c for c in plan() if not (OUT / f"{c['name']}.npz").exists()]
    print(len(todo), "to do", flush=True)
    done = 0
    for i in range(0, len(todo), 48):            # fresh workers now and then (max_tasks_per_child hangs on Windows with Python 3.12)
        with ProcessPoolExecutor(3) as pool:
            for job in as_completed([pool.submit(one, c) for c in todo[i:i + 48]]):
                done += 1
                print(done, *job.result()[:2], f"{job.result()[2]:.0f}s", flush=True)
