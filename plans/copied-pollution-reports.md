# F408: sewage plants and factories that sent the same pollution report twice
Written December 28, 2026, 7:14 AM. Seen: file sizes only. No row was read.
**Why.** Under the Clean Water Act dischargers measure their own waste water and send the numbers in every month (EPA file "NPDES DMR", one zip a fiscal year, about 640 MB). Nobody is known to check whether a report is a copy of an earlier one. A search found guidance papers, no study of copied reports.
**Data.** Practice: fiscal 2025. Exam: fiscal 2026, opened once, after the claims are fixed here.
**Unit.** One permit, one month. A report line = outfall, sampling place, season, parameter, statistic (average, maximum) and unit. Kept: numbers without "<" or ">" and with three or more significant digits; monthly lines only. A line whose value is the same in more than a third of the permit's months is left out (constants, design values).
**Test.** For every pair of months of one permit with 8 or more shared kept lines from 3 or more different parameters: the share of lines with exactly the same value.
- An honest pair should have a share near 0. A copied report has a share of 1 or nearly. If copying happens there is a second hump at 1 with little in between.
- "Copied" = 90% or more the same, and the flow (parameter 50050) among the lines that are the same. Flow is read by a meter every day; two months do not agree to three digits in average and maximum by themselves together with everything else.
**Placebo.** The same share between months of two different permits with the same kind of lines: gives the chance rate.
**Innocent reasons to look at first, in raw rows:** the same period entered twice under two dates; one sample a quarter reported for each month; a corrected report where the state kept the wrong month; a lab typing slip. A copied report shows that a number is wrong for at least one month. It does not show intent, and no plant is called dishonest.
**Counts.** Copied pairs, permits, share of all permits with 8+ lines, by state, by size; how many copied reports hide a month over its limit cannot be known and is not claimed.
**If it holds:** raw rows of 20 random cases read one by one, a blind second count, then public without names of private firms; the list goes to EPA and the states.

**Practice, fiscal 2025 (7:27 AM).** 15,384 permits with enough lines, 594,004 pairs of months. 92% of pairs share no value at all, 99.96% share under half. Then a second hump: 14 pairs at 90 to 99%, 54 at exactly 100%, against 24, 24, 38 and 23 in the four tenths below. By the full rule (flow the same too): 38 copied pairs at 37 permits, 17 of them in Texas, none in Connecticut. 36 of the 38 are neighboring months, though neighbors are only about a sixth of all pairs. Raw rows of all 38 looked at: for example every one of 23 lines the same in July and August down to "21.1617" pounds a day. Typical: August sent in on time in September, the same numbers sent in again in October as September. 32 more pairs are 90% or more the same without a three-digit flow among the same lines.

**Claims for the exam year, fiscal 2026 (written before the file was fetched).**
- C1. 30 or more pairs are the same in every kept line, and that is more than in any tenth between 50% and 90%.
- C2. By the full rule, 20 to 70 permits have a copied month.
- C3. 80% or more of the copied pairs by the full rule are neighboring months.
Then, as description only: fiscal 2017 to 2024 read the same way, to count how many copied months have stayed in the federal record.

## Part B (7:28 AM, before it was run): two permits, one set of numbers
Lines with four or more significant digits, same month (B1) or any two months (B2): permits that share the same value for the same kind of line. For permit pairs with 6 or more such lines in common, from 3 or more parameters: the share of all their common kinds of lines with the same value. Wholly innocent and expected: one plant with two permits (a second permit for reused water, a joint outfall). So names, addresses and flow are compared before anything is counted. This is also the placebo for part A: pairs of unrelated plants should have none.

**Part B, practice result (7:28 AM): clean, and part A's placebo holds.** 921,156 numbers with four or more digits from 24,348 permits: only 8 permit pairs share 6 or more, all in the same month, none across different months. The strongest is a cargo company's and the airport's own permit at one airport (same streams), then an old and a new plant of one Texas town. So unrelated plants never share a report by chance; a full match inside one permit across two months isn't chance either.

