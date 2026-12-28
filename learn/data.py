"""Loads both sets of batteries in the same shape and splits the real ones by way of use, never by battery or row."""
import json, re
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
END = 0.8          # life ends when capacity first falls to 80% of the first measured capacity
V = np.linspace(3.0, 4.18, 119)      # the voltages a check-up curve is kept at, every 0.01 V
SEED = 2026
TEST_SHARE = 0.25


def life(efc, q):
    """Full charges used when capacity first crosses END, on a straight line between the two check-ups around it."""
    q = q / q[0]
    below = np.where(q <= END)[0]
    if not len(below):
        return np.nan
    i = below[0]
    return float(efc[i - 1] + (q[i - 1] - END) / (q[i - 1] - q[i]) * (efc[i] - efc[i - 1]))


def own_units(c, depth=True):
    """Everything as a share of the battery's own first measured capacity, so different sizes can be compared."""
    q0 = float(c["curves"][0, 0])
    c["q0"] = q0
    c["curves"] = c["curves"] / q0
    c["efc"] = c["efc"] / q0
    if depth:
        c["depth"] = c["depth"] / q0
    c["life"] = life(c["efc"], c["curves"][:, 0].astype(float))
    return c


def real():
    d = np.load(ROOT / "data/real_cells.npz")
    ways = pd.read_csv(ROOT / "data/isu_conditions.csv").set_index("group")
    cells = []
    for n in sorted({k.split("/")[0] for k in d.files}):
        g = int(re.match(r"G(\d+)C", n)[1])
        c = dict(name=n, way=g, charge_c=ways.charge_c[g], discharge_c=ways.discharge_c[g], temp_c=30.0,
                 depth=float(d[n + "/depth"]),       # measured in the first week only: the published mean covers the whole life
                 curves=d[n + "/curves"], efc=d[n + "/efc"], cycles=d[n + "/cycles"])
        cells.append(own_units(c))
    return cells


def simulated():
    d = np.load(ROOT / "data/sim_cells.npz")
    cells = []
    for n in sorted({k.split("/")[0] for k in d.files}):
        c = json.loads(str(d[n + "/cell"]))
        c.update(curves=d[n + "/curves"], efc=d[n + "/efc"], cycles=d[n + "/cycles"])
        own_units(c, depth=False)            # sim depth is already a share of the full battery
        q = c["curves"][:, 0].astype(float)
        i = np.argmax(q / q[0] <= END)
        if np.isnan(c["life"]) or q[i] < 0.5:     # outlived the simulation, or broke down between two check-ups
            c["life"] = np.nan
        cells.append(c)
    return cells


def families():
    """Ways of use that are almost the same (charge and discharge within 0.1C, depth within 3 points) count as one.

    Otherwise 'never seen' would be untrue: group 24 charges at 1.8C and group 35 at 1.825C, all else equal.
    """
    w = pd.read_csv(ROOT / "data/isu_conditions.csv")
    fam = {g: g for g in w.group}
    rows = w.to_dict("records")
    for i, a in enumerate(rows):
        for b in rows[:i]:
            if (abs(a["charge_c"] - b["charge_c"]) <= .1001 and abs(a["discharge_c"] - b["discharge_c"]) <= .1001
                    and abs(a["mean_depth"] - b["mean_depth"]) <= .03):
                old, new = fam[a["group"]], fam[b["group"]]
                fam = {g: new if f == old else f for g, f in fam.items()}
    return fam


def test_families():
    fams = sorted(set(families().values()))
    rng = np.random.default_rng(SEED)
    return set(int(f) for f in rng.permutation(fams)[:round(TEST_SHARE * len(fams))])


def split(cells):
    fam, test = families(), test_families()
    dev = [c for c in cells if fam[c["way"]] not in test]
    return dev, [c for c in cells if fam[c["way"]] in test]
