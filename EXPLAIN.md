# Battery Life, explained

## The question
A battery test takes months, because you must wear the battery out to know how long it lasts. Can you stop after the first 100 full charges and still say how long it will go on, with an honest range?

"Full charge" means one battery's worth of energy used. Going from 100% to 50% twice is one. "Worn out" means a fifth of the capacity is gone.

## The tools, and why each was needed
**PyBaMM** is a free physics simulator for batteries. It follows lithium moving in and out of tiny particles, and the slow damage: a film that grows inside, metal that plates out when you charge too fast, particles that crack, material that stops working. I used it to wear out 384 virtual batteries and see whether that helps with real ones.

**LightGBM** builds hundreds of small decision trees, each correcting the ones before it ("fades faster than 2% per 100 charges? charged in under 30 minutes?"). It is good at tables with bends and combinations. With only about 180 batteries it can also learn noise, so its forecast is averaged with **ridge regression**, a careful straight-line formula. On development batteries the pair was as good as ridge alone and better than trees alone.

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
59 batteries, 15 ways of use the model had never seen, scored once.

| After the first 100 full charges | Average miss | Middle miss |
|---|---|---|
| Straight line | 46% | 39% |
| Final model | **32%** | **17%** |

- **The gain is likely, not proven.** With only 15 ways of use, the 90% interval runs from 4 points worse to 29 points better. After 150 and 200 charges it is clearly above zero.
- **On practice batteries the miss was 20%.** The test was harder. One way of use (filled in 30 minutes, 92% used each time) wore out three of its four batteries after about 140 charges, where the model said about 400. Without it the average miss would be 24%, but it counts.
- **The range was too narrow.** It promised 80% and held for 41 of 59 (70%). From habits alone, before any charge, it held for 81%.
- **Watching longer hardly helped.** On the 54 batteries that lived past 200 charges the miss went from 21% (habits only) to 20% (100 charges) to 19% (200). How a battery is used says most of it.
- **Twins differ.** Guess a battery from its sisters, used in exactly the same way, and you are 23% off. That is close to the best anyone can do from habits.

## What went wrong on the way
- **Sudden deaths.** Early virtual batteries all died at the same film thickness. A setting let the film block the pores, which made no sense with sped-up ageing in this simple model. Switched off.
- **The shortcut was 5% off at first**, because the check-ups were sped up too. Fixed, then 0.3%.
- **Published ageing was far too slow** for these cheap batteries: 2% loss after 700 charges. I had to turn it up, and tuned it on development batteries only.
- **The simulator gets some things wrong.** In real batteries, using twice as much each time cut life by about a quarter. In the simulated ones it changed almost nothing. And using the battery faster did not hurt the real ones, but slightly hurt the virtual ones.
- **A hidden leak in the data's own table.** The published depth of use is an average over the whole life, so it already contains the fade. I used the first week instead.

## Limits
- One kind of small, cheap battery, worn without pauses at 30 °C. A phone or car battery will differ.
- Real batteries also age while lying around. These tests do not show that, so the page never says "years".
- Nothing here about heat and cold: the real batteries were all kept at 30 °C, and the simulation gets it wrong (next section).
- 15 ways of use (14 after merging near-twins) is a small exam: the ranges around the scores are wide.

## Why the page says nothing about heat
The virtual batteries lasted longer the warmer they were: about 190 full charges at 10 to 19 °C and 810 at 36 to 45 °C. Published tests say otherwise. Waldmann et al. (2014) found the slowest ageing near 25 °C, faster in the cold (lithium plates out) and faster in the heat (the film grows, the positive electrode wears).

I looked for the reason (`sim/why_heat.py`): the same virtual battery at 15, 30 and 42 °C, with one kind of damage switched on and off.

| Charged in 1 hour, capacity left after 200 full charges | 15 °C | 30 °C | 42 °C |
|---|---|---|---|
| As I had set it | 87% | 93% | 94% |
| Without damage from mechanical stress | 97.6% | 96.7% | 95.5% |

Without stress damage, heat does harm, because the film grows faster. But stress damage was by far the biggest part of the wear. Cold makes lithium move slowly inside the particles, so stress builds up and material is lost. The published settings have no direct effect of heat on that damage, and I had turned it up 60 times by hand to match batteries at 30 °C. Nothing at 30 °C could show me the mistake at other temperatures. It was not plating: almost none happened in these runs.

So the chart came off the page. It was a fault of my settings, not a finding. The model for real batteries does not depend on it.

## Ten questions you may be asked
1. **Why not split the batteries at random?** Four batteries were used in exactly the same way. If three are in training, the fourth is nearly known. The question is about new ways of use.
2. **How bad is a wrong split here?** Very. Asked at every check-up how much life is left, the same model is 16% off if check-ups are shuffled and 30% off on new ways of use. Splitting whole batteries at random is a smaller mistake: 17.5% against 20%.
3. **How do you know no future data slipped in?** Features only read check-ups up to charge 100, and a test overwrites everything later and checks that nothing changes.
4. **Why the logarithm of life?** Lives run from about 40 to over 1,400 charges. On a log scale an error counts in percent, so short-lived batteries matter as much as long-lived ones.
5. **Why LightGBM and not a neural network?** About 180 training batteries. Small trees and a simple formula suit that; a big network would memorise.
6. **What is a conformal range?** A width taken from the model's own misses on unseen batteries. It needs no bell curve, but it assumes new batteries resemble the old ones, which a brand-new way of use can break.
7. **Did simulation help?** No, not dependably. I tried three ways of adding it. On practice batteries none beat real data alone, even with only 3 to 20 real ways of use to learn from. On the test, two of the three looked 4 to 5 points better after 100 charges, but that is within the noise and they were worse at 25. One thing it could do: with no real training data at all, the simulator alone was 34% off after 100 charges, against 46% for the straight line. Its ageing speeds had been set on five real ways of use, though.
8. **Why might simulation not help?** The virtual cell is a different product with a different chemistry mix, and its damage was tuned by hand. It can be right about physics in general and wrong about this battery.
9. **What does PyBaMM's single particle model leave out?** It treats each electrode as one average particle and ignores the liquid between them, so very fast charging is too kind in places. The fuller model is several times slower.
10. **What would you do next?** Test on another real data set with other temperatures, and fit the simulator to one cell type properly instead of by hand.
