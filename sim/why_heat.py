"""Why do warm virtual batteries last longer? The same battery at three temperatures, with and without damage from mechanical stress.

python sim/why_heat.py      writes results/why_heat.json (share of capacity kept after 200 full charges; no real battery is involved)
"""
import json, sys, warnings; sys.path.insert(0, ".")
from pathlib import Path
import numpy as np
from sim.cell import run
from sim.run import CENTRE

if __name__ == "__main__":
    warnings.filterwarnings("ignore"); out = []
    for charge in (1., 2.):
        for stress in (True, False):
            for temp in (15., 30., 42.):
                cell = dict(charge_c=charge, discharge_c=.5, depth=.8, temp_c=temp, **CENTRE)
                if not stress:
                    cell.update(lam_n=0., lam_p=0.)
                r = run(cell, max_efc=200); q = r["curves"][:, 0] / r["curves"][0, 0]
                # film and plating in Ah of 5, material in percent
                row = dict(charge_c=charge, stress=stress, temp_c=temp, charges=round(float(r["efc"][-1])), kept=round(float(np.interp(200, r["efc"], q)) if r["efc"][-1] >= 200 else float("nan"), 4),
                           reached=round(float(q[-1]), 4), losses=[round(float(v), 3) for v in r["losses"][-1] - r["losses"][0]])
                out.append(row); print(row, flush=True)
    Path("results/why_heat.json").write_text(json.dumps(out, indent=1))
