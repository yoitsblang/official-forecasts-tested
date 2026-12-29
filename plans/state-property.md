# F456. The state's own property in Connecticut: the list towns are paid by, rented space and empty buildings

Written 02:38 AM, December 29, 2026. Seen before writing: the column names, the first two rows of each table, the row counts and the description of three state data sets, and two sentences about leases from a state report. No total and no comparison.

**Data** (data.ct.gov, kept by the Office of Policy and Management): State Real Property (meyk-xprb, 13,626 rows, the list behind the state's payments to towns in place of property tax), State Owned Buildings (6htq-gj2r), Leased State Locations (u2up-g29d). Towns' own parcel files 2026 (ibe8-9i3q). Reports of the state's leasing office.

**Questions and rules**
1. Doubled land. Same town, same address, same deed page and same assessment, more than once, assessment above zero. Look at each case above $1 million by hand: two lots under one deed or two buildings at one address are not doubles.
2. Copied amounts. Same assessment above $1 million twice in one town under different addresses.
3. Missing land. Parcels that the town's own 2026 file gives to the State of Connecticut, valued above $1 million, with no row on the state's list for that town and address or deed page. Only leads: roads and some uses aren't paid for by law.
4. Sold land. Rows on the list whose parcel belongs to somebody else in the town's 2026 file.
5. Rented space beside empty buildings of the state in the same town: list only.
6. Leases past their end date in the list.

**Guesses**
1. Real doubles add up to at least $5 million of assessment.
2. At least 20 towns have a state parcel above $1 million that isn't on the list.
3. At least 5% of the state's buildings by floor area are marked empty or not in use.
4. At least a quarter of the leases are past their end date.

Before anything is told to a town or the state: read the law on what is paid for, and look for a newer list.

## Results (written 03:09 AM, December 29, 2026)
1. **Doubled land: none** beyond the whole file standing there twice (finding 65). Sikorsky airport is listed in two towns because the law says so. Guess 1 fails.
2. Copied amounts: nothing that holds.
3. **Missing land.** Strictly 28 towns have a state parcel of $1 million or more that isn't matched, so guess 2 holds on paper, but most are highway land, rest stops or listed under another address. What is left: the state's garage at 700 Main Street, Bridgeport ($26,149,490; $29,672,710 after the 2025 valuation), not on the lists of 2015, 2018 or 2024, and the station lot in Old Saybrook ($2,640,300). Weaker: rail property in Fairfield, New Canaan, Derby.
4. Sold land: not finished, nothing claimed.
5. Buildings (October 2024): 356 empty or out of use, 2,882,013 of 68.4 million square feet, 4.2%. Guess 3 fails. Mostly old prison, school and hospital buildings in poor shape. No real overlap with rented offices.
6. Leases (March 2025): 49 of 121 (40%) past the printed end, $12.8 million a year. Guess 4 holds. Many go on month by month at the old rent: no finding.

**Test of the list.** Value x tax rate of the October 2022 list x 45% (prisons 100%) x 33, 43 or 53% gives the fiscal 2025 payment of 94 of 162 towns within 0.1%.

**Second count** by a fresh counter with only the rules and raw files: garage missing in all three lists, 10 of 10 test rows found, $270,983 a year, the same. It also warned that the list is that of October 2022 and that the rest stops look left out on purpose. Both are in the text.

## Question 4, taken up again (rule written before the count)
Rows of the list valued at $200,000 or more that match a parcel in the town's 2026 file by deed page and town, or by exact address and town with the same acreage within 5%, where the owner is not the state, a state body, a town, a fire or water district, or the United States. Of those, only parcels whose last sale or deed is dated before October 1, 2022, the date the list stands for. Each one is read by hand. Airports, long leases to the state and shared parcels are not errors by themselves.
Guess: at least 10 such rows with at least $5 million together.

**Result of question 4 (03:17 AM, December 29, 2026): clean, the guess fails.** 1,313 of 1,976 rows matched a parcel. In 46 no state owner shows: 35 are city airports, tribal trust land, a state authority's buildings and the like, which the law includes. The other 11 are state bodies under their own name, or places sold after the list's date (the former Cedarcrest hospital in 2026) or without a usable sale date. Nothing shows payments for land already sold.
