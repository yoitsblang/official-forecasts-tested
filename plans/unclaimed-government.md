# F424. Money states hold as "unclaimed", owned by governments

Written December 28, 2026, 3:25 PM, before any record was opened.

**Source.** California State Controller, "Download Unclaimed Property Records": the whole public file, free, updated weekly (this copy: December 23, 2026). The Controller invites the public to use it to tell owners. Other states: noted where an official bulk file exists.

**Questions**
1. How many records and how much cash belong to public bodies: by kind (federal, state agencies, cities and towns, counties, schools, colleges, water and other districts, housing authorities, public hospitals, police/fire/courts), biggest owners?
2. Which belong to Connecticut public bodies?
3. Which belong to federal agencies and to other states' governments?
4. How old are they?

**Known beforehand.** Since 2020 a California law lets the Controller pay California public agencies without a claim (AB 1637, AB 3364). So the file may hold little for California's own towns, and more for owners outside California. The State Auditor wrote in 2003 that government property was left out of the website.

**Guess.** Cash for public bodies in all: $20 to 100 million. Outside California: $5 to 30 million. Connecticut: 50 to 400 records, $20,000 to $300,000. Federal: $2 to 20 million.

**Rules.** A name counts only if it says a public body in words ("City of X", "X Unified School District", "State of X", "Department of ..." plus a place, "Internal Revenue Service" and so on). Known private look-alikes are taken out ("City of Hope", banks, clubs, credit unions, churches, companies). Cash only; shares are counted apart. A property with several owners is counted once and marked. 200 hits and 200 near misses are read by hand and the error rate is given. No private person is listed, copied or looked up.

## Result (December 28, 2026, 3:38 PM)
- File: California State Controller, all records, copy of December 23, 2026: 98,808,524 rows, about $13.15 billion.
- Named for public bodies by the rules: 86,440 properties, $56,869,669 (guess was $20-100 million: inside). Middle amount about $70.
- Local $27.5M, federal $19.0M (guess $2-20M: inside), California state $5.1M, public universities and colleges $3.8M, other states $1.4M.
- $26.3M of it is cashier's checks, money orders, official checks and similar bought by somebody and made out to the agency. $30.5M is of other kinds (bills, refunds, insurance). Of that, $21.3M has one owner and no pending claim.
- Hand check, new sample of the final rules: 5 of 210 wrong (2.4%, range about 1-5%). Dollar-weighted sample before the last fix: 3 of 200 wrong, all one kind ("STATE OF AGG", totals for many owners), then removed; the final rules had no dollar-weighted check of their own.
- Near misses: about 10% of 210 were public after all; dollar-weighted about 15% of 200, so roughly $20-40M more is missed (mostly district hospitals). The total is a floor.
- Connecticut: 50 records found by hand search, $112,513.45 (guess 50-400 records, $20,000-300,000: inside). $109,069.79 of it is bought checks; only about $3,444 is of other kinds. Stamford: one record, $53.
- No date column, so age cannot be answered.
- Not verified: text of AB 1637 (only search summaries read).
Files: audit.json here; code augur/unclaimedgov.py; the raw file stays private.

**Second count (G230).** A fresh helper wrote its own name rules for the properties of $500 or more: 19,947 properties, $66,829,672. The first count had 15,098 and $49,860,532 there. Both lists share 14,671 properties worth $48,727,105, and only those are used in the finding. The helper read 150 hits (3 wrong) and 150 near misses (2 public after all) by hand. It found 7 more Connecticut records ($12,379.77), such as three for New Haven.
The text of section 1540(f) was then read in the Controller's own copy of the law.
