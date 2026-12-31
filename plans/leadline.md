# F646. Do reported lead results pile up just under the limit of 15?

Written 02:53, December 31, 2026, before any count. Seen: column names and two sample rows.

**The rule.** A water system takes lead samples at taps. If the 90th percentile is over 0.015 mg/L (15 parts per billion), it must treat, inform the public and in time replace pipes. Copper: the same at 1.3 mg/L.
**Data.** EPA's lead and copper file (PB90, 90th percentile), all systems and years.
**Split.** Systems are divided in two by a hash of their number. Half A is for looking and choosing the method, half B is counted once.
**Measure.** Results rounded to whole parts per billion. A smooth curve (log counts, straight or bent) through 6 to 12 and 19 to 28 says how many to expect at 13 to 18. Pile = observed over expected at 13, 14, 15 and at 16, 17, 18. Uncertainty by resampling systems. Round numbers 5, 10, 20, 25 are looked at too, because people like them.
**Guesses, half B**
A. At 13 to 15 together at least 10% more than expected. (60%)
B. At 16 to 18 at least 10% fewer than expected. (65%)
C. The step between 15 and 16 is at least 1.3 times as steep as the curve says. (65%)
D. The pile is smaller since 2016 (after Flint) than before. (45%)
E. Copper shows the same at 1.3. (50%)
**Innocent reasons to check:** rounding to 15 (0.015), systems that treat after a first excess and land just under, extra samples (allowed), results over the limit being resampled.
**Not to be claimed:** cheating. No system named.

## Practice (half A, 02:54): 13 to 15: 1.10 times the curve, 16 to 18: 0.89, step 1.29. By period step 1.38 (to 2005), 1.19 (2006-2015), 1.13 (2016 on). Method fixed: quadratic curve on logs, 10, 20 and 25 left out of the curve. Now half B, once.

## Exam (half B, once, 02:55)
13 to 15: 1.12 times the curve (1.09 to 1.16), 16 to 18: 0.94 (0.90 to 0.98), step 1.28 (1.20 to 1.36). **A held. B missed (6% fewer, bar 10). C missed narrowly (1.28, bar 1.3). D:** the step fell from 1.42 to 1.08, held on the step. **E can't be tested:** the copper file only holds excesses.

## Found afterwards, by size (not part of the guesses, same in both halves)
States only have to pass on results of systems up to 3,300 people when they are over the limit, so the small ones can't show the dip. **Community systems over 3,300 people, 134,819 results, 10,028 systems:** 1,160 results at 15, 476 at 16. 16 to 18: 26% fewer than the curve (range 21 to 32), 13 to 15: 27% more. Step 1.97 (1.72 to 2.25), half A 2.00, half B 1.94; 1.95 to 1.97 with six other curves; no other number from 7 to 23 comes near (next: 20 with 1.36).
Part of the peak at 15 can be people liking fives (10 has 1.2, 20 has 1.36). Without 15 itself: 13 and 14 against 16 and 17 is 3.24, the curve says 1.92, so 1.7 times.
By time: 1996-2000 3.0, 2001-05 2.0, 2006-20 1.5 to 1.6, 2021-26 1.02: **gone.** 15 more common than 16 in 20 of 23 states with enough results.
About 450 results over the line are missing in 35 years. The rule allows extra samples and picking which homes are sampled within the rules; treatment aimed at the limit also counts. The data can't tell these apart.
**Next test, sealed by the calendar:** the limit becomes 10 on November 1, 2027. If the line makes the pile, one should appear at 10.

## Forecast for the new limit, sealed 02:56, December 31, 2026
From November 1, 2027 the limit is 10. Measure: larger community systems (over 3,300 people), sampling periods ending January 1, 2028 to December 31, 2029; results at 8 and 9 against 11 and 12, over what the curve through 3 to 7 and 13 to 19 says (10 itself left out, people like tens). Today, 2021 to 2026: 0.87 (0.75 to 1.05), so no pile. Around the old limit, all years: 1.70 (1.55 to 1.88).
**40%:** it reaches 1.3 or more. **60%:** it stays below. The old pile faded, so we lean to no; and the way of sampling changes at the same time, which muddies it. Score when the file for early 2030 is out.

## Second count G337 and final count (03:03, December 31, 2026): holds, with three corrections
Final rule: one result per system and period, and bar 16 means over 15.0 (before, 15.1 to 15.4 were counted with 15). 120,790 results: 1,092 at 15, 452 at 16. 16+17 over 13+14: 0.32 (0.30 to 0.35). 16 to 18: 27 to 30% fewer than the curve. The other program: 1,101 and 452, same ratio. It could see our headline in a commit title, so it was not fully blind.
1. **"Gone since 2021" is withdrawn.** 0.44 (0.31 to 0.60) in 2022 to 2026: smaller, but not proven.
2. **"Extra just below" is not safe.** It depends on the curve. Only the missing ones above are.
3. **There is earlier work:** Andarge, Ghanem, Keiser, Lade, AER: Insights 7(3), 2025, 2011 to 2020, excess at exactly 5 and 15. They see little at 15. Name them first.
New and strong: the very first tests of 1992 and 1993 already have it (0.34), so treatment after an excess is not the main cause.
The forecast sealed at 02:56 stays as it is.
