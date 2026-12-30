# New York's own table shows which cooling towers have gone silent. Inspectors found other faults there almost three times as often, but visited them no more than the rest

**In plain words.** Cooling towers sit on the roofs of big buildings. When their water isn't cared for, a germ called Legionella can grow in it and make people in the area badly ill. In the summer of 2026, [94 people fell ill and 11 died](https://www.nyc.gov/mayors-office/news/2026/09/mayor-mamdani-announces-sweeping-new-measures-to-strengthen-new-.html) in one outbreak on the Upper East Side. Since May 8, 2026 every running tower in New York City must be [tested at least every 31 days](https://www.nyc.gov/assets/doh/downloads/pdf/notice/2026/noa-ch8-cooling-towers.pdf), and the owner must tell the city the date. The city puts those dates in a public table. We read it.

**The good news first.** The city says 81% of the towers kept to the rule in late August. We get 83% for August 28. Of the 3,728 towers that were tested both before and after the high season, 86% never went longer than 31 days all summer. We had guessed fewer than half.

**The silent ones.** On July 1, 770 towers registered before the rule began had no test date in the table for the first half of 2026. Some were surely switched off, and a tower without water needs no test. But look at what inspectors found from July 1 to October 16:

| | Silent before July 1 | All others |
|---|---|---|
| Towers | 770 | 4,056 |
| Visited by an inspector | 16.9% | 17.7% |
| Of those visited: fault in testing or reporting | 83% | 49% |
| **Of those visited: any other fault** (cleaning, daily checks, records) | **45%** | **17%** |
| Of those visited: nothing found | 15% | 46% |

![What inspectors found](img/cooling-towers.png)

A missing test date is a fault in itself, so the first of the fault rows is no surprise. The second is: a tower nobody hears from is often a tower nobody looks after.

**Is it a better sign than the ones in use?** The health commissioner told the City Council in 2025 that towers "with a history of poor inspection outcomes" and positive tests are [ranked higher for a visit](https://www.nyc.gov/assets/doh/downloads/pdf/public/testi/testi-20250919-legionnaires-disease-cooling-tower-inspections.pdf), and neighborhoods with more poverty and older people too. Silence wasn't named in that testimony. Among the 846 towers visited, those with a violation at their last visit had other faults in 36%. Silence is at least as good a sign (45%), and it costs nothing: the city already has the table. Where both were true it was 68%, but that is only 28 towers.

**What could be done with it.** Sort the table by silence and call or visit those towers first. 403 towers showed no test in the whole twelve months and no inspection since May 8.

**What we got wrong.** At first it looked as if silent towers were visited only half as often as others. That was our mistake. We had sorted the towers by the whole year, and a tower that gets a visit often starts to report and so leaves the silent group. Sorted by what was known before the visits, there is no difference. We had also guessed that at least one tower in ten went more than 62 days without a test in summer. It was 2.6%.

**What we can't see.** Whether a tower had Legionella in it. Whether a test was done but not reported. Which towers were switched off, and whether an inspector who finds a tower off leaves a line in the table. Some owners may report under another tower in the same building. The table is the state of December 30, so a test from the spring that was reported late counts as reported.

**Our forecast, written down on December 30, 2026:** 515 towers showed no test from May 8 to October 31. Among those of them visited from January to June 2027, other faults will be found at least 1.5 times as often as among the rest. We give that 80%. We'll check in October 2027.

A second program, written separately from the rules alone, gave the same numbers for this table, and found the same mistake in our first comparison. Data, read December 30, 2026: [registered towers and test dates](https://data.cityofnewyork.us/d/y4fw-iqfr), [inspections](https://data.cityofnewyork.us/d/f9wb-g8mb). The first table only goes back twelve months; since tonight we keep a daily copy. No building is named. Code: `code/augur/towers.py`; results: `results/towers_silent.json`. Plan with the guesses made before each count: [plans/towers.md](../plans/towers.md).
