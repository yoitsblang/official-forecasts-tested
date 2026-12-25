# F319: "Power back by 6 PM." Is it?

Written December 25, 2026, 9:46 AM. Seen so far: one snapshot of each archive (to learn the column names) and their first and last day. No promise has been compared with an outcome.

## Question
Pacific Gas and Electric (PG&E, northern California, 5.5 million electric accounts) shows every outage on a map with an estimated time of restoration. 1. How often is the power back by the first time given, and by the time shown at any moment? 2. If not, how much longer? 3. Can a simple forecast from what the map shows (cause, hour, customers, time out so far, how often the time moved, how many other outages are open) do better than the company's own time?

## Data
- github.com/simonw/pge-outages-pre-2024: copy of the outage list about every ten minutes, June 2019 to April 2022 (66,020 versions; start, estimate, automatic estimate, crew status, cause, customers, place).
- github.com/simonw/pge-outages: February 2024 to today, only the outages shown at a single point (17,008 versions, other layout).

## Definitions
- **Outage:** one outage number. It begins at the start time given. It is **over** when its number is no longer in the list and does not come back; the moment lies between the last copy with it and the first without. Where the archive has a hole of more than two hours at that moment, the outage is not used.
- **First promise:** the first estimate shown, and the time of the copy that shows it. Only promises at least 30 minutes ahead count.
- **Kept:** over by the promised time (within the uncertainty of the copies: both bounds are given). **Close:** over within one hour of it, either side.
- Main table: outages first seen within one hour of their start, so that old ones that were on the list when the archive began don't count.
- One vote per outage; second table with one vote per customer.
- Planned shutoffs for fire weather (October 2019, 2020) and planned work are counted apart.

## Split
Practice: June 2019 to December 2020. Exam: January 2021 to April 2022, and February 2024 to December 2026. Rules and claims are committed before the exam is opened, once.

## Forecast
From the map alone, as of the moment of the first promise: time until over. Judged against (a) the company's time, (b) the company's time corrected by the usual miss for its cause, (c) the usual length for the cause and hour. Error in minutes (middle) and score of a full set of chances (within 1, 2, 4, 8, 12, 24 hours).

## What could fool us
- An outage can leave the list because it is split or renumbered, not because the power is back. Check: a new number at the same place within minutes.
- The company knows more at some moments: an estimate set after the power is back looks perfect. So the first promise is judged, and later ones by how far ahead they were given.
- Estimates that are round defaults ("automatic") against ones set by a crew: apart.
- Clock: start times are in UTC seconds; the time of a copy is the time of the commit.
- One company, one state.

## Practice, June 2019 to December 2020 (written 9:54 AM, exam not opened)
125,072 outages (not planned, no fire-weather shutoff, on the map within an hour of the start, end known). 98,790 of them at a single customer.

| | outages | promised wait, middle | over by the first time | within an hour of it | more than 2 h late |
|---|---|---|---|---|---|
| one customer | 98,790 | 2.8 h | 74% | 28% | 12% |
| 2 to 99 | 20,697 | 2.9 h | 65% | 24% | 21% |
| 100 to 999 | 4,450 | 2.9 h | 59% | 18% | 29% |
| 1,000 or more | 1,135 | 2.9 h | 55% | 17% | 36% |

- **Changed on the way (before the exam):** one larger outage in six has a new number starting within 300 m around the time it leaves the list (in one of ten the new one is younger, so it carries on); those are followed on (`link`). Without this step the company looks better than it was (64% instead of 59% at 100 or more, 57 instead of 55% at 1,000 or more).
- More than one customer: month by month 57 to 68%, all together 64%. Still out at the promised time: 22% are over within one more hour, 36% within 2, 55% within 4, 78% within 8, 88% within 12, 97% within 24.
- A time that was moved holds no better than the first: 57% for the second, 59% for the third. 97% of the moves go later.
- Our forecast (trained June 2019 to February 2020, tried September to December 2020): squared error over eight marks 6% below a table by cause and promised wait, half that of the company's time taken literally; middle miss 0.84 h against 1.70 h.

