# Which counties will lose power tomorrow?

**In plain words.** Every evening this gives each county of the lower 48 states a chance that at least 1 in 20 (or 1 in 5) of its customers lose power at some moment of the next day. It uses NOAA's 3 km storm model as it was issued that evening, not the weather that later happened. Tested once on all of 2024 and 2025, 2.18 million county-days it had not seen: when it said 50% or more, the power went out 71% of the time (1,955 of 2,754). A formula with the forecast gust said that a third as often and was right 57% of the time.

**On the scoring of the closest published study, one day ahead, ours is ahead: 0.19 against 0.12**, where 1 is perfect and a county's own past rate gets 0.05. An independent rebuild that did not see our code or numbers got 0.18.

**It misses about half.** Of all new outages, 48% had been given less than a 5% chance. On 16 May 2024 a windstorm cut off about 500,000 customers in Houston; the evening before we gave a 1 in 5 outage there a chance of 0.2%.

It is not the first forecast of this kind (see below), and no official county forecast was found to compare with.

## The test

How much lower the error (Brier score) is than with the county's usual rate for the month. Rules written first; one look.

| | Outages | Gust formula | Same as today | Everything formula | Ours, weather only | Ours, with the evening's outages |
|---|---|---|---|---|---|---|
| 1 in 20 out, all days | 50,227 | 3.7% | 6.0% | 11.8% | 8.8% | **16.5%** |
| 1 in 20 out, quiet the evening before | 42,817 | 3.8% | 0.3% | 6.1% | 8.6% | **9.2%** |
| 1 in 5 out, all days | 10,386 | 2.6% | 11.1% | 15.1% | 6.7% | **21.6%** |
| 1 in 5 out, quiet the evening before | 7,842 | 2.9% | 0.2% | 4.0% | 7.2% | **8.0%** |

- The version with the evening's outages passed every line of the plan. **The nightly forecasts use the weather-only version**, because no open live outage feed covers the country. Where the power is already out, that version is behind the simple formulas that know about it.
- These gains are small in absolute terms. Most county-days are quiet, and most outages are small, local and not in the weather map.
- Pick as many county-days as there were outages: the weather-only version is right on 25.8%, the gust formula on 18.5%, the usual rate on 8.1% (1 in 20). For 1 in 5: 20.0%, 12.3%, 3.0%.
- Its chances can be read as they stand. Said 10 to 20%: happened 13%. Said 30 to 50%: 41%. Said 50 to 70%: 65%. Said over 70%: 91%.
- Placebo: with the forecast of another day of the same month, 3 to 7% of the gain is left.

## Real cases

Chance that 1 in 5 customers lose power, given the evening before by the weather-only version. The first four were picked because the gap was wide.

| Day and county | Gust formula | Ours | What happened |
|---|---|---|---|
| 22 Nov 2024, Pike, Pennsylvania (wet snow) | 0.7% | **43%** | 64% out, 17,423 customers |
| 12 Feb 2025, Appomattox, Virginia (ice) | 0.5% | **49%** | 52%, 3,940 |
| 4 Apr 2024, Belknap, New Hampshire (snow and wind) | 5% | **60%** | 62%, 20,092 |
| 8 Jul 2024, Walker, Texas (Hurricane Beryl) | 12% | **54%** | 61%, 21,805 |
| 16 May 2024, Harris, Texas (Houston windstorm) | 0.3% | 0.2% | **missed:** 27%, 500,567 |
| 20 Nov 2024, King, Washington (Seattle) | 0.6% | 0.7% | **missed:** 48%, 476,500 |
| 29 Apr 2025, Allegheny, Pennsylvania (Pittsburgh) | 0.3% | 0.2% | **missed:** 41%, 269,531 |
| 8 Jul 2024, Robertson, Texas (Beryl) | 44% | 62% | **false alarm:** 2% |

## Against the closest published study

