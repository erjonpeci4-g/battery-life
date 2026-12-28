"""python tools_check/try_cell.py charge discharge depth temp sei plating lam seconds"""
import sys, time; sys.path.insert(0, ".")
from sim.cell import run
a = list(map(float, sys.argv[1:9])); t0 = time.time()
def log(e, q):
    if time.time() - t0 > a[7]: raise SystemExit(f"stop {a[:7]} efc {e:.0f} q {q:.3f} {time.time()-t0:.0f}s")
r = run(dict(charge_c=a[0], discharge_c=a[1], depth=a[2], temp_c=a[3], sei=a[4], plating=a[5], lam_n=a[6], lam_p=a[6]), log=log)
q = r["curves"][:, 0] / r["curves"][0, 0]
print("done", a[:7], f"{time.time()-t0:.0f}s q0 {r['curves'][0,0]:.3f} efc", r["efc"].round()[::4], q.round(3)[::4], r["losses"][-1])
