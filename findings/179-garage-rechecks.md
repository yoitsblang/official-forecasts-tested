# Two in three New York garages due for a safety recheck have no accepted new report

**In plain words.** After a garage in Lower Manhattan collapsed in April 2023, New York City tightened its rules. A garage can be rated safe, unsafe, or "safe with repairs". That last one means it's safe today but needs repairs or monitoring to stay that way. An engineer has to look at it again and hand in a new report. The city shortened the time for that from three years to two on June 24, 2024 (Local Law 71 of 2024), effective at once.

We counted how many did.

| Garages rated "safe with repairs" in their first report, more than two years and 90 days ago | |
|---|---|
| All | 462 |
| A later report accepted | 157 |
| Something filed, but not accepted | 58 |
| Nothing filed since | 247 |

**305 of 462, or 66%, have no accepted new report.** That's the friendly way to count. The rule asks for an amended report after a new visit, and only 110 garages have one. The other 47 only moved the repair date or changed the status. We gave everyone 90 extra days, because the city needs time to review. The old limit doesn't explain it either: of the 295 garages whose first report is more than three years old, 176 (60%) have none.

**The second count is about garages rated unsafe.** Those must be repaired within 90 days, or by the date the engineer recommends. On December 30, 2026, 204 garages stood as unsafe in their latest accepted report. **For 111 of them the repair date had passed.** A year earlier it was 62.

![Garage rechecks](img/garage-rechecks.png)

That doesn't mean nobody is working on them. 83 of the 111 have a permit for structural work filed no earlier than six months before the first unsafe report. 25 have a new report started or waiting for review, 27 have only one that was rejected, and 59 have filed nothing since. Some repairs may be done, with only the paperwork missing.

**Our forecast, written down on December 30, 2026:**
- Of the 305 garages without a recheck, about 40 will have an accepted one by June 30, 2027 (15 to 75).
- Of the 111 unsafe garages past their date, about 12 will have a better accepted report by then (4 to 25).

We'll count again after July 15, 2027 and give the result here, right or wrong. [The forecast](../results/garages_sealed_F621_2027.csv)

**What this doesn't say**
- **It doesn't say these garages are dangerous.** "Safe with repairs" is a passing grade on the day of the visit. An unsafe garage may be closed or propped up, wholly or in part. The table doesn't tell.
- A missing report isn't proof of a missing visit or repair. The city's table may also lag behind.
- We use the day a report was created in the city's system as its filing date, but some are created before the engineer's visit. Counting from the later of the two days, it's 280 of 435 (64%). With 180 extra days instead of 90 it's 228 of 363 (63%).
- All 462 are in Manhattan and Brooklyn. The first reports in the Bronx, Queens and Staten Island are due by the end of 2027.
- The numbers for past dates are rebuilt from today's table, so a report accepted late counts as accepted from the day it was created.
- Extensions of up to 90 days for unsafe garages aren't in the table. 88 of the 111 are more than 90 days past their date.

**If you park in one:** the city has a [map of garage inspections](https://www.nyc.gov/assets/buildings/html/parking-structure-insp-map.html). Look up yours and, if it says "SREM", ask the operator when the recheck was done.

The rules: [Local Law 71 of 2024](https://www.nyc.gov/assets/buildings/local_laws/ll71of2024.pdf) and [1 RCNY 103-13](https://www.nyc.gov/assets/buildings/rules/1_RCNY_103-13.pdf). Data, read December 30, 2026: [DOB NOW parking structure compliance filings](https://data.cityofnewyork.us/d/9ycp-w8r6) and [construction filings](https://data.cityofnewyork.us/d/w9ak-ipjd). Our guesses before counting: more than a third without a recheck (66%), at least half of the unsafe garages past their date (54%), half of all garages rated unsafe better within 18 months (wrong: 29%), and at least 300 "safe with repairs" garages past their repair date (wrong: 219). We came to the recheck question only after the first count of unsafe garages. No garage, owner or address is named; the sealed list has the SHA-256 fingerprint `0d5607c1307c4a4eb9db605bbcd659237d2120fc90107a01047f5bba37aa2782`. A second program, written separately from the rules alone, got the same numbers and pointed out the 47 reports that only moved a date and the problem with the filing day. Code: [garages.py](../code/augur/garages.py), plan: [garages.md](../plans/garages.md).
