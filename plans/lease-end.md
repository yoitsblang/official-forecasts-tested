# F337: at the end of a car lease, is the car worth more than the buyout price? (registered December 26, 2026)

Why: every lease contract names a price at which the driver may buy the car at the end (the contract residual). It was set three years earlier and is a forecast. If the car is worth more, handing back the keys gives money away. Drivers are rarely told. Lenders in public lease trusts must report every single lease every month to the SEC (Form ABS-EE), with the buyout price and what a returned car sold for.
Data: SEC EDGAR, Form ABS-EE exhibit 102, about 3,300 monthly files, March 2017 to December 2026: BMW, Ford, GM, Mercedes, Nissan, Volkswagen/Audi, World Omni (Toyota), a little Porsche. Searched in `research/FINDINGS.md`, all plans and `augur/`: never used here.
Seen before writing: the field names, one Volkswagen file of August 2026 (first two records), and one file of August 2019 per lender with counts by code and the median of sale price over buyout price in that month (0.75 to 0.92). Everything filed in 2023 or later is unseen in its results.

## Unit and outcome
A returned car (termination code 2, checked per lender) that was sold: all sale proceeds added up over the months, sale at least 20% of the buyout price. **Gap** = sale proceeds minus contract buyout price, in dollars and in percent of the buyout price. "Money given away" = gap above $500 (a usual purchase fee).
Sale proceeds are wholesale (dealer or auction), after some costs. A private sale brings more, so the count is careful.

## Questions
- **A.** How often does a returned car sell for more than the driver's buyout price, and how much more, by year?
- **B.** Which makes and models? Do models keep their place from one year to the next?
- **C.** Share of drivers who buy or trade the car instead of returning it, by how much it would have been worth. Do people use the option when it pays? (gap of the model in that quarter from the returned cars, against the share bought)
- **D.** Can the gap be forecast at the moment of decision, from the model's recent sales (two months old), buyout price as a share of the sticker price, age, state?
- **E.** Electric cars against others.

## Split
Practice: months to December 2021 teach and tune; 2022 is a first check. **Exam, once: cars sold January 2023 to October 2026**, each month forecast only from sales reported at least two months before.

## Rulers
(a) gap zero (the contract is right); (b) last known average gap of all cars of that lender; (c) last known gap of the model; (d) ours. Mean absolute error in percent of the buyout price; for the yes/no "worth more by $500", log loss. Whole months resampled.

## What could fool us
- Drivers keep the good ones: returned cars are the worse part of each model. So the true gap of all cars is higher than what we count.
- Lenders fill the fields in different ways; sales can come in parts; small later payments. Codes are read from each lender's own files and checked against sums in the trust's monthly report.
- 2021 and 2022 were a used-car boom. A rule from then may turn.
- Leases in public trusts are prime customers with standard contracts.
- Payments at the end (excess miles, damage) are reported separately and are not part of the sale.

## If it holds
A page "Buy the car or give it back?", a public finding. Claims are written after practice and before the exam. Then a blind second count.

## After practice (files up to December 31, 2021), December 26, 2026, before anything newer was opened
How the lenders fill the form: code 1 = bought, paid off or traded; 2 = returned; 3 = taken back by the lender; 98 = other (mostly total loss). BMW never reports what a returned car brought. Mercedes gives code 1 to all. Volkswagen has mostly early endings and sales near the buyout price (often the dealer that took the car); it is shown alone. Nissan before October 2018 reports parts only: out. So the count uses **Ford, GM, Nissan, World Omni (Toyota)**, leases that ended at most 3 months before or after the agreed month.
545,000 returned and sold cars. Worth at least $500 more than the buyout price: 2017 to 2019 7 to 8%, 2020 22%, 2021 66% (middle extra $3,929; $258 million on 84,000 cars). Bought or traded: 15% in 2019, 22% in 2020, 66% in 2021. In 2021 drivers of models that lately sold more than 25% above the buyout price still handed back 15%.
Forecast (month by month, April 2019 to October 2021): miss 8.5% of the buyout price; 11.3% better than the model rule, 19.4% better than the lender's average, 35% better than "the contract is right". Chances too low while prices rose (2021: said 45%, came 65%). After a first look the chances got a second spread for whole months that move; the practice numbers are with it.
Models from year to year: rank correlation .87, .75, .86, .65.

