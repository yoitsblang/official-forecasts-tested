# F610. New York's facade deadline of February 21, 2027: how many tall buildings will miss it?
Plan written 05:55 PM, December 30, 2026. Seen before: the column names, the number of filings by round and kind (3,394 first reports in round 10 so far), and from our own F361 that more than 40% of owners file in the last two months of their two years. Not seen: anything about who misses a deadline.
**The rule.** Buildings of seven floors and more must have their outside walls inspected and a report filed in each round. The last digit of the block decides the two-year window. Round 10, first third (10A, blocks ending in 4, 5, 6, 9): February 21, 2025 to February 21, 2027.
**Data.** The city's table of facade filings (xubg-57si), read today.
**Group.** Buildings (control number) of the blocks concerned that are in the previous round, whatever was filed there.
**The same moment in earlier rounds.** Practice: 8A, 8B, 8C (deadlines February 21 of 2017, 2018, 2019) and 9A (2022). Exam, looked at once: 9B (2023) and 9C (2024). Then the forecast for 10A. On December 30 before each deadline: who has filed, who files by the deadline, who files within a year after, who not at all.
**Model.** Chance that a building that hasn't filed by December 30 misses the deadline, from what was known that day: filed late or never in the round before, days between its last report and that deadline, result of the last report, borough, walls, the engineer's record. Judged against a simple hand sort: "missed the last deadline or not".
**Guesses.**
A. On December 30 fewer than half of the buildings had filed in 9A, 9B and 9C each (57%).
B. Of those that hadn't, at least 25% missed the deadline, in 9B and 9C each (45%).
C. Buildings that missed the previous deadline miss again at least twice as often (57%).
D. The fifth with the highest chance from the model has at least twice the average share of missers in the exam (57%).
E. On December 30, 2026, fewer 10A buildings have filed than 9A buildings on the same day of 2021 (67%).
**Trying to break it.** Buildings that no longer exist or fell under seven floors; new control numbers; "Auto-Generated" rows; filings sent back and filed again (first submission counts); the pandemic in 9A.
**What it can't show.** Whether a wall is dangerous. A late paper isn't a loose brick. No building and no engineer is named in public.

**Practice done, 05:57 PM, December 30, 2026, before the exam.** Building numbers: the round is the first digit of the control number, so buildings are joined by the last five. Windows by last digit: A 4, 5, 6, 9; B 0, 7, 8; C 1, 2, 3 (99.75% agree with the report numbers).
Filed by December 30: 26%, 35%, 38%, 22% (8A, 8B, 8C, 9A). Of the rest 49%, 52%, 51%, 50% missed the deadline. Guess E is wrong already: 10A stands at 31.2%, 9A at 22.3%.
**The exam's numbers, said before looking:** 9B: 1,771 of 3,478 will miss; 9C: 1,441 of 2,946. In practice such totals were off by -13% to +17%, so a total within 17% passes. **10A: 2,292 of 4,381.**

**Exam (05:59 PM, December 30, 2026, looked at once).** 9B: said 1,771, came 1,775. 9C: said 1,441, came 1,418. Honest: "half of those left" gives 1,739 and 1,473, nearly as close. Where the model helps is who: of the fifth with the highest chance 81.9% and 80.8% missed, sorted by hand ("missed the last one") 67.3% and 70.6%; the lowest fifth 29.4% and 30.4%.
Guess A held (22%, 26%, 37%). B held (51.0%, 48.1%). **C failed** (65.2 against 43.1 and 66.4 against 40.2: one and a half times, not twice). **D failed** (1.6 and 1.7 times the average). **E failed** (31.2% against 22.3%).
**Sealed for February 21, 2027:** 6,369 buildings, 1,988 filed by December 30, 4,381 not. **2,292 of these will miss the deadline (range 1,900 to 2,680)**; file sealed_F610_10A.csv (building, chance), sha256 8e52b2d348c43918161b4bbe91dea8a365df197613be670a9f9df5a53d9cfa8f. Counted from the city's table on or after March 7, 2027, first reports sent through Sunday, February 21, 2027 (also given: through Monday the 22nd). The fifth with the highest chance (876) misses at least 75% of the time: 80%.
**Rule read in the original:** filing window for blocks ending in 4, 5, 6, 9 is February 21, 2025 to February 21, 2027 (service notice, Department of Buildings); no report costs $5,000 a year, late $1,000 a month (its fee page). Local Law 49 of 2025, in force since October 1, 2026, lets the city set intervals of 6 to 12 years by rule, and a new rule is in the making. If the city moves the 10A deadline before February 21, the forecast isn't scored.

**Blind recount G321** (rules only): the same numbers in all six past windows (at most one building apart); 6,363 buildings in 10A against our 6,369. Its own simple forecast: 2,300, range 2,050 to 2,650. It adds: 472 of the 9,967 misses have neither a report nor the city's "No Report Filed" row (perhaps gone or no longer tall enough), and 620 late reports aren't numbered as a first version, so they may have been sent in time, sent back and sent again. If all of these were innocent, 41 to 47% of the rest would still have missed.
