# Skills shown, where they are, and what each one changed

| Skill | Where | Measured effect |
|---|---|---|
| Checking a simulator before trusting it (PyBaMM) | `tools_check/check_pybamm.py` | Film growth equals the textbook formula to 1 part in 10 million; the published ageing example gives the published picture |
| Battery ageing simulation (PyBaMM) | `sim/cell.py`, `sim/run.py` | 384 virtual batteries, none failed, saved one by one and resumable |
| Finding out why a simulation is wrong | `sim/why_heat.py` | Warm virtual batteries lived longer, against published tests. Switching one kind of damage off found the cause, and the chart was taken off the page |
| Making a simulation faster without breaking it | `sim/check_fast.py` | Five times fewer simulated cycles, life within 0.3% of the full run |
| Cleaning raw lab data | `real/download.py`, `real/prepare.py` | 10.3 GB of logs to a 2.6 MB table, 251 of 251 batteries, lost weeks handled |
| Features from early data only | `learn/features.py`, `tests/test_core.py` | A test rewrites everything after the window; the inputs do not move |
| LightGBM and ridge regression | `learn/models.py` | Average miss 46% (straight line) to 32% on unseen ways of use, middle miss 39% to 17% |
| Validation by group, near-twins merged | `learn/data.py` (`families`, `split`), `learn/score.py` | 14 families kept apart, scored once with settings committed beforehand |
| Showing what leakage does | `learn/study.py` (`leak`) | Same model: 16% in the wrong exam, 30% in the fair one |
| Prediction ranges, measured (conformal) | `learn/study.py` (`width`) | Promised 80%, held 70% after 100 charges and 81% from habits alone |
| Simulation to real | `WithSim`, `Pooled` in `learn/models.py`, `learn/compare.py` | Did not dependably help |
| Reproducible runs | `rebuild.py`, `Dockerfile`, `requirements.txt`, `learn/repeat.py` | A second run gave identical forecasts |

## Tried and dropped, or no help
- **Virtual batteries in the final model.** Three ways tried, none better on development batteries.
- **More early signs** (size, bumps in the voltage curve, products): no clear gain.
- **Film blocking the pores** in the simulation: ended cells suddenly at one film thickness.
- **Docker for the app**: not needed, the app is plain Python. Docker only rebuilds the result.
