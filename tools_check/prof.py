import os, sys, time
os.environ.update(PYBAMM_DISABLE_TELEMETRY="true", OMP_NUM_THREADS="1")
import pybamm, numpy as np
mode=sys.argv[1]
opts = {"SEI": "solvent-diffusion limited", "SEI porosity change": "true", "lithium plating": "partially reversible",
        "lithium plating porosity change": "true", "particle mechanics": ("swelling and cracking", "swelling only"),
        "SEI on cracks": "true", "loss of active material": "stress-driven"}
if mode=="nocrack": opts={**opts,"particle mechanics":"swelling only","SEI on cracks":"false"}
if mode=="loose": sol=pybamm.IDAKLUSolver(rtol=1e-3,atol=1e-5)
else: sol=pybamm.IDAKLUSolver()
p=pybamm.ParameterValues("OKane2022"); p["Lower voltage cut-off [V]"]=2.8
def block(n): return pybamm.Experiment([("Charge at 1.5C until 4.2 V","Hold at 4.2 V until C/20","Discharge at 0.5C for 1.4 hours or until 3.0 V")]*n)
t0=time.time()
sim=pybamm.Simulation(pybamm.lithium_ion.SPM(opts),parameter_values=p,experiment=block(25),solver=sol)
s=None
for k in range(3):
    t=time.time(); s=sim.solve(initial_soc=0.3 if s is None else None,starting_solution=s,calc_esoh=False,save_at_cycles=[1]); 
    s=s.last_state
    print(mode,k,round(time.time()-t,2),float(s["Discharge capacity [A.h]"].entries[-1]),s["Loss of lithium inventory [%]"].entries[-1] if True else '',flush=True)
print('total',time.time()-t0)
for w in ("Negative electrode dead lithium concentration [mol.m-3]",): pass
print({k:p[k] for k in p.keys() if any(w in k.lower() for w in('sei','plating','lam','loss of active','crack')) and not callable(p[k])})