**Exam, fiscal 2026 (opened once, 7:44 AM).** 15,217 permits, 590,799 pairs of months.
- C1 PASS, narrowly dependent on where the edge of a tenth lies: 41 pairs are the same in every line; the tenths above half hold 33, 23, 28 and 22 (as counted in practice, a pair at exactly one half belongs to the tenth below). If pairs at exactly one half are put in the tenth above, that one holds 55 and the second half of C1 fails.
- C2 PASS: 30 permits by the full rule (said 20 to 70).
- C3 PASS: all 30 are neighboring months (said 80%; chance about 18%).
90% or more the same, flow or not: 59 pairs at 55 permits (2025: 70 at 68). Two permits show up in both years. One Connecticut permit in 2026.

**Nine years, description only (8:34 AM).** Fiscal 2018 to 2026: 493 copied pairs (90% or more of the kept lines the same) at 444 permits, 42 to 68 permits a year of about 15,000; 373 pairs are the same in every kept line; 277 include the flow. 426 of 493 are neighboring months (86%; 18% of all pairs are). 28 permits have copies in two or more years. Checked on ALL number lines, also the short ones: middle pair 100% the same, every line the same in 51% of pairs, 90% or more in 79%. Largest: a public utility's permit in Florida (FL0620564), February and March 2026, all 313 numbers the same, both received April 30, 2026; the neighboring months share 0 to 23 of 196 to 313. A repeat over the turn of the fiscal year (September and October) is not looked for, so the count is low. 238 of the 444 permits are publicly owned plants, 188 aren't, 18 have no type in EPA's service. Ten are in Connecticut; one is a public sewage plant (Bridgeport East Side, July and August 2019).
**Limits.** The record is wrong for at least one of the two months. It does not say where the copy arose: at the plant, the laboratory, the state's system or the transfer to EPA. Quarterly samples reported for each month can explain some pairs without flow.

## Part C (8:38 AM, before it was counted): reports that came in before their month was over
Seen in part A's raw rows: a plant's August report, the same as July's, received on August 15; a few more like it. A finished month can't be reported on the 15th.
- Early = one permit and month with 5 or more measured numbers, all received (VALUE_RECEIVED_DATE) two or more days before the last day of the month. "Strong" = a monthly average (statistic MK, 30-day average and the like) of flow is among them.
- Counts by year: early reports, permits. How many are the same as the month before (share of equal lines 0.9 or more), next to the same share among reports that came on time.
- Innocent: a plant that closed or stopped discharging during the month; a permit that asks for one grab sample; a state that writes its own receipt date or a wrong year in the date (then many reports of one state show it: look at states one by one, and at how many days early).
- Practice fiscal 2025, exam fiscal 2026. Claim before the exam is written here after practice.

**Part C, practice fiscal 2025 (8:40 AM).** 1,723 monthly reports with 5 or more measured numbers, from 760 of about 32,400 permits, were received two or more days before their month ended; 1,131 of them (483 permits) hold a monthly average of the flow. 512 came 4 to 7 days early, 554 came 8 to 14, 266 came 15 to 21, 66 came 22 to 31. 12 are more than a month early (likely a wrong year). All states, Illinois, Kentucky, Ohio and Georgia most. Only 34 of 1,318 repeat the month before, so most are not copies: either figures of part of a month sent in as the whole, or a report filed under the wrong month.
**Claims for fiscal 2026.** C4: 1,000 or more early reports from 500 or more permits. C5: 600 or more of them with a monthly average flow. C6: at least a quarter of the early ones came 8 or more days before the month was over.

