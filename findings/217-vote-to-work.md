# After voters say yes to a school building loan, when does the money come?

**In plain words.** California voters often allow their school district to borrow for buildings. In November 2026 more than fifty districts got a yes, [according to EdSource](https://edsource.org/2026/california-school-bond-measure-results-november-2026/771649). Then people wait. We joined 24 years of votes with the loans that followed, and with [how fast loans are spent](214-bond-spending.md).

![Share borrowed and spent by years after the vote, and by size](img/vote-to-work.png)

**What came out**
- **The first loan comes fast.** About half of the districts sell one within six months, and about 8 in 10 within a year.
- **Most of the money comes slowly.** After two years 29% of what voters allowed is borrowed, after five years 62%, after ten years 83%.
- **Building comes slower still.** Two years after the vote about 9% is spent, after five years 38%. Half is reached only after more than six years.
- **Size decides.** With up to $10 million allowed, 69% is borrowed after two years. Above $300 million it's 23%.
- **It can be forecast.** From size, kind of district, and the vote, our rule misses the two-year share by 20 points for a single district. Taking the average for everybody misses by 26. For all 216 votes of 2024 together ($40 billion) the rule said 26.4% after two years. It was 25.7%.

**What it's good for**
- **Parents and voters:** if little has happened two years after the vote, that's normal, above all for a large amount. After five years it's fair to ask what's left and why.
- **Builders and suppliers:** the busy years are about three to seven years after a vote. So the work of 2027 comes mostly from the votes of 2020, 2022 and 2024.
- **Districts:** a yardstick for your own plan.

Borrowing slowly isn't a fault. Districts borrow in steps to keep the tax at the level they promised, and money that sits around has to be spent within a few years under federal rules.

**How we tested it.** We wrote down rules and guesses first, practiced on votes from 2002 to 2016, and then opened November 2018 to 2022 once. Three of five guesses held. We had said 30 to 50% would be borrowed after two years, and it was 23% there. We had also said at least 5% of the votes would have no loan at all after five years, and it was 1%. We can't tell which district will be quick with its first loan. The votes of 2024 were a second test. A second count, written from our rules alone without seeing our code or results, comes within about three points everywhere: 32% borrowed after two years in the older votes (ours 30%), 62% after five (ours 60%), and for 2024 a forecast of 26.3% against a real 26.5%.

**Sealed:** the forecast for the [14 votes of June 2026](../live/votetowork/june2026.csv), score in June 2028. The votes of November 2026 follow as soon as the state adds them to its list.

**Where it falls short**
- Votes and loans are joined by the name of the district and the year of the vote in the name of the loan. Where a loan doesn't name its vote, it's missing. Los Angeles Unified mixes several votes in one loan, so it's left out. We noticed that only after the test, but none of the five results changes with it.
- The numbers for seven years and for spending are worked out from the other curves, not counted vote by vote.
- A few votes are marked wrong in the state's list (passed, but below the needed share, or the other way round). We left those out and will tell the state.

Data: [DebtWatch](https://debtwatch.treasurer.ca.gov/) of the California State Treasurer, downloaded January 1, 2027. Code: [votetowork.py](../code/augur/votetowork.py), rules, guesses and all results: [votetowork.md](../plans/votetowork.md).
