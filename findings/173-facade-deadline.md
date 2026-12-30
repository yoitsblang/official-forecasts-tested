# We expect about 2,300 tall New York buildings to miss the facade deadline on February 21, 2027. The number is written down seven weeks ahead

**In plain words.** Every building in New York City with more than six stories must have its outside walls checked by an engineer or architect in each round, so that nothing falls on the people below. For buildings on blocks ending in 4, 5, 6 or 9 the report is [due by February 21, 2027](https://www.nyc.gov/assets/buildings/pdf/facadecycle-sn.pdf). No report [costs $5,000 a year, a late one $1,000 a month](https://www.nyc.gov/site/buildings/safety/facade-fees-penalties.page). They have had two years.

As of December 30, 2026, 1,988 of 6,369 buildings had sent their first report. **4,381 had not.**

**What happened every other time.** We looked at the same day before the last six deadlines:

| Deadline, February 21 of | Buildings | Filed by December 30 | Filed in the last 53 days | Missed the deadline |
|---|---|---|---|---|
| 2017 | 5,082 | 1,319 | 1,936 | 1,827 (36%) |
| 2018 | 4,155 | 1,461 | 1,285 | 1,409 (34%) |
| 2019 | 4,158 | 1,594 | 1,255 | 1,309 (31%) |
| 2022 | 5,791 | 1,291 | 2,269 | 2,231 (39%) |
| 2023 | 4,671 | 1,193 | 1,703 | 1,775 (38%) |
| 2024 | 4,663 | 1,717 | 1,528 | 1,418 (30%) |
| **2027** | **6,369** | **1,988** | about 2,090 | **about 2,290 (36%)** |

![Six past deadlines and our forecast](img/facade-deadline.png)

**A rule of thumb for owners and engineers:** of the buildings that haven't filed by New Year, about half miss the deadline. It was between 48% and 52% all six times. And of those that do make it, three to four in ten file in the very last week.

**Our forecast, written down on December 30, 2026:** 2,292 buildings will miss it, somewhere between 1,900 and 2,680. We built it on the deadlines of 2017 to 2022 and then tested it on two it had never seen. For 2023 it said 1,771 and it was 1,775. For 2024 it said 1,441 and it was 1,418. To be fair, simply taking half would have come almost as close (1,739 and 1,473).

**Who misses.** Buildings that were late or didn't file the last time: 65% and 66% missed again in 2023 and 2024. Those that were on time: 43% and 40%. With the date and result of the last report and a few other things added, the forecast can tell more: of the fifth it was most worried about, 82% and 81% missed; of the fifth it was least worried about, 29% and 30%.

**What we got wrong.** We guessed that those who missed the last deadline miss again twice as often. It is one and a half times. And we guessed that this round is behind the one of 2022. It is ahead: 31% had filed by December 30, against 22% then, in the pandemic.

**What we can't see**
- A missing report isn't a loose brick. We say nothing about how safe a wall is.
- Some reports with a late date may have been sent in time, sent back and sent again. And some buildings are gone or no longer tall enough. If we excuse every such case, 41% to 47% of those left on December 30 still missed, not 48% to 52%.
- [Local Law 49 of 2025](https://www.nyc.gov/assets/buildings/local_laws/ll49of2025.pdf) lets the city stretch the time between checks to 6 to 12 years, and a new rule is being worked on. On December 30, 2026 the city's notice still gives February 21, 2027. If the city moves the date, our forecast doesn't count.

**What could be done with it.** If your building is on one of these blocks and you haven't booked an engineer, January is better than the last week. For the city: a reminder now to the buildings that were late the last time would reach the ones most likely to miss.

We'll count on or after March 7, 2027, and give the result here, right or wrong. February 21 is a Sunday, so we'll also give the number through Monday.

A second program, written separately from the rules alone, gave the same numbers for the six past deadlines, and its own simple forecast is 2,300. Data, read December 30, 2026: [facade filings of the Department of Buildings](https://data.cityofnewyork.us/d/xubg-57si). The group is every building with an entry in the round before. No building, owner or engineer is named. Code: `code/augur/facades.py`; results: `results/facades_exam.json`. Plan with the guesses made before each count: [plans/facades.md](../plans/facades.md).
