"""The models. All of them predict the logarithm of the life, so errors count in percent."""
import lightgbm as lgb
import numpy as np
from sklearn.impute import SimpleImputer
from sklearn.linear_model import RidgeCV
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

PARAMS = dict(objective="regression", learning_rate=.03, num_leaves=7, min_data_in_leaf=6, feature_fraction=.6, bagging_fraction=.8,
              bagging_freq=1, lambda_l2=1., verbose=-1, num_threads=1, deterministic=True, force_row_wise=True)
ROUNDS, BAGS = 300, 3
N_USE = 4            # the first four columns say how the battery is used


class Trees:
    """LightGBM, averaged over a few seeds because the real set is small."""
    def __init__(self, cols=None, rounds=ROUNDS, bags=BAGS, **over):
        self.cols, self.rounds, self.bags, self.over = cols, rounds, bags, over

    def pick(self, X):
        return X if self.cols is None else X[:, self.cols]

    def fit(self, X, y, w=None, start=None):
        self.base = None if start is None else True
        self.mean = 0. if start is not None else float(np.average(y, weights=w))
        t = y - (self.mean if start is None else start)
        self.models = [lgb.train({**PARAMS, **self.over, "seed": s}, lgb.Dataset(self.pick(X), t, weight=w), self.rounds) for s in range(self.bags)]
        return self

    def predict(self, X, start=None):
        p = np.mean([m.predict(self.pick(X)) for m in self.models], axis=0)
        return p + (self.mean if start is None else start)


class Line:
    """Ridge regression on the same columns, plus the logarithm of the way of use and of the early fade:
    wear usually follows power laws. (Development error 21.6% without them, 20.4% with; trees do not care.)"""
    @staticmethod
    def logs(X):
        early = [np.log(np.maximum(X[:, j], .05)) for j in (5, 6)] if X.shape[1] > 6 else []
        return np.c_[X, np.log(X[:, :3]), *early]

    def __init__(self, cols=None):
        self.cols = cols

    def fit(self, X, y, w=None):
        X = self.logs(X if self.cols is None else X[:, self.cols])
        X = X[:, self.keep(X)]
        self.m = make_pipeline(SimpleImputer(), StandardScaler(), RidgeCV(np.logspace(-2, 3, 16)))
        self.m.fit(X, y)
        self.lo, self.hi = y.min() - .3, y.max() + .3
        return self

    def keep(self, X):
        self.k = np.array([np.isfinite(X[:, j]).any() and np.nanstd(X[:, j]) > 1e-9 for j in range(X.shape[1])])
        return self.k

    def predict(self, X):
        X = self.logs(X if self.cols is None else X[:, self.cols])
        return np.clip(self.m.predict(X[:, self.k]), self.lo, self.hi)


class Both:
    """Half trees, half ridge."""
    def fit(self, X, y, w=None):
        self.a, self.b = Trees().fit(X, y), Line().fit(X, y)
        return self

    def predict(self, X):
        return (self.a.predict(X) + self.b.predict(X)) / 2


class WithSim:
    """Real batteries plus knowledge from the simulated ones. sim is a model trained on virtual batteries only.

    how="feature":  the simulator's own guess becomes one more column
    how="start":    trees learn only what the simulator gets wrong
    """
    def __init__(self, sim, how, inner=Trees):
        self.sim, self.how, self.inner = sim, how, inner

    def add(self, X):
        return np.c_[X, self.sim.predict(X)]

    def fit(self, X, y):
        if self.how == "feature":
            self.m = self.inner().fit(self.add(X), y)
        else:
            s = self.sim.predict(X)
            self.shift = float(np.mean(y - s))
            self.m = Trees().fit(X, y, start=s + self.shift)
        return self

    def predict(self, X):
        if self.how == "feature":
            return self.m.predict(self.add(X))
        return self.m.predict(X, start=self.sim.predict(X) + self.shift)


class Pooled:
    """Real and simulated batteries in one training set; the simulated ones weigh less and carry a flag."""
    def __init__(self, Xs, ys, share=.3):
        self.Xs, self.ys, self.share = Xs, ys, share

    def fit(self, X, y):
        shift = 0.
        Xa = np.r_[np.c_[X, np.ones(len(X))], np.c_[self.Xs, np.zeros(len(self.Xs))]]
        w = np.r_[np.ones(len(X)), np.full(len(self.Xs), self.share * len(X) / len(self.Xs))]
        self.m = Trees().fit(Xa, np.r_[y, self.ys + shift], w=w)
        return self

    def predict(self, X):
        return self.m.predict(np.c_[X, np.ones(len(X))])
