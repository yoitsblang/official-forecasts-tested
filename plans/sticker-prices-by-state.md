# F445. Which states' Medicaid programs still pay sticker prices for cheap drugs? (rules written December 28, 2026, before any insurance company row and any other state's total was seen)

Connecticut paid $243 for a tube of pain gel until June 2025 (F444). The same can happen anywhere a program or its insurance companies pay by a list price instead of the federal average pharmacy price (NADAC). This looks at every state, now.

**Data:** State Drug Utilization Data 2025 and 2026 (Medicaid.gov, versions of November 24, 2026), both kinds of rows: paid by the state itself (FFSU) and by insurance companies (MCOU). NADAC weekly files. Rows with fewer than 11 prescriptions are hidden in the source.

**Seen before writing:** Connecticut's own rows; the direct rows of other states for one gel and for products that stood out in Connecticut. No row of an insurance company, no total of another state.

**Rules**
1. Limit = units x the highest NADAC of the quarter and the quarter before + $15 a prescription (above the fee of nearly every state, on purpose).
2. A case: one state, one kind of row, one product code, one quarter, paid more than 3 times the limit and more than $5,000 above it.
3. Set apart, not counted: (a) flat visit rates of tribal clinics: direct rows in NM, SD, AZ, MN, UT, WA, OK, MT, ND, AK, ID, NV, OR, WI, WY, ND, NE, MI, CA, NC, FL whose payment per prescription is within 15% of the federal visit rate of the year or of the year before; (b) odd units: the product is paid over 2 times the limit in more than half of the state rows of that quarter (at least 4 rows); (c) units per prescription more than 3 times below the median of the other rows of the same product and quarter; (d) naloxone.
4. "Extra" = paid minus limit. By state and kind of row, by product, by over-the-counter or not, by brand or generic.
5. The same product elsewhere: the median price per unit in the other rows of the same quarter. A case is "strong" when at least 3 other rows exist and Connecticut's kind of gap shows: paid per unit at least 3 times that median.
6. Practice on 2025. Then claims are written down and committed, and the first half of 2026 is opened once. A blind second count follows before anything is published.

**Guesses**
1. Strong cases exist in at least 10 states in 2025.
2. Together the extra in strong cases is between $20 million and $200 million in 2025.
3. Insurance company rows hold more of it than direct rows.
4. Over-the-counter goods are under half of it.
5. Five states hold over 60% of it.

**Limits:** quarter totals, no pharmacies, no single prescription. Refunds from makers are secret, so nothing can be said about the final cost. What an insurance company reports as paid may not be what the pharmacy got. No maker, seller, pharmacy or insurance company is named in public.

## Addendum after the practice year 2025 (December 28, 2026, before 2026 was opened for any state but Connecticut, and before 2022 to 2024 were opened for insurance company rows)

Seen in 2025: 12,101 strong cases, $685 million. That number means little and won't be used: two thirds are hospital injections, where the "payment" is a share of a hospital's bill, and most of the direct rows in states with tribal clinics are flat visit rates mixed with ordinary prescriptions. So the comparison is cut down to goods a pharmacy hands over (no vial, injection, syringe, infusion, kit), and states with tribal flat rates (AZ, WA, MN, NM, SD, UT, WY, MT, OK, AK) are left out.

Two things are left, and they are counted on their own.

**Part A. Impossible payments.** Mississippi's insurance company rows say 72 birth control rings cost $2,004,563.61 in one quarter (normal: about $64 each). The normal price plus exactly two million. Two more rows of the same kind of ring: plus one million, plus two million. That looks like a placeholder such as 999,999.99 counted as money. In Pennsylvania one product of gas drops for babies goes from $9 to over $1,000 a prescription.
- A1. Round millions, all products of the file (a federal price isn't needed), 2022 to June 2026, all states and both kinds: rest = paid minus prescriptions x the median payment per prescription of the same product and quarter in the other rows (at least 3). A hit: the rest is over $900,000, lies within 1.5% of a whole number of millions, and is at least 5 times the normal amount. Placebo: the same with whole millions plus 250,000, 500,000 and 750,000. The hits mean something only if they are well above the placebo.
- A2. Impossible rows: goods a pharmacy hands over, paid per unit at least 50 times the federal price and at least 20 times the median elsewhere, over $100,000 above the limit.
- Claims for the first half of 2026: (1) at least 3 impossible rows; (2) Pennsylvania's gas drops still over $100 a prescription in at least one quarter; (3) at least one new round million row somewhere.

**Part B. Specialty generics.** Fifteen products stood out in ten or more states each, always in insurance company rows: emtricitabine-tenofovir 200-300, sildenafil liquid 10 mg/ml, dimethyl fumarate 240, deferasirox 360, fingolimod 0.5, tadalafil 20, cinacalcet 30, 60 and 90, entecavir 0.5, abiraterone 250, capecitabine 500, imatinib 400, mycophenolic acid 360, dalfampridine 10. Strong cases, 2025: about $34 million above the limit.
- The list is frozen. Claims for the first half of 2026: (4) at least $10 million above the limit in strong cases; (5) in at least 12 states; (6) at least 4 of Michigan, Florida, Pennsylvania, Maryland, Texas among the first 8; (7) emtricitabine-tenofovir is the largest product again.
- Yardstick for the page: what other states' insurance companies report for the same product code in the same quarter (median), and how many states report near the federal price.
- Known before: the Federal Trade Commission's reports of 2024 and 2025 describe high markups on specialty generics by the pharmacy managers' own pharmacies in commercial plans and Medicare. Prior work on Medicaid is looked up before anything is called new.

## Second addendum: Part C, Virginia (December 28, 2026, evening)

The round million search (rows over $900,000 whose payment is at least 5 times normal, all years) had no clear peak at whole millions for the country, so claim A1 as a national pattern fails. But it showed something else, not foreseen: 1,825 of its 3,026 rows and about $5.1 billion of the excess belong to one state and one kind of row, Virginia's insurance companies, 2022 to early 2024. Bags of salt water at over $1,000, heparin vials at $20,000. This part is written after seeing that list, so it is a description and not a test.

Rules: normal = median payment per prescription of the same product and quarter in the other rows (all states, both kinds, at least 4 others). A row is "over" when it pays at least 5 times normal. Excess = paid minus normal x prescriptions. Per state, kind and quarter: total paid, paid in rows over, excess, share. Then: when does it start and stop in Virginia, which products, and what does Virginia's own direct row and its neighbors show for the same products. Outside yardsticks: published notes on the file's quality, Virginia's drug spending in other federal reports, the federal drug dashboard. Nothing is said about money really paid: a file entry isn't a payment.

## The first half of 2026, opened once (December 28, 2026)

All seven claims hold: 31 impossible rows (1); Pennsylvania's gas drops at $1,039 and $965 a prescription (2); nine round million rows (3), but the placebo shifts give 7, 2 and 2, so this pattern means nothing and is dropped except for Mississippi's three rows of one kind of ring; specialty generics $13.5 million above the limit (4) in 24 states (5), Texas, Maryland, Florida, Pennsylvania and Michigan all among the first eight (6), emtricitabine-tenofovir the largest product again (7). For 2025 the same code gives $37.9 million in 27 states; the $34 million above had left out insurance company rows that happened to lie near the tribal visit rate.
