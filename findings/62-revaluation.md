# Who pays more after the next revaluation? Last year's home sales already say something

**In plain words.** Connecticut towns set the tax value of every home anew once in five years. The town needs about the same money the day after; it is split differently. A home whose value went up more than its neighbors' pays more, one that went up less pays less. Owners learn it from a letter in winter. We asked whether it can be told a year earlier, from the homes that were sold in the twelve months before.

We learned on 47 towns revalued in 2022 and 2023 and tested once on 46 other towns revalued in 2024 and 2025: 252,616 homes that we could follow, 7,032 sales.

- **It can be told, but only in part.** Of the fifth of homes we named as most likely to pay more, 40% saw their share rise by 5% or more against the town's middle home. Of the fifth we named as least likely, 11%. The forecast was better than "everybody rises alike" in 38 of 46 towns.
- **Most of it stays open.** The forecast explains 13% of the differences between homes (range 9 to 18%). The other 87% it does not.
- **Cheaper homes usually end up with more of the bill.** In 80% of the towns the cheapest third rose more than the dearest third.
- **Local sales matter where there are enough of them.** In towns with 100 or more sales the forecast explains 17%.

![Homes that paid more and less, by forecast; Stamford 2022](img/revaluation.png)

**Stamford.** For the revaluation of 2022, forecast with weights from the other towns only, 40 of 50 groups of neighborhood and type moved in the direction we said. Two-to-four family homes: we say 6% more, it was 6% more. Condos: right direction, but we say 3% less and it was 11% less. **The next one is October 1, 2027.** From sales until April 2026: two-to-four family homes about 4% more than the city's middle home, condos 2% more, single-family homes 1% less. These forecasts, home by home for 32 towns, are sealed (sha256 `39e5b07d32f4ef3d1038332ef816c0b22b9140df4aacf42861c7b2cc17245e17`) and will be scored when the state's file for 2028 is out.

**What to do with it.** If you own a two-to-four family home, or a cheap home in a town that is revalued next, do not plan with today's tax bill. When the letter comes, compare the new value with sales of the last twelve months on your street: the time to appeal is short.

**How sure is it?** Eight claims were written down before the towns of 2024 and 2025 were opened. **All eight came true.** Homes that were sold themselves are not the reason: without them it is the same 13%.

**Second count.** A separate Claude that saw only the rules, not our code or numbers, built it again from the state's files: 13.3% explained, better in 39 of 46 towns, 40% against 11%. With the sale prices shuffled, the sales add nothing, as it should be. Its cautions: only 18% of condos can be followed from one file to the next, so read the condo numbers as rough. Without the five towns where it works best, the forecast still explains 8.5%, but what the local sales add is then no longer certain; the same holds in towns with fewer than 100 sales. In 7 towns it was worse than "all alike", Greenwich most of all.

**What this does not show.** It compares homes with homes. Shops, offices and apartment blocks carry part of the bill too, and when their values fall behind, all homes pay more. A change of the budget moves every bill as well. Homes that were rebuilt are mostly left out.

**Known before.** That a revaluation shifts the bill between owners, and that house types move apart, is well known ([the state legislature's explanation](https://www.cga.ct.gov/2014/rpt/2014-R-0280.htm), [a newspaper's](https://www.yahoo.com/news/articles/7-things-know-connecticut-property-091500443.html)). In a short search we did not find a test of how well it can be told ahead, home by home.

Data: State of Connecticut, yearly property files, for example [2022](https://data.ct.gov/d/i7xw-titi), [2025](https://data.ct.gov/d/rny9-6ak2) and [2026](https://data.ct.gov/d/ibe8-9i3q). We load no owner, address, parcel number or map place. Code: `code/augur/reval27.py`, `code/augur/cthouse.py`. Plan: `plans/revaluation.md`.
