# The end of a car lease: buy the car or hand back the keys?

**In plain words.** A lease contract names a price at which the driver may buy the car at the end. It was fixed about three years earlier and is really a forecast. If the car is worth more by then, handing back the keys gives the difference to the lender. We read 3,299 monthly reports in which lenders list every single lease, and compared that price with what the returned cars sold for.

- **It happens a lot.** Of the returned cars, 63% sold for at least $500 more than the driver's price in 2023, 36% in 2024, 33% in 2025 and 22% in 2026 (January to August). Before 2020 it was 7 to 8%.
- **About $200 million** was left on the table this way in these leases alone, 221,397 returned cars of four lenders. In the middle case it was $1,800 to $1,900 per car in 2024 to 2026, $3,300 in 2023.
- **It depends on the model.** In 2026 a returned Ford Bronco Sport brought $116 for every $100 of its price, a Cadillac XT5 $110. A Nissan Rogue AWD brought $84, a Chevrolet Blazer EV $60.
- **For an electric car, hand it back.** The middle one sold 30% below its price in 2025 and 2026. The lender takes that loss.
- **Most people decide in the right direction, but not all.** Where a model had lately brought over 25% more than the price, 11% still handed the car back. Where it had brought 10 to 20% less, 22% bought it anyway.

![Left: returned cars worth at least 500 dollars more than the buyout price, 8 percent in 2018, 80 percent in 2022, 22 percent in 2026. Right: average sale price for every 100 dollars of buyout price in 2026, Ford Bronco Sport 116, Chevrolet Blazer EV 60](img/lease-end.png)

**What to do with it.** One or two months before the end, look up the buyout price in the contract and ask two or three car buyers for an offer. If the offers are higher, ask the lender for the payoff and whether a dealer may buy the car out. Some lenders sell only to the driver, who then pays the fee and the tax first.

## The test

The [plan](../plans/lease-end.md) was written before the results were seen. We practiced on leases that ended up to 2021, wrote twelve claims, and opened January 2023 to August 2026 once.

| Claim | Result | |
|---|---|---|
| Worth $500 more: 55 to 92% in 2023, 40 to 80% in 2024, 25 to 65% in 2025 | 63, **36**, 33% | **failed** |
| Middle extra of these cars $2,000 to $5,000 in each year | $3,302, **$1,868, $1,861, $1,817** | **failed** |
| More than half bought or traded in 2023, 40 to 80% over all years | 87% and 65% | held |
| The share bought rises with what the model lately brought; at most 35% below 90% of the price, at least 65% above 125% | 20% and 89% | held |
| At least $150 million left on the table | $200 million | held |
| Models keep their place from year to year: rank correlation at least 0.5 in two of three pairs | 0.61, 0.53, 0.80 | held |
| Our forecast: at least 8% less error than the lender's average, 3% less than the model's recent average | 25.1% (19.4 to 29.8) and 11.5% (5.7 to 16.5) | held |
| At least 25% less error than trusting the contract | 32.2% (25.8 to 38.1) | held |
| Better chances for "worth $500 more" than from the lender's average, by at least 3% log loss | 26.0% (19.5 to 31.6) | held |
| Chances and results differ by 15 points at most | 9 points | held |
| Electric cars of 2025 and 2026 at least 10% below the price | 30% below | held |
| Where we said 80% or more, at least 75% came true | 80.6% of 21,315 cars | held |

**Ten of twelve held.** Both failures have one cause: we thought the high prices of 2021 would fade more slowly. In 2023, when the market turned, our forecast was also 12% worse than the model's plain recent average. It was better in the three years after.

**Second count.** Another AI, which did not see our code, rules or results, worked from the same files with its own definitions (leases that ended 2 months before to 6 months after the agreed month). It counted 209,751 returned and sold cars.
- **It agrees on** the shares: 61.7, 34.8, 31.9 and 21.3% (ours 63.1, 36.0, 33.0, 21.8). It counts $187 million. The middle extra is within $30 of ours in every year. The same models lead and trail, electric cars beat their price in 1 to 2 of 100 cases, and the share bought rises with the model's recent sales in the same way.
- **Its forecast is weaker.** Its best mix beats the model's recent average by 5%, ours by 11.5%, and in 2023 and 2024 it lost. Its high chances were too sure, as ours were a little. So a simple look at recent sales of the same model gets you most of the way.
- **Nissan changed its prices.** The middle contract price went from 53% of the sticker price in 2023 to 69% in 2026. That fits the fall of the Rogue: old results of a model do not hold when the lender sets prices differently.
- **"Bought" includes dealers.** The files do not say whether the driver, or a dealer at a trade-in, took the car at the contract price.
- **Two traps in the files.** The "base" residual is not the driver's price; with it the share would be 77%. And 5,000 Volkswagen leases sit in two trusts.

## What this does not say

- People keep the good cars, so the returned ones are the weaker part. The share among all leased cars is probably higher.
- The sale price is what the lender got after its own selling costs, mostly wholesale. A private buyer pays more. Buying the car costs a fee and in most states tax. After a $500 fee per car the $200 million become $162 million, and tax takes more.
- Four lenders: Ford, GM, Nissan and World Omni (Toyota, southeastern United States), only leases that were sold to investors, mostly to people with good credit. BMW and Mercedes do not report what a returned car brought. Volkswagen and Audi look similar (15% in 2026), but many of these cars were sold to the dealer near the contract price, so we left them out.
- Some contract prices are set high on purpose to make the monthly payment low, above all for electric cars. A car that ends far below its price was often a cheap lease.
- We found reports about whole pools of leases, but no public count of this by model and year.

## Details

Source: Form ABS-EE, exhibit 102, U.S. Securities and Exchange Commission (EDGAR). Counted are leases that ended within three months of the agreed month. All sale payments of a car are added up; with only the largest payment the share is 31.8% instead of 33.9%, and with leases that ended in exactly the agreed month 34.9%. Code: [`leaseend.py`](../code/augur/leaseend.py). Tables: [`leaseend_practice.json`](../results/leaseend_practice.json), [`leaseend_exam.json`](../results/leaseend_exam.json).
