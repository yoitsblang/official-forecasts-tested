# Where will the next deadly crash be? Five years of history is too short

**In plain words.** Cities and states decide which streets to fix from recent crashes, usually the last five years ([Louisville](https://louisvilleky.gov/sites/default/files/2024-01/high-injury-network_methodology_vzl_jan_2024.pdf), [Charlotte](https://data.charlottenc.gov/datasets/charlotte::high-injury-network--1/about) and [San Francisco](https://media.api.sf.gov/documents/2024_Vision_Zero_Network_Update_Methodology_8.2026.pdf) say so). We cut the United States into half-kilometre squares, ranked them using deadly crashes from 2001 to 2019 only, and then opened 2020 to 2024.

- **A list of 5,000 squares:** ours caught 7,029 later deadly crashes. The best five-year heat map caught 5,437, a plain five-year count 4,334.
- **No model needed for half of the gain:** the same heat map fed with all 19 years caught 6,228.
- **Of our first 100 squares, 93 had another deadly crash within five years.** On the five-year map it was 77, and for any square that ever had one, 13 in 100.
- **Roads remember.** One deadly crash 11 to 19 years ago says almost as much about the next five years as one in the last five: 0.098 per square against 0.119.

![Deadly crashes caught by four kinds of list, and how often another deadly crash followed by rank](img/deadly-roads.png)

## A drop proves little

2,552 squares had three or more deadly crashes in the five years 2015 to 2019, 3.3 on average. In the next five years they had 1.2, **a fall of 65%**, while deadly crashes in the whole country went up by about 12%. Most of that fall is luck running out, not repair: a place gets onto a short list partly because it had a bad spell. The effect is well known to road engineers. We have not seen it measured for the whole country. A town that rebuilds its worst corner and then reports two thirds fewer deaths has, on average, shown nothing yet.

The same trap makes maps look better than they are. The 5,000 squares of the best five-year map hold 5.0% of the deadly crashes of the years it was drawn from, but only 2.9% of those in the next five years.

## Places

Ranks among 479,440 squares, made from data up to 2019. The first three were picked because crashes followed, to show what a five-year map cannot see. As a group: 734 squares on our list of 5,000 had no deadly crash in the last five years, and had 1.27 on average in the next five. Squares off the list that did have one had 0.18.

| Place | 2001 to 2019 | 2020 to 2024 | Our rank | Five-year map |
|---|---|---|---|---|
| Miami, SR 836 at SR 953 | 7, the last in 2014 | 5 | **569** | 211,293 |
| Davie, Florida, Turnpike at I-595 | 13, the last in 2014 | 4 | **607** | 45,940 |
| Bakersfield, Union Avenue | 10, the last in 2013 | 5 | **408** | 1,634 |
| Phoenix, 35th Avenue at Northern Avenue | 16 | 4 | **1** | 1,022 |
| Fort Lauderdale, I-95 at Broward Boulevard | 17 | 7 | **6** | 1,339 |
| Phoenix, McDowell Road at 51st Avenue | 15 | 6 | **4** | 7 |
| Philadelphia, Roosevelt Boulevard (one square) | 17 | 3 | **30** | 165 |
| US 93 in Mohave County, Arizona | 1 | 6 | 165,939 | 227,833 |
| San Antonio, I-410 (one square) | 0 | 6 | not on file | not on file |
| Dallas, US 175 at M.L. King Jr. Boulevard | 22 | 0 | 2 | 130 |

The Arizona and San Antonio squares are misses for both. The last row is one we were glad to miss. "Dead Man's Curve" in Dallas was second in the country on our list, with 2.9 deadly crashes expected. Texas [built a direct link](https://americastransportationawards.org/texas-department-of-transportation-u-s-175-sm-wright-freeway-phase-1) that takes the traffic around it, and the square had none in five years. Within one kilometre they went from 12 to 7, while the ring one to eight kilometres out went from 234 to 316. One place is a story, not proof.

## How it was tested

The plan with six claims was stored before the later years were opened. All six held:

| Claim | Result |
|---|---|
| 5,000 squares: at least 15% more than the best five-year heat map | 29% more |
| 20,000 squares: at least 10% more | 21% more (18,558 against 15,279) |
| The same heat map with all years: at least 8% more | 15% more |
| Every county its own list: at least 10% more, ahead in 40 states | 33% more (27 to 38), ahead in 44 of 51 |
| One crash 11 to 19 years ago counts at least 0.7 times a recent one | 0.82 times |
| Squares with three or more fall by at least 60% | 65% |

The five-year heat map got its best of three widths, chosen on the test itself, in its favour. We expected 6,523 deadly crashes in our first 5,000 squares and 7,029 came: the years after 2020 were deadlier than the years before.

**A recipe anyone can use.** Heat map of all years, 0.25 km wide, times (deadly crashes within 4 km + 1) to the power 0.3, times (deadly crashes on the same named road in the county) to the power 0.3. It caught 6,595 with 5,000 squares, 21% more than the best five-year map. It was chosen on 2015 to 2019, but this was our second look at 2020 to 2024.

**Second check.** A separate agent rebuilt the test from the raw files with its own grid and its own model, without seeing our results. Its model caught 6,892 against 5,608 for its best five-year heat map (23% more). It also set two things straight:

- The same model fed with 14 years instead of five gains 13% (7 to 19) with 5,000 squares, and nothing certain with only 1,000. **So about half of our lead is memory. The rest is a better method.**
- A plain five-year count is a weak rival, because thousands of squares tie. The fair comparison is the heat map.

When it shuffled the later crashes, the lead shrank to between 2 and 5%, as it should.

## Where it fails

**When serious injuries are counted, old years add little.** Many cities use serious injuries as well as deaths. We tested that on every reported crash in Pennsylvania, history 2006 to 2020, answers 2021 to 2025, with 1,000 squares and the recipe unchanged:

| Pennsylvania, deaths and serious injuries | Caught | |
|---|---|---|
| Five-year heat map | 3,225 | |
| The same with all 15 years | 3,411 | 6% more; we had said at least 3%: held |
| Our recipe | 3,331 | 3% more; we had said at least 8%: **failed** |

In Philadelphia alone, with 200 squares, the recipe was ahead as we had said, 1,036 against 982. For deadly crashes only, the gains in Pennsylvania are 8% and 12%. So: a place that knows only its deaths should use all the years it has. A place that also counts serious injuries gains a little.

**Most deadly crashes are on no list.** Of the 188,402 in 2020 to 2024, 58% happened in squares that had never had one since 2001.

## What this does not say

- **This shows where deaths happen, not how risky one trip is.** Busy roads have more deaths because more people use them.
- **A road that is not on the list is not safe.**
- Squares are not streets. A square can hold a motorway and the street below it.
- We had no traffic counts or road designs. Engineers use both, and we did not test against their methods.

## The list for 2025 to 2029

All 582,364 squares with a deadly crash since 2001 were ranked again with data up to 2024. The first 20,000 of ours, of the five-year map and of the recipe are sealed in [live/roads](../live/roads/deadroads_2025_2029.json). The federal file for 2025 was not out when we sealed it. Claims:

1. In the 2025 file, our first 5,000 squares catch at least 15% more than the five-year map's first 5,000.
2. The same over 2025 to 2029. We expect about 7,900 deadly crashes in ours.
3. At least 85 of our first 100 squares have another deadly crash by the end of 2029.

## Has this been done?

Ranking roads by past crashes is an old craft, and so is the warning about luck running out. [Cheng and Washington](https://www.sciencedirect.com/science/article/abs/pii/S0001457505000667) compared methods with three years, and an [Arizona report of 2005](https://rosap.ntl.bts.gov/view/dot/60581/dot_60581_DS1.pdf) concluded from simulated crashes that the most recent six years are enough. [Schneider and others](https://jtlu.org/index.php/jtlu/article/view/1825/1521) mapped pedestrian deaths across the country in two eight-year periods and found few corridors that were hot in both. We searched for a national test of how well five-year maps find the deaths that come next, and found none. That does not prove there is none.

**Data.** [Fatality Analysis Reporting System](https://www.nhtsa.gov/research-data/fatality-analysis-reporting-system-fars), 2001 to 2024, every US crash with a death, 97% with a usable map point. Pennsylvania's statewide crash files, one per year from 2006 to 2025 ([2023, for example](https://gis.penndot.pa.gov/gishub/crashZip/Statewide/Statewide_2023.zip)). No names, and nothing about the people in the crashes. Code: [deadroads.py](../code/augur/deadroads.py), [deadroads_pa.py](../code/augur/deadroads_pa.py). Plan: [plans/deadly-roads.md](../plans/deadly-roads.md).
