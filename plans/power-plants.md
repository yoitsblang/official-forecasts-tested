# When will a planned power plant really switch on? Plan, written before the exam

Written December 24, 2026, 16:34 UTC (time of the commit), before any forecast was scored on a list from December 2019 or later.

## Question
Every month the U.S. Energy Information Administration (EIA) prints a list of all planned generators of 1 megawatt or more, each with the month its developer says it will start. How likely is each one to be running within 12, 24 and 36 months, and does a forecast built only from the older lists beat (a) the developer's own date and (b) a simple table?

## Data
- EIA-860 yearly survey, 2001 to 2014 (state on December 31), and EIA-860M monthly lists, March 2015 and July 2015 to November 2026. Raw copies: PUDL archive on Zenodo and eia.gov.
- One row = one generator in one list. Outcome = the operating month EIA gives in its newest file. A unit that never started counts as "not started".
- Units already overdue by more than 12 months in a list are left out. Three units changed number when they started (same plant, kind and size) and were joined.
- For training, the tables and the records, a start counts only from the month a file first showed it.

## Rivals
1. The developer's date (due within h months = will be running within h months).
2. The table: share of units that made it, by stage (planned or waiting for permits, approved, building, more than half built, testing) and months to go, from the 5 years before (12 months) or 7 years (24 and 36 months).
3. The same table pulled toward each kind of plant ("card"), shown beside it.

## Ours
Boosted trees on month-by-month chances (13 stretches up to 5 years), five seeds averaged, trained on the 12 years before each list, refitted for every list. Facts used: months to go, stage and time in it, size, plant's and owner's total, units at the plant, time on the list, number and size of date changes, recent record of that kind of plant, owner's record, state, sector, month of the year. All settings were chosen on lists up to December 2018 and are frozen in `augur/plantdates.py`.

## Seen before the exam (disclosed)
- Lists to December 2018 with outcomes to December 2019: 12-month squared error .135 against .156 (table) on 2015-2018 lists and .161 against .200 on 2006-2014; 24 months .138 / .163; 36 months .153 / .166.
- The national total was NOT better there: off by 4.0 GW against 3.4 for the developers' plan and 3.9 for the plan cut by the usual share. No claim is made on totals.
- Shares of the 2019 list (made in 12 months: 55% of units, 58% of megawatts) and of the 2001-2019 lists after 3 and 5 years were seen in a data check, without any forecast.
- Published by others: plan against built for 2017 and 2020-2025 (EIA; Munim, Inc.), and the falling share that starts in the month planned.

## Exam: one look
24 lists: December 2019, then every third month to September 2025. A question is scored only if it could be followed to its end by November 2026 (12 months: lists to September 2025; 24: to September 2024; 36: to September 2023). Units due within the question's horizon only.

Claims
1. 12 months: squared error at least 5% below the table's, counting each unit once and also each plant once; the 95% range (whole plants redrawn) stays above zero.
2. 24 months: the same.
3. 12 months, weighted by megawatts: below the table's.
4. The 100 weakest promises in each list (5 MW or more, due within 12 months): ours hold more real misses than the 100 latest dates and than the table's 100.
5. Months of error (capped at 36, lists followed for 36 months): ours below the developer's date and below the table's middle value.
6. Honest level: average chance given for 12 months within 6 points of what came.
7. Placebo (everything but stage, months to go and kind dealt out at random): loses at least half of our lead over the table.

Reported without a claim: 36 months, by year, kind and stage, national totals, the calendar years, and the gas plants on today's list against those of 2001.

If claims 1 and 4 both hold, an independent rebuild follows before anything is made public. If not, it stays private and is reported as a miss.

## Said with it
The list of month t is printed about four weeks after the month ends, so part of the first month or two has passed for everyone alike. Units at one plant are not independent. A plant that is late is not a bad plant. No company is ranked or named as unreliable.

---

# Result (added after the exam; the text above is unchanged)

One look on December 24, 2026, 16:39 UTC. **Seven of seven claims held.** 24 lists, 18,981 listings due within a year, 4,781 units, 3,886 plants.

| Claim | Result |
|---|---|
| 1 | .1569 against .1793, 12.5% lower by unit (10.1 to 14.8), 11.4% by plant (9.3 to 13.3) |
| 2 | .1226 against .1473, 16.7% (13.6 to 19.9), by plant 15.4% (12.7 to 18.1) |
| 3 | .1628 against .1774, 8.2% (5.2 to 11.1) |
| 4 | 2,045 misses of 2,400; latest dates 1,754; table 1,938 (1,921 with ties broken fairly) |
| 5 | 4.5 months; developer 9.0; table 5.4. Among units that came within 36 months a tie: 5.8 against 5.9 |
| 6 | said 65.2%, came 60.6% |
| 7 | placebo .1698 against .1555 ours and .1765 table on six lists: 68% of the lead lost |

No claim, reported: 36 months 18.4% lower. National total of everything that starts within a year: ours off by 5.5 GW, the plan cut by the usual share 3.6, the plan 8.8. Listed units only: ours 2.6 / 3.1 / 3.6 GW at 1 / 2 / 3 years, table 3.2 / 3.5 / 2.7, promises 22 / 43 / 50.

Corrections found afterwards
- 87 units had gone on under other numbers (split or renumbered). Joined by the rule in `follow()`: 11.6% by plant instead of 11.4% (`mended.json`). The stored list for 2027 uses the joined data.
- "Outcome = the operating month in the newest file" should read: in the last file that shows the unit. 50 units ran and later vanished from the files.
- "About four weeks" is right only since spring 2022; before that a list came out seven to eight weeks after its month.
- The placebo left the recent record of each kind of plant (`rec6`, `rec12`) in place, which the plan did not say. With those dealt out too, 95% of the lead is lost (checked by the independent rebuild).

Independent rebuild (own code, blind): same counts; own untuned model 7.4 / 9.7 / 11.5% below its own table; our forecasts 11.6 / 14.4 / 17.4% below that table; built from files no newer than each list 12.3%; December lists only 11.7%; each unit once 9.4%. No leak that matters.

Stored: `ledger/world2027/plants_2026-11.json` (a9981c7ba6f4), 16:57 UTC. Score with `python -m augur.plantdates settle` once the files of November 2027, 2028 and 2029 are in.
