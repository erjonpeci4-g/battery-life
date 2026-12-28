"""Is PyBaMM set up right? Two checks against known answers, before anything is built on it.

1. Textbook: a film that grows by diffusion follows L(t)^2 = L0^2 + 2*D*c*V*t (parabolic growth). Rest a full cell and compare.
2. Published: O'Kane et al. 2022, as shown in PyBaMM's own "coupled degradation" notebook (DFN, 10 cycles): lost lithium is far
   larger than lost active material, and most permanent loss is film growth on cracks. And the LG M50 cell holds about 5 A.h.

python tools_check/check_pybamm.py film | notebook       (each writes its result to tools_check/results.json)
"""
import json, os, sys
from pathlib import Path
os.environ.update(PYBAMM_DISABLE_TELEMETRY="true", OMP_NUM_THREADS="1")
import numpy as np
import pybamm

OUT = Path(__file__).with_name(f"result_{sys.argv[1]}.json")


def film():
    p = pybamm.ParameterValues("OKane2022")
    p["SEI growth activation energy [J.mol-1]"] = 0
    sim = pybamm.Simulation(pybamm.lithium_ion.SPM({"SEI": "solvent-diffusion limited"}), parameter_values=p, solver=pybamm.IDAKLUSolver(rtol=1e-8, atol=1e-10),
                            experiment=pybamm.Experiment(["Rest for 1000 hours"], period="100 hours"))
    s = sim.solve(initial_soc=1.0, calc_esoh=False)
    t, L = s["Time [s]"].entries, s["X-averaged negative total SEI thickness [m]"].entries if "X-averaged negative total SEI thickness [m]" in s.all_models[0].variables else s["X-averaged negative SEI thickness [m]"].entries
    D, c, V = (p[k] for k in ("SEI solvent diffusivity [m2.s-1]", "Bulk solvent concentration [mol.m-3]", "SEI partial molar volume [m3.mol-1]"))
    slope = np.polyfit(t, L**2, 1)[0]
    want = 2 * D * c * V
    return dict(measured_slope=slope, textbook_slope=want, relative_error=abs(slope / want - 1), nm=[float(L[0] * 1e9), float(L[-1] * 1e9)], agrees=bool(abs(slope / want - 1) < 1e-3))


def notebook():
    model = pybamm.lithium_ion.DFN({"SEI": "solvent-diffusion limited", "SEI porosity change": "true", "lithium plating": "partially reversible",
                                    "lithium plating porosity change": "true", "particle mechanics": ("swelling and cracking", "swelling only"),
                                    "SEI on cracks": "true", "loss of active material": "stress-driven"})
    exp = pybamm.Experiment(["Hold at 4.2 V until C/100", "Rest for 4 hours", "Discharge at 0.1C until 2.5 V", "Charge at 0.3C until 4.2 V", "Hold at 4.2 V until C/100"]
                            + [("Discharge at 1C until 2.5 V", "Charge at 0.3C until 4.2 V", "Hold at 4.2 V until C/100")] * 10 + ["Discharge at 0.1C until 2.5 V"])
    sim = pybamm.Simulation(model, parameter_values=pybamm.ParameterValues("OKane2022"), experiment=exp, solver=pybamm.IDAKLUSolver())
    s = sim.solve()
    last = lambda n: float(s[n].entries[-1])
    q = s.cycles[2].steps[0]["Discharge capacity [A.h]"].entries
    r = dict(first_capacity_Ah=float(q[-1] - q[0]), film=last("Loss of capacity to negative SEI [A.h]"), film_on_cracks=last("Loss of capacity to negative SEI on cracks [A.h]"),
             plating=last("Loss of capacity to negative lithium plating [A.h]"), LLI_pct=last("Loss of lithium inventory [%]"),
             LAM_neg_pct=last("Loss of active material in negative electrode [%]"), LAM_pos_pct=last("Loss of active material in positive electrode [%]"))
    r["agrees"] = bool(r["film_on_cracks"] > r["film"] and r["LLI_pct"] > 5 * max(r["LAM_neg_pct"], r["LAM_pos_pct"]) and 4.7 < r["first_capacity_Ah"] < 5.2)
    return r


r = dict(film=film, notebook=notebook)[sys.argv[1]]()
OUT.write_text(json.dumps(r, indent=1)); print(json.dumps(r, indent=1))
