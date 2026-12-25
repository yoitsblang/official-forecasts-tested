# The town says your house is worth more. Is it too high?

**In plain words.** Connecticut towns set new home values every five years, and owners pay property tax on that number until the next time. 32 towns did it as of October 1, 2026, among them Hartford, New Haven, West Hartford and Manchester. An appeal is due by February 20, 2027. We took 13,759 homes in 98 towns with new values from 2022 to 2025 that were sold within a year afterwards, and compared the town's value with the price.

- **About one home in nine (11%) was valued at least 10% too high.** When it was, the usual cut needed to make it right was about 17%.
- **The best sign is what you paid.** Bring your price up to today's level with the state's price index. If the town's value is more than 10% above that, it was too high in 18% of cases. If it is more than 5% below, in 3%.
- **This works only if you bought in a normal sale.** A price from family, a bank or an estate tells you nothing.
- **What people complain about says little.** Homes whose value rose more than most in town were too high in 15% of cases, the others in 11%.
- **Old homes and long owners have it a little more often.** Built more than 90 years ago: 15% against 10%. Same owner for more than 12 years: 14% against 10%.

![Share of homes valued at least 10% too high, by the town's value as a share of the price paid, brought up to date: below 80% 2%, 80 to 90% 3%, 90 to 95% 4%, 95 to 100% 8%, 100 to 110% 14%, above 110% 18%. All homes 11%](img/house-value.png)

**What to do with it.** Take your price and multiply it by the change in the [state's house price index](https://fred.stlouisfed.org/series/CTSTHPI) since then. If the town's value is well above the result, get the town's record of your house, check size and condition, and find three to five similar sales close to October 1. If it is well below, let it go.

**What this does not say.** Even in the worst group four of five values were not that much too high, so this tells you whether to look, not that you will win. Homes that sell are not all homes. The index is for the whole state and doesn't know your street, or your new kitchen. This is not tax or legal advice.

## "Cheap homes are overvalued." It depends on the sorting

This is often said about property tax, so we checked it. Here "too high" means compared with the town's other homes, which is what moves the tax bill. We sorted the same homes in three ways, and the answer turned round:

| Sorted by | Cheapest fifth too high | Dearest fifth too high |
|---|---|---|
| the town's value | 17% | 32% |
| the sale price | 34% | 18% |
| the middle of both | 25% | 24% |

A home that happened to sell for little lands among the "cheap" ones and looks overvalued. A home that the town rated too high lands among the "dear" ones. Only the middle sorting is fair to both, and it shows no difference. (These are the second count's numbers; ours show the same turn.) One year is different: for the 2025 revaluations cheap homes were too high more often even by the middle sorting, 29 against 13%. So the complaint can be right in a given year. It can't be read off a list sorted by price.

## The test

The [plan](../plans/house-value.md) and its ten claims were written after looking at the revaluations of 2022 and 2023. Then 2024 and 2025 (45 towns, 5,057 sales) was opened once. These figures use a simpler price trend than the ones above, as written in the plan, and come out about two points higher.

| Claim | Result | |
|---|---|---|
| 9 to 17% of homes at least 10% too high | 13.1% | held |
| A forecast from what an owner knows is at least 1.5% closer than the average share | 1.8% (0.5 to 3.4) | held, just |
| Its highest tenth at least 19% too high, its lowest at most 8% | 21.7 and 5.2% | held |
| Value below 95% of the price paid: at most 6%; above 110%: at least 13% | 4.2 and 20.7% | held |
| Held more than 12 years: at least 2 points more than 3 to 12 years | 16.7 and 11.2% | held |
| The rise says little: top fifth at most 1.7 times the rest | 1.40 times | held |
| Sorted by the town's value, the dearest fifth at least 1.4 times the cheapest | 1.62 | held |
| Sorted by price, the cheapest at least 1.3 times the dearest | 2.31 | held |
| Sorted by the middle, a ratio of 0.75 to 1.35 | 1.31 (0.95 to 1.68) | held, just |
| Older than 90 years: at least 1.2 times newer homes | 1.38 | held |

**The catch.** The forecast gained 3.0% in the towns of 2024 and nothing in those of 2025. Only the price paid pointed the right way in all four years, so use that and not the forecast. In the 2025 towns it was weaker too: 10% against 1%.

**Second count, and a mistake it found.** A separate program, written without seeing our code or results, started from the raw files. It found 10.9% too high (ours 10.8), 3.3% below and 18.4% above for normal purchases (ours 2.9 and 17.8). It also found that **our first run had mixed up ten towns**: in the state's files the homes of West Hartford carry Hartford's number, Manchester's carry Chester's, and so on, about 83,000 homes a year. We repaired that and ran everything again. All ten claims held before and after. [First](../results/cthouse_exam_first_run_town_bug.json) and [second](../results/cthouse_exam.json) run are both here. Whoever uses these files should go by the town's name, not its number.

## Details

Sources: yearly property files of the state, 2022 to 2026 ([2026](https://data.ct.gov/d/ibe8-9i3q)), the [schedule of revaluations](https://portal.ct.gov/opm/igpp/publications/revaluation-date-by-municipality), [house price index](https://fred.stlouisfed.org/series/CTSTHPI) of the Federal Housing Finance Agency. We never loaded owners, addresses or parcel numbers. "Too high" means at least 10% above the later sale price, brought back to October 1 month by month. On the deadline: February 20, 2027 is a Saturday, and under a [new state law](https://prdext2.cga.ct.gov/2026/sum/pdf/2026SUM00114-R01SB-00362-SUM.pdf) the next working day counts too; some towns get a month longer. Ask your assessor. Code: [`cthouse.py`](../code/augur/cthouse.py), tables: [`cthouse_tables.json`](../results/cthouse_tables.json).
