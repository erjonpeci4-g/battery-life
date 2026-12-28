"""Did simulation change the answer on the test batteries? Looked at AFTER the one scoring; nothing was chosen from it.

Paired difference in average error (final model minus the other method), with a 90% interval over ways of use. Above 0: the other is better.
"""
import json, sys; sys.path.insert(0, ".")
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from learn.data import real, split
from learn.features import table
from learn.study import methods, fit_final, spread, WINDOWS, OUT


def one(n):
    dev, test = split(real()); X, y, _ = table(dev, n); Xt, yt, ct = table(test, n); make, _ = methods(n)
    miss = lambda p: abs(np.exp(p) - np.exp(yt)) / np.exp(yt) * 100
    e = {k: miss(m().fit(X, y).predict(Xt)) for k, m in make.items()}
    return n, {k: dict(gain=round(float((e["real only"] - v).mean()), 1), gain_90=spread(ct, e["real only"] - v)) for k, v in e.items() if k != "real only"}


if __name__ == "__main__":
    with ProcessPoolExecutor(3) as pool:
        r = dict(pool.map(one, WINDOWS))
    (OUT / "simulation.json").write_text(json.dumps(r, indent=1))
    for n, v in r.items(): print(n, v)
