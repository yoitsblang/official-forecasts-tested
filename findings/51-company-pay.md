# Same job, same county: the company decides a lot, and it stays that way

**In plain words.** US companies must file the pay they offer when they hire on an H-1B visa. The files name the company, the job and the county. We used five years of them, about half a million offers a year, to ask how much the company matters and whether its habit lasts.

- **For the same job in the same county a top-quarter company offers 46 to 49% more than a bottom-quarter one.** Among large employers of one job at the same official wage level it is still 22 to 23%.
- **It lasts.** Of the companies in the top quarter one year, 93 to 94% were above the others again the next year, by 17 to 20% in the middle. Of the lowest quarter only 4 to 6% were above.
- **Much of the lead is seniority.** Good payers also hire at higher levels. At the same official level last year's top quarter is 6% ahead in the middle, and 81 to 83% of them are above the others again. The habit is real, but smaller than it looks.
- **It carries over.** A company that pays its other kinds of work best also paid above the others in this one in 86 to 87% of the cases.
- **Four offers in ten are exactly the legal minimum** for the job. That is a habit too: where half or more of the offers were at the minimum one year, 77 to 78% were the next.

![Pay against other companies for the same job and county, sorted by 2025 and measured in 2026: top tenth plus 26%, top quarter plus 17%, middle half minus 3%, lowest quarter minus 14%, lowest tenth minus 18%](img/company-pay.png)

**What to do with it.** Before you name a number, look at how the company pays in general, not only at what the job pays. A low payer rarely changes.

## The test

The [plan](../plans/company-pay.md) was written before any wage was seen. We practiced on fiscal 2022 to 2024, wrote eleven claims, then opened fiscal 2025 and 2026 (October 2024 to September 2026) once. A company is compared with the other companies in the same occupation, county and year, each counted once, itself left out. To sort companies without being fooled by luck, one random half of a company's offers picks and the other half measures, or one year picks and the next measures.

| Claim (each year must hold) | 2025, 2026 | |
|---|---|---|
| Top against bottom quarter at the same wage level: 18 to 29% more | 23, 22% | held |
| Without the level: 38 to 60% more | 49, 46% | held |
| Order of companies against last year: .62 to .80 with level, .75 to .89 without | .70, .68; .83, .80 | held |
| Last year's top quarter 15 to 25% above, at least 89% of them above; lowest quarter at most 9% above | 20, 17%; 94, 93%; 4, 6% | held |
| Among people new to the company: order .70 or more | .79, .75 | held |
| By exact job title: order .62 or more, top quarter still 8% above | .72, .68; 12, 11% | held |
| Carries over to other kinds of work: order .42 or more, 77% or more above | .55, .54; 87, 86% | held |
| Knowing company and title takes 18% or more off the error of a guess from job and county; 38% or more within 10% | 29, 26%; 45, 42% | held |
| Exactly the legal minimum: 30 to 48% of offers; visa-dependent companies 20 points more often | 39, 39%; 30, 30 points | held |
| Half or more at the minimum last year: 65% or more again; under a tenth: 13% or less | 78, 77%; 8, 9% | held |
| Two years later: order .70 to .86 | .79 | held |

**All eleven held.** One repair came after the opening. In 2026 the files write "NEW YORK COUNTY" where they wrote "NEW YORK" before, and part of the 2025 rows have no county. In the first run the guess for 2026 therefore covered only 4,649 offers, and a whole state could count as one place. The table shows the numbers after the repair (402,068 offers). All eleven also held before it, and both results are [on file](../results/wages_exam.json).

**Second count.** Another AI, which did not see our code, plan or results, worked from the same files and tried to break the claim. It found 46 and 41% between top and bottom quarter (23 and 25% at the same level), an order from year to year of .82 and .79, 90 and 89% of last year's top quarter above the others again, .58 for the carry-over, and 63 and 62% of offers at the legal minimum for visa-dependent companies against 32% for others. The habit stays among people new to the company (.78, .74), without the 50 largest filers (.82, .78), among small companies (.77, .73), against rivals in the same industry (.74, .69) and without offers that were simply filed again (.81, .78). Company size does not explain it. What weakens it most is the wage level: with it fixed the order is .68 and .66 and the top quarter 6% ahead. It also found two flaws in the files: New England places are towns in 2025 and counties in 2026, and most rows of the last quarter of 2025 have no county. Filling these in from the city changed nothing in the result.

## What this does not say

- **These are offers to foreign workers.** The law asks for the same pay as for others in the same job. We cannot check that.
- **Base pay only.** Bonus and shares are missing, and they are large at big technology firms.
- Where a company named a range, the lower end counts.
- The official wage level is chosen by the company, so it only partly removes experience. Without it, a company that hires senior people looks like a good payer.
- One filing can cover several workers, and companies are matched by cleaned name.
- Known before: economists have long found that companies differ in pay for like workers. What we add is a test of how well last year's filings tell next year's offers.

## Details

Source: [US Department of Labor, LCA disclosure data](https://www.dol.gov/agencies/eta/foreign-labor/performance), 20 quarterly files. Certified full-time H-1B offers, $30,000 to $900,000 a year. Names and addresses of contact persons and lawyers were never loaded. Code: [`wages.py`](../code/augur/wages.py). Tables: [`wages_practice.json`](../results/wages_practice.json), [`wages_exam.json`](../results/wages_exam.json) (first run), [`wages_exam_fixed.json`](../results/wages_exam_fixed.json) (after the repair).
