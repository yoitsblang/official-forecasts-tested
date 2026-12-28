# F382: does every child care center in Connecticut get its yearly unannounced visit? (audit, plan written December 27, 2026, 7:20 PM)

**The law** ([CGS 19a-80](https://www.cga.ct.gov/current/pub/chap_368a.htm), b 3): the Commissioner of Early Childhood "shall make an unannounced visit, inspection or investigation of each licensed child care center and group child care home at least once each year."

**Honest start.** Seen before: the names of the columns, the number of rows, and how often each type of visit occurs. Not seen: any count by year or by center.

**Files** (data.ct.gov, updated daily): licences h8mr-dn95, inspections 6rnk-h6iy, investigations tett-bw6q.

## Rules
1. Who counts: "Child Care Center" and "Group Child Care Home" (not "Exempt"). Family homes and youth camps are shown apart; their law may be different and is read first.
2. A visit = a row of the inspections file with a visit date and a type that is not "announced" (UNANNOUNCED FULL or PARTIAL, CO/NCAP MONITORING), or a row of the investigations file with a visit date. Joined by the licence's own id (respondentcredentialidnt = credentialidnt). If a center got a new licence number at the same address, both count together in a second version.
3. **Headline A, now:** centers active today and first licensed at least 13 months ago: how many have no visit in the last 12, 13, 15, 18, 24 months. Because offices type late, the end point is also set 60 days back.
4. **Headline B, by calendar year 2015 to 2025:** centers licensed during the whole year (first licence date before January 1, and still active today or last changed / expired after December 31): share without a visit in that year. 2020 and 2021 apart (pandemic).
5. The longest gaps between two visits.
6. Full inspections only, without partial visits, as a second count.
7. Stamford by itself.
8. Follow-up: among visits, how often anything was found (violations file), only as background.

## What could make a hit wrong
Visit in the file under another id, new licence after a sale or move, closed for a time, visit typed late, a year counted by the state's own fiscal year, a visit made for another reason and kept elsewhere. Before anything is public: look at 20 hits by hand, also by name and address; compare with the state's own printed figures; blind second count (G204). No names of centers or persons in public.

## Change before the first count (7:25 PM)
The investigations file has no visit date, only the day a case was opened and closed. The law accepts an "investigation" too, so: strict = visits in the inspections file; **generous (used for the headline)** = also any day an investigation was opened, and any visit date in the violations file (ccit-2ev8, which also covers investigations).

## Result (December 27, 2026)
- The blind second count (G204) agrees after one fix of ours: 46 cases carry both labels, announced and unannounced, and we had kept the wrong one.
- 1,335 programs licensed for at least 13 months. In the last 12 months 28 have no unannounced visit or investigation on file, in 13 months 16. Three of the 16 are leftover entries whose license ended years ago, ten had a visit that is labelled "announced", and two are only a few days over. One is left, last visited about 17 months ago.
- By calendar year, among those active today: 27 of 1,101 without one in 2022, 30 of 1,141 in 2023, 73 of 1,193 in 2024, 79 of 1,253 in 2025. Of the 73 with a later visit 70 got it in January to March 2026, so the yearly round slipped past New Year.
- **The state mostly does what the law says.** No finding page, one line in the log.
- Looked at and explained: about half of the complaint cases in the violations file since August 2023 are missing from the investigations file. 1,596 of those 1,608 found no violation. The state seems to leave such cases out on purpose.
