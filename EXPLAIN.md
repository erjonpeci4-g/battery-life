# Battery Life, explained

## The question
A battery test takes months, because you must wear the battery out to know how long it lasts. Can you stop after the first 100 full charges and still say how long it will go on, with an honest range?

"Full charge" means one battery's worth of energy used. Going from 100% to 50% twice is one. "Worn out" means a fifth of the capacity is gone.

## The tools, and why each was needed
**PyBaMM** is a free physics simulator for batteries. It follows lithium moving in and out of tiny particles, and the slow damage: a film that grows inside, metal that plates out when you charge too fast, particles that crack, material that stops working. I used it to wear out @SIMN@ virtual batteries and see whether that helps with real ones.

**LightGBM** builds hundreds of small decision trees, each correcting the ones before it ("fades faster than 2% per 100 charges? charged in under 30 minutes?"). It is good at tables with bends and combinations. With only about 180 batteries it can also learn noise, so its forecast is averaged with **ridge regression**, a careful straight-line formula. On development batteries the pair beat either one alone.

**The straight-line forecast** is the baseline: draw a line through the capacity so far and see where it hits 80%. If a model cannot beat that, it is useless.

**Conformal ranges** turn past misses into a promise. I looked at how far off the model was on batteries it had not seen, and took the width that would have held 8 of 10. Then I counted on the test batteries whether that was true.

## What was built
1. **Real data.** 251 small lithium batteries worn out by Iowa State University and Iowa Lakes Community College, in 63 different ways. 10 GB of logs become one 2.5 MB table.
2. **Early signs.** Only check-ups finished within the first 100 full charges: how much capacity is gone, how fast, and how the voltage curve has shifted. A test changes everything after that moment and proves the inputs stay the same.
3. **Virtual batteries.** 128 ways of use, three batteries each.
4. **Models**, chosen on development batteries only, then scored once on test batteries.
5. **A page** that needs nothing but Python.

## How it was tested
- **PyBaMM first.** Film growth has a textbook formula; PyBaMM matched it to better than one part in a million. Its published ageing example gave the published picture: about 5 Ah, and most permanent loss from film on cracks.
- **The shortcut.** Real-time ageing took over three minutes per battery. I made ageing five times faster and let one simulated charge stand for five. Compared with two full simulations, life differed by 0.3% or less.
- **The split.** All batteries used the same way stay together. Four groups were so alike (1.8C and 1.825C charging) that I merged them first. 59 batteries in 14 families of use were set aside before I looked at any life.
- **Again.** A second training run gives the same forecasts (`learn/repeat.py`).

## What came out
@RESULTS@

## What went wrong on the way
- **Sudden deaths.** Early virtual batteries all died at the same film thickness. A setting let the film block the pores, which made no sense with sped-up ageing in this simple model. Switched off.
- **The shortcut was 5% off at first**, because the check-ups were sped up too. Fixed, then 0.3%.
- **Published ageing was far too slow** for these cheap batteries: 2% loss after 700 charges. I had to turn it up, and tuned it on development batteries only.
- **The simulator gets some things wrong.** @SIMWRONG@
- **A hidden leak in the data's own table.** The published depth of use is an average over the whole life, so it already contains the fade. I used the first week instead.

## Limits
- One kind of small, cheap battery, worn without pauses at 30 °C. A phone or car battery will differ.
- Real batteries also age while lying around. These tests do not show that, so the page never says "years".
- Heat and cold come from simulation only.
- 14 families of use is a small exam: the ranges around the scores are wide.

## Ten questions you may be asked
1. **Why not split the batteries at random?** Four batteries were used in exactly the same way. If three are in training, the fourth is nearly known. The question is about new ways of use.
2. **How bad is a wrong split here?** @LEAKANSWER@
3. **How do you know no future data slipped in?** Features only read check-ups up to charge 100, and a test overwrites everything later and checks that nothing changes.
4. **Why the logarithm of life?** Lives run from about 40 to over 1,400 charges. On a log scale an error counts in percent, so short-lived batteries matter as much as long-lived ones.
5. **Why LightGBM and not a neural network?** About 180 training batteries. Small trees and a simple formula suit that; a big network would memorise.
6. **What is a conformal range?** A width taken from the model's own misses on unseen batteries. It needs no bell curve, but it assumes new batteries resemble the old ones, which a brand-new way of use can break.
7. **Did simulation help?** @SIMANSWER@
8. **Why might simulation not help?** The virtual cell is a different product with a different chemistry mix, and its damage was tuned by hand. It can be right about physics in general and wrong about this battery.
9. **What does PyBaMM's single particle model leave out?** It treats each electrode as one average particle and ignores the liquid between them, so very fast charging is too kind in places. The fuller model is several times slower.
10. **What would you do next?** Test on another real data set with other temperatures, and fit the simulator to one cell type properly instead of by hand.
