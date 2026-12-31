# F693. Is a quarter of a state's Medicaid drug numbers a copy of another one?
Written December 31, 2026, 15:59, before loading the years 1991 to 2017. **Seen before:** the years 2018 to 2026 in other studies (F444, F445, F447: prices, never repeats), and the table's own help page (late data come in with the next posting; amounts before late 2007 can be off).
**Data:** State Drug Utilization Data, data.medicaid.gov, one file a year, 1991 to 2026. Each row: state, fee-for-service or managed care, product code, quarter, prescriptions, units, dollars. Hidden rows (small counts) are left out. Rows with the same key are added up.
**Rules**
1. For every state and kind, compare each quarter with the 12 before it. Only products with 20 or more prescriptions in both. At least 50 such products.
2. "Same" = prescriptions and units both equal to the last digit. A copy: 50% or more the same. A part copy: 5% or more, and ten times the state's own usual share.
3. The same two tests for fee-for-service against managed care in the same quarter (counted twice), and for two different states in the same quarter.
4. Holes: a state and kind has under half the prescriptions of both the quarter before and after, though both have 100,000 or more; or none at all in between.
5. Which one is the copy: the quarter that doesn't fit the ones around it.
**By hand:** every copy; the largest ten part copies.
**Guesses.** A (60%): at least 3 full copies of a quarter. B (45%): at least one state and quarter where the same prescriptions stand under both kinds. C (30%): two states with the same numbers. D (80%): at least 20 holes, most before 2010. E (65%): less than 1 in 200 state quarters is a copy.
**What would make it empty:** few products with small counts can be equal by chance (rule 1 guards that); a state may send the same quarter again on purpose as a correction, which would then replace it and not show.
**Before going public:** a blind second count, a search for earlier work, and a look at whether later versions of the file mended it.

## First results (December 31, 2026, 16:16)
9,524 state quarters. Full copies of a quarter: 2 (Rhode Island 2012Q2 = 2012Q1; Georgia 1992Q2 = 1992Q1 in two thirds). Two states with the same numbers: one pair of all, Georgia and Iowa, 2008Q1 to 2009Q3 (3,440 products with 20 or more prescriptions, $65,664,561). Both kinds the same: Arizona 2010Q2 to 2012Q1 first, then Maryland, a little in seven others.
**Added after seeing this (rule 6, near copies):** for each state and quarter, the dollars in fee-for-service rows whose prescriptions are within 15% of managed care's for the same product. Seen before for Arizona only. Everything else about the other states is new. Guess (70%): no other state has more than a third of its fee-for-service dollars in such rows for a whole year.
**Guesses settled:** A wrong (2, not 3 or more), B right, C right, D right (94 with nothing, 56 under half), E right, rule 6 right (only Arizona).
**Which Rhode Island quarter is the copy:** seasons (medicines that go up or down from winter to spring in other states): the repeated numbers look like a second quarter. Added after the first results.
