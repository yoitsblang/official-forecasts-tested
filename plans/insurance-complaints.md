# F362: the insurer says no, pays late or pays little. What does a free complaint to the state bring? (plan of December 27, 2026)

**Use:** anybody insured in Connecticut can complain to the state's Insurance Department for free. The state publishes every complaint with company, kind of insurance, reason, outcome and the money the customer got back. A person with a denied, slow or low claim wants to know: how often does money come back, how much, how long does it take, and for whom is it hopeless?

**Searched December 27, 2026:** only the department's yearly totals. No odds by kind and reason, none by insurer that were tested on later years. F324, F330 and F333 (appeals, complaints about banks and card companies) used other records; this file was never opened here. Gemini's idea C75.

**Data:** `t64r-mt64` on data.ct.gov (open, no names of customers). Two rows and the number of rows per year were seen before this plan.

**Years:** practice = complaints opened January 2022 to December 2024. Exam = opened January 2025 to June 2026 and closed; not downloaded until `## Claims for the exam` is committed.

**Rules fixed now**
- One file number and one company = one complaint, however many rows. Money = the largest amount on any of its rows (if rows repeat the same amount it counts once). *Money back* = more than 0.
- Only closed complaints. Kinds of insurance as the file names them, joined into: car, home, renters, health, dental, life and annuity, disability and long-term care, workers' compensation, travel, pet, other. Written down in the program before outcomes by insurer are looked at.
- First answer: money back by kind and reason (denied, delayed, too little, cancelled, price, and so on), with the middle amount and the middle number of days.
- Second: does an insurer's own past count? Money-back share of the insurer in the practice years, pulled toward its kind's average, against the kind-and-reason average alone, scored on later complaints.
- Compared with: the average of the kind.
- Chances are checked in groups (stated against seen).

**Not to be claimed:** that the complaint caused the payment. The insurer might have paid anyway; the file has no comparison with people who did not complain. People who complain are not the average customer. A low share for an insurer can mean that it had already paid what it owed.

## Seen in practice (complaints opened 2022 to 2024: 14,139, of them 13,297 by customers)

- The file lists every combination of coverage, reason and outcome as a row (47,282 rows). Kinds and reasons are joined by the word lists in `augur/ctinsure.py` (the first match counts). Complaints of doctors about contracts and codes (6%) are left out.
- **Money back:** car 14.8%, home 11.8, health 21.6, dental 35.9, disability and long-term care 20.8, travel 18.1, life and annuity 1.3.
- **By reason:** car, claim late 24.1% (middle $2,600), denied 9.5, paid too little 14.9. Home, late 23.3% ($8,941), denied 7.0, too little 16.7. Health, denied 44.6% ($1,470), late 45.9, "not medically necessary" 2.3% in money (that has its own review by outside doctors).
- **Added in practice, second outcome "went the customer's way":** money, or claim paid, coverage granted, premium refunded, policy restored, or the company's position overturned. Car late 33.7, denied 14.1; home 31.0 and 8.6; health denied 56.8, cancelled 60.2; car and home cancelled 13.3 and 11.2.
- Same insurer, late against denied: car 24.2 and 9.5%, home 24.0 and 7.1%.
- Middle time to the end 27 to 35 days.
- Chances from 2022 and 2023 put on 2024: kind and reason are 6.9% closer than kind alone (money), order .75; the insurer's own past adds 0.4% (-0.3 to 1.1): nothing.

## Claims for the exam (written December 27, 2026, before any complaint opened from January 1, 2025 on was downloaded)

Complaints opened January 2025 to June 2026 and closed. Chances fitted on 2022 to 2024.

1. Car: money back at least 18% when the claim is late, and at least 1.8 times the share after a denial.
2. Home: at least 16% when late, and at least 2 times the share after a denial.
3. Within the same insurer the late share is at least 1.6 times the denied share, for car and for home.
4. Health: money back after a denial at least 35%; "not medically necessary" under 6%.
5. Middle amount for late claims: car $1,500 to $4,500, home $5,000 to $15,000.
6. Middle time to the end 20 to 42 days for car, home and health each.
7. Kind and reason are at least 3% closer than kind alone (money back), range above zero.
8. The insurer's own past adds less than 1.5%.
9. Cancelled or not renewed: goes the customer's way in at least 45% for health, under 20% for car and for home.
10. In five groups by stated chance of money, stated and seen differ by at most 8 points in each.

## Exam opened once, December 27, 2026, 8:55 AM: 8 of 10 claims hold

Failed: 9 (health insurance cancelled or not renewed: 39% went the customer's way, not 45) and 10 (the top fifth: stated 32%, seen 23%). Claims 1 and 3 for cars only just (18.3% and 18.2% against 18). Attacks in `break.json`: late above denied in all nine half-years for car and home; the same without the ten biggest insurers and for $500 and more. Late health claims fell from 46 to 15% (8.5% in the first half of 2026, half of them about one insurer). The newest half year may still gain money notes.
