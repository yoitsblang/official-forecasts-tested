# The cheap airport nearby. Chicago has one, New York does not

**In plain words.** In many US areas people can choose between airports. We used the government's table of fares people really paid to ask whether last year's cheapest airport is still the cheapest, and how much it saves.

- **In 82% of the choices last year's cheapest airport was the cheapest again.** The same area, the same destination, the same quarter a year later.
- **In 69% it was not the busiest one.** Then it was $46 cheaper per person and direction, on average. In one case of ten it turned out dearer.
- **The saving comes from other airlines, not from the airport.** Where one airline flies from both, it costs about the same at both. Someone who already takes the cheapest airline at the busiest airport gains $13 to $26, not $46.
- **The lead tells how sure it is.** Ahead by less than $10: again cheapest in 54%. Ahead by $30 to $60: 91%. By $60 or more: 96%.
- **Some areas have one cheap airport for everything.** Near Chicago (Midway), Dallas (Love Field) and Houston (Hobby), always taking that one is as good as looking it up: right in 89 to 97%.
- **New York has none.** Always taking one airport is right in 30%, about as good as guessing (29%). It depends on the destination. Looking it up is right in 62%.

![How often last year's cheapest airport is the cheapest again, by area: Tampa 99%, Phoenix 98%, Chicago 97%, Dallas 94%, Houston and Miami 90%, San Francisco 82%, Washington 77%, Cleveland 76%, Los Angeles 72%, Boston 68%, New York 62%](img/nearby-airport.png)

**What to do with it.** Near Chicago, Dallas or Houston start with the airport named above. Near New York, Boston or Washington look up your destination, and trust a lead of $30 or more.

## The test

The [plan](../plans/nearby-airport.md) was written before any fare by airport was seen. We practiced on 2015 to 2019 and 2022, wrote ten claims, then opened January 2023 to June 2026 once: 7,938 choices. A choice is one area, one destination and one quarter, with at least two airports that each have 10 travelers a day to that place. The rule: take the airport that had the lowest average fare in the same quarter a year before.

| Claim (2023 to June 2026) | Result | |
|---|---|---|
| Again the cheapest in 72 to 85%, in each year | 81, 81, 82, 82% | held |
| **Not the busiest airport in 48 to 70%, in each year** | 69, 69, 67, 71% | **failed** |
| Then $25 to $55 below the busiest, dearer in 22% or less, in each year | $44, 44, 46, 52; 12, 12, 9, 7% | held |
| Lead under $10: again cheapest in 45 to 65%; $30 to $60: 86% or more; $60 and more: 92% or more | 54, 91, 96% | held |
| With a $45 bag on airlines that charge for one, at least 80% of the saving stays | 91% | held |
| Dallas, Chicago, Houston: 84% or more in each | 94, 97, 90% | held |
| New York is the least sure of the large areas, 45 to 70% | 62% | held |
| San Francisco area: another airport in 65% or more, then $30 or more cheaper | 90%, $61 | held |
| A table two years old still names the cheapest in 66 to 80% | 77% | held |
| Trips under 750 miles are surer than trips of 1,500 and more, by 4 points | 83 against 76% | held |

**Nine of ten held.** The failure is narrow and points the other way: in the first half of 2026 the cheapest airport was even more often not the busiest one.

**A later look, not part of the test.** We compared the table with a habit: always take the airport that is most often the cheapest in the area. All in all the table is right in 82% and the habit in 72%. Most of the difference comes from a few areas: New York (62 against 30%), Cleveland (76 against 51%), Washington (77 against 57%), Boston (68 against 49%), Los Angeles (72 against 64%). Counting travelers instead of choices changes little: 80% again cheapest, $47 saved.

**Second count.** Another AI, which did not see our code, plan or results, worked from the raw table. It found the same 7,938 choices: 82% again cheapest, 69% not the busiest, $46 cheaper then, 10% dearer. By lead 54, 71, 80, 91 and 96%. Always the same airport in New York: 31%. It also found what we had missed, where the saving comes from. In 1,799 cases one airline shows at both airports, and its fare differs by $1 in the mean. Among the airlines that are the largest at both it is $19, but these are only 535 cases. Comparing the cheapest airline at each airport gives $13, or $26 when only airlines with at least a tenth of the travelers count. In Dallas, Houston and Los Angeles the cheapest airline at the busiest airport is even cheaper than the one at the other airport, by $35, $24 and $8. These numbers come from the second count alone.

## What this does not say

- **An average fare is not the price you will see.** It mixes early and late bookers, flights with and without a stop, economy and first class. Business travelers pay more and may prefer the near airport. That alone can make an airport look dearer than it is for you.
- The way to the airport is not counted. $46 can be gone after one taxi ride.
- Bags are not in the fare. The table names only two airlines per airport pair, so the bag and airline tests are rough.
- Each fare covers both directions of a route.
- Known before: that low-cost airlines pull fares down, and that nearby airports differ. In a search of our own notes and plans we had not covered it. We did not make a full search of the literature.

## Details

Source: [US Department of Transportation, Consumer Airfare Report, Table 1a](https://data.transportation.gov/Aviation/Consumer-Airfare-Report-Table-1a-All-U-S-Airport-P/tfrh-tu9e), from a 10% sample of tickets, first quarter of 1993 to second quarter of 2026. Code: [`airfare.py`](../code/augur/airfare.py), [`airfare_break.py`](../code/augur/airfare_break.py). Tables: [`airfare_practice.json`](../results/airfare_practice.json), [`airfare_exam.json`](../results/airfare_exam.json), [`airfare_break.json`](../results/airfare_break.json).
