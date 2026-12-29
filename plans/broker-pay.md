# F452. What companies pay the broker of their health and benefit insurance (rules written 01:32 AM, December 29, 2026, before any file was opened)

Every employer with a larger insured benefit plan files a yearly public report (Form 5500, Schedule A). It lists each insurance contract, the premium, and the commissions and fees paid to each broker. The payment usually sits inside the premium, so many owners never see it.

**Question for a company:** do you pay your broker more than similar companies pay, and does it get cheaper when a company changes?

**Data:** U.S. Department of Labor, Form 5500 bulk files, plan years 2021 to 2025, newest version of each filing: main form, Schedule A, Schedule A part 1 (brokers).

**Rules**
1. One row = one insurance contract of one plan in one year. Welfare plans only (no pensions). Premium = the total premiums or charges stated for the contract; commission = commissions plus fees to all brokers of that contract.
2. Left out: premium under $10,000, commission above 50% of the premium or negative, people covered zero.
3. Kind of cover from the form's own boxes: health, dental, vision, life, disability, stop loss, other or mixed. Size group by premium: 10-50 thousand, 50-250, 250 thousand to 1 million, over 1 million.
4. Peer = same kind and size group, whole country, same year. High = above the 90th percentile of the peers.
5. Change of broker = none of last year's broker names is among this year's, same plan, same kind of cover. Names are compared after dropping punctuation and company endings.
6. Practice: 2021 to 2022 and 2022 to 2023. Exam, once: 2023 to 2024.
7. Companies and brokers are named only on a private page. Nobody is contacted.

**Guesses for the exam**
1. High payers stay high: at least 60% of contracts above the 90th percentile are above the 75th a year later.
2. Among high payers, those who changed the broker pay a rate at least 15% lower the next year than those who kept the broker, both against their own rate before.
3. The middle commission for health contracts over $1 million is under 3% of the premium, for dental or life contracts under $50,000 at least 10%.
4. In Connecticut the money above the peers' middle adds up to at least $20 million a year.

**Not shown:** that a high payer gets bad service, or that a broker did something wrong. Service may differ, and the filings hold mistakes.

## Practice (01:35 AM, December 29, 2026; 2024 not looked at)

Plan and cover matched where each year has exactly one such contract: 117,821 pairs 2021 to 2022, 118,948 pairs 2022 to 2023.
- High payers (above the 90th percentile of their peers): 85% are above the 75th a year later (others 18%).
- Their rate a year later: kept the broker, median 0.94 and 0.95 of the old rate; changed the broker 0.88 and 0.90. So changing alone is worth about 5%, not 15%. **Guess 2 will probably fail; it stays as written.**
- Changed broker and insurer together: 0.69 and 0.71. Kept the broker, new insurer: 0.85 and 0.87.
- Connecticut 2022: 3,459 contracts of 933 plans, premium $3.1 billion, broker pay $85 million, $26 million above the peers' middle, $14 million of it at the 234 contracts above the 90th percentile.

**Added guess 5 (from practice, before the exam):** among high payers who changed both broker and insurer the median rate is at least 12% lower than among those who kept the broker but changed the insurer.
Known weak point: a broker that was sold or renamed looks like a change. That makes the difference look smaller than it is.

## Exam, 2023 to 2024, opened once (written up 01:46 AM, December 29, 2026)

1. **Holds.** 83.7% of the high payers of 2023 were above the 75th percentile in 2024 (others 18%).
2. **Fails.** High payers who changed the broker paid 0.858 of their old rate, those who kept the broker 0.938. That is 8.5% lower, not 15%.
3. **Fails.** Middle rate for health over $1 million 3.00% (guess: under 3), dental under $50,000 8.0% (guess: at least 10), life under $50,000 14.0%.
4. **Holds.** Connecticut 2023: 3,410 contracts, 950 plans, premium $3.46 billion, broker pay $92.4 million, $30.9 million above the peers' middle.
5. **Holds.** Changed broker and insurer 0.688 (262 contracts), kept broker with a new insurer 0.866 (875): about 21% lower.

## Refinement for the private page (made after the exam, not part of it)

- Health contracts of companies that pay claims themselves show only a slice as premium, so the percentage looks inflated. Contracts with health cover are judged by broker pay per covered person, others by the percentage.
- Payments to a plan administrator (code 5, or a fee text that says administration, enrollment, technology or claims) aren't counted as broker pay.
- Contracts with more than five names are left out: cover sold to staff one by one, often by private persons.
- The same contract filed twice counts once. Only single-employer plans are listed. Private persons are never named.
- Listed: above the 90th percentile of the peers and at least $2,000 above the 75th.

## Second count (G251) and correction (01:52 AM, December 29, 2026)

The blind count agrees on every number of the exam (120,745 pairs; 83.68%; 0.9375, 0.8566, 0.8659, 0.6883; Connecticut 3,410 contracts, $92,403,706, $30,920,289).

**It broke the reading of guess 5.** Run backwards in time, the same gap appears (0.762 against 0.795 forward), and over all contracts it is gone (1.00). Picking high payers in the very year they are measured catches contracts that were high by chance. Most "changed" brokers also look like the same one under another name (654 of 877).

**Test without that trap (chosen after the exam):** high payers picked one year earlier.
| High in | Change | Broker and insurer kept | Only insurer changed | Only broker changed | Both changed |
|---|---|---|---|---|---|
| 2021 | 2022 to 2023 | 0.999 (7,216) | 0.979 (648) | 0.986 (426) | 0.846 (158) |
| 2022 | 2023 to 2024 | 0.997 (7,221) | 0.961 (605) | 0.997 (458) | 0.872 (174) |

Both against only the insurer: 0.864 (95% range 0.79 to 0.95) and 0.907 (0.83 to 0.98). So changing the broker alone does nothing measurable; changing both goes with 13 to 15% less, not 31%. Cause not shown.
