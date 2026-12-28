"""Development only: would other early signs help? python tools_check/more_signs.py"""
import sys; sys.path.insert(0, ".")
import numpy as np
from learn.data import real, split, families, V
from learn import features as F
from learn.models import Trees, Line, Both
from learn.score import errors, out_of_fold
dev, _ = split(real()); fam = families(); n = 100
X, y, cells = F.table(dev, n); g = [fam[c["way"]] for c in cells]
def dqdv(c):
    e, k = F.seen(c, n); d = -np.gradient(k, V, axis=1)
    return np.r_[[d[-1][a:b].max() - d[0][a:b].max() for a, b in ((40, 65), (65, 85), (85, 110))], V[np.argmax(d[-1][40:110]) + 40] - V[np.argmax(d[0][40:110]) + 40]]
sets = {"as is": X, "+ size": np.c_[X, [c["q0"] for c in cells]], "+ curve bumps": np.c_[X, [dqdv(c) for c in cells]],
        "+ products": np.c_[X, X[:, 0] * X[:, 2], X[:, 0] / X[:, 1]], "+ logs": np.c_[X, np.log(X[:, [0, 1, 2]]), np.log(np.maximum(X[:, 5], .05)), np.log(np.maximum(X[:, 6], .05))]}
for k, A in [(k, a) for k, a in sets.items() if len(sys.argv) < 2 or sys.argv[1] in k]:
    print(k, {m.__name__: round(float(np.mean([errors(y, out_of_fold(m, A, y, g, 5, s))["mape"] for s in range(3)])), 1) for m in (Trees, Line, Both)}, flush=True)
