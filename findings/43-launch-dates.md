# "Launch set for Tuesday." Will the rocket go that day?

**In plain words.** We took archived copies of a public launch schedule and compared every listed day with the day the rocket really flew.

- **Two to three days ahead it is a coin flip.** 50% fly on the listed day. The day before it is 57%, and on launch day itself still only 72%.
- **A week ahead, 4 in 10.** But 87% fly within seven days of that date.
- **Launches do not come early.** Of the missed dates, at most 8% were missed because the rocket flew before the listed day.
- **A delay is usually short.** Half of the slips seen 4 to 7 days ahead are over within three days. One in seven takes more than 11 days.
- **An old record is a bad guide.** Our own forecast, built on how each rocket had done in past years, was worse than a plain table. Rocket companies change too fast.

![Launches on the listed day and within a week of it. Launch day 72 and 97%; the day before 57 and 93%; 2 to 3 days ahead 50 and 91%; 4 to 7 days 41 and 87%; 8 to 14 days 32 and 80%; 15 to 30 days 32 and 75%; 31 to 60 days 17 and 55%; 61 to 120 days 18 and 29%](img/launch-dates.png)

**What to do with it.** If you travel to see a launch, plan for a week and not for a day. Book things that can be changed. Decide on the last drive the evening before, and expect to go home without a launch about four times in ten.

## By how far ahead

Copies from January 2023 to October 2026. Each mission counts once in each row.

| You look | Missions | Flew on the listed day | Within 1 day | Within 7 days |
|---|---|---|---|---|
| on launch day | 112 | 72% | 88% | 97% |
| the day before | 166 | 57% | 75% | 93% |
| 2 to 3 days ahead | 236 | 50% | 68% | 91% |
| 4 to 7 days | 254 | 41% | 59% | 87% |
| 8 to 14 days | 164 | 32% | 51% | 80% |
| 15 to 30 days | 88 | 32% | 45% | 75% |
| 31 to 60 days | 47 | 17% | 26% | 55% |
| 61 to 120 days | 17 | 18% | 18% | 29% |

Within the last week Soyuz kept 86% of its dates, Falcon 9 52% and Electron 53%. Starlink flights were not more punctual than other Falcon 9 flights.

## The test

The [plan](../plans/launch-dates.md) was written before any date was compared with a launch. We practiced on copies of 2014 to 2022, wrote eleven claims, and opened 2023 to 2026 once. **Six held at first, five after a correction.**

| Claim | First count | Corrected | |
|---|---|---|---|
| Launch day 68 to 86%, the day before 57 to 77% | 76; 62% | 72; 57% | held |
| 4 to 7 days ahead 43 to 63%, 8 to 14 days 36 to 58% | 44; 35% | 41; 32% | **failed** |
| 15 to 30 days ahead 28 to 50%, 61 to 120 days 12 to 34% | 33; 18% | 32; 18% | held |
| The share falls from each row to the next | yes | not in the last row | **failed** |
| At most 8% of the misses are early | 8% | 8% | held |
| Half of the slips from 4 to 7 days ahead take 2 to 7 days; at least 15% more than 11 | 3 days; 14.9% | 3 days; 14.2% | **failed** |
| Best and worst rocket at least 30 points apart in the last week | 33 | 34 | held |
| Electron at least 15 points worse than the others | 3 | none | **failed** |
| A date that moved in the last week is kept less often, by 3 points or more | 10 | 4 | held |
| Our forecast at least 3% better than the table by days ahead | **5% worse** | **4% worse** | **failed** |
| What we say and what comes differ by 12 points at most | 14 | 13 | **failed** |

**The correction.** Another AI did a blind second count from the same pages. It counted 57.1% for the day before, we had 62%. Its report named the trap: a listing like "January 8/9" means one moment, January 8 in America and January 9 in world time. We had also accepted a launch a full day later. With that fixed we get 57.2%. Its other rows are a little lower than ours, because it takes the first copy in each row and we take the one nearest the middle; with the last copy it gets 47% for 4 to 7 days ahead.

**Why the forecast failed.** Electron kept 21% of its dates in our practice years and 53% in the exam. Falcon 9 went from 45 to 52%. Whoever learned from the past gave both too little. A record of only the last twelve months, tried afterwards, was no clear gain either. So use the table.

## What this does not say

- The schedule is one news site's. Others may be quicker with changes.
- Only listings with a day count. "March" or "to be announced" was more than half of all entries, and those are less certain still.
- Chinese launches are mostly not listed ahead.
- From October 29, 2026 the archived pages are empty shells, because the site changed its technique.

## Details

Sources: archived copies of the [Spaceflight Now launch schedule](https://spaceflightnow.com/launch-schedule/) in the [Internet Archive](https://web.archive.org/), and [Jonathan McDowell's launch log](https://planet4589.org/space/gcat/). Code: [`launchslip.py`](../code/augur/launchslip.py). Tables: [`launchslip_exam.json`](../results/launchslip_exam.json) (corrected), [`launchslip_exam_first.json`](../results/launchslip_exam_first.json), [`launchslip_table.json`](../results/launchslip_table.json).
