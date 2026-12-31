# F615. When a building skips its elevator's yearly test, what happens next? (New York City)

Written December 30, 2026, before any joined count. Seen so far: totals of missed-test violations per round, totals of elevator complaints per year, and how old the last test on file is for all active elevators today (81,555 active; 403 with none, about 300 with the last one from 2017 or earlier).

**Data (New York City Open Data).** Missed yearly tests: DOB Safety Violations 855j-jady, type FTF-VT-CAT1-CO (rounds 2018 to 2025; the housing authority's and the "NJ" ones are left out). Elevators: the city's device table, saved today, status Active, type Elevator. Complaints: DOB complaints eabe-havv, categories 6S and 6M (elevator not working). Homes per building: PLUTO.

**Unit.** A building (BIN) with at least one active elevator. "Skipped" in round Y: at least one of its active elevators has a violation for round Y.

**Time order.** A broken elevator can't be tested, so a skipped test may be the result of a breakdown and not a sign of the next. So only complaints AFTER the violations of a round were issued are counted, for 12 months: round 2022 (issued by August 12, 2023): September 2023 to August 2024. Round 2023 (issued September 11, 2024): October 2024 to September 2025. Round 2024 (issued August 29, 2025): September 2025 to August 2026.

**Practice** on rounds 2022 and 2023, **exam once** on round 2024.

**Fair comparison.** Same group of homes per building (0, 1 to 19, 20 to 49, 50 to 99, 100 and more), same number of elevators (1, 2, 3 to 4, 5 and more), same number of complaints in the 12 months BEFORE the violation (0, 1, 2 to 3, 4 and more). Expected = rate of the not-skipped buildings in the same cell.

**Guesses**
- A. At least 300 elevators listed as active today have a missed-test violation for all eight rounds, 2018 to 2025. (50%)
- B. Buildings that skipped have more complaints per building afterwards than others with the same homes and elevators. (75%)
- C. Also with the same number of complaints before: at least 1.2 times as many. (45%)
- D. Of the buildings with an elevator from A, at least one in ten had an elevator complaint since January 2024, so somebody uses it. (50%)
- E (private, for repair firms). Ranking buildings by a model finds more buildings with 3 or more complaints in the next 12 months than sorting by last year's complaints: at least 1.15 times as many in the top 500. (35%)

**What would sink it:** C near 1.0, or C only from buildings without homes on file.

## Practice result (December 30, 2026) and a second question found on the way

Practice: buildings that skipped had 1.93 and 1.47 times the later complaints of others with the same homes and elevators (B holds). With the same number of complaints before it is 1.29 (1.08 to 1.52) and 1.11 (0.96 to 1.28), for buildings with homes in round 2023 only 1.02. So C fails in practice: the skipped test marks buildings that already have trouble, it adds no forecast. A: 492 elevators in 383 buildings, 42 of these (11%) with a complaint since 2024 (D holds, narrowly). E is dropped with C. The exam round 2024 is run once anyway for B and C.

**Second question.** Seen first, so it needs its own test: in 2025 the Department of Buildings' complaint file has 31% fewer elevator complaints than in 2024 (8,686 against 12,566), while calls to 311 about broken elevators rose (21,424 against 20,864), from more buildings (6,343 against 6,213). The waits for an inspection were at their longest then (median 78 days). Idea: while a complaint waits, new calls about the same elevator get no record of their own, so slow inspections make the complaint count FALL.

**Fresh test: 2010 to 2019**, 311 calls (76ig-c548, agency DOB, type Elevator) and complaint categories 63, 6S, 6M, none of it looked at before (only yearly totals of the categories).
- F. A call that comes while an earlier complaint at the same address waits for its inspection gets a new record (entered 0 to 3 days after the call) at most a third as often as a call with nothing waiting. (60%)
- G. Over the 40 quarters, the longer the median wait, the fewer records per 100 calls: rank correlation below minus 0.3. (50%)
- H. Over the same quarters, the longer the wait, the larger the share of calls that come while something waits: above plus 0.5. (70%)

## Results (December 30, 2026)

Exam, round 2024, one look: B 1.61 (1.38 to 1.89), C 1.30 (1.14 to 1.49), buildings with homes 1.42 (1.20 to 1.70). All three rounds with homes: 1.27 (1.13 to 1.43). A, B, C and D hold; C is weak in round 2023 (1.02 with homes). E was not run.
Fresh test 2010 to 2019: F fails (99 against 98 of 100: a waiting complaint made no difference), G fails (plus 0.19), H holds (0.63). So long waits alone don't shrink the count; the recording changed in September 2019. A second program, written from the rules alone (G324), got the same numbers.