**Part C, exam fiscal 2026 (8:41 AM).** C4 PASS: 1,653 early reports, 690 permits. C5 PASS: 1,045 with a monthly average flow, 430 permits. C6 PASS: 54% came 8 or more days early. Kentucky's reporting manual tells plants not to report even "no discharge" before the period has ended.
Next, description: only public sewage plants (they run all month, so "stopped discharging" can't explain an early report), and the older years.

Clock times in this file were set to the commit record on December 28 (some had been estimates, up to 19 minutes late). The order of the steps did not change.

## Part C, stricter cut (written after the claims C4 to C6 were opened, before the strict 2026 count)

C4 to C6 passed, but a look at raw rows of 2025 shows that most early reports have a harmless explanation: a plant that measures once a month can file on the day it measured. So the count that may be published is narrower.

Strict report: a public sewage plant (POTW in EPA's permit list); a report of 5 or more numbers with a monthly average flow; every number received 7 to 31 days before the month's last day; and the record itself says the flow was measured daily or non-stop (frequency 01/01, 99/99, 05/07, 07/07 or starting with 24, 99 or CN).

Practice, fiscal 2025: 36 reports at 17 plants, out of 197 early public-plant reports with a monthly average flow. (First written here as 26 at 16: that count took one flow line per report at random. The frequency is now read on the monthly average line itself. Changed before 2026 was opened; C7 and C8 stay as they were, except that C8 now speaks of 17 plants.) 4 of the 36 repeat the month before. One village's plant did it in all 12 months, 12 to 19 days before each month was over, with new numbers each time.

- C7: fiscal 2026 has at least 15 strict reports at 10 or more plants.
- C8: at least 4 of the 17 plants of 2025 are there again in 2026.
- Not claimed: that any number is made up. The receipt date is the one in EPA's file; a state system can write it wrong.

**Strict cut, fiscal 2026 (8:53 AM, opened once).** C7 PASS: 32 strict reports at 14 public plants. C8 PASS, exactly at its limit: 4 of the 17 plants of 2025 are there again. None of the 32 repeats the month before.
One village plant (permit ILG580142) has all 24 months of the two years in the list, 9 to 22 days before each month's end, a non-stop flow meter named each time, different numbers each month. Two readings, and the file can't tell them apart: the average covers part of a month, or each report sits one month off (the September report filed in mid-October under October). In both cases the month in the record isn't the month that was measured.

**Corrections (8:57 AM, before anything was public).** (1) Prior work: in 2010 and 2014 environmental groups found copied reports at a Kentucky coal company (settled 2015). "Nobody is known to check" at the top of this file is too strong; new is the national count. (2) The second counter's rule (three digits instead of four) finds 79 matching reports from 20 pairs of permits in fiscal 2025, not 8 pairs. Nearly all have one owner or one place. Two pairs are of different towns or districts. So the control in part B holds for chance, but the sentence "only 8" depends on the four digits.

**Second count G212 (blind, back between 9:34 and 9:37 AM): HOLDS for part A.** Same numbers for 2025 (70 pairs, 68 permits) and 2026 (59, 55). One false match (a spray-field permit, one number repeated for 24 fields). New rule, made after the test and applied to all nine years: at least 5 different matching numbers. It takes out 30 pairs. Final: 463 pairs, 415 permits, 238 with every number the same, 403 neighboring months, 32 where the flow differs, 75 without flow, 47 where the later report came in on or before its month's last day. The totals further up are from before this rule.
**Part C is not published.** The second counter got 67 strict reports at 32 plants in 2025 and 50 at 21 in 2026, because this count kept only monthly filers and the rule as sent didn't say so; with that filter it got 36 at 17 and 32 at 14 as well. In 98 of its 117 the average flow equals the highest day, so the code for "non-stop" can't be trusted there, and in 6 of the 68 the numbers were entered after the month. That question is now its own study (F409).
Also corrected: Kentucky's manual does define a monthly average as the average of all samples of the calendar month.

**Told (9:38 AM).** EPA (office for electronic discharge reports) and Connecticut's environment office, with the public page. Answers go here and into INVESTIGATIONS.
