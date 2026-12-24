# When will a new power plant really switch on? Of the gigawatts promised within two years, a little more than half come

**In plain words.** Every month the US Energy Information Administration (EIA) prints a [list of every power plant that is planned](https://www.eia.gov/electricity/data/eia860m/), with the month in which its developer says it will start. Grid planners, reporters and investors add those dates up. We followed every unit on 24 of these lists, from December 2019 to September 2025, to the month it really started, and built a forecast from the older lists.

- **About one unit in four or five starts by the month promised.** That is 23% of the units due within a year (29% of the megawatts). With three extra months it is 47%, with six 60%.
- **Two years ahead, a little more than half of the promised power comes.** The five December lists from 2019 to 2023 promised 78 to 116 gigawatts within two years. 46 to 61 came. Our forecast said 47 to 61.
- **Look at the stage, not at the date.** The list says how far each unit is. Of those due within a year, 83% of the units already testing made it and 80% of those more than half built, but 34% of those that only had their approvals and 18 to 22% of those still waiting for permits or not begun.
- **A forecast for each single plant is possible.** Its chance of "running within a year" was closer than a table of stage and months to go in all 24 lists, by about a tenth.

![Gigawatts promised, forecast and really running for five December lists, and share of units that made it by stage](img/power-plants.png)

**What the list is for.** The developer's date is a plan, handed in by law, and EIA prints it as given. EIA itself writes about [solar projects that come late](https://www.eia.gov/todayinenergy/detail.php?id=62003). A late plant is not a bad plant: grid connections, permits, parts, weather, courts and money all take time. The point is narrower: the dates on this list should not be added up as if they were a forecast.

## A table to use

Units due within the next 12 months of a list, share that was running 12 months after the list:

| Stage on the list | Due in 1 to 3 months | 4 to 6 months | 7 to 12 months |
|---|---|---|---|
| Planned, approvals not begun | 51% | 35% | 14% |
| Waiting for permits | 38% | 26% | 13% |
| Approved, not building yet | 63% | 45% | 25% |
| Building, half done or less | 77% | 65% | 49% |
| More than half built | 87% | 73% | 50% |
| Finished, testing | 86% | 65% | too few |

## Plants people know

| Plant | What the list said | Our chance | What happened |
|---|---|---|---|
| Vogtle 3, Georgia, nuclear | June 2022: running in March 2023 | **20%** within a year (the table: 66%) | July 2023 |
| Vogtle 4, Georgia, nuclear | December 2022: running in December 2023 | **11%** within a year (the table: 33%) | April 2024 |
| Vineyard Wind 1, Massachusetts, sea wind | December 2020: running in October 2023 | **4%** within two years | fully counted as running in April 2026 |
| Cheyenne Ridge wind farm, Colorado | December 2019: November 2020, permits still pending | **63%** (the table: 21%) | August 2020 |
| SunZia wind farms, New Mexico, 3,500 megawatts | December 2024: June 2026 | 34 to 36% within two years | May 2026: **the developer was right.** Our miss |
| Traverse wind farm, Oklahoma, 999 megawatts | September 2020: December 2020 | 96% within a year | April 2022. **Our miss** |
| Chillingham Solar, Texas, 350 megawatts | December 2024: finished, testing, due January 2025 | 96% within a year | still listed as testing in November 2026. **Our miss** |

## The test

The [plan](../plans/power-plants.md) with seven claims was stored before the forecast was scored on any list after December 2018. It was then run once. For each list it was trained only on starts that an earlier file had shown. All seven held.

| Claim | Result |
|---|---|
| Running within 12 months: average squared error at least 5% below the table's | 12.5% below by unit (range 10 to 15), 11.4% by plant (9 to 13): 0.157 against 0.179; taking the date at its word 0.394 |
| The same for 24 months | 16.7% below by unit, 15.4% by plant: 0.123 against 0.147 |
| 12 months, big plants counting more | 8.2% below (5 to 11) |
| The 100 weakest promises of each list: more real misses than the 100 latest dates and than the table's 100 | 2,045 of 2,400, against 1,754 and 1,938 |
| Error in months, up to 36, below the developers' and the table's | 4.5 months, developers 9.0, table 5.4 |
| Expected and real share within 6 points | 65% expected, 61% came |
| With all other facts dealt out at random, at least half of the lead is lost | two thirds is lost (nearly all, 95%, if the recent record of each kind of plant is dealt out too) |

"The table" is made fresh for every list from the five years before, like the one above.

**Built twice.** A separate agent rebuilt everything from the raw files with its own code, without seeing ours. It found the same 18,981 listings (4,781 units), 22% started by the promised month, 60% within a year. Its own forecast, not tuned at all, was 7% closer than its own table for one year, 10% for two and 12% for three; ours was 12, 14 and 17% closer than that same table. So the safe way to say it is **about 7 to 12% closer than a simple table**, and more than twice as close as the dates taken at their word. It rebuilt all 24 lists from files no newer than each list: 12.3% instead of 12.5%. With only the December lists it is 11.7%, with one unit per plant 11.2%, with each unit counted once 9.4%.

## What this does not show

- **For the national total the simple table is as good as ours.** One, two and three years ahead it was off by 3.2, 3.5 and 2.7 gigawatts on average, ours by 2.6, 3.1 and 3.6, the promises by 22, 43 and 50. What ours adds is which plants.
- **Forecasts of all new power in a year did not work better.** Between 17 and 32% of what started within a year was not on the list at its beginning. Counting that in, ours was off by 5.5 gigawatts, the plan cut by the usual share by 3.6. We had made no claim on this.
- **We expected a little too much** in most years, by up to 9 points in 2022.
- **Among plants that did start within three years** the developer's date and our middle guess were equally far off (5.9 and 5.8 months). As with [federal rules](22-federal-rules.md), the lead comes from knowing which will not come.
- **Numbers change.** After the test we found 87 units in the monthly lists that had left it without starting, but really went on under other numbers: one gas plant in Ohio had been split in four. Joined up, the result is the same (11.6% below the table by plant instead of 11.4%). Both are in the results file.
- **The lists of 100 hold the same names again and again.** The 2,400 places are 1,015 different units. Breaking ties fairly, the table's lists held 1,921 misses, not 1,938.
- Units at one plant are not independent, so plants were also counted once each. The list of a month is printed three to eight weeks after it, so for everyone the first weeks have already passed. Leaving out what started in the first two months, the lead is 12.8%.
- 50 units ran and later vanished from the files; they count as started. 75 others vanished without ever being shown running; they count as not started. Counting all 75 as started leaves 11.6%.
- The state is as the developer reports it. We did not visit anything.

## The gas boom then and now

At the end of 2001 the list held 278 gigawatts of gas plants. Five years later 110 of them were running, 39%. Today's list (November 2026) holds 72 gigawatts of gas, 60 of them not being built yet. The largest entry, 8.8 gigawatts in Texas, is meant for a data center campus.

Of the 47 gigawatts of gas due by November 2029 we expect about 25.

## Stored for 2027 to 2029

On December 24, 2026 we stored the chance of [each of the 2,396 units](../live/plants/plants_2026-11.json) on the list of November 2026. In gigawatts:

| Due by | Promised | Our forecast | The simple table |
|---|---|---|---|
| November 2027 | 88 | **59** | 55 |
| November 2028 | 187 | **107** | 96 |
| November 2029 | 243 | **136** | 117 |
| gas only, November 2029 | 47 | **25** | 15 |

In most years we were a little too high, so the real numbers are more likely to be below ours than above. New plants that are not on the list yet come on top. Some of the big ones:

| Plant | Promised for | Running by November 2027 | By November 2028 |
|---|---|---|---|
| Coastal Virginia Offshore Wind, 2,640 megawatts | January 2027 | 86% | 96% |
| Sunrise Wind, New York, 924 megawatts | October 2027 | 32% | 79% |
| Empire Wind 1, New York, 810 megawatts | October 2027 | 30% | 78% |
| Mill Creek 5, Kentucky, gas, 740 megawatts | June 2027 | 73% | 94% |

The model does not read the news. It knows only what the lists say.

**Related work.** [Munim, Inc.](https://www.munimtech.com/research/planned-power-plants-slip) counted in October 2026 how many units start in the month planned one month before (47% in 2016 to 2019, 35% in 2022 to 2025), how each January's plan compares with what was built, and [shares by stage](https://github.com/munimtechnologies/eia860m-slip/blob/main/docs/stage-leadtime.md) for 2016 to 2023; their own next-month forecast did not beat the plain share. EIA has written about [delays](https://www.eia.gov/todayinenergy/detail.php?id=66604) and [whole-year plans](https://www.eia.gov/todayinenergy/detail.php?id=67205). For the earlier step, requests to join the grid, Berkeley Lab keeps [Queued Up](https://emp.lbl.gov/queues). We found no tested forecast, plant by plant, for one to three years ahead. That does not prove there is none.

Code: [plantdates.py](../code/augur/plantdates.py). All numbers of the test: [plantdates_exam.json](../results/plantdates_exam.json), tables: [plantdates_tables.json](../results/plantdates_tables.json), joined-up numbers: [plantdates_mended.json](../results/plantdates_mended.json).
