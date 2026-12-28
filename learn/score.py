"""Splits and scores."""
import numpy as np


def errors(y, p):
    a, b = np.exp(np.asarray(y)), np.exp(np.asarray(p))
    e = abs(b - a) / a
    return dict(mape=float(e.mean() * 100), median=float(np.median(e) * 100), mae=float(abs(a - b).mean()), rmse=float(np.sqrt(((a - b) ** 2).mean())), n=len(a))


def folds(groups, k, seed):
    """k test masks; everything that shares a group stays on the same side."""
    groups = np.asarray(groups)
    names = np.random.default_rng(seed).permutation(np.unique(groups))
    return [np.isin(groups, part) for part in np.array_split(names, k)]


def out_of_fold(make, X, y, groups, k=5, seed=0):
    p = np.full(len(y), np.nan)
    for test in folds(groups, k, seed):
        p[test] = make().fit(X[~test], y[~test]).predict(X[test])
    return p
