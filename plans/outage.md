# Tomorrow's chance that a big share of a county's homes loses power

Written 2026-12-22 by Claude, before the 2024 and 2025 outcomes were built or scored. (Seen before writing: file sizes, how many counties report, and the raw count of readings above 5% and 20% per year, printed while checking the files. No forecast was compared with any 2024 or 2025 outcome.)

## Question
For each county of the lower 48 states and DC, at about 9 pm Eastern the evening before: the chance that at least **5%**, and at least **20%**, of its customers are without power at some moment of tomorrow (midnight to midnight, local standard time).

## Data
- **Outages:** Oak Ridge National Laboratory's EAGLE-I county records, 15-minute steps, 2015 to 2025, from the authors' own open copy (figshare 24237376), fingerprints checked.
- **Customers per county:** the middle one of three numbers: the authors' modelled customers (2022), the customers printed in the 2024 file, and 0.466 per resident. Single sources are badly wrong in a handful of counties (one lists 1 customer).
- **Peak of a day:** the second highest 15-minute reading, so one stray reading counts for nothing.
- **Stuck readings:** a number that has not moved for 24 hours counts as a dead feed from then on. A county-day with half or more of its day dead is left out.
- **Which county-days count:** the county sent at least one reading in the 30 days before the evening cut (known that evening, no look ahead); the national collection worked for at least 80% of the day. The files leave out rows when nobody is out, so a reporting county without rows counts as zero. Connecticut is left out from 2025-05-15, when its codes change to new districts.
- **Known the evening before, nothing later:** NOAA's 3 km storm model HRRR, run of 00Z (complete before 02Z), as issued: gust, hourly peak wind, lightning, rain, snow, freezing rain, temperature, storm energy, soil wetness, snow on the ground, averaged and peaked over each county; its rotation and hail fields from our storm table; the Storm Prediction Center's day-ahead outlook issued about 17:30Z; outage readings up to 01Z; how often this county had outages in EARLIER YEARS only; land cover, height, customers per square km, place, time of year.

## Split
- Train and choose: 2018-07-13 (first day of the 36-hour storm model run) to 2023-12-31. Choices are made on 2019 to 2023 scores with each year left out in turn.
- **One look: all of 2024 and 2025, with the model frozen.** Usual rates for 2024 use 2015 to 2023; for 2025 they use 2015 to 2024, as a live service would.

## Rivals, each given its best shot (fitted on the same training years)
- **A. The county's usual rate for that month**, from earlier years, smoothed toward its yearly rate and its state's season, recalibrated.
- **B. Rate + gust:** a formula (logistic) on that rate and the forecast gust, with bends at several gust speeds.
- **C. Same as today:** a formula on today's peak share, the share out right now, and that rate. The plain yes/no version is reported too.
- **E. The everything formula:** a logistic formula on the rate, today's outages, gust, wind, snow, ice, rain, lightning. Not part of the pass, always reported: it says what machine learning adds over a simple formula.
- Official or published forecasts: none found open to compare with (the search is written up in the result). A public GitHub model scored on the same two years, but with the weather that really happened and for 1% and 250 customers; our score for that same definition is reported beside its published one, as a rough comparison only.

## Score
Brier score and log loss over all counted county-days, and separately for **quiet evenings** (under 2% out in the hour before the cut): those are the new outages, the ones worth forecasting. Uncertainty: weeks redrawn 2,000 times (whole country together), 95% range of the difference.

## What counts as a pass
All of these on 2024 and 2025 together:
1. For both 5% and 20%, for all days and for quiet evenings: lower Brier AND lower log loss than A, B and C, with the whole 95% range on our side.
2. Better than A, B and C in each year on its own (point estimate).
3. Honest chances: of the county-days given 30% or more, the share that happened is within a fifth of the average chance given (both thresholds).
4. Still ahead without California (planned shutoffs), and without the ten worst days.
5. Placebo: the same model fed the forecast and evening readings of a random other day of the same month gains less than a tenth of the real gain over A.
A miss on any line is reported as a miss on that line.

## Added 2026-12-22, still before any 2024 or 2025 outcome was built or scored
- **Weather-only version** (reported, not part of the pass): the same model without the evening's outage readings. Reason: the only open live county feed (Oak Ridge's ODIN) covers about 65 utilities and its open copy was last refreshed on 2026-12-08, so a live version from open data may have to do without them.
- The final model is the average of five models, each trained without one of the years 2019 to 2023, blended with the everything formula; the blend weights come from those left-out years.
- Placebo detail: forecast and evening readings are moved together to another day of the same month, at least three days away, for the whole country at once.

