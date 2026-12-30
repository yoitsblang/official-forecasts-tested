# F606. When the New York subway replaces an elevator, does it break less, and do fewer people get stuck?
Plan written 05:11 PM, December 30, 2026, before any outage, entrapment or availability figure was looked at. Seen before: the columns, two sample rows of the tables, the replacement dates and the months out of service (needed to find the cases), and from a web search that others counted 1,268 entrapments in 2025.

**Data.** data.ny.gov rc78-7x78 (each machine, each month since January 2015: outages planned and unplanned, entrapments, hours open) and 94fv-bak7 (inventory with the latest installation date).
**A replacement.** The latest installation date lies at least 24 months after the machine's first month in the table, and the machine had no open hours for at least 3 months just before it. 
**Before.** The last 24 months with open hours before the closing. **After.** Year 1 = months 1 to 12 after the month of reopening, year 2 = 13 to 24, year 3 = 25 to 36.
**Compared with others.** For every month, the rate per 1,000 open hours of all machines of the same type that were not replaced within the span used. Expected number = that rate times the machine's own hours. Effect of year k = (counted/expected after) / (counted/expected before), over the same machines before and after. Ranges: machines drawn again 1,000 times, by station.
**Guesses** (chance from our own record of first guesses)
- A. Elevators, year 1: unplanned outages at least 0.9 times those before. A new elevator hardly breaks less. (57%)
- B. Elevators, year 1: people stuck at least 1.0 times those before. (67%)
- C. Elevators, year 3: unplanned outages at most 0.8 times those before. (57%)
- D. The open hours a replaced elevator gains per year in years 2 and 3 are less than a tenth of the hours it was closed for the work. (57%)
- E. Escalators gain more than elevators: a lower number for unplanned outages in year 1. (67%)
**Trying to break it.** False dates given to machines never replaced (must give about 1.0); months 25 to 48 before as the "before" (a machine may be at its worst just before the work); counts per calendar month instead of per open hour; without the machines run by third parties; without 2020 and 2021; the median machine instead of the sum; a second count by somebody with the rules only.
**What it can't show.** Why a machine was chosen, whether the old one could have gone on (parts, safety rules), whether reporting changed, how long people were stuck. An old machine has to be replaced some day; the question is what riders can expect afterwards.

## Results of the main count, December 30, 2026
126 elevators and 86 escalators were replaced. "Effect" is the number after against before, both measured against the other machines of the same type in the same months.
- Elevators, unplanned outages: year 1 1.13 (0.86 to 1.45), 91 machines; year 2 0.77 (0.60 to 1.03); year 3 0.76 (0.58 to 1.03), 54 machines.
- Elevators, people stuck: year 1 1.38 (1.00 to 1.88); year 2 1.20 (0.74 to 2.03); year 3 1.28 (0.85 to 2.03).
- Escalators, unplanned outages: year 1 0.64 (0.53 to 0.75); year 3 0.74 (0.57 to 0.89).
- Open hours, 54 elevators with three years seen: 94.4% before, 95.4% after. Closed 5,966 hours for the work on average, 85 hours a year gained.
Guesses: A held (1.13, at least 0.9). B held (1.38, at least 1.0). C held narrowly (0.76, at most 0.8). D held (85 against 5,966). E held.
**Breaking it.** Never-replaced elevators that had been just as bad before came to 0.82 (0.77 to 0.89) in year 3 without any replacement, so most of the year 3 gain is not the new machine's. The middle machine is 1.17 for outages and 0.87 for people stuck: a few bad machines carry the second figure (ten machines have 40% of the cases). Without the machines reopened in 2019 to 2021 year 1 is 1.55 (1.30 to 1.94).

## Second part, rule written 05:13 PM, December 30, 2026, after seeing the split by year and before counting any machine reopened since December 2025
Seen, and chosen after the fact: elevators reopened in 2024 and 2025 (37 with a full year) had 1.94 times the unplanned outages (1.54 to 2.46) and 1.78 times the people stuck (1.24 to 2.69); those of 2017 to 2021 did better than before. A split found by looking proves nothing by itself.
**Untouched test.** Elevators reopened from December 2025 on, never counted so far because they lack a full year. Window: all months after the month of reopening up to November 2026, at least 2. Same measure, same "before".
- F. Unplanned outages: at least 1.3. (57%)
- G. People stuck: at least 1.2. (57%)
- H. Escalators reopened in the same time: below 1.0. (67%)
If F fails, the finding is only "no clear gain in year 1", and the split by year is reported as something seen, not shown.

## Result of the untouched test, December 30, 2026
29 elevators reopened December 2025 to September 2026: unplanned outages 1.96 (1.37 to 2.66), 21 of 29 worse; people stuck 1.79 (1.07 to 2.90), 14 of 27 worse. 17 escalators 0.86 (0.66 to 1.06). **F, G and H held.**
All 66 elevators reopened since January 2024, first year or what there is of it: unplanned outages 2.05 (1.69 to 2.58), 54 of 66 worse, 1.76 to 3.79 per 1,000 open hours; people stuck 1.87 (1.33 to 2.56), 0.55 to 1.10 per 1,000 hours, 34 of 63 worse. Planned outages fell (0.71).
**Breaking it** (`checks/recent.py`). Without the first 3 months 1.96; "before" two years earlier 1.73; without the 10 worst machines 1.70 for outages, but 1.26 (0.92 to 1.79) for people stuck, so that half rests on few machines; false dates on never-replaced elevators 1.01; the last year before closing was not unusually good (0.91). Open 97.7% of the time before, 96.5% after, others 97.7%. 60 brand new elevators at new places since 2024: 0.96 times the outages of others, so being new, or new monitoring, does not explain it alone. All 66 are hydraulic, at 25 stations.

## Blind second count (G316), December 30, 2026
Written from the rules alone: 66 elevators, 2.05 (1.66 to 2.60) and 1.87 (1.32 to 2.65); untouched 29: 1.96 and 1.79; escalators 0.74. Same main count. It added: all outages together, planned or not, 1.23 (1.08 to 1.44 in our count), so part of the rise may be work labelled differently; leaving out any one station gives 1.89 to 2.14; before 2024 the first year came to 0.84.

## Correction, December 30, 2026
The second part says the machines reopened since December 2025 had never been counted. Not quite: one curve drawn before that rule was written (breakdowns by month since reopening, all years together) had their first months mixed in. They were not shown or counted on their own until the rule stood.
