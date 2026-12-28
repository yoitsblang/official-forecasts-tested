# F416. Lead pipe inventories in Connecticut: missing, or handed in and never closed?
Written December 28, 2026, 12:34 PM Eastern, AFTER a first look at the data (a count of public records, not a forecast). The rules below are fixed for the second count.

**Rule of the law.** Every community water system and every "non-transient non-community" system (schools, workplaces) had to give the state an inventory of its service lines by October 16, 2024 (40 CFR 141.84(a)).
**Source.** EPA's drinking water download (SDWA_latest_downloads.zip), state reports up to the third quarter of 2026, Connecticut's rows last reported September 29, 2026.
**Systems counted.** Active, type CWS or NTNCWS, by primacy agency.
**Open violation.** Violation code 2E, contaminant 5200, status "Unaddressed" or "Addressed" (EPA's words for not closed), one row per system and violation number.
**Hand-in date.** Table of events, milestone LSLI, reason INIT, column EVENT_END_DATE. The other column, EVENT_ACTUAL_DATE, is October 16, 2024 nearly everywhere, so it looks like the due date. How we test this reading: (a) the closing date of closed violations against both columns, by state; (b) the state's own comments that name a hand-in date; (c) Connecticut systems without a violation should have a date up to October 16, 2024.
**Counts wanted.** Open violations by state as a share of systems; Connecticut's open ones with a hand-in date, by month, on time and late; the same for the closed ones; schools and people served; the same mismatch in other states.
**Innocent reasons to check.** The inventory came in but was incomplete, so the violation rightly stays open; the date is a letter or a review and not a hand-in; the next quarterly report closes them.
**Naming.** No system by name. The state's comments name people: never copy them.

## Second count, December 28, 2026
A separate AI helper got the rules above and the files, not our numbers: 950 systems, 318 open, 315 with a date (8 by October 16, 2024, 307 later), median February 26, 2025, 62,994 people, 86 schools or day cares. Its corrections:
- The state wrote that EPA enforces these violations. So "the state never closed them" would be unfair.
- Late lists are real violations, and a hand-in isn't an acceptance.
- EPA's published field descriptions read the other way round. Our reading comes from the data: the closing dates in North Carolina (359 of 359), Maryland (333 of 335) and New Mexico (157 of 158), and about 22 notes with dates in Connecticut.
- The violation for not reporting the list (code 4G) is the cleaner mismatch: 307 open, 304 with a date.
- A ranking of states isn't fair, because 16 states never reported such a violation.