## Frozen 2026-12-22, 21:20 Eastern (02:20 UTC on the 23rd), before the 2024 and 2025 outcomes are built
- Smoothing of the usual rates, chosen on 2019 to 2023: see `tune()` in augur/outagetab.py.
- Model settings: PAR in augur/outage.py (900 small steps, 95 leaves). Chosen on 2021 and 2023 among four settings and three sets of inputs. The differences were small (Brier gain on quiet evenings 6.96% to 7.15% in 2021, 9.20% to 9.37% in 2023 for the 5% question). The first run of that comparison was void for the new inputs (a failed edit left them out, so two rows were identical); it was run again.
- Inputs added at this step: forecast wind against what is normal for the county (from 2018-07 to 2023-12 forecasts only), and last year's outage rate on its own.
- What the left-out years 2019 to 2023 gave, quiet evenings, Brier gain over rival A: 5% question: gust formula 2.8%, same as today 0.3%, everything formula 4.7%, weather only 6.9%, ours 7.5%. 20% question: 1.7%, 0.2%, 2.4%, 4.1%, 4.9%.

---

# Our outage forecast on the scoring of the closest published study

Written 2026-12-22 by Claude before any forecast is scored this way.

**The study:** Golkar, de Oliveira, Alipour (University of Illinois), arXiv 2610.20918, October 2026. Outages in 2,491 counties from archived AI weather forecasts (GraphCast, FourCastNet), 1 to 5 days ahead. Published for 24 hours ahead, test year 2024: AUC-PR 0.1207 with land surface inputs, 0.1027 with weather only, 0.047 for the county's own past rate, at an event rate of 2.27%. Share of the outage burden in the 10% of counties ranked highest, in the worst tenth of windows: 0.356 (0.264 to 0.454), past rate 0.192, perfect 0.893.

**Their outcome, rebuilt from their text:** six-hour windows; the highest 15-minute reading over the county's housing units; windows without records left out; counties reporting on fewer than half the days of 2022 to 2024 left out; an event is a run of windows at 5% or more lasting at least 24 hours, gaps of up to 12 hours joined. Differences I know of: housing units of 2020 (Census estimates) in place of the 2018-2022 survey average; a window without records inside a run counts as a gap.

**First gate, no forecast involved:** the rebuilt event rate must be 1.7 to 2.2% in 2022 and 2.0 to 2.6% in 2024 (theirs 1.93 and 2.27), counties 2,350 to 2,650 (theirs 2,491). **Second gate:** the county's 2022 rate must score AUC-PR 0.040 to 0.055 on our 2024 windows (theirs 0.047). If a gate fails, no comparison is claimed.

**Our forecast:** the 00Z run of the storm model, for the window that starts 24 hours later (00Z to 06Z), so one window a day where they have two or four. Same lead or slightly longer than theirs. Inputs: the weather-only inputs of `augur.outage` for the day that ends in that window, plus the hourly gust and wind of the window itself and of the 24 hours before. No outage readings of the evening.
- **Main version, same data budget as theirs:** trained on 2022, stopped early on 2023, scored on 2024, their LightGBM settings as printed (1,000 trees, rate 0.05, 63 leaves, 0.8, 0.8, penalty 1, 100 a leaf), no search of my own.
- Also reported: trained on 2018-07 to 2022, stopped on 2023; and with the evening's outage readings added, which they may not have used.

**Pass:** AUC-PR of the main version above 0.1207 with the whole 95% range (weeks redrawn 1,000 times) above it. The burden share is reported beside theirs, no pass rule (their windows cover other hours).
**What it can and cannot say:** the sample of windows is not the same, so this is "on their scoring", not a head-to-head on identical cases. The weather is a different kind (a 3 km model with gusts for one day, against world models without gusts for five days): a win says the finer weather is worth more, not that their method is worse. They look up to five days ahead; we don't.

## Changed 2026-12-22, 22:34 Eastern (03:34 UTC on the 23rd), still before any forecast was scored this way
The first gate FAILED as written: with the 24-hour rule my event rate was 0.62% in 2022 and 0.97% in 2024. Looking at outcomes only (no forecast):
- My severity matches all seven storms they print (Harris in Beryl 204 hours and 0.90; Greenville 252; Buncombe 420; Hillsborough 174; Pinellas 150; Harris in May 144; Fort Bend 150 hours at 5% or more).
- Their formula (2) marks every window at 5% or more; the 24-hour rule is said about the list of events. Read that way the rate is 1.85% in 2022, 1.91% in 2023, 2.20% in 2024 (theirs 1.93%, not given, 2.27%), 2,541 counties (2,491), 44.2% of windows without records (46.3%).
So the outcome is the formula as printed: a window at 5% or more. The gate limits stay the same and now pass. Everything else above is unchanged, the second gate included.
