# Battery Life: plan, decisions, results

**Goal.** From a battery's first charges, say how long it will last, and how sure that is. **Niche:** anyone who tests or buys batteries and cannot wait a year for the answer.
**Before and after:** error of a straight-line forecast against the final model, on batteries used in ways the model never saw.

## Steps
1. Existing work and open data. 2. PyBaMM against known answers. 3. Real data table. 4. Virtual batteries. 5. Models, chosen on development batteries only. 6. One scoring of the test batteries. 7. App, tests, zip, papers.

## Existing work, and what is different here
- Severson et al. 2019 (Nature Energy): early prediction from the change in the voltage curve, 124 LFP cells. The idea of the early signs comes from here.
- Li, Zhou, Thelen, Howey, Hu 2023 (arXiv 2307.08382): the paper behind the data used here. 15% error on similar use, 22% on shallow use, from about three weeks of ageing. No simulation. Its life rule (80% of the rated 250 mAh) and its split differ from mine, so the numbers cannot be compared one to one.
- Geslin et al. 2023 (Joule): warns that features which give away the way of use can leak in life prediction.
- Kenney et al. 2024 (arXiv 2410.06422): pre-training on PyBaMM curves helped two of three model types continue a fade curve (Severson data).
- Filgueira da Silva et al. 2026 (arXiv 2603.24475): transfer between two simulated sets with PyBaMM and conformal ranges, no real cells.
- BatteryML, BatteryLife (KDD 2025): large benchmarks.
**Different here, not first:** one small, repeatable experiment that asks whether PyBaMM batteries help predict REAL ones used in unseen ways, at different amounts of real data; near-twin ways of use merged before splitting; the damage of two wrong splits measured on the same model; and a page a normal person can use.

## Data
| What | Source | Licence | Size |
|---|---|---|---|
| ISU-ILCC battery ageing, 251 NMC/graphite pouch cells, 63 ways of use, 30 °C | Li, Thelen, Liu, Tischer, Hu, doi 10.25380/iastate.22582234.v2 | CC BY 4.0 | 10.3 GB, not in Git; the 2.5 MB table made from it is |
| OKane2022 parameters (LG M50 cell) | inside PyBaMM; O'Kane et al. 2022, doi 10.1039/D2CP00417H | BSD 3-clause (PyBaMM) | |
Tools: PyBaMM 26.12.1 (BSD 3-clause), LightGBM 4.7 (MIT), scikit-learn, NumPy, SciPy, pandas (BSD). No graphics card, no Docker needed.

## Decisions
- **Life** = full charges used until capacity falls to 80% of the battery's own first measurement. "Full charges": charge taken out divided by that first capacity, so ten charges from 100 to 90% count as one. The paper uses 80% of the rated size; own capacity fits every battery size, and all 251 batteries reach it, so nobody has to be left out.
- **First N charges**: only check-ups finished by then are read. Batteries already dead at N are not scored (nothing left to predict).
- **Depth of use** comes from the first week of cycling. The published "mean depth" is an average over the whole life and would leak the fade.
- **Split** by way of use. Four near-identical groups (such as charging at 1.8C, 1.825C and 1.875C) are merged first: 63 ways become 58 families, 14 of them (59 batteries) are the test set, drawn with seed 2026 before any life was looked at.
- Lost check-ups and one lost week (groups 20 to 29, named in the data set's README) are skipped or filled from the weeks around them.
- **PyBaMM**: single particle model with film growth, plating, cracking and loss of active material. "Film blocks the pores" is off: with ageing sped up it ended cells suddenly at one fixed film thickness, and this model has no liquid whose flow the pores could hinder.
- **Published ageing speeds are far too slow** for this cheap real cell (2% loss in 700 charges), so they are multiplied. The factors were picked from a few tries on five DEVELOPMENT ways of use (`sim/calibrate.py`).
- **Five times faster ageing** (`FAST`): every slow ageing rate times 5, so one simulated cycle stands for five. Checked against full simulations in `sim/check_fast.py`: life within 0.3%. An earlier version was 5% off because the check-ups were sped up too; fixed.

- **Model choice** (development batteries only, `results/dev.json`): half trees, half ridge, real data only, 20.0% error after 100 charges. Adding simulated batteries gave 20.2 to 22.8%. Frozen in `results/settings.json` and committed (bb9092d) before the test batteries were scored (c98611d).
- **No second try.** The test came out worse than practice and the range too narrow. Nothing was changed after seeing it.
- **Full run in Docker** starts from the two saved tables; making those again needs the 10 GB download and some hours of simulation.

- **Temperature taken off the page.** Virtual batteries lived longer when warm, against published tests (Waldmann et al. 2014, J. Power Sources 262, 129: slowest ageing near 25 °C; a published model has the best temperature move up to 35 to 45 °C for fast charging, so a rise is not absurd, but one this strong also for slow charging is). Cause, by switching it off in `sim/why_heat.py` (`results/why_heat.json`): stress-driven loss of positive material, turned up 60 times by hand at 30 °C and without a heat setting of its own. Without it, heat ages the cell faster. Nothing was retuned and the test was not scored again.
- **Two ranges, two numbers.** From habits alone (0 charges) the 80% range held for 81% of the 59 test batteries; after 100 charges it is narrower and held for 70% of the same 59. Each place now says which.

## Results (test batteries, scored once: 59 batteries, 15 ways of use, 14 families)
| First full charges | Straight line | Final model | Gain, 90% interval | Range held (80% promised) |
|---|---|---|---|---|
| 0 (habits only) | 62%* | 29% | 17 to 53 | 81% |
| 25 | 80% | 28% | 30 to 77 | 81% |
| 50 | 64% | 27% | 21 to 55 | 75% |
| **100** | **46%** | **32%** | **-4 to 29** | **70%** |
| 150 (55 batteries) | 40% | 21% | 14 to 23 | 80% |
| 200 (54 batteries) | 33% | 19% | 8 to 19 | 70% |

*No fade to draw a line through yet: the middle life of the training batteries.
Average miss in percent. Intervals draw whole ways of use again and again. Early rows include batteries that die young, later rows do not, so compare across rows only with `same` in `results/context.json`: on the same 54 batteries the model goes 21, 21, 20, 20, 20, 19%.

**Does simulation help real predictions? No, not dependably.** Development: no gain at any amount of real data, 3 to 44 ways of use. Test after 100 charges: real only 31.9%, with the simulator's guess 31.0%, simulator corrected by real 27.0%, one mixed set 27.9%; paired 90% intervals all include zero (`results/simulation.json`). Simulated only, no real training data: 34.4%, better than the straight line's 46.1%, though its ageing speeds had been set on five development ways.
**Leakage** (development, same model): random check-ups 16.2%, new battery 28.7%, new way of use 30.4%. Whole batteries at random 17.5%, new ways 20.0%.
**Twins** (each test battery guessed from its sisters): 22.6%.
**Checks looked at after scoring** (`learn/compare.py`, `learn/look.py`) explain the result; nothing was chosen from them.
