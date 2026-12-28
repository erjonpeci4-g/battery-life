"""What the model may know about a battery after its first N full charges. Nothing after N is ever read."""
import numpy as np
from learn.data import V, END

AT = [3.5, 3.6, 3.7, 3.8, 3.9, 4.0]
IDX = [int(np.argmin(abs(V - v))) for v in AT]
USE = ["charge_c", "discharge_c", "depth", "temp_c"]
EARLY = ["kept", "fade_per_100", "last_step_per_100", "dq_mean", "dq_low", "dq_logvar"] + [f"dq_{v}" for v in AT]


def seen(cell, n):
    """The check-ups that were finished by the time n full charges had been used."""
    k = int(np.sum(cell["efc"] <= n))
    return cell["efc"][:k], cell["curves"][:k]


def alive(cell, n):
    """A prediction only makes sense for a battery that is still working: its life must be longer than n."""
    return cell["life"] == cell["life"] and cell["life"] > n


def features(cell, n):
    """n = 0 gives the way of use alone; the early signs are then missing (NaN), which LightGBM can handle."""
    use = [cell[k] for k in USE]
    efc, curves = seen(cell, n)
    if len(efc) < 2:
        return np.array(use + [np.nan] * len(EARLY), float)
    per = 100 / efc[-1]                       # check-ups fall at different moments: count everything per 100 full charges
    dq = (curves[-1] - curves[0]).astype(float) * per
    q = curves[:, 0].astype(float)
    step = (q[-2] - q[-1]) / (efc[-1] - efc[-2]) * 100
    return np.array(use + [q[-1], (1 - q[-1]) * per, step, dq.mean(), dq.min(), np.log10(dq.var() + 1e-8)] + [dq[i] for i in IDX], float)


def table(cells, n):
    cells = [c for c in cells if alive(c, n)]
    return np.array([features(c, n) for c in cells]), np.log([c["life"] for c in cells]), cells


def straight_line(cell, n, cap):
    """The simple baseline: draw a line through the check-ups so far and read off where it reaches 80%."""
    efc, curves = seen(cell, n)
    if len(efc) < 2:
        return np.nan
    slope = np.polyfit(efc, curves[:, 0].astype(float), 1)[0]
    if slope >= 0:
        return cap
    return float(np.clip((1 - END) / -slope, n, cap))
