# F699. How fast does borrowed building money get spent, and who spends next?
Written 12:09 PM, January 01, 2027, before any spending was added up. We have seen the unspent totals for 2024-25 (F698), not the spending.
**Use.** Builders, suppliers and architects want to know which school district will spend building money in the next year. Districts want to know if they're slow. We found no earlier spending curve from these reports (one search; the state's summary gives totals by type).
**Data.** California's yearly debt reports 2016-17 to 2024-25 (54,900). General obligation bonds of K-12 districts and community colleges. Project funds only (rule of F698).
**Target.** What a loan spends in a report year, out of what was there at the start: the balance at the end of the year before, or for a loan sold during that year its project money (shown as the "new loan" group, only used for the curve, not for the forecast, because a year ahead we don't know who'll sell).
**Forecast, one year ahead.** For each loan with over $100,000 left: age at the end of the year, balance, share already spent, last year's spending as a share, size of the loan, the district's other loans. Model: gradient boosted trees on the share spent, weighted by the square root of the balance, with few settings fixed in advance (200 trees, depth 3, rate 0.05). Against two simple rules: last year's dollars again (at most the balance; for first-year loans the average share by age), and the average share by age.
**Practice:** reports up to 2023 to forecast 2024. **Exam:** reports up to 2024 to forecast 2025, opened once.
**Count only** loans with a report in both years. Loans without the second report are counted and named as a gap.
**Claims, with our chance**
A. The total spent in the exam year is within 10% of our forecast: 50%.
B. The usual miss per district (in dollars, added up over districts) is at least 10% smaller than that of the better simple rule: 55%.
C. Of the 50 districts we put on top, at least 35 are in the true top 50: 60%.
D. The 80% ranges per district hold 75 to 85%: 50%.
E. Half of a school bond's project money is spent within two years of the sale (by dollars): 50%.
**If A or B holds:** a sealed forecast for 2025-26 (July 2025 to June 2026), by district, before the next reports are due on January 31, 2027. Score in March 2027.
**What it can't show.** What exactly is built, who gets the jobs, whether the reports are right (19 of 597 weren't in line with the books, finding 213).

## Results (12:11 PM, January 01, 2027)
**Practice** (to 2024): forecast $7.41 billion, true $7.85 billion; miss per district $8.39 million against $9.58 (by age) and $10.50 (last year again). In 2021 to 2023 the total was off by 0%, 19% and 13%.
**Exam** (to 2025, opened once, 643 loans, 382 districts, 0.2% of second reports missing): on hand $19.22 billion, spent $8.29 billion, forecast $7.57 billion.
A held (8.6% too low). B held ($8.23 million against $10.92 and $11.43: 25% smaller than the better simple rule). C failed (33 of the true top 50, not 35; the age rule gets 34). D held (79.6%). E held (half is spent before two years are over).
For the total alone the plain age rule is as good as the model (6.7% too low). The model is better at the single district.
**Sealed for 2025-26** at 12:11 PM, before any report for that year is in the data: $22.51 billion on hand, forecast $8.82 billion (7.4 to 9.7, the spread of our five earlier years). By district in live/bondspend/2026.json, sha256 b223fe524867cf24898673c0dccb52341a7883a3dad16d7b9c801f066f923098. Score in March 2027.

## Second count G362 (12:13 PM, January 01, 2027)
Own code, rules only: the same curve (22.5, 50.8, 75.4, 87.6, 96.0%), 643 loans, 382 districts, $19.22 and $8.29 billion, age rule $7.73 billion with a miss of $10.92 million, last year's dollars $5.67 billion and $11.43 million. Its remarks: the median miss of "last year's dollars" is smaller than that of the age rule; adding up misses loan by loan turns the order of the two simple rules around. Our claim B is about district sums, as written before.
