# Connecticut housing permits: federal count against the state's own survey (rules written December 28, 2026, before the town-by-town comparison was run)

Known before writing: state survey 2025 = 9,834 homes, Stamford 1,564; federal December 2025 year-to-date file = 7,009; Stamford federal 2025 = 1,561, January to November 2026 = 81. A state official said the early federal numbers run about 30% low (CT Public, November 13, 2026). No town-by-town comparison had been looked at.

Sources: Census Building Permits Survey place files (annual `neYYYYa.txt`, year to date `neYYMMy.txt`; "months reported" per place, 0 = the town sent nothing and the number is the Bureau's estimate) and data.ct.gov `stm9-38x4` (the state survey, by town, from 2018).

Rules:
1. Years 2018 to 2025, all 169 towns. Places that belong to one town are added up. Federal number = all units, estimates included.
2. Towns are put in three groups per year by months reported: 12, 1 to 11, 0.
3. For each group: federal total, state total, the difference. Main question: does the gap sit in the towns that did not report?
4. Control: towns with 12 months reported should agree. Their gap shows how much the two surveys differ for other reasons.
5. The gap per town is listed. A difference is a difference, not an error by one side, unless a third source settles it.
6. For January to November 2026 only the reporting state is described; the state's own 2026 numbers are not out.
7. Nothing public before a blind second count.

## What came out (December 28, 2026)

- 2025: federal 7,272, state 9,834, gap 2,562 (26%). 2,352 of it (92%) is in the 146 towns with 12 months reported. The guess in rule 3 (the gap sits in the silent towns) is wrong.
- By building size (state file `wmfh-25km`, added after the first look): 2,320 of 2,562 (91%) is in buildings with five or more homes.
- 2022 to 2024 the same: 10%, 25%, 13%, nearly all in large buildings. 2018 to 2021 can't be compared: the state labels those years "U.S. Census Bureau & DECD", and in many silent towns its number is the Bureau's own estimate.
- Stamford 2025: 1,564, the highest of any town in any year since 1990. January to November 2026: 81, none in a large building.
- Second count G207 (a fresh Claude, own code, rules only): same totals within 1 home, 91.8% and 90.6%. It added the label point and the limit on conversions.
- Not settled: which file is right, and why. Conversions of old buildings are excluded in both by the definitions, but a town may have counted them for the state.
