import sys,time,warnings;sys.path.insert(0,'.');warnings.filterwarnings("ignore")
import cProfile,pstats
from sim import cell as C
t0=time.time()
def log(e,q):
    print(round(time.time()-t0,1),round(e),round(q,3),flush=True)
    if time.time()-t0>40: raise SystemExit
pr=cProfile.Profile();pr.enable()
try: C.run(dict(charge_c=2.,discharge_c=.5,depth=.919,temp_c=30.,sei=30,plating=10,lam_n=40,lam_p=40),log=log)
except SystemExit: pass
pr.disable();pstats.Stats(pr).sort_stats('cumtime').print_stats(45)
