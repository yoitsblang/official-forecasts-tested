# Your flight leaves late. Do you still make the connection? Look where the next plane is

**In plain words.** With a late first flight, people take the layover and subtract the delay. We checked that sum on every flight the large US airlines reported from January 2023 to October 2026.

- **When the sum says no, about one in three still makes it.** When it says yes, one in twenty misses it anyway.
- **Two thirds of the saved ones are saved because the next flight is late too.** Planes make up only 3 to 6 minutes on average.
- **The best single hint is where the plane for your next flight is.** With only 0 to 29 minutes left on paper, 95% make it if that plane is due to land after your next flight should leave. If it is due 50 minutes before or earlier, 40 to 43% do.
- **That sure case is rare,** 3% of the close calls. In about one of seven the plane is due less than 35 minutes before the departure or later; then 70% or more make it.
- **At booking:** 30 to 44 minutes of layover work in 77% of the cases, an hour in 90%, an hour and a half in 94%. An hour in the evening is weaker than an hour in the morning.

![Share that makes a close connection by when the next plane should land. After the next departure: 95%. Up to 20 minutes before: 87%. 20 to 34: 72%. 35 to 49: 52%. 50 or more: 42%](img/flight-connections.png)

**What to do with it.** Before you change your booking or give up, open the airline's app and look up your next flight. Many apps show where its plane is coming from. If that plane is still far away, your flight will hardly leave on time. If it is already at the gate, take the sum seriously and get a second plan while there are seats.

"Made it" means here: the next flight really left its gate at least 30 minutes after the first one really reached its gate.

## The test

The [plan](../plans/flight-connections.md) was written before any result was seen. We practiced on 2023 and 2024, wrote the claims, then opened January 2025 to October 2026. First thirteen claims, then, registered as a second part, five about the next plane. A possible connection is two flights of the same airline at an airport where it has 50 or more departures a day, with 30 to 180 minutes between them. "Late" is a first flight that left 15 minutes to 5 hours late.

| Claim, in both years | 2025 | 2026 | |
|---|---|---|---|
| The sum says no: 29 to 40% still make it | 34% | 37% | held |
| The sum says yes: 3 to 7% miss it | 5.2% | 5.0% | held |
| 55 to 75% of the saved are saved by the next flight's delay | 68% | 65% | held |
| A late flight makes up 2.5 to 7 minutes, 35 to 48% make up 10 or more | 3.3; 40% | 5.1; 45% | held |
| After a late first flight the next one is late at least 8 points more often | 12 | 13 | held |
| Layover of 30 to 44 minutes 72 to 83%, 60 to 74 minutes 88 to 94%, 90 to 104 minutes 92 to 97% | 77, 90, 94% | 77, 90, 93% | held |
| Chance by minutes left; an hour at 9 to 11 is at least 4 points safer than at 18 to 20 o'clock | | | held (two claims) |
| Airline and airport pairs keep their place: rank correlation at least 0.80 | 0.93 | 0.84 | held |
| At the same minutes left Southwest is at least 6 points better than American | 14 | 12 | held |
| Our forecast has 14% less error than the sum and 4.5% less than a table by minutes left | 18.5, 6.6% | 19.3, 7.0% | held |
| The delays on the airport's departure board are worth at least 1.5% | 3.1% | 3.0% | held |
| A small formula that runs on a phone is 3.5% better than the table and honest within 5 points | 5.7% | 5.8% | held |
| **Next plane due after the departure time, 0 to 29 minutes left: at least 90% make it** | 95% | 95% | held |
| Next plane due 50 or more minutes before: 33 to 47% | 40% | 43% | held |
| 1 to 30 minutes short on paper: at least 80% if the plane comes after the departure, 5 to 17% if it is 50 minutes early | 85, 11% | 84, 12% | held |
| The next plane's place takes at least 8% off the error, together at least 13.5% less than the table | 10.8, 16.7% | 10.7, 17.0% | held |
| The small formula with it: at least 10.5% better than the table | 13.9% | 13.7% | held |

**Eighteen of eighteen held.** The forecast learned from 2023 and 2024 only.

**We tried to break it.** Some of our pairs use one and the same plane for both flights, and nobody can miss those. Southwest does that often. Without them the first number falls from 34 to 32% and from 37 to 35%. The claims about the next plane are all without such pairs. Asking for 20 or 45 minutes between the flights instead of 30 gives 33 to 36% and 29 to 31%. On days when more than 5% of the flights at the airport were cancelled, a yes of the sum fails in 19 to 20% of the cases, not 5%.

**Second count.** Another AI, which did not see our code, rules or results, worked from the raw files of six months. Without pairs on the same plane it gets 32 and 36% where the sum says no, 5.2% missed where it says yes, 94% when the next plane is due after the departure time, 41 and 45% when it is due 50 or more minutes before. With 1 to 30 minutes short on paper: 84 to 85% and 12 to 14%.

## What this does not say

- **These are pairs of flights, not people.** We see no passengers, no running, no bags and no long walks between terminals. Nor do we see a crew that waits for you.
- **The files have the plane that really flew.** If an airline swaps a late plane for another one, we see the new one, while your app may have shown the old one. So a late next plane helps a little less in real life. The size of this cannot be read from the data. About 1 in 10 cancelled flights have no plane in the files; that flatters the numbers a little as well.
- Airlines do not sell all of these pairs, and passengers do not spread over them evenly.
- Domestic flights only. Doors usually close 10 to 15 minutes before departure.
- A late next flight means that you get there late too. In the sure case it left about 100 minutes late on average.
- Known before: that delays travel with the plane through the day, and that apps show the incoming plane. In one search we found no public table of what it means for a connection.

## Details

Source: [Bureau of Transportation Statistics, On-Time Performance of marketing carriers](https://www.transtats.bts.gov/), US government, public domain. 46 monthly files, about 29 million flights. For each flight one onward flight was drawn at random in each half hour of layover. The next plane is the last arrival of the same tail number at the airport up to ten hours before; what is known of it is taken at the moment the first flight leaves its gate, in the airport's local time. Code: [`connect.py`](../code/augur/connect.py). Tables: [`connect_practice.json`](../results/connect_practice.json), [`connect_exam.json`](../results/connect_exam.json), [`connect_practice2.json`](../results/connect_practice2.json), [`connect_exam2.json`](../results/connect_exam2.json).
