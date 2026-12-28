"""One virtual battery in PyBaMM: charge it, use it, check it up, until a fifth of its capacity is gone.

Physics: single particle model with the O'Kane 2022 ageing set (LG M50, NMC811 against graphite-silicon):
a film that grows on the anode (SEI), lithium plating, cracking particles and loss of active material, all at once.
Temperature is held constant. Life is counted in full charges: 1 = one battery's worth of charge taken out.
"""
import os
os.environ.setdefault("PYBAMM_DISABLE_TELEMETRY", "true")
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(v, "1")
import numpy as np
import pybamm

NOMINAL = 5.0                              # A.h, the size of the simulated cell
V_GRID = np.linspace(3.0, 4.18, 119)       # every 0.01 V, as in learn/data.py
CHECK_EVERY = 25                           # full charges between check-ups
FAST = 5                                   # ageing runs 5 times faster, so 1 simulated cycle stands for 5 (checked in sim/check_fast.py)
END = 0.8                                  # life ends at 80% of the first measured capacity
OPTIONS = {"SEI": "solvent-diffusion limited", "SEI porosity change": "false",
           "lithium plating": "partially reversible", "lithium plating porosity change": "false",
           "particle mechanics": ("swelling and cracking", "swelling only"), "SEI on cracks": "true",
           "loss of active material": "stress-driven"}
# What differs from cell to cell. Each is a factor on the published value.
FACTORS = {"sei": "SEI solvent diffusivity [m2.s-1]",
           "plating": "Lithium plating kinetic rate constant [m.s-1]",
           "lam_n": "Negative electrode LAM constant proportional term [s-1]",
           "lam_p": "Positive electrode LAM constant proportional term [s-1]",
           "thick_n": "Negative electrode thickness [m]",
           "thick_p": "Positive electrode thickness [m]"}


def faster(p, fast):
    """Multiplies the speed of every slow ageing step and leaves charging and discharging alone.

    Film: thickness squared grows with diffusivity times time, so 5 x diffusivity is 5 x time. The other steps are rates.
    """
    for k in ("SEI solvent diffusivity [m2.s-1]", "Dead lithium decay constant [s-1]", "Negative electrode LAM constant proportional term [s-1]",
              "Positive electrode LAM constant proportional term [s-1]"):
        p[k] = p[k] * fast
    crack = p["Negative electrode cracking rate"]
    p["Negative electrode cracking rate"] = lambda T: crack(T) * fast
    return p


def parameters(cell, fast=FAST):
    p = pybamm.ParameterValues("OKane2022")
    p["Lower voltage cut-off [V]"] = 2.8
    p["Ambient temperature [K]"] = p["Initial temperature [K]"] = 273.15 + cell["temp_c"]
    for k, name in FACTORS.items():
        p[name] = p[name] * cell.get(k, 1.0)
    return faster(p, fast)


def simulator(p, steps):
    model = pybamm.lithium_ion.SPM(OPTIONS)
    solver = pybamm.IDAKLUSolver(rtol=1e-4, atol=1e-6)
    return pybamm.Simulation(model, parameter_values=p, experiment=pybamm.Experiment(steps), solver=solver)


CHECKUP = [("Charge at 0.5C until 4.2 V", "Hold at 4.2 V until C/20", "Discharge at 0.2C until 3.0 V")]


def ageing(cell, n):
    c, d, depth = cell["charge_c"], cell["discharge_c"], cell["depth"]
    return [(f"Charge at {c}C until 4.2 V", "Hold at 4.2 V until C/20",
             f"Discharge at {d}C for {depth / d:.5f} hours or until 3.0 V")] * n


def curve(sol):
    """Charge taken out at each voltage of the grid during the check-up discharge, as a share of nominal."""
    step = sol.cycles[-1].steps[-1]
    v, q = step["Voltage [V]"].entries, step["Discharge capacity [A.h]"].entries
    order = np.argsort(v)
    return np.interp(V_GRID, v[order], (q - q[0])[order]) / NOMINAL


def run(cell, max_efc=3000, log=None, fast=FAST):
    p = parameters(cell, fast)
    per_block = max(1, round(CHECK_EVERY / cell["depth"] / fast))
    check, age = simulator(parameters(cell, 1), CHECKUP), simulator(p, ageing(cell, per_block))     # check-ups age at normal speed
    sol = check.solve(initial_soc=0.5, calc_esoh=False)
    curves, efc, cycles = [curve(sol)], [0.0], [0]
    side = [losses(sol)]
    while curves[-1][0] > (END - 0.02) * curves[0][0] and efc[-1] < max_efc:
        state = sol.last_state
        before = state["Throughput capacity [A.h]"].entries[-1]
        sol = age.solve(starting_solution=state, calc_esoh=False, save_at_cycles=[1])
        state = sol.last_state
        used = (state["Throughput capacity [A.h]"].entries[-1] - before) / 2 / NOMINAL * fast
        sol = check.solve(starting_solution=state, calc_esoh=False)
        curves.append(curve(sol)); efc.append(efc[-1] + used); cycles.append(cycles[-1] + per_block * fast)
        side.append(losses(sol))
        if log:
            log(efc[-1], curves[-1][0] / curves[0][0])
        if len(curves) > 3 and used < 1:            # the cell can no longer be charged
            break
    return dict(efc=np.array(efc), cycles=np.array(cycles), curves=np.array(curves, dtype=np.float32), losses=np.array(side))


LOSSES = ["Loss of capacity to negative SEI [A.h]", "Loss of capacity to negative SEI on cracks [A.h]",
          "Loss of capacity to negative lithium plating [A.h]", "Loss of active material in negative electrode [%]",
          "Loss of active material in positive electrode [%]"]


def losses(sol):
    return [float(sol[n].entries[-1]) for n in LOSSES]
