# F607. No heat in New York: what really brings the complaints down, a violation or a new boiler?
Plan written 05:22 PM, December 30, 2026, before any complaint was counted before and after a violation or a boiler. Seen before: the columns and yearly totals; from two earlier studies of ours, how many complaints end in a violation and how that depends on the weather.

**What is said.** The City Comptroller's report "Turn Up the Heat" (2023, update 2025) says heat violations go with a 62% drop in a building's heat complaints in the next heat season, lawsuits with 63%. It calls this a correlation. As far as we could read it, it doesn't compare with buildings that had as many complaints and got no violation. After a very bad winter the next one is often better anyway.

**Data.** NYC Open Data: complaints to the housing department (ygpa-z7cr, heat and hot water, without "heat on in summer"), violations (wvxf-dwi5, order numbers for missing heat or hot water: those whose text names sections 27-2028, 27-2029 or 27-2031), boiler permits (rbx6-tga4, "Boiler Equipment"), all by building.
**A season** is October 1 to May 31. Seasons 2017-18 to 2025-26. A complaint is one complaint number.

## Part 1: violations
A building with at least 5 complaints in season S. "With": at least one heat or hot water violation inspected in S. "Without": none in S.
1. Raw change of the sum of complaints from S to S+1, and the middle building's change, for both groups.
2. Like with like: "with" and "without" buildings that had the same number of complaints in S (up to 20 one by one, then in steps) and in the season before (0, 1, 2-4, 5-9, 10-19, 20 and more), same season, same borough. Ratio = complaints in S+1 of those with a violation / of those without, weighted to the buildings with one. Ranges: buildings drawn again 500 times.
3. A harder comparison: only buildings whose complaints in S were visited; a violation against "the inspector could not get in" and nothing else.

## Part 2: new boilers
Permits with reason "Initial Permit" whose text says replace, replacement, new or install together with boiler, and not register, temporary, inspection only, or new building. First such permit of a building, issued October 2019 to November 2024, in buildings with at least 5 complaints in the 24 months before.
Compared with up to 5 buildings of the same borough without any boiler permit that had about the same number of complaints in months 24 to 13 before and in months 12 to 1 before (same calendar months; same steps as above).
Ratio = complaints in months 13 to 24 after the permit, new boiler / the others. Also months 1 to 12 and 25 to 36.

**Guesses** (chance from our own record of first guesses)
- A. The sum of complaints of buildings WITHOUT a violation falls at least half as much, in percent, as that of buildings with one. (67%)
- B. Like with like, buildings with a violation have at least 0.9 times the complaints of those without in the next season: hardly any visible effect. (57%)
- C. New boiler, months 13 to 24: at most 0.85 times the others. (57%)
- D. At least half of the buildings with a new boiler still have a heat complaint in months 13 to 24. (57%)
**Practice and exam.** The code is tried on seasons S up to 2020-21 and permits up to September 2021; everything later is counted once.
**Trying to break it.** Days with a complaint instead of complaints; without repeated complaints flagged by the city; thresholds 3 and 10; only buildings with complaints from at least 2 apartments; false violation dates (the season before the first one); a second count from the rules alone.
**What it can't show.** Whether an apartment was warm. A violation goes to the worse cases, so "with" buildings may have been worse than their number of complaints says: that hides an effect. A permit is not a finished job. Tenants may stop calling because nothing happens. No building or owner is named in public.

## Practice (seasons 2017-18 to 2020-21, permits to September 2021), 05:25 PM, December 30, 2026, before the exam
With a violation the sum fell 32%, the middle building's complaints 62% (the Comptroller's figure); without one 15% and 50%. Like with like 0.86 (0.79 to 0.94). New boiler, year 2: 0.76 (0.58 to 0.96), 279 buildings, 79% still complaining. Code locked at this point. By the practice B will probably fail; it stays as written.

## Exam (seasons 2021-22 to 2024-25, permits October 2021 to November 2024), 05:26 PM, December 30, 2026
Violations: with one the sum fell 17.9%, the middle building 50.0%; without 2.6% and 41.7%. Like with like 0.926 (0.869 to 0.994). Boilers, matching as planned: year 2 0.61 (0.44 to 0.82), 82% still complaining.
**A failed** (2.6% is not half of 17.9%; but the two groups differ in size, so this was a poor test). **B held.** **C held as written, but the planned matching was unfair**: the others had 37.6 complaints in the two years before, the boiler buildings 32.6. With the nearest five buildings year 2 is 0.83 (0.66 to 1.02) in the exam years and 0.80 (0.68 to 0.95) for all 711 permits since 2018; year 3 0.70 (0.61 to 0.81). These are the numbers to use. **D held.**
**Seen while breaking it, not planned:** 1 violation 0.98, 2 to 4 0.98, 5 or more 0.79 (0.71 to 0.87). Guess for the older winters, written before looking there: 5 or more at most 0.9, and lower than 1 violation. (67%)

