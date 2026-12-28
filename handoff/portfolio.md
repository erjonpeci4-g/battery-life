# Battery Life, for the portfolio

**One line:** Choose how a battery is charged and used, and see how long it should last, with an honest range.

**Niche:** anyone who tests or buys batteries and cannot wait months for the answer.

**Three numbers**
1. **46% to 32%** average miss, straight line against the model, after the first 100 full charges, on 59 real batteries used in ways it had never seen (scored once). Middle miss 39% to 17%. Say with it: only 15 ways of use, 90% interval from 4 points worse to 29 better.
2. **16% against 30%**: the same model in a wrong exam (check-ups shuffled) and a fair one (new ways of use). Measured on the 192 development batteries.
3. **384 virtual batteries did not dependably help** predict real ones: 20.0% without, 20.2% with (development batteries).

**Honest points to keep:** the forecast after 100 charges has an 80% range that held for 70% (41 of 59). The sliders use another forecast, from habits alone, with a wider range that held for 81% (48 of 59). Watching longer hardly helped (21% from habits alone, 19% after 200 charges, same 54 batteries). The simulation got temperature wrong (warm batteries lived longer), so it is not shown; EXPLAIN.md says why.

**Do not say:** that it predicts phone or car batteries, that simulation improved it, that it is the first, or anything about heat or cold.

**Built with:** PyBaMM, LightGBM, scikit-learn, Python, Docker. Page in plain HTML and Python.

**Data:** ISU-ILCC battery ageing, Li et al., CC BY 4.0 (credit needed).

**Zip:** `dist/battery-life.zip`, 64 KB. First start downloads nothing. Port 8044.

**Files here:** `demo.json` (real forecasts for all 59 test batteries, misses included, and the habit table), `shots/` (1600x1000).
