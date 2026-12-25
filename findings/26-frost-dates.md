# The official first-frost dates are almost a week early. The last-frost dates are right.

**In plain words.** NOAA's U.S. Climate Normals say, for thousands of places, by which day the first freeze of fall has a 10, 50 or 90% chance to have come, and after which day in spring another freeze has a chance of 90, 50 or 10%. Planting calendars and frost-date websites are built on these tables. We took the current one (made from 1991 to 2020, in use since 2021) and counted what happened in the years after it.

- **Fall: too early.** By the "50%" day only **30%** of the first freezes had come (4,527 places, 2021 to 2026). By the "10%" day 4%, by the "90%" day 76%. The first freeze came 6 days after the official middle day (median).
- **Spring: right.** After the "50%" day another freeze came in 47% of the cases, after the "10%" day in 7%.
- **So the warm season got longer at one end only.** Nothing here is a reason to plant earlier in spring.
- **The table before it had the same fault.** The 1981 to 2010 edition, in use from 2011 to 2020: 37% instead of 50% in fall, 44% in spring.
- **A simple correction helps.** Moving each fall date by the trend of the last 40 years around the place was closer in five of six falls, with 9% less error. It is still a bit early (41% instead of 50%).

![Left: how often the freeze had come against the chance in the table. Right: first freezes of nine cities against the official day](img/frost-dates.png)

## Why it happens

The table is not miscalculated. Inside its own years it is right. But a 30-year average describes the middle of those years, here 2005, and the first freeze of fall has been moving later by about two days every ten years. So the fall dates are out of date on the day they are printed, and more so each year until the next edition. The last freeze of spring has moved much less.

## The numbers

Share of the place-years in which the freeze had come (fall) or still came (spring). If the tables were right, the numbers would equal the first line.

| The table says | 10% | 20% | 30% | 40% | 50% | 60% | 70% | 80% | 90% |
|---|---|---|---|---|---|---|---|---|---|
| **Fall 2021 to 2026** | 4% | 10% | 16% | 22% | **30%** | 38% | 48% | 61% | 76% |
| **Spring 2021 to 2026** | 7% | 16% | 26% | 37% | **47%** | 58% | 68% | 79% | 89% |

| By the official 50% day | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|---|
| Fall: the first freeze had come | 17% | **56%** | 31% | 28% | 22% | 19% |
| Spring: another freeze came | 65% | 62% | 49% | 28% | 27% | 51% |

Fall 2026 counts only the 1,699 places whose season was over by December 20.

All places share the weather of a year, so six years are only six throws of the dice. Drawing whole years, the 30% lies between 20 and 42%. Both editions together, 16 falls: 34% (28 to 41). In spring 45% (39 to 52), which includes the 50% the table promises.

First freezes against the official 50% day:

| | Official | What came, 2021 to 2026 |
|---|---|---|
| Chicago O'Hare | Oct 28 | Nov 2, Nov 11, Oct 30, Nov 20, Nov 9, Nov 14 |
| Boston | Nov 9 | Nov 23, Nov 18, Nov 12, Nov 13, Nov 20, Nov 25 |
| Denver airport | Oct 9 | Oct 13, Oct 24, Oct 13, Oct 25, Oct 18, Oct 16 |
| Kansas City | Oct 24 | Nov 2, Oct 18, Oct 28, Oct 16, Nov 1, Nov 12 |
| Louisville | Nov 7 | Nov 4, Oct 20, Oct 31, Nov 29, Nov 9, Nov 14 |

## Where it holds and where less

| Fall, by the official 50% day, 2021 to 2026 | |
|---|---|
| North (Maine to Kansas) | 24% |
| West | 28% |
| South (Virginia to Texas) | 42% |
| Official day in August or September | 21% |
| in October | 27% |
| in November | 43% |
| Airports | 31% |
| Volunteer observers | 29% |

In the South the early end of the table did not fail at all: 10.5% had frozen by the "10%" day, much of it in the cold October of 2022. A late average does not protect anyone from an early night.

## How it was tested, and what failed

The [plan](../plans/frost.md) was stored before any outcome was opened. The older table and the years 2011 to 2020 were for practice, 2021 to 2026 was opened once.

| Claim | Result |
|---|---|
| Fall: fewer than 8% by the 10% day, fewer than 45% by the 50% day | held: 4.4 and 29.8 |
| Spring: 7 to 13% after the 10% day, 42 to 55% after the 50% day | held: 7.4 and 47.3 |
| Fall dates moved by the local trend are closer, in at least 4 of 6 years | held: 8.6% less error, 5 of 6 (2022 lost) |
| A forecast on March 1 from the winter and El Niño beats the spring table | **failed**, as we expected: 0.5% worse |
| Moving the spring dates by their trend | **failed** in practice and again in the test (1.1% worse) |

Attempts to break it: inside the years it was made from, the table is right by our count (54% by the 50% day in fall, 52% in spring), so the definition is not the cause. Only places with every year complete: 30%. Every area counted alike: 29%. Without 2026: 31%. The last 10 years alone would also be a better guide than the official 30 (5.8% less error), the trend a bit better (8.6%).

**Built twice.** A second program, written by an AI agent that was given only the question and the files, chose its own rules for missing days and found 28.6% by the 50% day in fall (we: 29.8) and 47.3% in spring (we: 47.3). It also found all nine regions below 50% in fall, no pattern by region in spring, and that the moved dates are closer in 13 of all 16 falls.

## What was there before

That fall freezes come later than they used to is well known; the [EPA](https://www.epa.gov/climate-indicators/climate-change-indicators-freeze-free-season) has followed it for years, and a [Colorado study of its own stations](https://climate.colostate.edu/blog/index.php/2024/09/20/first-fall-freezes/) shows it is uneven, with some valleys freezing earlier. The normals are averages of the past and [NOAA](https://www.ncei.noaa.gov/products/land-based-station/us-climate-normals) makes them that way on purpose. But its own pages offer them as an answer to [when to expect the first fall freeze](https://www.ncei.noaa.gov/news/when-expect-first-fall-freeze). We searched for a check of the printed chances against the years after, by question and by the name of the data columns, and found none. We may have missed one.

## Limits

- Six years, one of which (2022) went the other way. The next cold October will not care about a trend.
- 32 F at the height of a weather station. A garden in a hollow freezes earlier, a city yard later.
- Lower 48 states, places with a freeze in most years. Station moves are not corrected for in the daily readings; the official table is.
- For a single night the local forecast is worth more than any table.

## Locked for the years ahead

First-freeze days for fall 2027 for 6,315 places were stored on December 25, 2026 ([file](../live/world2027/frost_2027.json)). Over the falls of 2027 to 2029 we say: by the official 50% day fewer than 45% will have frozen, by ours 35 to 60%, and ours has the smaller error. For spring we say the official table stays right (38 to 58% after the 50% day).

**Data:** [U.S. Climate Normals 1991-2020 and 1981-2010](https://www.ncei.noaa.gov/products/land-based-station/us-climate-normals), [GHCN-Daily](https://www.ncei.noaa.gov/products/land-based-station/global-historical-climatology-network-daily). **Code:** `code/augur/frost.py`.
