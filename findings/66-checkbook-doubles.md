# Connecticut's public checkbook lists $110 million of payments twice

**Found December 27, 2026.** Connecticut shows the payments it makes in a public file, the [state ledger on data.ct.gov](https://data.ct.gov/d/ajdm-rvz7). For fiscal 2020 to 2026, 1,448 bills have lines in it twice, $110.3 million in all. Where the state's printed books can be compared exactly, the money was booked once. So the public file, not the spending, looks wrong. A web search found no earlier report of it.

**The state's answer, December 28, 2026.** The Comptroller's office confirmed that the state paid once. In these cases one payment was split into two transfers, and the file shows the full amount on both rows instead of the share of each. The office is looking into ways to make this clearer, maybe with a note in the description. Until then, adding up the file still counts these payments twice.

![Payments listed twice by year, and one budget line against the state's books](img/checkbook-doubles.png)

## What repeats

Each bill has a voucher number. In these cases the same line of the same voucher, with the same amount and the same day, is listed once as an ordinary payment and once more under a second payment number, with the method "Giro - EFT". Neither row is marked canceled, stopped or void. The column `payment_count` says 2 or more on every one of the second rows.

| Fiscal year | Bills | Rows listed a second time | Dollars |
|---|---|---|---|
| 2020 | 181 | 331 | $13.9 million |
| 2021 | 79 | 119 | $1.9 million |
| 2022 | 238 | 325 | $7.0 million |
| 2023 | 319 | 491 | $35.3 million |
| 2024 | 204 | 309 | $32.8 million |
| 2025 | 200 | 304 | $6.8 million |
| 2026 | 227 | 363 | $12.7 million |

It is small against the whole file ($242.6 billion), about 5 cents in every $100. For a single program it can be large: two lines for children's services are shown 25% too high for 2023.

## How we checked it against the books

The Comptroller prints what was spent on each budget line. We compared the file with the printed reports for fiscal [2022](https://osc.ct.gov/reports/annual/2022/Budgetar%202022.pdf), [2023](https://osc.ct.gov/wp-content/uploads/2024/01/Budgetary_Final_Dec29.pdf) and [2024](https://osc.ct.gov/wp-content/uploads/2025/01/Budgetary-Report-Final.pdf). Nine General Fund lines agree to the dollar once the second rows are taken out. No line with second rows agrees as the file stands.

| Fiscal year | Budget line | Public file | Second rows | File without them | Printed books |
|---|---|---|---|---|---|
| 2023 | Community care coordination (children and families) | $10,279,685 | $2,083,103 | $8,196,582 | $8,196,582 |
| 2024 | Behavioral services (developmental services) | $10,652,318 | $614,508 | $10,037,810 | $10,037,810 |
| 2023 | Regional behavioral health consultation | $2,144,815 | $424,699 | $1,720,116 | $1,720,116 |
| 2024 | Provider bonuses (developmental services) | $50,085,274 | $85,275 | $49,999,999 | $49,999,999 |
| 2023 | Dairy farmers, agriculture sustainability | $1,060,759 | $60,759 | $1,000,000 | $1,000,000 |
| 2022 | Dairy farmers, agriculture sustainability | $1,020,419 | $20,419 | $1,000,000 | $1,000,000 |
| 2023 | Elderly rental registry and counselors | $988,270 | $7,400 | $980,870 | $980,870 |
| 2024 | Dairy farmers, agriculture sustainability | $1,006,340 | $6,340 | $1,000,000 | $1,000,000 |
| 2023 | After-school programs | $5,483,646 | $4,688 | $5,478,958 | $5,478,959 |

(In the 2023 report the community care line has only its number, 12637. The name is in the 2024 report.)

## What this does not show

- **It is not fraud and not double payment.** We wrote on December 27 that we couldn't rule out a second transfer that came back. The state's answer settles that.
- **The books prove it only for these nine lines, about 3% of the dollars.** The other 129 lines with second rows match neither way, because most budget lines also hold pay or bookkeeping entries that are not in this file. Of the lines without second rows, about four in ten match. Other funds and the years 2020, 2021, 2025 and 2026 were not compared. There we only see the same pattern.
- **The cause** (a payment split in two) is the state's explanation. It fits the rows we looked at. We couldn't check it for all 1,448 bills, because the file doesn't show the two shares. "Giro - EFT" is also used for some 27,000 rows a year that are listed once.

**If you use the file:** when a voucher line appears twice with the same amount and day, and one of the two is "Giro - EFT", count it once, or at least look twice.

**Second count.** A separate Claude got the question and the raw data, not our code. It found the same nine lines, and the same numbers for six of the seven years. For 2023 its rule also counted one bill with two such second payments: 4 rows, $8,000 more. The wording of the limits above follows its objections.

We also tested whether agencies now keep purchases just under the $25,000 line that has applied since July 2025, above which they should get three quotes. There are more such orders than before, but not clearly more than at amounts that mean nothing. So: nothing to report.

Code: [`ctbuy.py`](../code/augur/ctbuy.py). `python -m augur.ctbuy get 2020 2021 2022 2023 2024 2025 2026`, then `python -m augur.ctbuy audit`, prints every number above. Plan and results: [plan](../plans/checkbook.md), [`ctbuy_audit.json`](../results/ctbuy_audit.json).
