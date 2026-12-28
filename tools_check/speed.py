"""How long does each PyBaMM model take for a few ageing cycles? python tools_check/speed.py SPM 10"""
import os, sys, time
os.environ.update(PYBAMM_DISABLE_TELEMETRY="true", OMP_NUM_THREADS="1")
import pybamm
name, n = sys.argv[1], int(sys.argv[2])
opts = {"SEI": "solvent-diffusion limited", "SEI porosity change": "true", "lithium plating": "partially reversible",
        "lithium plating porosity change": "true", "particle mechanics": ("swelling and cracking", "swelling only"),
        "SEI on cracks": "true", "loss of active material": "stress-driven"}
exp = pybamm.Experiment([("Discharge at 1C until 2.5 V", "Charge at 0.3C until 4.2 V", "Hold at 4.2 V until C/100")] * n)
sim = pybamm.Simulation(getattr(pybamm.lithium_ion, name)(opts), parameter_values=pybamm.ParameterValues("OKane2022"),
                        experiment=exp, solver=pybamm.IDAKLUSolver())
t = time.time()
sol = sim.solve(calc_esoh=False, save_at_cycles=[1])
v = sol.summary_variables
print(name, n, f"{time.time() - t:.1f} s", "LLI", v["Loss of lithium inventory [%]"][-1], "LAM", v["Loss of active material in negative electrode [%]"][-1])
if name == "SPM":
    print(v.all_variables)
