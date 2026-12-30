# New York has replaced 66 subway elevators since 2024. So far they break down twice as often as the old ones did

**In plain words.** The MTA publishes, for each subway elevator and each month, how often it failed without warning and how often people were stuck inside. We took the elevators that were taken out, replaced and reopened since January 2024, and compared their first year (or what there is of it) with the last two years of the old machine at the same spot.

| 66 replaced elevators at 25 stations | Old machine, last two years | New machine, first year |
|---|---|---|
| Unplanned breakdown, per elevator | about every 24 days | about every 11 days |
| People stuck inside | about every 75 days | about every 38 days |
| Unplanned breakdowns against other elevators in the same months | 0.88 times | 1.80 times |
| People stuck against other elevators in the same months | 1.76 times | 3.30 times |

Days mean days of being open. Measured against the other elevators, breakdowns came to 2.05 times what they were (range 1.69 to 2.58). 54 of the 66 got worse. People stuck: 1.87 times (1.33 to 2.56).

![Before and after](img/replaced-elevators.png)

**Escalators are the opposite.** The 48 replaced since 2024 have a quarter fewer unplanned breakdowns than before (0.74 times, 0.60 to 0.89).

**How we know it isn't luck.** We noticed the bad years only after a first count, and a pattern found by looking proves little. So we wrote down a new guess (at least 1.3 times) and then counted the 29 elevators reopened since December 2025, which we hadn't counted on their own before: **1.96 times** (1.37 to 2.66) for breakdowns, 1.79 (1.07 to 2.90) for people stuck. (Their first months had been part of one earlier curve of all years together.) A second program, written separately from the rules alone, gave the same numbers.

**What we tried to make it go away**
- Leaving out the first three months: still 1.96 times. It is not only teething trouble of the first weeks.
- Comparing with the old machine two years earlier: 1.73.
- Leaving out the 10 worst machines: 1.70 for breakdowns. For people stuck only 1.26 (0.92 to 1.79), so **that half rests on a few machines.** For the elevator in the middle of the list it was 1.26 times.
- Giving false replacement dates to elevators that were never replaced: 0.99, as it should be.
- 60 elevators opened since 2024 at places that had none before: 0.96 times the breakdowns of the others. So a new elevator doesn't have to fail more often.

**What speaks for the new ones.** Planned outages fell (0.71 times). All outages together, planned or not, are up by about a quarter (1.23, range 1.08 to 1.44), so part of the rise may be work that used to be planned. The new elevators are open 96.5% of the time; the old ones were open 97.7%. And an old machine can't run forever: this doesn't say that replacing them was wrong.

**Earlier years were different.** The elevators reopened from 2017 to 2021 did not get worse in their first year. After three years, 54 replaced elevators (all from before 2024) had about a quarter fewer breakdowns, but old ones that had been just as bad and were not replaced improved almost as much.

**What we can't see.** Why. The [City Reporter](https://www.thecityreporter.nyc/2026/10/23/mta-subway-elevators-161-yankee-stadium-station/) wrote in October about new elevators at one station; there the MTA named low voltage and old wiring. We don't know whether that explains the rest, whether the way of counting changed with the new machines, or how long people were stuck. All 66 are hydraulic elevators.

**What could be done with it.** Someone at the MTA can look up the cause of each of the 1,670 breakdowns in the first year; the public table gives only the number. If you depend on an elevator, check [its status](https://www.mta.info/elevator-escalator-status) before you leave, also when it is brand new.

Data: [each machine by month](https://data.ny.gov/d/rc78-7x78) (January 2015 to November 2026) and [the list of machines](https://data.ny.gov/d/94fv-bak7), read December 30, 2026. Replaced means: a new installation date at least two years after the machine first appears, after at least three months without service. Code: `code/augur/lifts.py` and `code/augur/liftcheck.py`; results: `results/lifts_summary.json`. Plan with the guesses made before each count: [plans/lifts.md](../plans/lifts.md).
