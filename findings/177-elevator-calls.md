# New York's file shows 31% fewer elevator complaints in 2025. But more people called

**In plain words.** When the elevator breaks, people call 311, and the Department of Buildings gets the complaint. The department publishes a file of the complaints it received. In that file elevator complaints fell by 31% from 2024 to 2025. In the 311 file, the calls behind them went up by 3%.

| | Calls to 311 about a broken elevator | Records in the department's file | Records per 100 calls | Half waited longer than |
|---|---|---|---|---|
| 2018 | 15,093 | 14,830 | 98 | 16 days |
| 2022 | 14,672 | 11,068 | 75 | 21 days |
| 2023 | 18,406 | 12,831 | 70 | 33 days |
| 2024 | 20,862 | 12,566 | 60 | 41 days |
| **2025** | **21,424** | **8,686** | **41** | **78 days** |
| 2026 (to December 27) | 25,134 | 11,780 | 47 | 34 days |

![Calls and records](img/elevator-calls.png)

**What happened.** Up to August 2019 practically every call got a record: 98 of 100, in good years and in bad ones. In the first week of September 2019 that changed. Since then many calls are closed with "reviewed this complaint and closed it" and don't show up. The department says so itself, in a note on the file: complaints that were closed administratively are not included. What the note doesn't say is how many that is now: more than half.

**Were these people ignored?** Mostly not. For about nine in ten of the closed calls the same address had an inspection within 180 days. They look like repeat calls about an elevator that was already waiting. (From fall 2024 to fall 2025, when waits were longest, it was about three in four.)

**Why it matters.** Whoever counts complaints in this file to see if elevators are getting better gets the wrong answer. 2025 looks like the best year and was one of the worst: the wait for an inspection was the longest of all years since 2010, and in four of ten cases it took more than 100 days. The number of addresses calling rose from 6,212 to 6,343, and to 7,353 in 2026. **Count the calls or the buildings, not the records.**

**The good news.** Waits have come down a lot. Half of the complaints from July to September 2026 were inspected within 31 days; a year earlier it was 105. (For those three months hardly any complaint is still waiting, so the number is fair.) That inspections had become slow [was shown by the State Comptroller in June 2026](https://www.osc.ny.gov/files/reports/osdc/pdf/gss-for-dob-june-26-approved.pdf); the department names staff and budget as the reason.

**Where we were wrong.** We first thought that long waits alone make the count fall, because new calls pile onto an open complaint. So we wrote that down and tested it on 2010 to 2019. It failed. Waits were long then too (a median of 49 to 66 days from 2010 to 2015), and still every call got its record. It took the change of September 2019.

**Written down for 2027** (December 30, 2026): 26,000 calls (22,500 to 30,000) and 50 records per 100 calls (40 to 65). [Our list](../results/skippedtests_sealed_F615_2027.csv)

A second program, written separately from the rules alone, got the same numbers.

**Corrected January 1, 2027.** The table said 31 days for 2026. That was the middle of the complaints already inspected and left out the 12% still waiting, most of them from the last weeks. Counting them as well gives 34. A year ago the same mistake would have made the last quarter of 2025 look like 8 days; it turned out to be 67.

"Wait" means days from the complaint to the inspection date in the file, which is the last inspection before it was closed; there may have been an earlier try. Data, read December 30, 2026: 311 calls [since 2020](https://data.cityofnewyork.us/d/erm2-nwe9) and [2010 to 2019](https://data.cityofnewyork.us/d/76ig-c548), [DOB Complaints Received](https://data.cityofnewyork.us/d/eabe-havv), categories 63, 6S and 6M. Code: [elevcalls.py](../code/augur/elevcalls.py), plan: [PLAN.md](../plans/skippedtests.md). The department has not been asked for its view.
