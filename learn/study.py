"""Everything that is reported, in two steps.

python learn/study.py dev     development batteries only: choose, leakage demonstration, learning curves, range width.  Writes results/dev.json
python learn/study.py test    the one scoring of the test batteries, with the settings frozen in results/settings.json. Writes results/test.json
Seeds are fixed; `python learn/repeat.py` runs it again and compares.
"""
import json, sys; sys.path.insert(0, ".")
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from learn.data import real, simulated, split, families
from learn.features import table, straight_line, features, alive, seen
from learn.models import Trees, Line, Both, WithSim, Pooled
from learn.score import errors, folds, out_of_fold

OUT = Path("results"); OUT.mkdir(exist_ok=True)
WINDOWS = [0, 25, 50, 100, 150, 200]
N = 100                   # the headline: after the first 100 full charges
REPEATS = 5
FEW = [3, 5, 10, 20]      # how many real ways of use a small project might have tested
RANGE = 0.8               # the range should hold the true life 8 times out of 10


def sim_tables(n):
    X, y, _ = table(simulated(), n)
    return X, y, Trees(rounds=400, min_data_in_leaf=10).fit(X, y)


def methods(n):
    Xs, ys, sim = sim_tables(n)
    return {"real only": Both, "real only, trees": Trees, "real + simulator's guess": lambda: WithSim(sim, "feature", Both),
            "simulator corrected by real": lambda: WithSim(sim, "start"), "one mixed set": lambda: Pooled(Xs, ys)}, sim


def baselines(cells, y, train, test, n):
    cap, mid = np.exp(y[train].max()), np.median(y[train])
    lin = [straight_line(c, n, cap) for c, t in zip(cells, test) if t]
    return np.full(test.sum(), mid), np.array([np.log(v) if v == v else mid for v in lin])


def mean_of(rows):
    return {k: round(float(np.mean([r[k] for r in rows])), 2) for k in rows[0]} | {"mape_low": round(min(r["mape"] for r in rows), 2), "mape_high": round(max(r["mape"] for r in rows), 2)}


def window(n):
    """Every method at one window, five different grouped splits."""
    dev, _ = split(real()); fam = families()
    X, y, cells = table(dev, n); g = [fam[c["way"]] for c in cells]
    make, sim = methods(n)
    make = {"way of use only": lambda: Trees(cols=[0, 1, 2]), "ridge": Line, **make}
    r = {k: [] for k in ["middle life", "straight line", "simulated only", *make]}
    for s in range(REPEATS):
        a, b = np.full(len(y), np.nan), np.full(len(y), np.nan)
        for t in folds(g, 5, s):
            a[t], b[t] = baselines(cells, y, ~t, t, n)
        r["middle life"].append(errors(y, a)); r["straight line"].append(errors(y, b)); r["simulated only"].append(errors(y, sim.predict(X)))
        for k, m in make.items():
            r[k].append(errors(y, out_of_fold(m, X, y, g, 5, s)))
    return n, len(y), {k: mean_of(v) for k, v in r.items()}


def few(k):
    """Only k real ways of use to learn from: is the simulator worth more then? 15 draws, scored on all other development ways."""
    dev, _ = split(real()); fam = families()
    X, y, cells = table(dev, N); g = np.array([fam[c["way"]] for c in cells])
    make, sim = methods(N); r = {m: [] for m in make}
    for s in range(15):
        train = np.isin(g, np.random.default_rng(100 * k + s).permutation(np.unique(g))[:k])
        for m, f in make.items():
            r[m].append(errors(y[~train], f().fit(X[train], y[train]).predict(X[~train]))["mape"])
    base = np.array(r["real only"])
    return k, {m: dict(mape=round(float(np.mean(v)), 2), better_in=int(np.sum(np.array(v) < base)), of=len(v)) for m, v in r.items()}


def leak(_=None):
    """The same model, scored the wrong way and the right way.

    Battery level: a random split puts sister batteries (used in exactly the same way) on both sides.
    Row level: each check-up becomes a row that asks 'how much life is left?'; a random split puts one battery on both sides.
    """
    dev, _ = split(real()); fam = families()
    X, y, cells = table(dev, N); g = np.array([fam[c["way"]] for c in cells])
    out = {}
    for name, groups in dict(random_batteries=np.arange(len(y)), new_ways=g).items():
        out[name] = mean_of([errors(y, out_of_fold(Both, X, y, groups, 5, s)) for s in range(REPEATS)])
    rx, ry, battery, way = [], [], [], []
    for i, c in enumerate(dev):
        for e in c["efc"][1:]:
            if e < c["life"] * .97:
                rx.append(np.r_[features(c, e), e]); ry.append(np.log(c["life"] - e)); battery.append(i); way.append(fam[c["way"]])
    rx, ry = np.array(rx), np.array(ry)
    for name, groups in dict(row_random=np.arange(len(ry)), row_new_battery=battery, row_new_way=way).items():
        out[name] = mean_of([errors(ry, out_of_fold(lambda: Trees(bags=1, num_leaves=31, learning_rate=.05), rx, ry, groups, 5, s)) for s in range(3)])
    return out


def width(residuals, share=RANGE):
    """Conformal half width on the log scale: the (n+1)*share-th smallest absolute miss on batteries the model had not seen."""
    a = np.sort(abs(residuals)); return float(a[min(len(a) - 1, int(np.ceil((len(a) + 1) * share)) - 1)])


def dev():
    with ProcessPoolExecutor(3) as pool:
        w = list(pool.map(window, WINDOWS)); f = list(pool.map(few, FEW)); l = pool.submit(leak).result()
    r = dict(windows={n: dict(batteries=b, methods=m) for n, b, m in w}, few=dict(f), leakage=l)
    (OUT / "dev.json").write_text(json.dumps(r, indent=1))
    for n, b, m in w:
        print("first", n, "charges,", b, "batteries"); [print(f"   {k:30s} mape {v['mape']:6.1f} ({v['mape_low']:.1f}-{v['mape_high']:.1f})  median {v['median']:5.1f}  mae {v['mae']:4.0f}") for k, v in m.items()]
    print(json.dumps(r["few"], indent=1)); print(json.dumps(l, indent=1))


if __name__ == "__main__":
    dict(dev=dev)[sys.argv[1]]()
