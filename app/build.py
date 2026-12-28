"""Makes app/data.json from the frozen results, so the app opens without any of the heavy tools. python app/build.py

Habits: the model that knows only the way of use (N = 0), with its measured range. Batteries: the test batteries, scored once.
Cold and heat: simulation only. It is the only part of the page that does not come from real batteries.
"""
import json, sys; sys.path.insert(0, ".")
from pathlib import Path
import numpy as np
from learn.data import real, simulated, split
from learn.study import fit_final, frozen, N
from learn.features import EARLY

CHARGE = [(.5, "2 hours"), (1., "1 hour"), (1.5, "40 minutes"), (2., "30 minutes"), (2.5, "24 minutes"), (3., "20 minutes")]
DEPTH = [(.25, "a quarter"), (.5, "half"), (.75, "three quarters"), (1., "all of it")]
USE = [(.5, "2 hours"), (1., "1 hour"), (2., "30 minutes")]


def habits():
    model, w, *_ = fit_final(0, frozen()["model"])
    tested = {(c["charge_c"], c["discharge_c"], round(c["depth"], 2)) for c in real()}
    out = []
    for c, _ in CHARGE:
        for d, _ in DEPTH:
            for u, _ in USE:
                p = float(model.predict(np.array([[c, u, d, 30.] + [np.nan] * len(EARLY)]))[0])
                far = min(((c - a) / .5) ** 2 + ((u - b) / .5) ** 2 + ((d - e) / .15) ** 2 for a, b, e in tested) ** .5
                out.append(dict(c=c, d=d, u=u, life=round(np.exp(p)), low=round(np.exp(p - w)), high=round(np.exp(p + w)), near=bool(far <= 1)))
    return out


def batteries():
    _, test = split(real()); by = {c["name"]: c for c in test}
    out = []
    for e in json.loads(Path("results/test.json").read_text())[str(N)]["each"]:
        c = by[e["name"]]
        out.append(e | dict(charge_c=float(c["charge_c"]), discharge_c=float(c["discharge_c"]), depth=round(c["depth"], 2), checks=int((c["efc"] <= N).sum()),
                            efc=[round(float(v)) for v in c["efc"]], kept=[round(float(v), 4) for v in c["curves"][:, 0]]))
    return out


def temperature():
    """Simulated batteries only: the middle life in four bands of temperature, over the same spread of charging and use."""
    s = [c for c in simulated() if c["life"] == c["life"]]
    out = []
    for lo, hi in ((10, 19), (19, 28), (28, 36), (36, 45.1)):
        v = [c["life"] for c in s if lo <= c["temp_c"] < hi]
        if v:
            out.append(dict(low=lo, high=round(hi), n=len(v), life=round(float(np.median(v)))))
    return out


if __name__ == "__main__":
    t, d, x = (json.loads(Path(f"results/{f}.json").read_text()) for f in ("test", "dev", "context"))
    pick = lambda r: {k: dict(mape=v["mape"], median=v["median"]) for k, v in r["methods"].items()}
    data = dict(charge=CHARGE, depth=DEPTH, use=USE, habits=habits(), batteries=batteries(), temperature=temperature(), n=N,
                windows={n: dict(batteries=v["batteries"], range=v["range"], methods=pick(v)) for n, v in t.items()}, gain_90=t[str(N)]["gain_over_line_90"], leakage=d["leakage"],
                practice={k: d["windows"][str(N)]["methods"][k]["mape"] for k in ("real only", "real + simulator's guess")}, same=x["same"], twins=x["twins"])
    Path("app/data.json").write_text(json.dumps(data, separators=(",", ":")))
    print(len(data["habits"]), "ways,", len(data["batteries"]), "test batteries,", Path("app/data.json").stat().st_size // 1024, "KB", data["temperature"])
