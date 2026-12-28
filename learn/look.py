"""Three facts that put the scores in context. Looked at after the one scoring; nothing was chosen from them. Writes results/context.json

same:  the same batteries at every window (those still alive after 200 full charges), so early deaths dropping out cannot look like progress
twins: guess each test battery from its sisters, used in exactly the same way (middle of their lives): how good could any forecast from habits be?
habit: life for one habit change, real against simulated, from a ridge line on the way of use only (log scale, 30 °C)
"""
import json, sys; sys.path.insert(0, ".")
import numpy as np
from learn.data import real, simulated, split
from learn.study import OUT

pct = lambda v: round(float(v) * 100, 1)
t = json.loads((OUT / "test.json").read_text()); last = {e["name"] for e in t["200"]["each"]}
same = {n: dict(batteries=len(last), final=pct(np.mean(m)), final_median=pct(np.median(m)), line=pct(np.mean(l))) for n, v in t.items()
        for m, l in [zip(*[(abs(e["said"] - e["life"]) / e["life"], abs(e["line"] - e["life"]) / e["life"]) for e in v["each"] if e["name"] in last])]}
dev, test = split(real()); miss = []
for c in test:
    s = [np.log(o["life"]) for o in test if o["way"] == c["way"] and o is not c]
    miss.append(abs(np.exp(np.mean(s)) - c["life"]) / c["life"])
twins = dict(mape=pct(np.mean(miss)), median=pct(np.median(miss)), batteries=len(test))


def slopes(cells):
    X = np.log([[c["charge_c"], c["discharge_c"], c["depth"]] for c in cells]); y = np.log([c["life"] for c in cells])
    w = np.linalg.lstsq(np.c_[X, np.ones(len(X))], y, rcond=None)[0][:3]
    return {k: round(float(2 ** v), 2) for k, v in zip(("charging twice as fast", "using twice as fast", "using twice as much each time"), w)}


habit = dict(real=slopes(dev), simulated=slopes([c for c in simulated() if c["temp_c"] == 30]))
(OUT / "context.json").write_text(json.dumps(dict(same=same, twins=twins, habit=habit), indent=1))
for k, v in dict(same=same, twins=twins, habit=habit).items(): print(k, v)
way = {}
for e in t["100"]["each"]: way.setdefault(e["way"], []).append(abs(e["said"] - e["life"]) / e["life"])
print("without way 53:", pct(np.mean([x for w, v in way.items() if w != 53 for x in v])))
