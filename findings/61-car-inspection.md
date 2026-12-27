# New battery or a cleared code? How far to drive before the car can pass inspection

**In plain words.** A new battery, or a repair shop that clears a code, wipes the car's memory of its own self-tests. Until the car has run them again, many states turn it away as "not ready", even if nothing is wrong. The usual advice is "a few days of mixed driving" or "50 to 100 miles". New Jersey publishes every inspection, with the miles each car had driven since its memory was wiped. So we counted: 920,371 first inspections from July to December 2025, after practicing on 889,660 from the first half of the year.

- **50 to 100 miles is not enough for every car.** Turned away: 82% within 10 miles, 30% at 26 to 50, 18% at 51 to 100, 7% at 151 to 200. Nine of ten cars are ready at about **130 to 140 miles**.
- **The make matters more than anything else we looked at.** Nine of ten are ready after about 30 miles at Toyota and Lexus, 110 at Ford and Jeep, 140 at Honda, and **about 220 to 240 at General Motors** (Chevrolet, GMC, Cadillac, Buick), Kia and BMW, 260 at Hyundai. Between 50 and 150 miles, GM cars were turned away nine times as often as Toyota and Lexus: 29% against 3%.
- **Miles in one long trip do not do it.** Some tests only run at a cold start. At 201 to 400 miles, cars started fewer than five times were turned away four times as often as cars with 7 to 20 starts (17% against 4%).
- **The warning light tells you nothing here.** Of all first tests that failed the computer check, about 70% were simply "not ready", and nine in ten of those had no warning light on.

![Share turned away by miles, and miles needed by make](img/car-inspection.png)

**What to do with it.** Don't change the battery or have a code cleared in the week before the inspection. If it has to be, drive the miles for your make in the picture, spread over at least a week, with a cold start each morning. A cheap code reader (about $20) shows which self-tests are still open; federal guidance lets one test stay open on cars from 2001 on, but look up the rule of your state. If you were already turned away, give it more: cars back for a second try took longer (GM about 510 miles for nine in ten).

**Why GM?** One test is left over: the one for fuel vapor. It was still open in 96% of the GM cars at 50 to 150 miles, and in 17% of the Toyotas and Lexuses. One open test is allowed, so in a GM car a single other unfinished test is enough to be turned away.

**How sure is it?** Thirteen claims were written down before any inspection from July on was downloaded. **All thirteen came true.** The order of the makes was nearly the same in both halves. The gap between GM and Toyota holds for cars without any trouble code, in state lanes and in private garages, for old and for new models, and for cars of the same year with the same miles and starts (26% against 3%).

**Second count.** A separate Claude that saw only the rules, not our code or numbers, built it again from the raw file: 28.7% against 3.0% between 50 and 150 miles, 139 miles for all cars, 33 for Toyota and Lexus, 241 for GM. It tried 24 ways to make the gap between the makes go away. The smallest it got was three times (cars of 2001 to 2007). For cars with fewer than 1,000 inspections in the picture (Land Rover, Infiniti, Volvo, Buick) read the miles as rough.

**What this does not show.** One state and one year. New Jersey turns a car away with two or more open tests; where one is too many, it takes longer. We see each car once and not the same car over time. For smaller makes the miles are rough: Buick and Volkswagen moved by a fifth between the two halves. Electric and diesel cars are not in it.

**Known before.** That a cleared memory leads to "not ready", and that the fuel-vapor test is slow, is well known to mechanics. We did not find a measured table of miles by make; the nearest study we know, [an analysis of readiness tests in inspection and roadside data from 2018](https://saemobilus.sae.org/articles/analysis-evaporative-exhaust-related-board-diagnostic-obd-readiness-monitors-dtcs-using-m-roadside-data-07-11-01-0001), we could not read in full.

Data: [Vehicle Inspection Data](https://data.nj.gov/d/gvur-kt7q), State of New Jersey. Code: `code/augur/obdready.py`, `code/augur/obdready_break.py`. Plan: `plans/car-inspection.md`.