## Newer archive (only its layout was looked at)
Its times are local times written as if they were UTC (first seen "7 to 8 hours after the start"); they are put right by the time zone. It holds only outages shown at a single point: 41,000 of 46,000 from February to April 2024, after that 100 to 300 a month. It is used for February to April 2024, single customers, as a second look at one figure only.

## Claims
1. More than one customer, January 2021 to April 2022: 58 to 70% over by the first time shown.
2. 1,000 customers or more: 45 to 62%.
3. One customer: 69 to 79%.
4. Still out at the promised time (more than one customer): 28 to 45% are over within two more hours.
5. A second time, after the first was moved, is kept less often than first times.
6. Our forecast beats the table by cause and promised wait by at least 3% in squared error, for all outages and for those with more than one customer.
7. Its middle miss is at most 65% of the company's.
8. February to April 2024, one customer: 60 to 85% over by the first time.

## Exam (tables opened 9:54 AM, forecast 9:55 AM, December 25, 2026)
123,763 outages from January 2021 to April 2022.

| Claim | Result | |
|---|---|---|
| 1. More than one customer: 58 to 70% | 65.6% (29,069) | held |
| 2. 1,000 or more: 45 to 62% | 52.7% (1,165) | held |
| 3. One customer: 69 to 79% | 76.1% (94,694) | held |
| 4. Late ones over within two more hours: 28 to 45% | 34.0% | held |
| 5. A second time is kept less often than a first | 56.8 against 65.6% | held |
| 6. Forecast at least 3% better than the table by cause and promised wait | 7.1% all, 8.3% more than one customer | held |
| 7. Its middle miss at most 65% of the company's | 0.91 against 1.92 hours (47%) | held |
| 8. February to April 2024, one customer: 60 to 85% | 84.9% (27,890) | held, at the edge |

Honest about 7: the plain table does as well there (1.04 hours; for more than one customer 1.36 against our 1.38). The company's times are cautious for small outages, so anything that halves them wins on the middle.

## After the exam (10:00 AM)
- **Three ways to count** (`official.py`, `three.json`; 115,744 outages with an automatic time, weighted by customers): back by the first automatic time 58%; by PG&E's own measure 74% (82% if early returns before a hand-set time also count); back by the last time shown 95%. PG&E's measure is defined in its EPSS metric summary of December 2022, page 5: customers restored "prior to the auto ETOR or within 2-hours of the first manual update". Its chief operating officer spoke of "more than 91% accuracy systemwide" in December 2025.
- A time counts as set by hand here when the automatic field is empty. That is our reading of the archive, not PG&E's documentation.
- Real wait against promised wait, more than one customer: half over after 0.62 of it, 80% after 1.9 times, 90% after 3.2 times.
- Checks in `checks.json`: 65 to 69% whichever way the cases are chosen.

## Two more companies (written 10:08 AM, December 25, 2026; only the layout of a few copies was read, no outcome)
Is this only PG&E? Two more public copies of outage maps, both still running:
- **Nova Scotia Power** (Canada, about 550,000 customers): github.com/danp/nspoweroutages, every ten minutes since December 26, 2020.
- **Rocky Mountain Power** (Utah, Idaho, Wyoming, about 1.2 million): github.com/richardsondev/rmp-outages, every 15 minutes since August 19, 2023.

Neither gives an outage number. **Same outage** = same start time and, from one copy to the next, a place within 5 km. Groups of outages drawn as one mark: Nova Scotia lists what is inside (used), Rocky Mountain does not (left out; an outage that disappears while such a mark appears within 5 km has no known end). Nova Scotia hides numbers below five customers, so the main group for all three companies is **five customers or more**. Planned work is left out where the cause says so. The time an outage was last seen is the last copy taken before the change, whether or not the list had changed in between. Everything else as above, all years, January 2021 (Nova Scotia) and August 2023 (Rocky Mountain) to December 24, 2026.

