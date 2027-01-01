# F704. Which California towns and schools can refinance a loan in 2027, and what would it save after fees?
Written 12:30 PM, January 01, 2027. Seen: how many loans have a payoff date, an amount still owed and a year (1,191 loans sold since 2017 can first be paid off early in 2027). No savings computed, no refinancing looked at.
**Why.** Public loans can usually be paid off early after about ten years. Loans reported in full begin in 2017, so 2027 is the first year a whole class opens up. Advisers watch this for big clients; a small district may not hear of it, or only from somebody who earns on it.
**Earlier work.** Towns are known to refinance late or at a bad time (Ang, Green, Longstaff and Xing on refinancing before the payoff date; Chen, Cohen and Liu, "Calling All Issuers", on late refinancing across the country). To check before public: whether anybody publishes such a list for California.
**Data.** CDIAC loan list and yearly debt reports (DebtWatch, downloaded January 1, 2027). Kinds: general obligation, special tax, certificates and leases, utility revenue, lease revenue, assessment and tax allocation bonds. Not: loans passed on to private borrowers, pools, commercial paper, notes, variable rates.
**Savings.** The price paid at sale (amount plus premium) and the true interest cost give the average coupon, assuming even yearly payments. What is still owed (June 30) gets even payments at that coupon until the last year. New rate: from sales of the last twelve months before the cut-off (kind, size, years, rating, taxable or not, market rate of the day). Fees: from the same sales, by size and kind. Saving = value today of the old payments minus the amount owed minus fees, in percent of the amount owed. Towns usually want 3% (rule of thumb of the finance officers' association).
**Test.** Cut-off June 30, 2023 (practice) and June 30, 2024 (exam, opened once): loans that can be paid off by the end of the next report year, $2 million or more owed, three or more years left. Outcome: the report of the following year shows half or more of the amount owed as refinanced.
**Claims for the exam, with our chance**
A. Loans with an estimated saving of 3% or more are refinanced at least 3 times as often as the others: 65%.
B. The estimated saving sorts refinanced from not refinanced loans with at least 0.70 (0.5 is chance): 50%.
C. Most loans with 3% or more are still NOT refinanced within that year (under half): 75%.
D. For 2027: at least $10 billion owed can first be paid off in calendar 2027: 70%; and at today's rates at least $300 million could be saved after fees on loans at 3% or more: 50%.
**Sealed afterwards:** the chance of being refinanced for each loan that opens up by June 30, 2027, score when the reports for that year are in (early 2028).
**In public:** totals and how to check your own loan. A list of public loans is public data, but it is a question for the district, no advice. Nothing about buying bonds.

## After practice, before the exam (12:31 PM)
Cut-offs 2022 and 2023: only 2 of 272 and 4 of 356 loans were refinanced in the year after, as rates were rising. So the exam will hardly say anything about A and B (chance now: A 35%, B 35%); C 97%.
The payoff date in the list is often not the real one for leases and bank loans (some "open" months after the sale). Therefore the 2027 count uses only the standard class: first payoff date 8.5 to 10.6 years after the sale, bought by the public (no bank loans). Claim D is counted on that class.

## Exam, cut-off June 30, 2024, opened once; and the 2027 count (12:39 PM)
442 loans with a next report, 8 refinanced. Saving 3% or more: 38 loans, 4 refinanced (10.5%); others 404, 4 (1.0%). A held (10.6 times), B held (0.71, needed 0.70), C held. Only eight cases, so A and B are thin.
D held: 626 loans in the standard class, $26.6 billion owed in June 2025; saving at 3% or more $656 million on 74 of 480 loans (need was $300 million).
**Changed after the exam:** even payments made the old coupon too high (San Francisco Bay Area Rapid Transit 4.75 against 4.48% in its official statement), so coupon and growth of payments are now fitted to what was still owed in June 2025, and one debt listed twice is counted once. Before the change: 89 loans, $722 million. Check against four official statements, average coupon of the part that can be paid off: Dixon 4.16 against 4.12, BART 2017A 4.55 against 4.55, BART 2017E 4.63 against 4.48, Temecula CFD 03-02 4.24 against 3.94.
Swing: coupons 0.15 lower: 64 loans, $518 million. Rates +0.50: 22 loans, $187 million; -0.50: 161 loans, $1,333 million. Schools and colleges: 17 of 248 loans, $51 million ($39 million with the lower coupons).
**Sealed:** public_repo/live/refi2027/loans.csv, sha256 104a1cf51eb01c71cf330c7dd948119c2a96a29738020f8b87e1c7f3e84bc695. Claim: loans marked yes are refinanced (half or more of the amount owed in June 2025, reports for 2026-27 and 2027-28) at least 3 times as often as the others by June 30, 2028: 75%. Score in early 2029.

Second count G364 (blind, rules only): 626 loans, 555 reports, $26.6 billion; test 4 of 38 against 4 of 404, the same; 2027: 480 loans, 71 at 3% or more, $659 million (years rounded in the rate model too); schools and colleges 16 of 249, $55 million.
