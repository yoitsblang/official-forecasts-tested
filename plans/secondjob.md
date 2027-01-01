# F706. A firm's first job for the State of Connecticut: does a second one follow, and which first jobs lead to more?
Written 12:51 PM, January 01, 2027. Known from F437: where newcomers get their first job. Not looked at: what happens to them afterwards.
**Use.** A small business can choose which door to knock on: the one with many first jobs, or the one where first jobs turn into steady work. Public in general numbers, no firm named.
**Data.** The state's payment files, July 2019 to December 2026 (already on disk). Sellers marked as corporation or similar; no persons, no towns, schools, other governments, no health and social services payments (grants and care run by other rules): only accounts for goods, repairs, building, equipment, professional and other bought services (list fixed in the code before any outcome is counted).
**Newcomer** = first payment after at least 24 months without any payment in the file (so first payments from July 2021 on). First job = all payments in the first 60 days.
**Regular** = paid again in months 7 to 18 after the first payment, by any department. **Big regular** = $25,000 or more in those months.
Practice: first payments July 2021 to December 2023. Exam: January to June 2025 (18 months are over by December 2026), opened once. (2024 stays as a spare year.)
**Claims for the exam, with our chance**
A. Fewer than half of the newcomers are regulars: 60%.
B. A first job under a state contract (contract number in the payment) leads to regulars at least 1.3 times as often as one without: 65%.
C. Between the best and the worst quarter of kinds of purchase (30 or more newcomers in practice) the share of regulars differs by 20 points or more, and the order of practice holds in the exam (rank correlation 0.5 or more): 55%.
D. Newcomers with a second payment within the first 60 days are regulars at least 1.5 times as often: 70%.
E. A simple rule from practice sorts regulars from one-timers with 0.70 or more in the exam: 60%.

## PAUSED January 1, 2027, 12:53 PM for other work. Plan stands, nothing counted.

## Resumed January 1, 2027, 1:46 PM
Practice (1,229 newcomers, July 2021 to December 2023): 39% are regulars, 13.5% big ones. First job under a state contract 68% against 34%; second payment day within 60 days 64% against 31%; by size of the first job 31% (under $1,000) to 70% (over $100,000); kinds from 9% (larger equipment) to 50% (teaching, consulting, workshop supplies). Rule trained to 2022 sorts 2023 with 0.71. Account list: the 41 of F437, fixed before. Code fixed now (augur/secondjob.py); exam opened after this commit.

## Exam, January to June 2025, opened once (1:46 PM)
227 newcomers, 37.0% regulars, 16.3% big ones. A held. B held: contract 78% (41) against 28% (186), 2.8 times. C failed: best against worst quarter 34% against 10%, but order only 0.34. D held: second payment day 72% (58) against 25% (169), 2.9 times. E held: 0.79.
All newcomers July 2021 to June 2025: 1,961; 39.3% regulars, 14.0% big; contract 69.5% against 33.5%; at the same size of the first job 69.5% against 38.9%.

## Second count G366 (blind, rules only): every number the same
It also showed that "paid again" is often the same order going on. Our own check (augur/secondjob_orders.py, newcomers July 2021 to December 2024, order numbers on file): paid again 39.6%, on a NEW order 33.9%. New orders: contract 44.5% against 31.8% (difference 6 to 19 points); at the same size 44.5 against 33.8; at the same size and number of payment days 44.5 against 38.8. Second payment day 52.3% against 27.4%. 15% of later lines have no order number and count as new. This part came after the exam.
The headline was changed from "a contract doubles the chance" to "one in three gets a new order".
**Sealed (app, public money):** newcomers of July to December 2025: 38 to 46% paid again (by December 2026 it was already 38%); January to June 2026: 33 to 45% paid again, 28 to 40% on a new order; those with a contract at least 1.5 times as often paid again.
