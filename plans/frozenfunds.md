# F685. State money that hasn't moved by a cent in years
Written 2026-12-31 11:20. Seen before: the shape of Oklahoma's monthly files on revolving funds (agency, fund number, name, law, month, balance; about 1,300 to 1,450 funds a month), three rows, the number of different balances per year. Not seen: how many funds never change, or how much money is in them.
Data: data.ok.gov, "State of Oklahoma Revolving Funds", all months offered (2011 to November 2026).
Rules
1. A fund = agency number + fund number. Its balance is taken at each month offered.
2. Frozen since month M = the balance is the same to the cent in every month from M to the newest month, and above 0. Take only funds present in the newest month.
3. Count funds and dollars frozen for 2 years or more (24 months) and for 5 years or more. Years with missing months are named.
4. Balances under zero are counted apart.
5. Also: funds with the same non-zero balance in two different agencies (possible double entries), looked at by hand.
Guesses: A (60%) more than 50 funds with money frozen for 2 years or more. B (55%) together more than $5 million. C (50%) at least one fund with more than $1 million. D (65%) the ten largest hold more than 80% of it.
What would make it empty: money held for a purpose by law (court, trust), balances shown but invested elsewhere, funds closed and only listed. So the law named in the row is read for the largest ten, and earlier reports (state auditor, legislature's oversight office) are searched before saying anything.

## Results (December 31, 2026)
98 full months, newest November 2026, 1,464 funds. Unchanged for 24 months or more: 66 funds, $15,382,318.46. For 60 months or more: 39 funds, $13,109,723.33. Largest: Attorney General, Purdue Political Subdivision Fund, $12,666,761.70, the same in all 52 months posted since May 2021 (82% of the total).
Guesses: A right (66). B right ($15.4 million). C right (one over $1 million, only that one). D right (98%).
Rule 5: three pairs of funds with the same balance above $1,000. One pair is two funds of the same agency, two are round or equal starting sums. Nothing to report.
Correction while working: the first run skipped the older files because their column names differ. The final program reads them all.
Law and plan read in the original: Title 74, sections 30.5 to 30.7; Purdue confirmation order, document 8263, page 136 of 325.
Second count (G350, a separate program from the rules alone): the same 66 funds and $15,382,318.46, the same 39 and $13,109,723.33, the same 52 months for the largest. It also corrected us: the two full lists inside the 2022 file belong to November and December 2022, not May and June (the number of funds and the share of unchanged balances fit the list of January 2023). The number of missing months stays 15: September 2021 to October 2022, and July 2026.
