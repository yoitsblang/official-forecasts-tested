# F611. How many Connecticut LLCs will miss their yearly report on March 31, 2027?
Plan written 06:04 PM, December 30, 2026. **Seen before:** the kinds and numbers of filings in 2026 (349,174 yearly reports of all kinds of companies in the whole year), that in June 2025 426,545 companies were open, that 47,787 active companies owed only their 2026 report on December 29, that the state dissolved 67,782 late companies in 2025 (F467, F508, F599). **Not seen:** how many file by March 31, in any year, or who doesn't.
**The rule.** Every LLC files a short report between January 1 and March 31 (Connecticut General Statutes 34-247k), $80. Who doesn't loses good standing; after more than a year the state can dissolve the company.
**Data.** Filing history ah3s-bes7 (2017 to December 2026) and register n7gp-d28j, as read December 29, 2026.
**Group for year Y.** LLCs in the register, registered before January 1 of Y, that were open on December 31 of Y-1: no closing filing since the last reinstatement. LLCs that ended before 2017 are left out by their status. Connecticut and foreign LLCs both; the domestic ones also apart.
**Missed** = no yearly report filed from January 1 to March 31 of Y. (A late report for an older year counts as filed; the year on the form has been missing since 2023.)
**Practice:** Y = 2022 to 2025. **Exam, once:** Y = 2026. **Forecast:** Y = 2027.
**Model.** Chance to miss from what was known on December 31: which of the last three Marches were kept, day of the last report, age, reports ever, closing notice open, home state, kind of town. Judged against sorting by hand: kept or missed last March.
**Guesses.**
A. Fewer than 60% of the open LLCs file by March 31, in each practice year (57%).
B. LLCs in their first March miss at least 1.3 times as often as the older ones (57%).
C. Who missed last March misses again at least twice as often as who kept it (57%).
D. The number of missers said for 2026 before looking is within 5% (57%).
E. The share that misses is lower in 2025 than in 2022 (67%).
**Trying to break it.** Empty shells that never filed; the law changed the date for LLCs (the first March was 2021 or so: check); the state's big clean-up of 2025 and 2026 removes old missers and lowers the share; reports filed on April 1 to 5.
**What it can't show.** Whether a company that didn't file is in trouble. Many are asleep. No company is named.

**Practice, 06:07 PM, December 30, 2026.** Open LLCs and share that missed March 31: 2022 386,662 / 66.7%; 2023 348,789 / 53.5%; 2024 307,604 / 42.5%; 2025 308,080 / 48.2%. First March: 56.8, 54.2, 53.5, 60.4%. Kept last March: 22.3, 18.1, 20.0, 29.7%; missed last March: 89.2, 78.1, 72.2, 77.3%.
Guess A held (33, 47, 58 and 52% filed in time). B failed (0.8, 1.0, 1.3, 1.3). C held (2.6 to 4.3 times). E held (48.2 against 66.7).
**2025 was odd:** 15,460 reports in January against 47,000 to 57,000 in 2023, 2024 and 2026. Cause not known yet.
**A slip of ours:** looking at the days around March 31 also showed the monthly numbers of 2026. So the total for 2026 isn't blind any more and guess D can't be scored. What stays blind in the exam is WHO misses.

**Model practice (06:14 PM).** Among companies that kept last March: tenth with the highest chance missed 47.7% (2024) and 58.9% (2025), average 20.0 and 29.7%, sorted by hand (latest day last year) 34.4 and 44.5%. For companies in their first March the model knows next to nothing (0.55 where 0.5 is a coin).
The law's words: reports are due "after January first and before April first"; the first one in the year after the company was formed.
**Bar for the exam (2026, who misses), fixed now:** among those that kept March 2025, the highest tenth misses at least 1.8 times as often as the average AND at least 8 points more often than the hand-sorted tenth (chance 65%).
**Guess F:** new LLCs miss their first March in more than 50% of cases again in 2026 (67%).

**Exam (06:16 PM, December 30, 2026, once).** 2026: 328,684 open, 121,208 missed (36.9%). Bar passed: among 156,442 that kept March 2025 the highest tenth missed 38.8% (2.5 times the average of 15.4%), by hand 25.0%. Its total was too high (148,625 said), because 2025 was a bad year and it had learned from that. **Guess F failed:** 47.6% of 50,059 new LLCs missed their first March, not more than half.
**Sealed for March 31, 2027:** 348,892 open LLCs (register of December 29, 2026). **136,000 will miss (39%), range 110,000 to 165,000** (totals were off by up to 25% in practice and exam). New LLCs, registered in 2026: 53,771, about 27,000 will miss (50%, range 45 to 60%; the model says 54% and has leaned high). Among the 203,381 that kept March 2026, the highest tenth misses at least 1.8 times as often as the average: 80%. File sealed_F611_2027.parquet (company, chance), sha256 83c25dd893511ce5fe56ff93bbf0d019fd95e416833f6fa5317f91f218664436. Score with the filing history read after April 7, 2027.
**Found on the way, not guessed:** new LLCs that miss their first March are closed far more often by the end of the next year (2023 to 2025: 49 to 58%, those that filed 9%). Mostly the state's own closings, which follow from the missing report by rule; to be split.

**Second count (06:19 PM).** Written by a helper from the rules alone: the same shares in all five years; differences of up to 69 companies come from closings dated December 31. Its forecast for 2027: 131,000 (108,000 to 160,000), new ones 27,500. It also found: in 2026 47.6% of the new ones hadn't filed by March 31, 42.7% by April 30, 34.4% by the end of December.
