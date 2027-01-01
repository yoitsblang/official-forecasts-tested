# F717: which Connecticut trade contractors will stop soon? (registered January 1, 2027, 16:24)

**Why.** Business half: many small electrical, plumbing and heating firms end when the owner stops, without being sold. Firms that buy such companies, and young tradespeople looking for one to take over, want to know who is near that point. State half: how many licensed contractors will be left, and where.

**Source.** The state's register (ngch-56tr): contractor licenses for electrical, plumbing and heating/cooling work (unlimited and limited contractor), with first issue date, last valid day, status, town. Seen so far: only that the kinds exist (ELC, PLM, HTG) and how many were issued in 2024 to 2026.

**Method.** For each start year s = 2016 to 2023: everyone with a license in force on January 1 of s; years since first issue on that day; gone = not in force three years later (last valid day before that date and not active). Learn the chance by years held and trade on s = 2016 to 2019, test once on s = 2023 (three years end January 1, 2026). Compared with one chance for all.

**Guesses**
- A. Of contractors with 40 or more years since first issue, at least 20% stop within three years. 60%
- B. At least three times the share among those with 10 to 20 years. 55%
- C. Years held beat "the same chance for all" in the test (log loss). 75%
- D. At least a quarter of today's contractors have held the license for 30 years or more. 55%
- E. Over the next three years fewer will start than stop (new contractor licenses per year against the expected exits). 40%

**Traps.** First issue dates may have been set new when the state changed its system (look for dates with very many). One person can hold several contractor licenses (count people by name code too). Out-of-state addresses counted apart. Ending a license isn't the same as closing a firm.

**Care.** Names stay in a private list; nobody is contacted without a clear yes. Public only as counts.

**Changed at 16:25, before any outcome was counted.** Licenses that ended before 2018 mostly have no first issue date (65 to 74%), later ones do. So learning uses s = 2018, 2019 and 2020 (the last three years end on January 1, 2023, the day the test starts), the test s = 2023. And 952 licenses in force carry a first date in September to November 1999, when the system was changed: their true date is older or unknown. They are a group of their own ("dated 1999 by the system") and count as 27 years or more.

## Result, January 1, 2027, 16:30 (second version)
First version used the register's "active" mark and gave 11,026 people today. Wrong: that mark also covers retired and lapsed licenses whose last day has passed (found by the second count). Corrected to licenses valid on the day, for all years.
People with a Connecticut address, January 1 of 2018 to 2027: 10,802, 10,741, 10,692, 10,605, 10,576, 10,517, 10,556, 10,641, 10,707, 10,633. Plumbing 3,622 to 3,282 (about 150 ran out on October 31 and may renew late).
Test (s = 2023): gone within three years by years held 2.5, 2.8, 4.4, 5.9, 7.4, 8.9, 9.6, 14.4, 25.9% (40 or more, only 58), 23.6% with a 1999 date. Log loss 0.2712 against 0.2897 for one chance for all (better by at least 0.015), ranks 0.69. Expected 1,012, came 972.
Guesses: A held (25.9%, but only 58 people), B held (40 or more against 10 to 20: about five times), C held, D held narrowly (25.1%; 31.8% with the 1999 dates), E missed: 850 to 1,060 stops expected against 900 to 1,200 starts.
## Second count G372 (blind, one helper with the rules only)
10,814 (2018), 10,512 (2023), 10,626 (2027); new people 198, 266, 187, 313, 273, 301, 382, 375, 381; 30 years or more 25.5% to 31.6%; 30 or more stop 2.3 times as often as 10 to 20, with the 1999 dates 23.6%. Agrees after our correction.
Private list (Fairfield County, 2,285 rows): PRIVATE_business/lists, not public.
