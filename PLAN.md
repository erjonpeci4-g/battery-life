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

## Where it stands (28 December 2026, 17:35). Go on from here
Done: PyBaMM checks, real data table, faster ageing check, models chosen on development data (half trees, half ridge: 20.0% error after 100 full charges against 39.6% for the straight line, 5 grouped folds), new page design (claimed in DESIGNS.md).
The test batteries have NOT been scored yet. `app/data.json` does not exist yet: the page was only tried with made-up placeholder numbers, which were removed.
1. `python sim/run.py` was running (384 virtual batteries, resumable, `simrun.log`). When finished: `python sim/run.py pack`.
2. `python learn/study.py dev`. Choose the model from that, write `results/settings.json` as {"model": "real only"} (or the winner), commit it, THEN `python learn/study.py test` once, then `python learn/repeat.py`.
3. `python app/build.py`, look at the page at 1600 and 390 wide (new design not yet seen on phone width; `#say` leaves a gap on the right side at the top).
4. Fill the @...@ marks in EXPLAIN.md. Write README.md, SKILLS.md, requirements.txt (pinned), handoff/ (portfolio.md, demo.json, shots at 1600x1000).
5. `python make_zip.py`, try it from an empty folder, run the tests, commit, push. Delete data/raw (10 GB) only when nothing needs it any more.
