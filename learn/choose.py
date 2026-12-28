"""Development only: which model, and what does each extra charge bring? The test batteries are not touched here."""
import sys; sys.path.insert(0, ".")
import numpy as np
from learn.data import real, split, families
from learn.features import table, straight_line
from learn.models import Trees, Line, Both
from learn.score import errors, folds, out_of_fold

dev, _ = split(real()); fam = families()
for n in [100] if len(sys.argv) < 2 else map(int, sys.argv[1:]):
    X, y, cells = table(dev, n); g = [fam[c["way"]] for c in cells]
    r = {}
    for s in range(3):
        base = np.full(len(y), np.nan); line = base.copy()
        for t in folds(g, 5, s):
            base[t] = np.median(y[~t]); cap = np.exp(y[~t].max())
            line[t] = [np.log(v) if (v := straight_line(c, n, cap)) == v else np.median(y[~t]) for c, tt in zip(cells, t) if tt]
        r.setdefault("middle", []).append(errors(y, base)); r.setdefault("straight line", []).append(errors(y, line))
        for name, make in dict(use_only=lambda: Trees(cols=[0, 1, 2]), use_ridge=lambda: Line([0, 1, 2]), trees=Trees, ridge=Line, both=Both).items():
            r.setdefault(name, []).append(errors(y, out_of_fold(make, X, y, g, 5, s)))
    print("first", n, "charges,", len(y), "batteries,", len(set(g)), "families")
    for k, v in r.items():
        print(f"  {k:14s} mape {np.mean([e['mape'] for e in v]):5.1f}  median {np.mean([e['median'] for e in v]):5.1f}  mae {np.mean([e['mae'] for e in v]):5.0f}  rmse {np.mean([e['rmse'] for e in v]):5.0f}")
