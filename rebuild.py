"""One command that rebuilds the main result and says whether it came out the same. python rebuild.py   (about 10 minutes)

It starts from the two saved tables (251 real, 384 virtual batteries). To make those again too, see README.md.
Tolerances: one virtual battery simulated again must give the same life within 1%; every forecast within 1%.
"""
import json, subprocess, sys
from pathlib import Path
import numpy as np


def run(*a):
    print("\n>", *a, flush=True)
    subprocess.run([sys.executable, "-W", "ignore", *a], check=True)


def same_battery(name="W059C3"):
    from sim.cell import run as simulate
    from learn.data import life
    d = np.load("data/sim_cells.npz")
    r = simulate(json.loads(str(d[name + "/cell"])), max_efc=2000)
    a, b = (life(e / c[0, 0], c[:, 0].astype(float)) for e, c in ((d[name + "/efc"], d[name + "/curves"]), (r["efc"], np.asarray(r["curves"]))))
    print(f"virtual battery {name}: life {a:.1f} saved, {b:.1f} now", flush=True)
    return abs(a - b) / a < .01


if __name__ == "__main__":
    ok = [same_battery()]
    old = json.loads(Path("results/test.json").read_text())
    run("learn/study.py", "dev"); run("learn/study.py", "test"); run("app/build.py")
    new = json.loads(Path("results/test.json").read_text())
    worst = max(abs(a["said"] - b["said"]) / a["said"] for n in old for a, b in zip(old[n]["each"], new[n]["each"]))
    ok.append(worst <= .01)
    run("-m", "pytest", "-q", "tests")
    m = new["100"]["methods"]
    print(f"\nlargest difference in any forecast: {worst:.2%}\nerror after 100 full charges: straight line {m['straight line']['mape']}%, final model {m['final model']['mape']}%")
    print("SAME RESULT" if all(ok) else "DIFFERENT RESULT"); sys.exit(not all(ok))
