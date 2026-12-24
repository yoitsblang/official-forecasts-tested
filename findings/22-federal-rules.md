# When will a federal rule really come out? One date in seven is kept

**In plain words.** Twice a year US agencies publish a [calendar of the rules they are writing](https://www.reginfo.gov/public/do/eAgendaMain), with the month in which each next step, a proposal or a final rule, is meant to be printed. Businesses, hospitals, states and reporters plan by it. We compared every edition since 1995 with what the [Federal Register](https://www.federalregister.gov) really printed, and built a forecast from the record.

- **About 14% of the dates are kept.** That is for the 18 calendars from fall 2016 to September 2025: 39,503 dated listings. In no year since 1995 was it more than 21%.
- **Less than half (47%) are printed within two years of the calendar.** The typical promise is about four months ahead.
- **The sign to look at is free: how often has the date moved before?** Never moved: 45% are out within a year. Moved five times or more: 13%.
- **The other sign: is it at the White House?** Rules under review at the [White House rules office](https://www.reginfo.gov/public/do/eoReviewSearch) came out within a year in 77% of cases, those not sent there yet in 30%.
- **A forecast from these records beats the calendar.** From each calendar we took the 200 rules with the earliest dates and the 200 our forecast was surest of. Within six months 1,546 of the agencies' 3,600 were out, and 2,475 of ours.

![Share of rules printed on time or with extra months, and share printed within a year by how often the date had moved](img/federal-rules.png)

**What the calendar is for.** Agencies say themselves that the dates are goals, and a rule can wait for good reasons: comments, courts, a new government, a better idea. Late is not the same as bad, and early is not the same as good. The point is narrower: the printed month should not be read as a forecast.

## A table to use

For a rule that is not at the White House rules office, the share printed within a year of the calendar:

| Date moved later in earlier calendars | Proposal due | Final rule due |
|---|---|---|
| never | 33% | 53% |
| once | 26% | 40% |
| twice | 21% | 31% |
| 3 or 4 times | 17% | 21% |
| 5 times or more | 10% | 14% |

On the rules office's desk: 77%. Cleared by it and not printed yet: 59%.

## Rules people know

| Rule | What the calendar said | Our chance | What happened |
|---|---|---|---|
| Ban on formaldehyde in hair straighteners, proposal (FDA) | April 2024, then July 2024, September 2024, March 2025, December 2025 | **5 to 19% within a year**, each time | none of the five was kept |
| Safety standards for e-cigarettes, proposal (FDA) | a date in 14 calendars, 2018 to 2024 | **1 to 7%**, each time | not printed |
| Explosives rules after the law of 2002, final (ATF) | a date in 39 calendars since 2003 | **1 to 3%** each time, 2017 to 2024; 8% in July 2026 | printed September 25, 2026 |
| Patient access to health records (HIPAA), final | a date in 9 calendars, from October 2022 to August 2026 | 1 to 12% in seven of the first eight (35% once), **70%** in the ninth, July 2026 | printed November 19, 2026 |
| Overtime pay, final (Labor) | April 2024 | 70% | printed April 26, 2024: **the agency was exactly right** |
| Ban on menthol cigarettes, final (FDA) | March 2024 | 73% | never: [withdrawn in January 2025](https://abc17news.com/cnn-health/2025/01/24/trump-administration-withdraws-proposed-menthol-ban/). **Our miss** |
| Immigration appeals without a written opinion, final (Justice) | May 2019 | 1% | printed July 2, 2019. **Our miss** |

## The test

The [plan](../plans/federal-rules.md) with six claims was stored before the forecast was scored on any calendar after spring 2016. It was then run once. For each calendar the forecast was trained only on what was known on the day it came out. All six held.

| Claim | Result |
|---|---|
| Fewer than 20% of dates kept | 14% |
| Chance of "out within 12 months" closer than the best simple rule | average squared error 0.168 against 0.186 (35,321 listings; gap 0.016 to 0.019) |
| Error in months at most 60% of the agencies' and below the simple rule's | 5.0 months, agencies 12.0, simple rule 5.8 |
| Lists of 200: at least 1.4 times the agencies', and more than the simple rule's | 1.6 times; 2,475 against 1,546 and 2,090 |
| Ahead of the simple rule under each of the last three presidencies | yes: 0.176 against 0.195, 0.164 against 0.180, 0.155 against 0.164 |
| Expected and real share within 5 points | 35.2% expected, 34.3% came |

"The simple rule" is a card like the one above, moved by each agency's own past record. "Error in months" follows each promise for 24 months and counts a rule that never came as 24.

**Built twice.** A separate agent rebuilt everything from the raw files with its own code, without seeing ours. It found 14.5% kept, 37% out within a year, 49% within two. Its own forecast was ahead of its three simple rivals in all 18 calendars (0.178 against 0.199 for the best of them) and found 72% in the lists of 200, the agencies 45%.

## What this does not show

- **When a rule does come out, the agency's date is the better guess.** Among rules printed within two years, the agencies were off by 5.4 months, we by 8.0. Our lead comes from knowing which rules will not appear, not from naming the month.
- **"It will not come" is a strong rival.** In the second program, always saying "not within two years" also had a smaller error in months (7.3) than the agencies' dates (12.4).
- **These are listings, not rules.** A slow rule returns in every calendar and is counted each time. Counting only the first listing of each rule, 19% of dates were kept (20% in the second program) and about 60% were printed within two years.
- **How it is counted matters.** Agencies hand in their dates months before the calendar appears. We count a rule printed in the five months before as a promise kept. Without that it is 10%.
- **The level is off when the government changes.** From the calendar of December 2024 we expected 29% within a year, and 20% came. From that of September 2025 it was 28% and 23%.
- **Moved dates are a sign, not a cause.** The drop is there inside single agencies too: within the same agency and kind of step, 37% for dates never moved, 15% for five times or more.
- Left out: rules without a date (about a quarter), and rule numbers used for hundreds of routine notices, such as safety zones and aircraft directives. Some rules are printed without their number and are missed.

## Stored for 2027

On December 24, 2026 we stored the chance of [each of the 1,702 rules](../live/rules/rules_2026-12-23.json) that had a date in the calendar of July 3, 2026 and were not printed by December 23. We expect 585 of them within a year. The first months of this calendar came in below our forecast, so the total is more likely too high than too low; correcting for that did not help in the past, so it is left as it is. Some of them:

| Rule | Calendar says | Out by June 2027 | Out by December 2027 |
|---|---|---|---|
| Wheelchairs on planes, proposal (Transportation) | August 2026 | 79% | 89% |
| Formaldehyde in hair straighteners, proposal (FDA; at the White House since August) | November 2026 | 62% | 80% |
| Changes to the H-1B visa, proposal (Homeland Security; at the White House since August) | August 2026 | 53% | 72% |
| Tips for workers, proposal (Labor) | August 2026 | 44% | 70% |
| Which foods food stamps can buy, proposal (Agriculture) | December 2026 | 15% | 43% |
| Nutrition label on the front of packages, final (FDA) | December 2026 | 14% | 33% |
| Trucks without a driver, proposal (Transportation) | August 2026 | 10% | 25% |
| Tire labels for fuel use, proposal (Transportation; date moved 20 times) | November 2026 | 4% | 12% |

These are chances of being printed, not views on whether a rule is good.

Looking through the list we found a flaw. The method counts a rule as cleared by the White House even when only its earlier proposal was cleared. For the final rule on the "waters of the United States" that gives 83% by December 2027; without the flaw it is 73%. On average it hardly matters: on past calendars the error falls from 0.1621 to 0.1615. The first list stays as it was stored, a [second one](../live/rules/rules_2026-12-23b.json) without the flaw stands beside it, and both will be scored.

**Related work.** The [GAO found wrong dates and stages in the calendar in 2001](https://www.govinfo.gov/content/pkg/GAOREPORTS-GAO-01-1024R/html/GAOREPORTS-GAO-01-1024R.htm). A [2015 report for the Administrative Conference](https://www.acus.gov/sites/default/files/documents/Unified%20Agenda%20Draft%20Report%20041315%20FINAL_0.pdf) looked at the most important rules of one edition and quotes the view that the dates are often "wildly wrong". A [consultant counted](https://isienvironmental.com/blog/epa-2026-unified-agenda-upcoming-regulations-manufacturers/) one agency's dates for July 2026: eight of nine missed. Others have studied [how long rules take once proposed](http://www.augustinepotter.com/uploads/4/4/7/4/44746433/slowroll.public.pdf). We found no count over all agencies and years, and no tested forecast of the dates. That does not prove there is none.

Code: [rulecal.py](../code/augur/rulecal.py). All numbers of the test: [lateness_exam.json](../results/lateness_exam.json).
