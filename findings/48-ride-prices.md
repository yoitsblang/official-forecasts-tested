# Uber costs too much right now. Waiting is the weakest move

**In plain words.** Every Uber, Lyft and yellow taxi ride in New York City is public, with the minute, the zones and the price. We used it to ask what gets you a lower price when Uber costs 25 to 50% more than usual.

- **Waiting 15 minutes takes off 2 to 3% in the middle, an hour 5%.** In 33% of the cases the price is at least 10% lower after 15 minutes. That sounds better than it is: after an ordinary price it is 20%, by plain chance.
- **Looking at the other app does more.** At the same moment Lyft was at least 10% cheaper in 74% of the cases for rides that start in Manhattan, and in 49% elsewhere.
- **It hardly works the other way round.** When Lyft is dear, Uber is at least 10% cheaper in about one case in four.
- **Walking helps too.** The best zone within a mile was at least 10% cheaper in 44%.
- **Inside Manhattan the yellow taxi is the cheap one,** even on an ordinary day. Before tip Uber cost 39% more in the middle, Lyft 25% more. With Uber at 25 to 50% above usual it was 93% more.
- **Waiting does work when the price is extreme.** At twice the usual price or more, 12% is off after 15 minutes, 30% after an hour, 43% after two hours.

![How often each move finds a price at least 10% lower when Uber costs 25 to 50% more than usual: wait 15 minutes 33%, wait an hour 40%, walk within a mile 44%, Lyft outside Manhattan 49%, Lyft in Manhattan 74%; an ordinary price 15 minutes later 20%](img/ride-prices.png)

**What to do with it.** Open the other app before you wait. In Manhattan look for a yellow taxi. Wait only if the price is about double or if you have an hour. High prices fade faster at night and in the morning (12 and 9% after an hour) than in the evening rush (4%).

## The test

The [plan](../plans/ride-prices.md) was written before any price was seen. We practiced on January, April, July and October 2025, wrote eleven claims, then opened January, April, July and September 2026 once. The price of a ride is its fare divided by the usual fare of the same company for that length, duration and pair of boroughs. The price of a moment is the middle of at least 5 rides that start in one zone within 5 minutes, against what is usual there at that hour of the week.

A price picked because it is high is partly high by luck, and then falls by itself. So the rides were split at random. One half picks the high moments, the other half measures them, now and later. Without this step waiting looks several times better than it is.

| Claim (2026) | Result | |
|---|---|---|
| Uber 25 to 50% up: 2 to 6% lower after 15 minutes, 4 to 11% after 60, in each month | 2.5%, 5.4% | held |
| After 15 minutes at least 10% lower in no more than 42%, at least 10% higher in 15% or more | 33%, 25% | held |
| 50 to 100% up: 12 to 25% lower after an hour, 18% or more after two | 17%, 24% | held |
| Twice or more: at least 20% lower after an hour, 35% after two | 30%, 43% | held |
| Uber 25% or more up: best zone within a mile 3 to 12% cheaper, at least 10% cheaper in 35% or more | 8.6%, 47% | held |
| **Uber 25 to 50% up: Lyft at least 10% cheaper in 70% or more, in 35 to 62% at ordinary prices, in each month** | 62 to 69%, 19 to 30% | **failed** |
| Lyft 25 to 50% up: Uber at least 10% cheaper in 30% or less | 21% | held |
| Inside Manhattan, ordinary: Uber 25 to 55% above the taxi, Lyft 8 to 30% | 39%, 25% | held |
| The same with Uber 25 to 50% up: at least 70% above, dearer in 95% of the rides | 93%, 97% | held |
| **From JFK and LaGuardia, ordinary: Uber 5 to 25% above the taxi in each month** | 12 to 29% | **failed** |
| Our forecast has 25% less error than "as now" and 15% less than "back to usual" after 15 minutes; 30 and 12% after 30 minutes | 37, 44%; 41, 36% | held |

**Nine of eleven held.** Both failures have a reason that matters. Lyft was clearly the cheaper app in 2025. During 2026 it became dearer, and at ordinary prices the two are now about equal across the city. And at the airports Uber rose against the taxi.

**We tried to break it.** Without the five busiest days of each month waiting gives the same (2.6% after 15 minutes, 5.0% after an hour). With at least 15 rides in each half, so with less luck in the pick, it is 3.6 and 8.2%. The files do not say whether a ride was a plain or a larger car. With the cheaper quarter of the rides instead of the middle one the high price is smaller (10% above usual where the middle was picked at 25 to 50%), but it falls just as slowly.

**Second count.** Another AI, which did not see our code, plan or results, worked from the raw files for April and September 2026. Waiting: 2.4 to 3.7% lower after 15 minutes, 6 to 11% after an hour. Walking: 51 to 66% at least 10% cheaper, more than we found. Taxi inside Manhattan: Uber 38 to 41% and Lyft 25 to 30% above it. Lyft when Uber is high: 46 to 49% at least 10% cheaper, or 67 to 68% where many rides start. That was below our 66%, so we looked again. Our first figure compared one typical trip. Measured on the Lyft rides themselves it is 63%, and that is a mixture: 74% in Manhattan, 49% elsewhere. The two numbers above come from this later look, not from the test.

## What this does not say

- **These are prices that were paid, not prices that were shown.** People who found the ride too dear are missing.
- "25 to 50% above usual" is the middle of a zone, seen afterwards. The app does not show it. In the half that measures, these moments were 15% above usual on average, because part of a high pick is luck.
- One price can differ from the middle by a quarter either way.
- A 10% change is common by chance alone. That is why the grey bar is there.
- Finding a free taxi takes time, and that is not counted. A 20% tip takes away more than half of the taxi's lead over Uber in Manhattan at ordinary prices. At the airports it takes nearly all of it.
- New York only. The city caps and taxes these rides in its own way.
- Known before: papers on how surge prices work, and that prices differ between the apps. In one search we found no public table of what waiting gives.

## Details

Source: [New York City Taxi and Limousine Commission, trip record data](https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page), eight monthly files of app rides (165 million rides) and of yellow taxis. Shared rides, wheelchair requests and rides under half a mile or over 30 miles are left out. Taxi comparisons use the same two zones, the same three hours of the day, workdays and weekends apart, without tolls and tips. Code: [`surge.py`](../code/augur/surge.py). Tables: [`surge_practice.json`](../results/surge_practice.json), [`surge_exam.json`](../results/surge_exam.json), [`surge_break.json`](../results/surge_break.json).