Change to the exam before opening: leases that **ended** January 2023 to August 2026 (files to November 2026, so that cars have time to be sold). 2022 is used for learning only and is reported, not claimed.

Claims:
1. Returned cars worth at least $500 more than the buyout price: 55 to 92% of those of 2023, 40 to 80% of 2024, 25 to 65% of 2025.
2. The middle extra of these cars is $2,000 to $5,000 in each year 2023 to 2026.
3. More than half of the leases that ended in 2023 were bought or traded, and 40 to 80% over all years.
4. Drivers use the option in the right direction, but not fully: the share bought rises from band to band of what the model lately brought (at most one step backwards); below 90% of the buyout price at most 35%, above 125% at least 65%.
5. Given away by handing back cars worth $500 or more above the price: at least $150 million in the four lenders' public trusts, all years together.
6. Models keep their place from year to year: rank correlation at least .5 in two of three pairs of years.
7. Our forecast misses by at least 8% less than the lender's average and at least 3% less than the model rule.
8. It misses by at least 25% less than "the contract is right".
9. Its chances for "worth $500 more" have at least 3% less log loss than those from the lender's average.
10. In every fifth of our chances said and came differ by 15 points at most.
11. Electric cars of 2025 and 2026: the middle returned one sells at least 10% below its buyout price.
12. Of the returned cars where we had said 80% or more, at least 75% brought $500 more than the price.

## Result of the exam (opened once, December 26, 2026): 10 of 12 claims hold
662,756 leases that ended January 2023 to August 2026; 65.1% bought or traded; 221,397 returned and sold.
| Year | returned, sold | worth $500 more | middle extra of those | given away |
|---|---|---|---|---|
| 2023 | 23,405 | 63.1% | $3,302 | $56 million |
| 2024 | 68,233 | 36.0% | $1,868 | $60 million |
| 2025 | 65,317 | 33.0% | $1,861 | $51 million |
| 2026 to August | 64,442 | 21.8% | $1,817 | $33 million |

1. **Failed**: 2024 was 36.0%, we said 40 to 80%. 2023 (63.1%) and 2025 (33.0%) inside.
2. **Failed**: the middle extra was under $2,000 in 2024, 2025 and 2026.
3. Holds: 86.8% in 2023, 65.1% over all years.
4. Holds: share bought by what the model lately brought: 6, 22, 49, 75, 88, 89%. Below 90% of the price 20%, above 125% 89%.
5. Holds: $200 million ($162 million after a $500 fee per car).
6. Holds: .61, .53, .80.
7. Holds: 25.1% better than the lender's average (19.4 to 29.8), 11.5% better than the model rule (5.7 to 16.5).
8. Holds: 32.2% (25.8 to 38.1).
9. Holds: 26.0% (19.5 to 31.6).
10. Holds: largest difference 9 points. The top fifth was too sure (said 90, came 81).
11. Holds: electric cars 30% below in the middle.
12. Holds: 80.6% of 21,315 cars, middle $2,731.

Also weak: in 2023 our forecast was 12% worse than the plain model rule, because the market turned.

Tries to break it (after the exam): only the largest sale part counted 31.8% instead of 33.9%; leases that ended in the agreed month 34.9%; one sale part only 34.8%; no lease twice; worth at least $1,000 more 28.5% (2024), 25.9%, 17.0%. 94 to 97% of returned cars have a usable sale.

Blind second count (another AI, own rules, 209,751 cars): 61.7, 34.8, 31.9, 21.3% (ours 63.1, 36.0, 33.0, 21.8); $187 million; order of models .71 on average within a lender; electric 1 to 2%; its forecast only 5% better than the model rule (ours 11.5%), worse in 2023 and 2024, high chances too sure. "Bought" includes dealers. Sale prices are after the lender's costs. Nissan raised its contract prices from 53 to 69% of sticker (2023 to 2026).
