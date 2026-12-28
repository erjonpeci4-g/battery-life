"""Short looks at how one setting changes the fade. python tools_check/explore.py seconds key=value ..."""
import sys, time; sys.path.insert(0, ".")
from sim import cell as C
kw = dict(charge_c=1., discharge_c=.5, depth=.9, temp_c=30.); lim = float(sys.argv[1])
kw.update({a.split("=")[0]: float(a.split("=")[1]) for a in sys.argv[2:]}); t0 = time.time(); seen = []
real = C.losses
def spy(sol): seen.append(real(sol)); return seen[-1]
C.losses = spy; hist = [(0, 1.)]
def log(e, q):
    hist.append((round(e), round(q, 3)))
    if time.time() - t0 > lim: raise SystemExit
try: C.run(kw, log=log)
except SystemExit: pass
except Exception as x: print(repr(x)[:200])
print(" ".join(sys.argv[2:]), "|", hist[::max(1, len(hist) // 6)], hist[-1], "| sei cracks plating lam_n lam_p", [round(x, 3) for x in seen[-1]], f"{time.time()-t0:.0f}s", flush=True)
