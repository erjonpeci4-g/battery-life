"""Checks on the parts the numbers rest on. python -m pytest -q"""
import json, sys
from pathlib import Path
import numpy as np
import pytest
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from learn.data import life, real, split, families, V
from learn.features import features, straight_line, seen, alive
from learn.score import folds, errors
from learn.study import width


@pytest.fixture(scope="module")
def cells():
    return real()


def fake(drop=.001, n=20):
    efc = np.arange(n) * 25.
    top = np.linspace(1, 0, len(V))[None]
    return dict(charge_c=1, discharge_c=1, depth=.8, temp_c=30, efc=efc, curves=top * (1 - drop * efc)[:, None], life=.2 / drop)


def test_life_is_where_the_line_crosses():
    assert life(np.array([0, 100, 200.]), np.array([1, .9, .7])) == pytest.approx(150)
    assert np.isnan(life(np.array([0, 100.]), np.array([1, .9])))


def test_straight_line_is_right_on_a_straight_fade():
    assert straight_line(fake(), 100, 5000) == pytest.approx(200)


def test_nothing_after_the_window_is_used(cells):
    """Change everything after the window: the inputs of the model and the baseline must not move."""
    for c in cells[::10]:
        for n in (25, 50, 100, 200):
            k = len(seen(c, n)[0])
            d = {**c, "curves": c["curves"].copy(), "efc": c["efc"].copy(), "life": 1., "cycles": None}
            d["curves"][k:] = 9; d["efc"][k:] += 1000
            assert np.array_equal(features(c, n), features(d, n), equal_nan=True)
            assert np.array_equal(straight_line(c, n, 3000), straight_line(d, n, 3000), equal_nan=True)


def test_no_way_of_use_is_on_both_sides(cells):
    dev, test = split(cells); fam = families()
    assert len(dev) + len(test) == len(cells) == 251
    assert not {fam[c["way"]] for c in dev} & {fam[c["way"]] for c in test}
    assert fam[24] == fam[35] == fam[38] and fam[9] == fam[36]


def test_folds_keep_groups_together():
    g = np.repeat(np.arange(13), 4); parts = folds(g, 5, 1)
    assert np.sum(parts, axis=0).tolist() == [1] * len(g)
    for t in parts:
        assert not set(g[t]) & set(g[~t])


def test_every_real_life_was_reached(cells):
    assert all(np.isfinite(c["life"]) for c in cells)
    assert all(np.all(np.diff(c["efc"]) >= 0) for c in cells)


def test_errors_in_percent():
    assert errors(np.log([100, 200]), np.log([110, 180]))["mape"] == pytest.approx(10)


def test_range_covers_what_it_promises():
    rng = np.random.default_rng(0); hit = []
    for _ in range(400):
        w = width(rng.normal(size=80)); hit.append(np.mean(abs(rng.normal(size=200)) <= w))
    assert .79 < np.mean(hit) < .84


def test_pybamm_agreed_with_known_answers():
    for n in ("film", "notebook"):
        assert json.loads((Path(__file__).parent.parent / f"tools_check/result_{n}.json").read_text())["agrees"]
