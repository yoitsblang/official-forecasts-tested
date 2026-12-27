# The wind blows, the power does not come: official wind forecasts miss the off switch

**In plain words.** On sunny, windy days Europe can have more electricity than it can use. The price for the next day then falls to zero or below, and wind farms are switched off. That is known. The official wind power forecast, published the day before, does not seem to take it into account, although the price is known by early afternoon.

- **In hours with a German price under minus 20 euro, Germany got 30% less wind power than officially forecast, Denmark 36%, the Netherlands 38%, Spain 42%.** In hours with a normal price the forecasts of Germany, the Netherlands and Spain were right within 5%.
- **It is the price, not the wind.** With the same amount of wind forecast in the same country, 9% was missing when power cost nothing and nothing was missing otherwise.
- **It can be corrected the evening before.** We let our forecasts for wind, sun and demand in 27 countries see each other and the price. In the hours when power cost nothing, the wind forecast came 12% closer than our own best one, and 26% closer than the official one.
- **On ordinary days it hardly matters.** Over all hours the gain on our own forecast was 1.4%.

![Wind power delivered against the official day-ahead forecast by the German price of the hour. Over 60 euro: Germany plus 1%, Netherlands plus 4, Spain minus 1, Denmark plus 19. About zero: minus 5, 14, 19 and 4. Under minus 20 euro: minus 30, 38, 42 and 36](img/wind-switched-off.png)

**Why it matters.** The German price was zero or less in 1 to 2% of all hours in 2020 to 2022, 4% in 2023, 6% in 2024, 7.5% in 2025 and 6% in 2026. In those hours the 27 countries together got 3.6, 5.5 and 3.9 terawatt hours less wind power in 2024, 2025 and 2026 than the official forecasts said, 11 to 15% of it. A grid operator who takes the forecast at its word plans with power that will not come.

## The test

The [plan](../plans/wind-switched-off.md) with eight claims was written before the exam. The idea itself came from looking at days inside the exam period, which the plan says openly. Size, model and claims came only from data up to 2023. The exam, January 2024 to December 21, 2026, was opened once.

| Claim | Result | |
|---|---|---|
| Hours at 1 euro or less: at least 4% closer than our forecast before | 12.1% (10.2 to 13.9) | held |
| The same in Germany, the Netherlands, Denmark, Belgium: at least 10% | 19.5% (15.0 to 23.3) | held |
| Closer than the same correction without the other forecasts | 9.8% (7.9 to 11.7) | held |
| All hours: closer than before | 1.35% (0.9 to 1.8) | held |
| At minus 20 or less at least 15% short of the official forecast in Germany, the Netherlands and Denmark, at 60 or more under 5% off in the first two | 30, 38, 36%; 1 and 5% | held |
| Much wind and sun but a normal price: change between minus 2 and plus 2% | 2.0% | held |
| After the correction less than half of the shortfall is left | 8.9% short before, 1.0% too much after | held |
| Demand, all hours: closer than before, and than the correction alone | 1.3% (1.0 to 1.5) and 1.3% | held |

For sun we made no claim, because it had failed in practice.

**We tried to break it.** The shortfall starts in the hour in which the price crosses zero: nothing the hour before, then 3, 6 and 9%. With what the other forecasts say taken from a wrong day, the gain falls from 12 to 6%, so about half of it comes from a country's own record in such hours. Leaving out only the price costs little (1.3%): how much wind and sun Europe expects already tells most of it.

**Second count.** Another AI, which did not see our code, plan or results, worked from the raw data and made its own choices. It found 30, 38 and 36% missing in the same three countries, and 42% in Spain, 39% in Poland, 34% in France, 14% in Belgium. Three things it added:

- **At sea more is switched off than on land.** Denmark's wind farms at sea delivered a quarter of the forecast, those on land all of it, in the same hours.
- **When the price comes back above zero, so does the power, within one hour.** The Netherlands go from 86 to 99% of the forecast. Weather rarely does that.
- **Sweden is the check.** It has its own water power and prices, and its wind power came in as forecast (98%).

## What this does not say

- **Not that nobody knew.** That German wind farms stop at prices below zero has been measured well, for example by [Hirth (2026)](https://arxiv.org/abs/2609.10053), who comes to about 35% between minus 20 and minus 50 euro. We did not find a test of the official forecasts, or a correction with the price that is already known. We may have missed one.
- Part of the shortfall can be orders from the grid operator because lines are full, which happens at the same hours, above all in Poland and Spain.
- A price is low partly because too much wind was forecast. That makes a small shortfall even if nothing is switched off. Sweden suggests about one point.
- The German price stands in for all countries.

## Details

Sources: ENTSO-E actual and day-ahead forecast generation and load through [Energy-Charts](https://www.energy-charts.info/), German day-ahead price from [SMARD](https://www.smard.de/en). 664,638 country hours of wind, 1,086 days; 1,955 hours with a German price at 1 euro or less. Ranges from redrawing whole blocks of days. Code: [`glue.py`](../code/augur/glue.py), [`glue_break.py`](../code/augur/glue_break.py), [`glue_price.py`](../code/augur/glue_price.py). Tables: [`glue_exam.json`](../results/glue_exam.json), [`glue_attack.json`](../results/glue_attack.json), [`glue_practice.json`](../results/glue_practice.json).
