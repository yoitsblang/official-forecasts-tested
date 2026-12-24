# Which tap water systems will break a health limit next (plan, 2026-12-23, before any look at 2021 to 2026 answers)

**Question.** The EPA keeps a list of priority systems ("serious violators", "enforcement priority"), made from points for each unresolved violation: 10 acute health, 5 other health, 1 paperwork, plus years unresolved, priority from 11 points (memo of December 8, 2009). Violations reported as fixed or under a formal order do not count. The list exists to decide who gets enforcement. Nobody we found has checked how well it points at the systems that break a health limit next.

**Data.** EPA's Safe Drinking Water files, third quarter of 2026: every violation of the 97,156 community systems that ever existed, with the day it was first reported, the day a fix or a formal order was reported, inspections, size, owner, source. Only what had been reported by the last quarter covered by EPA's list of that day is used. EPA's own list is taken from its full download files as kept by the Internet Archive, not rebuilt. (A rebuild from the memo agreed with today's real list on only 80% of the systems, and made the EPA look much worse. It was dropped.)

**What counts.** A community system has at least one new health-based violation beginning in the 12 months after the day of the list. Paper violations of the new lead-pipe inventory (rule 351, code 2E, 4,784 of them in late 2024) do not count.

**Explored (lists of January 2018 and May 2019, answers to May 2020).** Same length as EPA's list (about 1,250 community systems): EPA 863 breakers in two years, one rule (most health violations in the last year, latest first) 1,503, our model 1,654. Systems under a formal order: 51% break again within a year. Orders of 2008 to 2013: arsenic broken again by 70% in the first year, 35% in the fifth.

**Test, one look.** Lists of November 2, 2021, January 19, 2023, June 11, 2024 and June 23, 2025, each followed for 12 months. Model (boosted trees) trained on answers up to September 2021 and stored before.

**Claims, all four lists together**
1. The one rule catches at least 1.4 times as many breakers as EPA's list with the same number of systems.
2. Our model at least 1.6 times, and at least 4% more than the better of two one-line rules (picked on the test).
3. Both are ahead of EPA's list on each of the four dates.
4. Of systems with a health violation under a formal order and not reported fixed, at least 40% break a limit again within 12 months, and at least 60% of them are not on EPA's list.
5. First formal orders of 2016 to 2020 for arsenic: at least 50% break the arsenic limit again in the first year, at least 20% in the fifth.
6. Systems without a health violation in three years: the first 2,500 of ours catch at least 15% more than the best of five simple signs (picked on the test).
7. Clean systems that missed a required test in the last three years break a limit at least 1.4 times as often as clean systems of the same state, size and source that missed none. (The link itself is not new: GAO-11-381, 2011.)
8. The number of breakers expected over the four years is within 15% of what came.

**Then:** a blind rebuild by a second program, a sealed chance for every system for 2027.
**Limits known beforehand.** Violations are what states report: GAO found in 2011 that about a quarter of health violations never reached the EPA. A recorded violation is not the same as harm. The last list ends June 2026, and some violations of spring 2026 may be missing from the file. A system under an order may be building its new plant on schedule: breaking the limit until it is ready is expected, not a scandal.

**Correction before the look (03:12 UTC).** In EPA's file of November 2021 the flag column is empty ("N" for all); the list is in the status column ("Enforcement Priority", "Serious Violator" in older files). EPA's list is read from the status for every date. No answers had been opened.

**After the look (03:26 UTC).** All eight claims held. A second program, written without seeing ours, got 1.8 times for counting and 2.0 times for its model, on the same lists. It also showed the limits: most of the lead is systems that break the same kind of rule again; for a kind of violation a system did not have in the year before, no list is clearly ahead of EPA's; and without systems under orders, plain counting has no secure lead (1.2, range 0.9 to 1.5), the model does (1.5, range 1.2 to 1.8). It counts a violation as closed only when the system "returned to compliance"; we also count violations closed in other ways. That is why it finds 48% breaking again under an order and we 55%. It starts the clock on the day an order was signed, we on the day it was reported: 71% against 56% in the first year after an arsenic order. For 2027 two harder claims were added before sealing.