**Number of violations, older winters (2017-18 to 2020-21):** 5 or more 0.63 (0.52 to 0.75), 1 violation 0.89: the guess held. **But closer matching takes it away** (`checks/dose2.py`, the five nearest buildings by complaints in both winters and by apartments that called): 5 or more 0.73 in the older and 1.01 in the newer winters, where the buildings compared had 39 complaints and not 50, because there are no equals without a violation. So nothing is claimed about many violations. The same matching gives 0.98 to 1.08 for one to four violations: the visible effect of violations is somewhere between nothing and 7%.

## Blind second count (G317) and a new question, 05:31 PM, December 30, 2026
G317 agrees: with -62.3% / -50.0% (middle), without -50.0% / -41.7%; like with like 0.860 and 0.926; with similar numbers of apartments 0.924 and 0.973; boilers year 2 0.79 (0.68 to 0.92), year 3 0.67 (0.58 to 0.78). Correction: the permit file begins August 31, 2019, so "permits since 2018" above means since then.
**New question.** Read in the original: the 2025 update gives a 62% average decrease after a violation for the heat seasons 2022 to 2024 (40% for 2017 to 2021) and 63% after a lawsuit "in the two most recent heat seasons examined"; its data were "accessed in October 2024". Rebuilding its way of counting with full winters gives 24% for 2022-23, not 62%. **Suspicion:** the winter after 2023-24 hadn't begun in October 2024 and was counted as almost no complaints.
**Test, fixed before it is run.** Cut the complaints at October 1 to 31, 2024. Violations (approved date, 27-2028 and 27-2029) and lawsuits (59kj-x8nc, "Heat and Hot Water", open date) in the winters 2022-23 and 2023-24. If the suspicion is right, the cut data give about 62% and about 63%, and 2022-23 alone far less. Guess: both within 5 points. (57%) Likewise 2017-18 to 2021-22 with the data ending in summer 2022 should give about 47% and 45%, the numbers of the first report.

**Result of the October test.** Two winters 2022-23 and 2023-24, all buildings together: 71% and 69%, so the guess **failed** as written (the plain mean of the two winters gives 66% and 64%). Seen afterwards: three winters, 2021-22 to 2023-24, together with data to October 15, 2024 give 61% and 62% (report: 62% and 63%), and the four winters 2017-18 to 2020-21 give 38% and 39% (report: 40% and 39%). This fits the report's own labels "2017-2021" and "2022-2024", but it was picked out of about eight ways of counting, so it needs a fresh test.
**Fresh test, fixed 05:32 PM, December 30, 2026 before the repair tables were downloaded.** The report also gives city repairs (Emergency Repair Program): 31% for 2017-2021 and 58% for 2022-2024. Rule: the repair orders of both charge tables (handyman, open market; work types 7AFA, ELEC, HEAT, PLUMB, STOPAG, UTIL; date of creation), each building once a winter, winters as above, all together, data to October 15, 2024. Guess: both numbers within 5 points of the report. (57%) If so, also show the same three winters with full data.
**Wording whatever comes out:** we can rebuild the number this way; we don't know how the office counted. It is asked before anything is posted about it.

**Result of the fresh test, 05:33 PM, December 30, 2026: held.** Repairs 30.1% and 56.1% (report 31% and 58%). With the same rule violations 38.1% and 60.5% (40 and 62), lawsuits 39.5% and 62.1% (39 and 63). With the whole winter 2024-25 the three later numbers are 25.5%, 29.6% and 29.7%. In the cut data the last step alone "falls" 98%, because the winter had just begun. Not tested: the Heat Sensor number (63% to 46%). Blind count G318 started.

**Blind count G318, 05:35 PM, December 30, 2026:** agrees on all numbers (61.3 / 62.8 / 56.7 with data to October 1, 2024; 25.5 / 29.6 / 29.7 with all). It adds: the city's complaint table has no gap in the winter 2024-25; matched buildings without a violation fell 8.5% to 10.7% in the same winters.
