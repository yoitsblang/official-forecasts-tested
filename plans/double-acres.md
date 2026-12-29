# F461. Do counties get paid for all the federal land they have? (rules written 05:45 AM, December 29, 2026, before any county table but Connecticut's 2026 page was opened)

The Interior Department pays local governments every year for federal land that can't be taxed (Payments in Lieu of Taxes, PILT). The payment follows a list: acres by county and by agency, handed in by each agency. When an acreage is found to be wrong, Interior has paid earlier years again (Bureau of Land Management in Oregon, 2016 to 2020, in the 2021 report). So a wrong line is money a county can ask for.

**Data:** pilt.doi.gov, acres by agency and payments by county, fiscal 2010 to 2026, all states. Annual reports for corrections already made.

**Rules**
1. A line = one county and one agency. Counties are matched by state and name.
2. **Gap:** acres fall by at least half and by at least 1,000 acres against the year before, stay down one to five years, and come back to within 5% of the old number. Land that is sold doesn't come back to the same size, so a gap points to a line left out.
3. **Gone:** acres fall by at least half and by at least 1,000 acres at some point from 2022 on and are still down in 2026.
4. Moved, not missing: if other lines of the same state rise in the same year by 80 to 125% of the fall, it is a move (another agency, or a county next door). Shown apart.
5. Many lines at once: if ten or more counties of one state and agency fall in one year, it counts as one event.
6. Copied: a line whose acres are exactly the same for ten years is normal and says nothing.
7. Size of the money: acres missing times that year's low rate (no deductions) and high rate, never more than the county's population ceiling allows. The real payments before, during and after the gap are shown beside it. A county at its ceiling loses nothing.
8. Already repaired? The annual reports list corrections for earlier years. A gap named there is out.
9. A county is named only after a second source (the agency's own land report, or a map of federal land) shows that the land was still federal in the gap.
10. Placebo: the same rule turned around (acres at least double, then go back to within 5% of the old number). If such bumps are as common as gaps, the list is noisy in both directions, and that is said.

**Guesses**
1. 10 to 60 gaps since 2010, after rule 5.
2. At least five "gone" lines from 2022 on that aren't moves.
3. Bumps are at least half as common as gaps.
4. The money in gaps that weren't repaired, at the low rate, is under $5 million in all.
5. At least one case is in the last three years and still open.

**Limits written before:** a fall can be a real sale, a transfer to a tribe or a state, or land that stopped qualifying. We say "dropped off the list", never "cheated" or "owed".

## Addendum (05:53 AM, December 29, 2026): lines that are counted twice

**Seen by now:** county totals 2019 to 2026 for all states (from the yearly reports), and the lines by agency 2018 to 2026 for eight states only: VT, WV, IL, SC, MN, TX, WA, SD. In the totals I saw five exact doublings or halvings (Bond and Fayette IL, Coryell TX, Wyoming WV). In the eight states land of the Army Corps of Engineers changes to exactly double or exactly half in Bond, Fayette, Wyoming WV, Mineral WV, Oconee SC, Asotin WA, Coryell TX, Lyman SD, and to about half in Benton WA. The other states' lines by agency have not been looked at. They are the exam.

**Rules for the exam (all states but these eight)**
11. A double step: a line of at least 200 acres that changes to twice or to half its size from one year to the next, within 0.3%, or within 5% ("about").
12. Control: the same count for ratios of 1.5 and 3 (within 0.3%), and for the other agencies' lines.
13. A second source for the Corps' land by county, not taken from this list, tells whether a line in the 2026 list is about twice too large (ratio 1.9 to 2.1). If no usable source is found, only the steps are reported.
14. Cost: the payment worked out again with half the acres, by the formula in the yearly report (alternatives A and B, ceiling), for every year the line stood doubled.

**Guesses for the exam**
6. At least 10 more counties with an exact double step in the Corps' lines, 2010 to 2026.
7. Exact doubling or halving is at least five times as common as the control ratios.
8. In the Corps' lines it is at least five times as common per line as in the other agencies' lines.
9. More doublings than halvings up to 2023, more halvings in 2025 and 2026.
10. Lines still doubled in 2026: at least five, together at least 50,000 acres too many.

We'd say "looks counted twice", not "overpaid", until a second source agrees. No blame on a county: the agencies hand in the acres.

## Results (06:36 AM, December 29, 2026)

Tables for all states, 1999 to 2026. A second program, written by a fresh reader who only had the rules and the saved pages, came to the same 19 doublings, the same years and the same sum ($3,532,156).

- **Doublings:** 19, all in the Corps' lines. One in Arizona in 2006 (320 to 640 acres, never went back). 18 between 2014 and 2020: 14 in the eight states seen before the rules, 4 in the others. 11 went back by 2016, 2025 or 2026. Seven still stand in 2026, 56,098 acres above the old numbers.
- **Controls:** ratios of 1.5 and 3 give 8 steps, ratio 2 gives 29 (up and down).
- **Money (rule 14):** share of the payment that belongs to the extra acres, $3,532,156 for 2014 to 2026 and $198,543 in 2026. By the formula, 2019 to 2026, $3,140,085 against $2,974,498 by share.
- **Second source (rule 13), done once:** the Corps' own maps show 26,562 acres in Sioux (list 51,045), 4,238 in Stutsman (8,373), 11,506 in Fayette (22,620), 989 in Bond (1,812) and 5,563 in Jersey (10,734). Ratios 1.92, 1.98, 1.97, 1.83 and 1.93, so Bond is outside the 1.9 to 2.1 we had set. 17 other counties on the same maps: 0.85 to 1.28. Pickens: 2,690 acres in the national map of public land (list 5,576). Monroe: no map found.
- **Gaps (rule 2):** four that hold: Posey IN 2017 and 2018, Grant WI 2014, Marion MO 2014, Brunswick NC 2017, all Corps lines, about $41,000. Other gaps were changed names (Alaska boroughs, Grays Harbor WA, Vermont towns).

**Guesses:** 1 failed (4 gaps, not 10 to 60). 2: falls since 2022 were looked at one by one and none is claimed. 3: bumps are far more common than gaps, so it holds, but for a reason we hadn't thought of. 4 holds. 5 failed. 6 failed (4 more counties in the other states, not 10). 7 failed by its own number (29 against 8 is under five times). 8 holds. 9 only partly. 10 failed for the other states alone (3 lines). With the eight states it would be 7 lines and 56,098 acres.