[Golkar, de Oliveira and Alipour](https://arxiv.org/abs/2610.20918) (University of Illinois, October 2026) forecast county outages one to five days ahead from archived AI weather models. We rebuilt their outcome from their text (six-hour windows with 5% or more of housing units out). All seven storms they print match, and so do the event rate (2.20%, theirs 2.27%) and the number of counties (2,541, theirs 2,491). Then we trained on 2022, stopped on 2023 and scored 2024 once, with their model settings.

| 24 hours ahead, 2024 | Area under the precision-recall curve |
|---|---|
| County's past rate | 0.053 (theirs 0.047) |
| Theirs, weather only | 0.103 |
| Theirs, best | 0.121 |
| **Ours, weather only, same training years** | **0.191** (0.139 to 0.251) |
| Independent rebuild, own code and settings | 0.184 (0.135 to 0.239) |
| Ours, trained on 2018 to 2022 | 0.217 (0.152 to 0.288) |

Read with it:
- **Not the same windows.** Ours start at 00 UTC only, where outages are a little more common (2.5%). Thinned to their rate ours scores 0.181. Without the five worst weeks: 0.159, past rate 0.046.
- **One measure is a tie.** Share of the outage burden in the tenth of counties ranked highest, in the worst tenth of windows: 42% against their 36%, inside their own range (26 to 45%).
- **They look up to five days ahead. Ours only does tomorrow.**
- The likely reason is the weather, not a cleverer method: a 3 km model with gusts and ice, where theirs has a coarse grid and no gusts. Their paper itself names the missing gust as the main limit.
- In the rebuild, half of the events were already under way in the six hours before. Neither forecast is told so. On counties that were quiet the evening before, ours scores 0.205.
- Our first reading of their outcome was wrong (we applied their 24-hour rule to every window). The event rate gave it away before any forecast was scored; the change is written in the plan.

## What else is out there

- [storm-outage-forecast](https://github.com/adwitiyashukla/storm-outage-forecast): the same two test years and a similar question, but fed the weather that really happened, so it is not a forecast yet. On its definition, roughly compared, theirs is ahead on all days (error 21.3% lower, ours 16.1%) and ours on new outages (11.0%, theirs 10.0%).
- [OutageDiT](https://arxiv.org/abs/2609.01896): seven days of outage counts, three test months, with observed weather. Oak Ridge has a [study of the next 24 hours](https://www.ornl.gov/publications/hazard-specific-county-level-power-outage-prediction/) in selected states (we could read the summary only). Others cover [Kentucky](https://github.com/manmeet3591/kentucky-outage-forecast), [Missouri and Illinois](https://github.com/UgoBruzadin/storm-outage-risk) or [five counties](https://github.com/lishuangyi/weather-driven-outage-risk-forecasting).
- PowerOutage.us shows an outlook, but its site refuses automated reading, so we did not look at it. Utilities have their own models and mostly do not publish them.

We did not find another forecast for the whole country made from weather forecasts as issued, scored on two full unseen years, with each night's chances stored in the open beforehand. If you know one, please open an issue.

## Weak spots

- Summer is weakest. Single thunderstorms and broken equipment cannot be seen the evening before.
- More than half of the new outages are in counties with under 10,000 customers, where one line is 1 in 20.
- **The outage records are rough.** They have false spikes (Los Angeles County, 8 January 2025, jumps from 157,204 to 1,715,196 and back), feeds that freeze, and counties that fall silent in a storm, which count here as nothing out. Counting only outages of an hour or more, the gain on quiet evenings is 10.0% and 8.8% (looked at afterwards).
- For anyone using these files: at 07:00 UTC on 192 days of 2023 about 260 extra counties report a zero, which looks like an artefact; Connecticut's codes change in May 2025; customers per county are estimates and wrong in some places.
- Alaska, Hawaii, Puerto Rico and, since May 2025, Connecticut are not covered.

## Nightly forecasts, stored before the day

`live/outagecalls/<day>.json`: 3,045 counties, sealed the evening before from the 00 UTC run. `p5` and `p20` are our chances for 1 in 20 and 1 in 5, `gust5` and `usual5` the gust formula and the usual rate. The first is for 23 December 2026. The answers come with Oak Ridge's yearly file, about February 2027, and will be scored here whichever way they fall. Only files pushed before the day began count.

**Checked by.** The outcomes and all scores of the big test were rebuilt from the raw files with separate code (by the same AI): 99.9994% of the 2024 outcomes and all of 2025 agree. The comparison with the study was rebuilt by a second AI agent that did not see the first one's code or numbers. No human expert has looked at it.

**Do not rely on this for safety.** If someone in your home needs power for medical equipment, have a backup whatever the number says. Follow your utility and the National Weather Service.

Code: `code/augur/outagedata.py`, `outagewx.py`, `outagetab.py`, `outage.py`, `outagecmp.py`, `outagelive.py`. Rules, written first: `plans/outage.md`. Numbers: `results/outage_result.json`, `outage_compare.json`, `outage_spikes.json`. Data: [EAGLE-I](https://doi.org/10.6084/m9.figshare.24237376) (Oak Ridge National Laboratory; [paper](https://doi.org/10.1038/s41597-024-03095-5)), [HRRR](https://registry.opendata.aws/noaa-hrrr-pds/) (NOAA).
