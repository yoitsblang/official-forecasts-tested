# F373: Connecticut's checkbook: paid twice, and purchases that stop just under the line (plan, December 27, 2026)

Source: data.ct.gov `ajdm-rvz7` (state payments, fiscal 2020 to now, 5.9 million lines) and `avfh-2eg7` (older years). Seen before this plan: columns, yearly totals and line counts, four example lines. No purchase sizes looked at.

## The rule
Department of Administrative Services, General Letter 71.
- **Until June 30, 2025:** purchases between $5,000 and $200,000 need three written quotes where possible (quoted so by the state's auditors in their reports on Public Safety, fiscal 2022 and 2023, and the Secretary of the State, fiscal 2023 and 2024; the Motor Vehicles report for 2019 and 2020 names $50,000 to $200,000 for that size of purchase). Below $5,000: none.
- **Since July 1, 2025** (technical changes July 22): up to $25,000, once and within a year: no quotes. Over $25,000 up to $100,000: three quotes. Above $100,000: the department bids it.
- Other lines that stay in place: personal service agreements $50,000 (law 4-216).
A purchase made under a state contract is not bound by these lines.

## Part A: the same bill paid twice (audit, no claims needed)
`invoice_id` is the state's own voucher number. Counted: the same voucher, line and distribution with two or more payment numbers, none canceled, and the same amount. Equal amounts under different vouchers prove nothing and are not counted. Copies of rows (everything equal) are an error of the file, not of the payment, and are counted apart.

## Part B: do purchases pile up just under a line?
Unit: one purchase order (`purchase_order_number`), the sum of all its payments in the 12 months from its first payment, dated by the first payment. Canceled payments out. Main group: orders without a contract number; comparison group: orders with one.
Pile at line L = orders from 0.90 L up to and including L, divided by orders above L up to 1.10 L. With no line this ratio is a little above 1, since small orders are more common.
Change at L = pile in the new year divided by the pile before.
- Practice: orders first paid from July 2021 to June 2024, old rule only: is there a pile at $5,000, how strong is it, which width of band is steadiest? The band may be changed here, never later.
- Exam: first paid October 2025 to June 2026 (orders placed before July 1, 2025 are paid until autumn) against October to June of the three years before. Lines $25,000 and $100,000. False lines for comparison: $15,000, $35,000, $40,000, $60,000, $75,000, $150,000.
- Range: agencies resampled as whole blocks.
What a pile means: agencies keep under the line. That is lawful for a single purchase. It is unlawful only when one purchase is split, which this file can't prove. So no agency is accused; agencies are named only for plain counts, private people and sellers never.

## Part C: one need, several orders (description only)
Orders without a contract from one agency to one seller within 30 days, each at or under the line, together above it. Count before and after, against the same count at the false lines.

## Claims
Added after practice, before the exam. A blind second count follows. Failures are reported.

## After practice, before the exam of part B (December 27, 2026)
Practice, orders first paid July 2021 to June 2024 without a contract number (42,772 orders): pile (band 10%, kept) 1.79 at $5,000, 1.48 at $25,000, 1.90 at $50,000 (service agreements), 2.01 at $100,000; at the false lines 1.41, 1.0 to 1.1 (35,000 not looked at), 1.12, 0.96. Round numbers alone make piles, so only the CHANGE counts.
Changed before the exam: payments after June 2026 are left out, so an order counts only what was paid by the end of the fiscal year of its first payment, the same for all years. Orders first paid October to June, fiscal 2023, 2024, 2025 against 2026.
Claims, orders without a contract number:
1. At $25,000 the pile grows by at least 30% (new divided by old 1.3 or more), and its range (agencies resampled) lies above 1.
2. At $25,000 it grows more than at the false lines taken together, range above 1.
3. At $5,000, where the line is gone, the pile shrinks (below 1).
4. At $100,000 it grows (above 1); too few orders to promise a range.
5. Orders WITH a contract number: no growth at $25,000 beyond the false lines (range holds 1).

## Results (December 27, 2026)
**Part B, exam opened once: 3 of 5, nothing to publish.** No contract number, 10,292 new orders against 35,411 before.
1. $25,000: pile 1.34 to 2.21, change 1.65 (1.01 to 2.60). Yes, just.
2. Against the false lines 1.40 (0.80 to 2.35). No: false lines moved too (1.18).
3. $5,000: 0.96. Yes in direction, but (0.76 to 1.23) means no real change.
4. $100,000: 0.88. No.
5. With a contract number, $25,000: 1.20 (0.97 to 1.39), against false lines 1.20 (0.95 to 1.44). Yes.
So: no proof that agencies now stop under the new line. Part C is dropped (it needs part B to mean anything). Try again with fiscal 2027 complete.
**Part A: the state did not pay twice; its file lists some payments twice.** 2,242 lines on 1,448 vouchers, fiscal 2020 to 2026, $110.3 million: same voucher, line, amount and day, once as an ordinary transfer and once as "Giro - EFT". Check against the Comptroller's printed budget reports for 2022, 2023 and 2024: nine General Fund lines agree to the dollar only when the second rows are taken out (Community Care Coordination 2023: file $10,279,685, books $8,196,582), none agrees as published; of 775 lines without doubles 314 agree. Blind count G197 under way.
**G197 (blind): HOLDS.** Same nine lines, 2,246 rows and $110,288,732 (one bill with two second payments counted by its rule). Its limits: books prove a single booking for 3% of the dollars only; a payment sent back can't be ruled out.