Claims, for each of the two companies, five customers or more:
A. 50 to 80% are over by the first time shown (PG&E: about 65%).
B. With 1,000 customers or more it is at least 5 points less than with 5 to 99.
C. A second time, after a move, is kept less often than a first.
D. The last time shown is kept by at least 85% (PG&E 95%).
E. Half are over after 0.4 to 0.9 of the promised wait, 80% after 1.2 to 2.6 times, 90% after 1.8 to 4.5 times (PG&E 0.6, 1.9, 3.2).
F. The rule of thumb "twice the promised wait" is right for 72 to 90%.

## Correction (10:20 AM, before anything was public)
The blind recount (own code, raw files) agrees on every whole-outage number: with the same rule for changed numbers 75.8/65.3/58.6/51.2% against our 76.1/65.6/59.9/52.7% (one, more than one, 100-999, 1,000+), second times 57.3 against 56.8%, moves later 95 against 95%. Two things it showed:
1. **"By customers 58%" was wrong.** Large outages come back in sections; the count of customers falls before the number disappears. Followed copy by copy with hand-overs (`augur/poweron3.py`): **84% of customers back by the first time** (practice years 83%, bounds 83 to 85%, with every possible move to other numbers 83%), PG&E's own measure **91%** (practice 90%), last time shown 96%. So the company's "more than 91%" can be reproduced. By size, customers back by the first time: 75/70/77/90%.
2. Outages are swallowed by bigger ones nearby. Following that too, 63% instead of 66% of outages with more than one customer are over by the first time.
These numbers were not claims. The eight claims are about whole outages and stand.

## The two companies, opened (10:21 and 10:29 AM; claims were committed 10:08, 7e11b76)
| | PG&E (for comparison, more than one customer) | Rocky Mountain Power | Nova Scotia Power |
|---|---|---|---|
| Outages with 5 or more customers | 29,069 | 13,049 | 23,027 |
| Middle promised wait, hours | 3.1 | 3.1 | 4.8 |
| Over by the first time | 66% | 75% (74 to 76) | 80% (79 to 82) |
| 5 to 99 / 100 to 999 / 1,000+ | 67 / 60 / 53 | 73 / 79 / 88 | 83 / 79 / 74 |
| Second time | 57% | 71% | 74% |
| Last time shown | 95% | 82% | 94% |
| Real wait / promised, 50 / 80 / 90% | 0.6 / 1.9 / 3.2 | 0.56 / 1.19 / 1.79 | 0.37 / 1.00 / 1.65 |
| Over by twice the promised wait | | 92% | 92% |

Claims. Rocky Mountain: A and C hold; B, D, E, F fail. Nova Scotia: B, C, D hold; A (by a hair), E, F fail. Six of the seven misses are in one direction (Rocky Mountain D is the exception): **both companies are better than PG&E made me expect.** What holds in all three: a second time holds less often than a first.
Checks: Rocky Mountain, pieces with the same start within 30 km followed: 71% (1,000+ still 80%); Nova Scotia, outages followed by a new mark within 1 km with at least half the customers: 4%, so 78 to 80%.
A blind second count is running; nothing about these two is public before it.

**Second count (blind, 11:00 AM):** Rocky Mountain 76.1% (15,691 outages), Nova Scotia 82.4% (21,837); sizes in the same direction as ours (74/81/88 and 84/81/76); second time 72 and 77%; twice the wait 92 and 93%. Customers back by the first time: 91% and 81%. It counts an outage that vanishes and returns with the same start as one (6% of outages), and links up to 10 km in Nova Scotia. Traps found: Nova Scotia rewrites start times (4%, one to two points), bursts where many marks vanish at once, a hole in July 2023; Rocky Mountain merges marks closer than 1.6 km, our 5 km rule drops more than needed (74 to 77% with them); its share falls from 80% (2023) to 71% (2026) in both counts.
