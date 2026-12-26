# F335: "The drive says it is healthy." Will it die in the next three months? (registered December 26, 2026, before any file was opened)

Why: a dead hard drive takes photos and work with it. Every drive counts its own faults (SMART numbers), and free tools show them. What do these numbers really say: how high is the risk with a clean record, how high after the first bad number, and how many days of warning are there?
Data: Backblaze, daily readings of every drive in its data centers (about 300,000), free quarterly files. Searched in `research/FINDINGS.md`, all plans and `augur/`: never used before, so the exam period is fresh.
Known from their own blog, so not new: five numbers matter (5, 187, 188, 197, 198); about three of four failed drives had one of them above zero; yearly failure rates by model, 1 to 2% overall.
Seen before writing: file sizes only.

## Questions
- **A.** On the first day of a quarter: chance that a drive fails within that quarter, from model, size, age, temperature and its fault numbers.
- **B.** The day a clean drive shows its first fault (any of 5, 187, 197, 198 above zero): chance to fail within 7, 30 and 90 days. Which of the four is worst?
- **C.** Of the drives that failed, how many had a clean record the day before, a week before, a month before?
- **D.** Does a model's failure rate last? Rate of the last four quarters against the next one.

## Split
Practice: quarters 2022 Q1 to 2023 Q4. Exam, once: 2024 Q1 to 2026 Q3 (what can be loaded), each quarter forecast from earlier quarters only.

## Rulers
A: (a) one rate for all; (b) the model's rate, shrunk; (c) "any of the five numbers above zero", as a two-line table; (d) ours. Log loss and share of failures among the 1% with the highest chance; drives resampled.

## What could fool us
- "Failed" is what the company pulled for a fault, also because of these very numbers. Then the numbers "predict" their own rule. Check: failures by number among those that simply stopped answering are not marked, so say it openly.
- Drives leave for other reasons (replaced by bigger ones). They count as not failed; count how many leave.
- A data center is not a desk: always on, cool, no falls, no USB. The order of risks should carry over, the size may not.
- Solid-state drives are few and report other numbers: counted apart, no claims.
- Models that report nothing (188 is not given by all makers): zero and missing are kept apart.

## If it holds
Page "Will my hard drive die?" with the four numbers to type in, a public finding, and a look at this PC's own hard drive only on request.
Claims are added after practice and before the exam. Then a blind second count.

## After practice (2022 Q1 to 2023 Q4; forecasts for the four quarters of 2023), December 26, 2026, before the exam
970,613 drive-quarters in 2023, 4,111 failures (1.7% a year). Hard drives of 1 TB and more; the few with neither maker nor numbers stay in. "Fault" = any of 5, 187, 197, 198 above zero. Yearly numbers are 1 - (1 - quarter)^4.
Clean 0.7% a year, any fault 20%; fault that did not grow in the last quarter 6.6%, a grown 187 67%, a grown 5 43%. 188 and 199 say little. Ours 28% less error than one rate for all, 11% less than "fault or not"; the 1% of drives with the highest chance holds 43% of the failures.
Of 6,576 failed drives 23% were clean the day before, 29% a week, 38% a month, 52% three months before. After the first fault of a clean drive 4.5% fail within 7 days, 10% within 30, 18% within 90.

Claims for the exam (2024 Q1 to 2026 Q3, each quarter forecast from the eight before):
1. All hard drives fail at 1.0 to 2.0% a year.
2. Clean drives at under 1% a year; drives with any fault at 12 to 28%; at least 15 times the clean rate.
3. A fault that did not grow in the last quarter: 4 to 10% a year. A 187 that grew: at least 45%.
4. Ours: at least 6% less error than the two-line table "fault or not", in the whole and in at least 9 of 11 quarters.
5. The model's rate alone: at most 6% less error than one rate for all; "fault or not": at least 12%.
6. The 1% with the highest chance holds 33 to 52% of the failures.
7. 15 to 32% of the failed drives were clean the day before, 42 to 60% three months before.
8. After the first fault of a clean drive 7 to 14% fail within 30 days, 13 to 24% within 90.
9. First fault only 187 is worse than only 5: at least 1.6 times as many fail within 90 days.
10. 199 (cable errors) above zero: at most 1.4 times the rate of the others.
11. A model's failure rate lasts: rank correlation of the last four quarters with the next at least 0.6 in at least 9 of 11 quarters.
12. In every band of our chances with 40 failures or more, said and came differ by a factor of 1.4 at most.

## Result (exam opened once, December 26, 2026, 1:10 PM)
9 of 12 held. Failed: 3 (no growth 3.2%, said 4 to 10), 8 (6.1 and 11.0% after a first fault, said 7 to 14 and 13 to 24), 12 (one band off by 1.46). Numbers in `exam.json`; public finding 42.
After the exam: `year.json`, real years instead of quarter times four (2.05 million records, 2024 Q1 to 2025 Q3 starts): clean 0.8%, any fault 12.7%, no growth 4.7%, grown 26%. Growth beats size: 24% with 1 to 8 grown errors, 12% with over 100 still ones.
Blind second count: same population within 40 rows, same shares, own forecast 16.1% better than the two-line table (ours 13.2%). It found why three claims failed: at equal models a fault was 0.66 times as deadly in 2024 to 2026 as in 2022/23 (0.31 to 0.43 since the end of 2025 in its matched groups). Traps it named: silent drives before the failure mark, hour counters that wrap at 65,536.
