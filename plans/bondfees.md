# F703. What does it cost a California school district to borrow, and who pays twice as much for the same size?
Written 12:19 PM, January 01, 2027. Seen: the column names of the state's loan list. No fee looked at.
**Earlier work.** Marc Joffe, "Doubly Bound" (Haas Institute, 2015): 812 bonds since 2012, fees about 1.02% on average, over 8.5% for six small school districts. So that small bonds cost more per dollar is known. We found no price table by size for the years since, and no test whether the same district pays too much again.
**Use.** A district that is about to sell a bond can see what others of the same size paid, and ask.
**Data.** CDIAC's loan list (DebtWatch), general obligation bonds of K-12 districts marked sold, no private placement, principal $1 million or more. Series sold by one district on the same day are one sale (fees and principal added). Fees = "Total Issuance Costs" if it fits the sum of the single fees within 10%, otherwise the sum of the single fees; sales without fees are left out and counted.
**Normal price.** Straight line of log fees on log size, with year, refunding or not, and bond insurance, fitted on 2018 to 2021 (practice), tested on 2022 to 2025 (exam, opened once).
**Claims, with our chance**
A. In the exam years a bond of $5 to 10 million costs at least 2.5% in fees at the median: 50%.
B. At the same size (groups of 5 to 10, 10 to 25, 25 to 50, 50 to 100 million) the dearest quarter pays at least 1.5 times the cheapest quarter in every group: 60%.
C. A district that paid above the normal price once does it again: the two differences of one district (sales at least a year apart, second one in the exam years) go together with at least 0.3: 60%.
D. Sales by auction ("competitive") cost at least 10% less in fees than negotiated ones of the same size: 50%.
E. If every sale above the normal price by over a quarter had paid a quarter above it, districts would have saved at least $5 million a year: 55%.
**What it can't show.** Whether the more expensive adviser got a better interest rate. So the interest rate is looked at beside it: do dear sales have a lower rate than others of the same month and length? If yes, we say so. No firm and no district is named in public. Private: the list by adviser firm (only for us).

## After practice, before the exam (12:23 PM, January 01, 2027; nothing from 2022 on has been looked at)
Practice 2018 to 2021: 935 sales. Middle fee 6.5% and 6.4% (1 to 5 million), 3.1% and 3.1% (5 to 10), 1.9% and 1.9% (10 to 25), 1.1% and 1.1% (25 to 50), 0.8% and 0.8% (50 to 100), 0.6% and 0.6% (above). Dearest quarter 1.2 to 1.6 times the cheapest. Same district again: 0.35, no weaker where the adviser changed (0.44) or the underwriter changed (0.31). Auctions cost MORE in fees (+12%, +16%), against our guess D, but go with lower interest.
Chances now: A 90%, B 10%, C 70%, D 3%, E 65%.
New claims for 2022 to 2025, rules as in augur/bondfees.py (like, both):
F. Like for like (month, rating, size, length, refunding, insurance, taxable share, number of series, compound-interest bonds) an auction costs at least 10% more in fees: 75%.
G. Like for like an auction goes with at least 0.10 points less interest (true interest cost), and the 95% range leaves out zero: 75%.
H. In the same district both ways, 2018 to 2025 together, the interest is lower by auction with a range that leaves out zero: 50%.
Warning written beforehand: districts are not sent to an auction by lot. Strong districts choose it and hard cases are negotiated, so G is a comparison, no proof of what one district would save; H is the harder look and decides how we word it.

## Exam, 2022 to 2025, opened once on January 1, 2027
739 sales, 438 districts, $41.8 billion, fees $341 million (0.82%), 109 auctions.
A held (3.19%). B failed (ratios 1.42 to 1.64). C failed (0.22). D failed (-0.2%, range -9.5 to +9.1). E held ($5.3 million a year, 110 sales). F failed (+4%, range -2 to +10). G held (-0.138 points, -0.205 to -0.066). H held (76 districts, -0.149, -0.222 to -0.080, lower in 75%); their fees were 13% higher by auction.
Same district again: 0.28 with the same adviser, -0.09 after a change (63 districts), 0.32 and 0.18 for the underwriter. In practice it was the other way round for the adviser, so nothing is claimed.
Tries to break G: market rate of the day -0.132; only current-interest, new-money, tax-free -0.181; with share repaid in the first three reports -0.153; $10 to 100 million -0.177; over 20 years -0.131; uninsured and AA- or better -0.145; single years -0.097, -0.188, -0.060, -0.172 (2022 and 2024 include zero); without each of the three counties with most auctions -0.131 to -0.147. 2018 to 2021: -0.195 to -0.254.
Second count G363 (blind, rules only): same sales, table and auctions; -0.134 and -0.150 (73.7% lower), the difference comes from how a double rating is read.
