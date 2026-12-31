# F621. Garages New York called unsafe: how many still are, after the date their own engineer gave for the repair?

Written December 30, 2026. Seen so far: 4,089 filings for 2,981 garages, status of all filings (Safe 1,570, SREM 1,433, Unsafe 717, No Report Filed 284), types of filings. "SREM" means safe with repairs or monitoring. Not seen: anything by date or per garage in order.

**Data:** DOB NOW Safety, Parking Structure Compliance Filings (9ycp-w8r6), read December 30, 2026.
**Rules:** one garage = one parking structure number, active ones only. Order of filings = the day the report was created. Accepted reports only for the main count; the same with all reports that aren't rejected as a check. "Latest" = the last accepted report. "Date passed" = the repair date on the latest report (unsafe_srem_completion_date) lies before December 30, 2026.

**Questions**
1. How many garages have "Unsafe" as their latest accepted report, and in how many has the repair date passed? By months.
2. Of all garages ever rated unsafe: how many have a later accepted report that isn't unsafe, and how long did it take (a curve that counts the open ones properly)?
3. The same for "safe with repairs": how many dates have passed with no new report?
4. How many reports only move the date?

**Guesses:** of garages now standing as unsafe, the repair date has passed in at least 50% (chance 65%). Half of the garages rated unsafe got a better report within 18 months (45%). At least 300 SREM garages are past their date (50%).
**What can't be said from this:** a missing report isn't a missing repair. An unsafe garage may be closed, wholly or in part. No garage, owner or address is named.
**Forecast if it holds:** how many of the overdue ones will have a better accepted report by June 30, 2027, with a range, sealed.
**Before it goes public:** a blind second count (G327), a search for earlier counts, the wording curious, not accusing.

## Added after the first count (December 30, 2026), before running them
Seen: 204 stand as unsafe, 111 with the date passed. 59 of these have no later filing of any kind, 52 have one that isn't accepted (many rejected). The rule (1 RCNY 103-13): unsafe conditions must be corrected in 90 days, or in the time the engineer recommends; an amended report within two weeks of an inspection after the repair; $1,000 a month otherwise. "Safe with repairs" needs a new assessment and an amended report no later than two years after the first filing.
- 5. Permits: how many of the 111 have a construction filing (DOB NOW w9ak-ipjd) after the report? Says whether work may be under way. Guess: more than half (60%).
- 6. Same count as of December 30, 2025, and how many of those had a better report by June 30, 2026 and by today: gives the forecast.
- 7. SREM: how many first filings older than two years have no later accepted report? Guess: more than a third (60%).

## Final counting rules (December 30, 2026). The recheck becomes the main count
Seen by now: 500 first "safe with repairs" reports older than two years, 160 with a later accepted report; as of past days the overdue unsafe garages were 34 (Dec 2024), 58, 62 (Dec 2025), 83, 111. 83 of the 111 have a permit for structural work.
**Law:** first three years, since June 24, 2024 two years, at once (Local Law 71 of 2024); the city's rule followed on February 23, 2025. The new report has to be filed no later than two years after the first filing.
**Main count (R):** active garages whose first accepted report of the type "Initial" is "SREM" and was created at least 2 years and 90 days before December 30, 2026 (the 90 days: a report may be created before it is handed in, and the city needs time). Rechecked = any later accepted report of any type. Also: any later filing at all, in any state. Also only those older than 3 years (late under the old limit too). Margins of 0 and 180 days as a check.
**Second count (U):** latest accepted report "Unsafe" and the repair date before December 30, 2026. "Something is on its way" = a later filing that is neither accepted nor rejected.
**Forecast:** from the same list half a year and a year ago. Sealed list: `sealed_F621_2027.csv`.

## Result of the final count (December 30, 2026) and the sealed forecast
R: 462 due, 157 rechecked, **305 (66%) without an accepted new report**, 247 of them with no later filing at all. Without the extra 90 days 340 of 500, with 180 days 228 of 363. Older than three years: 176 of 295 (60%). U: 111 of 204 overdue; 25 have something on its way, 27 only a rejected report, 59 nothing. A year earlier 62.
Guesses: "passed in at least 50% of the unsafe" held (54%). "Half of the garages rated unsafe got better within 18 months" failed (29%). "At least 300 SREM garages past their repair date" failed (219). "More than half of the overdue have a construction filing" held (106 of 111). "More than a third without a recheck" held (66%).
**Sealed, to be scored after July 15, 2027 with the table read then:**
- of the 305, about 40 will have an accepted later report by June 30, 2027 (15 to 75). Basis: 8 of 206 in the last half year, plus the 58 that have already filed something.
- of the 111, about 12 will have an accepted report that isn't unsafe (4 to 25). Basis: 5 of 83 in the last half year, plus 8 or so waiting.

Blind count G327 (`gemini/g327_garage_recount.py`): same 462 / 157 / 215 / 295 / 119, 204 / 111, 222 / 62. Added to the page: only 110 have the amended report the rule asks for; counting from the later of creation and visit 280 of 435.
Score after July 15, 2027. For the record: before X or any mail the Department of Buildings is asked first (needs the owner's yes).

Correction: two headings above first carried clock times (20:50 and 21:00) that were ahead of the real clock. They are removed. The order of the steps is right and is kept in our dated history.
