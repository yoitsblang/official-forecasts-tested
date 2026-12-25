# "Ground stop until 5:15, extension probability medium." Is it over by then?

**In plain words.** When an airport can't take more planes, the Federal Aviation Administration (FAA) holds flights to it on the ground. Each notice gives an end time and says how likely an extension is: LOW, MEDIUM or HIGH. Airlines and apps pass the time on. We read all 6,443 first notices from January 2024 to December 23, 2026 and followed what came of them.

- **By the stated end, it is over in 46 of 100 cases.** 36 are extended. 17 turn into a delay program, which lets flights go, but later.
- **If it is extended, plan on an extra hour.** That is the middle, counted from the first stated end. One in ten lasts more than three hours longer.
- **The label is honest, but it rarely tells you anything.** LOW was extended 17% of the time, MEDIUM 38%, HIGH 77%, just as the FAA's own scale says (under 30, 30 to 60, over 60). But nine of ten notices say MEDIUM.
- **The reason tells you more.** Thunderstorms: 54% extended. Too many flights: 17%. Wind: 20%. Low clouds: 22%.
- **The airport matters too.** At Baltimore 65% of the MEDIUM ones were extended, at San Francisco 6%. But San Francisco and Las Vegas turn half of theirs into a delay program, so travelers there don't get out earlier.

![What came of the first MEDIUM notice at 18 large airports. Over by the stated end: Charlotte 60%, Atlanta 46, Chicago O'Hare 41, Newark 36, New York JFK 33, Boston 31. Extended: Baltimore 65%, Orlando 53, Atlanta 50, San Francisco 6](img/ground-stops.png)

**Why the time is so often wrong.** It is not really an end. The business pilots' association [explains it](https://nbaa.org/aircraft-operations/airspace/tfm/tools-used-for-traffic-flow-management/ground-stop-gs/) as "the time at which the stop will be re-evaluated and either extended or cancelled". Passengers usually see it as the time when flights go again.

**What to do with it.** Look up the reason in the notice or on [the FAA's status page](https://nasstatus.faa.gov). With thunderstorms, treat the stated end as a coin flip and add an hour before you give up a connection or leave for the airport. Stay near the gate all the same: of the stops that end without an extension or a delay program, about nine of ten are lifted early, often by a quarter of an hour.

**What this does not say.** An extension is not a mistake. Storms move. The end of a ground stop is not the departure of your flight either: planes and crews still have to get there, and we did not check single flights.

## By reason

First notices, any label. "Later by" is the middle for those extended, counted from the first stated end.

| Reason in the notice | Notices | Over by the stated end | Extended | Delay program | Later by |
|---|---|---|---|---|---|
| Thunderstorms | 2,963 | 38% | 54% | 9% | 60 min |
| Wind | 533 | 44% | 20% | 36% | 60 |
| Volume (too many flights) | 513 | 60% | 17% | 23% | 39 |
| Low ceilings | 472 | 47% | 22% | 31% | 43 |
| Compacted demand | 259 | 76% | 12% | 12% | 30 |
| Staffing | 253 | 49% | 18% | 34% | 37 |
| Construction | 188 | 46% | 13% | 41% | 36 |
| Outage of equipment | 163 | 60% | 29% | 12% | 52 |
| Snow or ice | 153 | 38% | 32% | 30% | 45 |
| Low visibility | 123 | 57% | 27% | 16% | 30 |
| Security | 94 | 59% | 23% | 18% | 30 |
| Emergency | 65 | 75% | 15% | 9% | 32 |
| Disabled aircraft | 63 | 78% | 16% | 6% | 14 |

## By label

| Label | Notices | Extended | Over by the stated end | Delay program |
|---|---|---|---|---|
| LOW | 553 | 17% (13 to 20) | 64% | 20% |
| MEDIUM | 5,797 | 38% (36 to 39) | 45% | 17% |
| HIGH | 93 | 77% (68 to 86) | 10% | 13% |

A stop that was extended once is more likely to be extended again. The second count found 36% for the first notice, 44% for the second, 49% for the third and 53% for the fourth.

## The test

The [plan](../plans/ground-stops.md) and its eight claims were written after looking at 2022 and 2023 only. Then 2024 to 2026 was opened once. The forecast learned each month only from earlier months.

| Claim | Result | |
|---|---|---|
| LOW is extended in 16 to 30% | 16.6% | held |
| MEDIUM in 35 to 48% | 37.7% | held |
| HIGH in less than 60%, so less often than the FAA says | 77.4% | **failed**: the FAA was right |
| At least 80% of first notices say MEDIUM | 90.0% | held |
| If extended, over 45 to 75 minutes after the first stated end (middle) | 60 | held |
| LOW: over by the stated end in 50 to 65% | 63.7% | held |
| Las Vegas and San Francisco together under 25%, JFK, Orlando and the two Dallas airports over 42% | 9.7 and 47.8% | held |
| Our forecast at least 4% closer than the past share of the label (squared error) | 13.5% (11.4 to 15.7) | held |

**Second count.** A separate program, written without seeing our code or results, started from the same saved notices. It found 6,491 first notices and the same shares: extended LOW 16.1, MEDIUM 37.7, HIGH 77.7%, 89.9% saying MEDIUM, 60 minutes in the middle. Its own forecast came 15.3% closer than the label. A plain table of label, first or later notice, and thunderstorm or not gets about half of that. It also found:
- Some stops are cancelled and issued again minutes later. We count those as over. Counting them as extended would move MEDIUM from 37.7 to 39.7%.
- Allowing for the reason, the season and what else was going on, only a few airports stand out. Baltimore is extended more often than expected, Teterboro and LaGuardia a little. Minneapolis, San Francisco and Las Vegas less often.
- "Over" does not always mean no delay: in 15% of those cases a delay program was already running.

## Details

Source: advisories of the [FAA's command center](https://www.fly.faa.gov/adv/), read one at a time. "Extended" means a later ground stop notice for the same airport with an end at least 5 minutes later, sent no more than 15 minutes after the old end. July 15, 2024 is left out because we had read it while planning. The public list has a gap from August 23 to 26, 2025, and nothing for February 9, 2026. Code: [`groundstops.py`](../code/augur/groundstops.py), tables: [`groundstops_exam.json`](../results/groundstops_exam.json), [`groundstops_tables.json`](../results/groundstops_tables.json).
