# F479: does Connecticut rush to spend what's left before June 30?

Written 11:27 AM, December 29, 2026. Seen before: yearly totals by kind of spending, and four months of 2019 for a few kinds of goods. No June figure has been seen.

**Question.** Most of the money that the legislature gives to an agency's General Fund accounts lapses on June 30. Federal and bond money mostly doesn't. Researchers found a rush of poor purchases in the last week of the federal budget year (Liebman and Mahoney 2017). Does Connecticut's checkbook show a rush in June, and only in the money that lapses?

**Source.** The state's payment file, data.ct.gov ajdm-rvz7, budget years 2020 to 2026 (July to June), by invoice date.

**Goods that can wait** (account codes): office supplies 54060, controllable and other property 54150 and 54151, IT hardware 54153, 54154, 55700, IT supplies 53920, office equipment 55610, general equipment 55690, printing supplies 54180, promotional supplies 54200, educational supplies 54240, clothing 54020, publications 54190.
**Goods that can't wait** (the control): food 54050, drugs 54040, medical supplies 54140, electricity 53331 (without the subsidy line of the budget office), natural gas 53338, water 53334, laboratory supplies 54090.
**Money that lapses:** General Fund (fund code 11000). **Money that mostly doesn't:** all other funds.

**Rules.**
1. June ratio = spending with an invoice date in June, divided by the average of the other eleven months of the same budget year (all invoice dates from July 1 to June 30, whatever year the payment was booked in).
2. Main number: June ratio of goods that can wait, General Fund, for each year and for all seven together.
3. The same for May, to see orders placed a little earlier.
4. Extra spending = June minus the average month, in dollars, summed over the years.
5. By agency, only for agencies with at least $1 million of such goods in the seven years.

**Guesses, written first.**
A. June ratio in the General Fund for goods that can wait: at least 1.5 over all years.
B. It's higher than in the other funds in at least six of seven years, and at least 1.3 times as high over all.
C. Goods that can't wait stay under 1.25 in the General Fund.
D. The extra spending in June is at least $1 million a year on average.

If A or B fails there's no rush to report, and that will be written down as the result.

## Results (December 29, 2026)
Second count by a helper that saw only the rules, from all 1,341,142 payments: same numbers. The file's "invoice date" equals the payment date in every row, so all of this is "paid in June". The state budget office's electricity subsidy and vehicle charging lines were left out.

| June ratio | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 | All |
|---|---|---|---|---|---|---|---|---|
| Can wait, General Fund ($177.6M) | 2.96 | 2.38 | 1.92 | 1.99 | 2.38 | 2.92 | 2.93 | 2.50 |
| Can wait, other funds ($446.1M) | 1.98 | 0.81 | 1.34 | 3.72 | 2.12 | 1.22 | 1.23 | 1.66 |
| Can't wait, General Fund ($989.3M) | 1.18 | 1.10 | 1.22 | 1.13 | 1.11 | 1.74 | 1.31 | 1.27 |
| Can't wait, other funds ($1,508.7M) | 1.86 | 0.66 | 1.18 | 0.50 | 0.93 | 0.61 | 0.85 | 0.96 |

May, all years: 1.31, 1.44, 0.97, 1.57.

- A holds (2.50). B holds as written (6 of 7 years, 1.51 times), but it isn't robust: without the ten largest payments of every month it's 2.32 against 2.20. C fails (1.27; without drugs 1.12). D holds ($2.83 million a year; about $2.2 million if June and the next July are taken together).
- The guess behind the study, "only in the money that lapses", is not shown.
- Without June's ten largest payments a year the ratio is 1.36, a one-sided cut. Number of payments: 1.36. Equipment and hardware 5.01, the rest 1.51. June 22 to 30: half of June's dollars, against 32% in other months.
- Some of the other funds (Transportation, Insurance, Banking, Workers' Compensation) lapse too. They show 3.1.
