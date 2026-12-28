# Battery Life

Choose how a battery is charged and used, and see how long it should last, with an honest range. Behind it: a model trained on 192 real batteries that were worn out in a laboratory, and tested on 59 others used in ways it had never seen.

## Results

After the first 100 full charges, how far off is the forecast of the battery's life?

| 59 unseen batteries, scored once | Average miss | Middle miss |
|---|---|---|
| Straight line through the fade | 46% | 39% |
| This model | **32%** | **17%** |

- There are only 15 ways of use in the test, so the gain is uncertain: 90% interval from 4 points worse to 29 better.
- The range promised to be right 8 times in 10. After 100 charges it was right for 41 of 59 (70%); the wider range from habits alone, used by the sliders, for 48 of 59 (81%).
- Even batteries used in exactly the same way miss each other by 23%.
- **Do simulated batteries help?** I wore out 384 virtual ones in PyBaMM. They did not dependably improve forecasts for real ones.
- **A wrong exam flatters:** the same model is 16% off if check-ups are shuffled at random, 30% off when the way of use is new.

"Full charge" is one battery's worth of energy used. "Worn out" means a fifth of the first capacity is gone.

## Run it

You need Python 3.9 or newer. Nothing is installed or downloaded.

```
python start.py
```

It opens at http://127.0.0.1:8044.

## Rebuild the result (from the full project, not the zip)

```
docker build -t battery-life . && docker run --rm --cpus 3 --memory 2500m battery-life
```

It simulates one virtual battery again, trains and scores everything from the two saved tables, runs the tests and says whether the result is the same (tolerance 1%).

To make the tables again too: `pip install -r requirements.txt` (Python 3.12), then `python real/download.py`, `python real/prepare.py` (10.3 GB), `python sim/run.py` and `python sim/run.py pack` (some hours; stop and go on at any time).

## Limits

One kind of small lithium pouch cell, used without a break at 30 °C. A phone or car battery will give other numbers. It says nothing about heat or cold: the simulation got those wrong (see EXPLAIN.md).

## Credits

- Real batteries: [ISU-ILCC battery ageing data](https://doi.org/10.25380/iastate.22582234.v2) by Li, Thelen, Liu, Tischer and Hu, CC BY 4.0.
- Simulation: [PyBaMM](https://pybamm.org), BSD 3-clause, with the parameters of O'Kane et al. 2022.
- Models: LightGBM (MIT), scikit-learn (BSD). Letters: Rubik, SIL Open Font License.
