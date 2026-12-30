# The gap clock: how long shops keep a license, read from the numbers that are missing

**Finished December 30, 2026.** Many public offices only publish the licenses that are valid today. Whoever closed is gone from the list, so the list alone doesn't seem to say how long a new shop lasts. We found a way to read it anyway.

License numbers are usually handed out in order. If numbers 5,001 to 5,100 were given out in 2016 and only 45 of them are on today's list, then about 45% of the licenses of 2016 are still valid. The only thing missing is the year in which each number was given out, and that can be worked out too.

![Used car dealers' license numbers by year, and the test on six trades](img/gap-clock.png)

## Two ways to date a number

1. **Founding dates.** A firm can't get a license before it exists, and many are founded shortly before. Among neighboring numbers, the newest founding dates in the state's company register mark the time.
2. **The month wheel.** Many licenses end in the month in which they were given out. Along the numbers, those months go round like the hand of a clock. Counting the turns back from today dates every number, without any other list.

## Does it work?

Connecticut's big license table also keeps the licenses that ended, with their dates. We hid those, ran the method on the valid ones only, and then compared. The rules and our guesses were written down first, and the settings were chosen on other trades.

| Test on six trades, licenses of 2008 to 2024 | Middle error | Average error |
|---|---|---|
| Gap clock, our count | 3.7 points | 5.8 points |
| Gap clock, second count with its own code | 1.9 points | 3.9 points |
| Habit: the average of other trades for that year | | 11.5 to 12.1 points |

The second counter improved two steps after seeing its first comparison with the truth. Its very first run had an average error of 5.1 points.

The month wheel was tested on three trades. It missed the true date by 0.7, 1.7 and 2.9 months in the middle.

**One guess failed.** We expected dates within six months for all six trades. For home improvement contractors the numbers jump, and one block of numbers was used years earlier, so the dates were far off. There the method missed by about 40 points or more in the newest years. It has to be checked for jumps before it's used.

## First use: car shops in Connecticut

The motor vehicle department's weekly list holds only valid licenses. Read with the month wheel:

| License given out in | Repair shops still valid | Used car dealers | New car dealers |
|---|---|---|---|
| 2010 to 2014 | 30% | 33% | 29% |
| 2015 to 2019 | 49% | 49% | 50% |
| 2020 to 2022 | 71% | 60% | 76% |
| 2023 to 2025 | 86% | 88% | 85% |

- **About half of the licenses are still valid after nine years.** The yearly loss is close to 7.5% in all three groups.
- **Used car dealers don't end sooner than repair shops, as far as this can show.** We had guessed they do. In 2020 to 2022 it looks that way, but more than a third of the valid repair numbers of those years belong to chains with four or more licenses that got new numbers together. Without the chains both are at about 60%.
- **Fewer used car licenses are given out.** About 870 numbers in 2005 to 2009, about 520 in 2015 to 2019. (The second count has about 720 for the earlier years. Dates that far back are less sure.)

## What it can't tell

- **An ended license isn't a failed shop.** The owner may have retired, sold it, moved, or changed to another kind of license.
- **Some numbers may never have been used.** Then the true shares are higher than shown. In the liquor trades that is 12 to 14% of all numbers. The newest car numbers show few such holes, but for older years it can't be tested.
- **A new number isn't always a new shop.** Chains and takeovers get new numbers as well.
- Single years are shaky, so only groups of years are shown for cars. No shop is named.

We looked for earlier descriptions of this method and found none. The nearest relative is the [German tank problem](https://epub.ub.uni-muenchen.de/2094/1/paper_499.pdf), where the size of a whole series is estimated from a few serial numbers. If you know of earlier work, please tell us and we'll add it.

## Check it yourself

- Data: [car dealers and repairers](https://data.ct.gov/d/apne-w8c6), [state licenses](https://data.ct.gov/d/ngch-56tr), [company register](https://data.ct.gov/d/n7gp-d28j).
- [Plan with all guesses and results](../plans/gapclock.md), [code](../code/augur/gapclock.py).
- Law on car dealers and repairers: [Connecticut General Statutes, chapter 246, section 14-52](https://www.cga.ct.gov/current/pub/chap_246.htm#sec_14-52).
