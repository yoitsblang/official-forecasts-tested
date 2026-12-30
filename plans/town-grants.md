# F521. Did every state grant that Connecticut lists for a town reach that town?

Plan written 06:57 PM, December 29, 2026. Known before: for the veterans' grant (additional exemption) the payments were right to the cent, while the 2024 column of the public table is one town off (F514). No other grant had been compared with payments.

**Why.** The state publishes what each town was granted, by program and year. The state's checkbook shows what was paid. Nobody seems to put the two side by side, town by town.

**Data.** Grants to towns (5w85-2euh), fiscal years 2020 to 2026. State checkbook (ajdm-rvz7), payments of the Office of Policy and Management to towns and cities.

**How.** For every program and year the payments are grouped by their program label in the checkbook and by town. The label whose town sums equal the grant table most often is taken as its counterpart (at least 60 in 100 towns equal to the cent, at least 20 towns). Then every town where the two differ by more than a dollar is listed, and every town that stands in only one of the two. A payment made in the next fiscal year or under another label counts as paid when the exact amount turns up for the same town.

**Guesses, with the chance from our own record (finding 137)**
A. A counterpart is found for at least 40 program years. (count, "at least": 42)
B. In the matched program years at least 97 in 100 town amounts agree to the dollar. (share: 55)
C. At least 3 program years have a block of towns that doesn't fit, or a town that is paid clearly less than listed without an explanation in the files. (count, "at least": 42)

**Limits.** The checkbook doesn't show money that was held back against a debt or sent through another office. A difference is a question for the office, not a finding against it.

## Results (written 07:10 PM, December 29, 2026)

A **missed by one**: 39 program years with a counterpart (guess: 40), of 43. B **held**: 97.4% of the town amounts agree to the dollar in those. C **held**: five program years with a block of towns that doesn't fit.

After the open leftovers were looked at one by one (`augur/grantpaid_all.py`, nine programs, fiscal 2020 to 2026): 5,049 amounts listed for the 169 towns, $2.92 billion. 4,863 ($2.47 billion) were paid to the dollar. 38 more fit once the share of a fire or tax district is added that was paid through the town. 29 were completed under another label. Nothing is left that looks like a town went without its money.

What stood out, and what it was:
- **The public table has some rows mixed up; the payments are right.** State-owned property grant 2020 and 2021 and the casino grant 2022 and 2023: East Granby, East Haddam, East Hampton, East Hartford, East Haven, East Lyme, East Windsor and Eastford hold each other's amounts. Casino grant 2022 and 2023: also New London, New Milford and Newington. Casino grant 2020 to 2023: Southington's $7,160 stands beside Southbury. Veterans' grant 2024: one town off (known from F514).
- **One town really wasn't paid: Killingly, casino grant, fiscal 2023, $94,184.** That is public: state law withholds this grant from a town whose school keeps a Native American mascot without a tribe's consent (press, November 2022). The check found it without knowing. In fiscal 2024 the town is not on the list, from 2025 it is listed and paid again.
- Norwalk, Groton and Winchester were first paid too little of the tiered property grant in November 2022. The state sent the exact rest on January 13, 2023.
- Distressed-municipalities grant: 2020 was paid in two parts, the second under another label. On September 25 and 26, 2020 the same towns got a further $4.1 million that stands in neither column of the table.
- Differences of $1 to $10 are rounding.

**Lessons.** A payment that looks short may have been completed under another label: search the whole checkbook for the exact gap first. A true exception (Killingly) is the best proof that such a check works.

**Second count** (blind, own program, saw only the rules): 5,170 amounts, $3.00 billion, ten programs (also the elderly freeze and the 2024 supplemental grant). 5,027 to the dollar, 8 off by $1 to $11, 21 with a district's share, 3 completed in January 2023, 29 paid in full plus something extra, 81 exchanged in the listing, 1 not paid (Killingly). All 5,049 amounts of the first count are in it, with the same listed sums. The extra money for Bridgeport and Waterbury in November 2023 was a special grant for that year.
