# F444. Does Connecticut's Medicaid pay for drugs what its own rule says? (rules written December 28, 2026, before any payment was seen)

Connecticut's Medicaid has no insurance companies in between: the state pays each prescription itself. Its rule since April 2017 (state plan amendment 17-0015): the lowest of the pharmacy's usual price, the federal average purchase price for that exact product (NADAC), the federal upper limit, or the list price (WAC) if no NADAC exists; plus $10.75 per prescription. So for every product with a NADAC, the payment has a ceiling that anybody can work out.

**Data:** State Drug Utilization Data 2025 and 2026 (Medicaid.gov, versions of November 24, 2026): per state, product code (NDC) and quarter the prescriptions, units and dollars. NADAC weekly files 2024, 2025, 2026. Rows with fewer than 11 prescriptions are hidden in the source and are left out.

**Seen before writing:** the rule, the dispensing fee, the names of the files. No row of either file.

**Rules**
1. Connecticut, all rows paid directly by the state, not hidden, with a NADAC in the quarter or the quarter before.
2. Ceiling = units x the highest NADAC of that quarter and the quarter before + $10.75 x prescriptions. Excess = dollars paid minus ceiling, if above zero. The highest price of six months is generous to the state on purpose.
3. A case counts as "over the rule" when the excess is over 10% of the ceiling and over $5,000 in the quarter.
4. A yardstick against odd units (kits, inhalers, millilitres against pieces): the same product in the same quarter in the other states that pay directly. If the median state is over its own ceiling by the same factor, the unit is the problem, not Connecticut. Those cases are set apart.
5. The other direction, wrong units: units per prescription in Connecticut more than 5 times above or below the median of the other states with at least 3 states reporting. Matters because the makers' refunds to the state are counted per unit.
6. Practice on 2025. Then claims are written down, and 2026 (first and second quarter, whatever is there) is opened once.

**Known reasons for a payment over the ceiling that are not mistakes:** another insurance paid part (the total holds both), clotting factors (cost plus 8%), corrections of earlier quarters, items paid by list price because the NADAC came later, compounds. Each large case is looked at for these before anything is said.

**Guesses**
1. Over 97% of the dollars lie at or under the ceiling.
2. The excess of all cases over the rule is under 1% of the dollars.
3. Fewer than 40 cases a quarter are over the rule after rule 4.
4. At least 5 products a quarter have units more than 5 times off.
5. Connecticut's payment per unit is within 3% of the median direct-paying state.

**Limits:** quarter totals, no single prescriptions, no pharmacies. Refunds from the makers aren't in the file, so nothing can be said about the final cost.

## Addendum after the practice year 2025 (December 28, 2026, before 2022 to 2024 and 2026 were opened)

Seen in 2025: Connecticut paid 98.6% of the ceiling on $1.56 billion of products with a price; 98.5% of the dollars in rows at or under 1.1 times the ceiling. The rest is mostly odd units that every state shares (Restasis, Xiidra, Nayzilam). What is left ($1.4 million in 47 rows) is nearly all over-the-counter goods. The state plan pays those by the average wholesale price, a sticker price set by the seller, without the $10.75. One pain gel cost $2.43 a gram against $0.09 to $0.25 for the same gel of other sellers, $648,439 in two quarters, and is gone from July 2025 on.
High prices in New Mexico, South Dakota, Arizona, Minnesota, Utah and Washington are the federal flat fee for tribal clinics ($801 per visit in 2025), not an error. They are left out of every comparison.

Now to be counted:
A. Connecticut 2022 to 2024: over-the-counter rows paid at more than 3 times the ceiling, per product and year; the gel's whole history. "Extra" = paid minus (units x highest price of the same goods, all sellers, in the quarter + $10.75 per prescription).
B. Exam 2026, Connecticut, opened once. Claims: (1) paid / ceiling between 0.96 and 1.01; (2) at least 97.5% of dollars in rows at or under 1.1 times the ceiling; (3) after taking out units that are odd elsewhere too, the excess is under $700,000 a quarter; (4) over-the-counter goods make up most of what is left; (5) the gel does not come back.
