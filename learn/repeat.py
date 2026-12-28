"""Does a second run give the same answer? Trains the headline model again and compares every forecast with results/test.json.

python learn/repeat.py      (tolerance: 0.1% on each battery)
"""
import json, sys; sys.path.insert(0, ".")
from learn.study import score_window, N, OUT

if __name__ == "__main__":
    old, new = json.loads((OUT / "test.json").read_text())[str(N)], score_window(N)[1]
    worst = max(abs(a["said"] - b["said"]) / a["said"] for a, b in zip(old["each"], new["each"]))
    print(f"{len(new['each'])} forecasts, largest difference {worst:.3%}; error {old['methods']['final model']['mape']} then {new['methods']['final model']['mape']}")
    sys.exit(worst > .001)
