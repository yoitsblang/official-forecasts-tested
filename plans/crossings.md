# Rail crossings: the government's danger formula against ours
Registered 2026-12-23 19:39 UTC, before any result. Seen so far: the formula's report (DOT/FRA/ORD-20/40), counts of crashes a year, one state's record dates. Not fresh in one respect: F189 (2026-12-21) had already shown on July 2021 to June 2026 that trees plus crash history beat plain counting, with today's crossing records. What is new here: the official formula itself as opponent, the crossing records as they stood on each day, the one-in-a-hundred list, deaths, and five years ahead.

**Why it matters.** States pick crossings for federal repair money with lists built on this formula. A crossing that is missed gets no gate.

**Data.** Every version of every crossing record since 1970 (4.9 million, US DOT open data) and every reported crash (Form 57, to 2026-09-30). On January 1 of year Y both sides see only the record in force that day and the crashes before it.

**Opponent.** The FRA model of 2020 as printed: table 4-1, zero-inflated count model, then the crossing's own last five years by empirical Bayes. Rebuilt by me; checks against the report: average 0.083 crashes in five years for the 2014 to 2018 sample, and 1.6 to 2.0 expected at crossings with three crashes. Second opponent: crashes in the last five years, plain count. Where the formula cannot be applied (no traffic count), middle values fill in; the main result uses only crossings where it can.

**Ours.** Starts from the official number of each crossing and learns, only from years before Y, where that number errs (small trees, Poisson). Extra facts: older crashes, neighbours within 1 and 5 km, the railroad's and county's record against the formula, changes of warning device, age of the records, angle, nearby roads, school buses.

**Split.** Explore: test years 2012 to 2018. Closed, one look: 2020 to 2025 (2019 left as a gap, shown but not counted), and January to September 2026 separately. Five years ahead: explore 2014 to 2018 from January 1, 2014; closed 2021 to 2025 from January 1, 2021.

**Measures.** (1) Share of the next year's crashes at the 1% of crossings ranked highest; also 5%, 10% and the top 1,000. (2) Deaths, same lists. (3) Information per crash against "every crossing the same". Ranges: counties redrawn 1,000 times.

**Claims are frozen after the explore half and before the closed half, below.**

## Changes before any result (19:41 UTC)
- My first rebuild expected 0.025 crashes where the report says 0.083. Cause: the report's "exposure" counts five years of 300 traffic days (equation 1), so cars a day x trains a day x 1,500. Repaired; the rural/urban flag was read from the wrong column, repaired.
- **A possible flaw in the official formula, found by reading it.** To weigh a crossing's own crashes against its traits, Hauer's rule (which the report cites) uses the variance of the true danger between crossings. The report puts in the variance of the crash count, which also holds pure chance (equations 7 and 8). The weight on a crossing's own five years is then never below one half, even for one crash. Third contestant: **the official formula with only that weight corrected** ("fix"). Expectation written before looking: the correction catches more of the next year's crashes at the top 1% and gains information.
- Ours now starts from the corrected number.

## Practice half (2012 to 2018), seen 19:53 UTC
The suspected flaw is there. Crossings with one crash in five years: printed formula 0.124 a year, happened 0.053. With none: 0.0070 against 0.0120. With the weight corrected 0.062 and 0.0126. Share of next year's crashes at the top 1%: printed 10.1%, plain count 10.1%, corrected 11.0%, ours 13.0% (11,611 crashes). Five settings of ours tried on three practice years, no clear winner, first one kept.

## The government's live tool (read by hand in the browser, 14:54 to 19:56 UTC, https://safetydata.fra.dot.gov/gxaps-app/)
GXAPS says it uses this 2020 formula; its notice of 2024-08-30 says "a calculation error within the APS2020 formula" was corrected. 45 Maryland numbers (`gxaps_maryland.txt`): all 45 crash counts equal mine, order equal (correlation 0.999). Leaving the "chance counted in" term free, the live numbers give 0.997 (1 = the mistake, 0 = Hauer's rule). The part from traits is about a third of the printed formula's (factor 0.3254); reason unknown. Fixed there and then tried on 55 Ohio numbers (`gxaps_ohio.txt`): typical error 0.6%, worst 1.5%; with the correct weight the typical error would be 70%. So the mistake is in the tool today, with or without the 2024 correction. "live" joins the contest.

## Claims for the closed years 2020 to 2025, frozen 20:00 UTC, one look
1. **The mistake shows.** At crossings with exactly one crash in five years the live tool expects at least 1.6 times what happens, and at crossings with none at most 0.5 times. With only the weight corrected both lie between 0.8 and 1.3.
2. **The correction helps.** The corrected formula catches more of the next year's crashes at the top 1% and top 5% than the live tool (counties redrawn, range above zero, for top 5%; top 1% more in total).
3. **Ours helps more.** At least 20% more crashes caught at the top 1% than the live tool, range above zero, and more in each of the six years.
4. Ours beats the corrected formula at the top 1%, 5% and 10%, ranges above zero.
5. Deaths: ours finds more than the live tool at the top 10%, range above zero.
6. Five years ahead from January 1, 2021: ours catches more than the live tool at the top 1% and 5%.
Claim 1 is the finding. If it fails there is none.

## Results on 2020 to 2025 (one look, 20:06 UTC; 10,162 crashes at crossings the formula can be used on)
1. **Passed.** Expected against happened: no crash in five years 0.19 (0.18 to 0.20), exactly one 1.84 (1.71 to 1.99). With only the weight corrected 0.97 and 1.05.
2. **Not passed as written.** Corrected against live tool: top 1% 1,371 against 1,309, top 5% 3,167 against 3,067 but the range touches zero (-0.9 to +7.4%). Only the top 10% is clear (+2.2%, 1.0 to 3.5).
3. **Not passed as written.** Ours finds 16% more at the top 1% (1,522 against 1,309; 9 to 23%), more in all six years, but the claim said at least 20%.
4. Passed: ours over corrected +11% (4 to 18), +16% (12 to 20), +14% (11 to 17).
5. Passed: deaths at the top 10%, 909 against 807 of 1,474 (+13%, 7 to 19).
6. Passed: five years ahead from January 1, 2021, +16% (7 to 26) at the top 1%, +21% (15 to 26) at the top 5%.
January to September 2026, shown separately: top 1% 203 against 179 of 1,272 (+13%, 2 to 25); deaths at the top 10% equal (118 each).

## The second slip (20:13 UTC, after the results)
The unexplained factor on the live tool's traits part, 0.3254, is 365 to the power -0.19023 = 0.3255, the exponent of traffic exposure in the formula: the tool behaves as if exposure were divided by the 365 days of a year. Written down before opening Delaware: both slips together reproduce it. Delaware, 58 numbers, 44 of them at crossings without a crash: typical error 1.7%, worst 4.0%; leave the 365 out and it is 176%, leave the weight out 88%. The page's own totals show it: Delaware, Ohio, Texas and California together, expected 269.8 a year, seen 426.2 a year (2021 to 2025); the formula of the 1980s, behind a switch on the same page, expects 376.5.

## Independent rebuild (15:06 to 20:13 UTC; the helper was not told the answer but had seen a commit title that mentions a mistake)
Agrees: live copy 0.19, 1.83, 1.56, 1.08 for 0, 1, 2, 3 or more crashes; corrected 0.97, 1.05, 0.97, 0.71. The extra term in the live weight is 0.99 (0.987 to 0.994; 0 correct, 1 chance counted in). Not a result of repairs after a crash (same with unchanged devices), nor of reading regression to the mean backwards (same with time reversed). **Corrections it brought:** (a) what is called "printed" above is equation 8 with a misplaced bracket repaired; read literally the equation gives a third weight (0.30, 2.68, 2.22, 1.50) that does not fit the report's own table, the repaired one does. (b) The corrected formula is too low at three or more crashes (0.71). (c) The harm is mainly in the numbers, much less in the order.

## Sealed for 2027 (20:15 UTC)
`ledger/world2027/crossings_2027.json`, sha256 in seals.txt. 1,000 quiet crossings: ours 120 crashes, copy of the tool 11. 1,000 one-crash crossings: ours 18, tool 103. Ours ran high on the quiet list in January to September 2026 (90 expected, 67 happened, tool 8.5).

Note: the "ours" column in `flaw_explore.json` is five times too large (a scale mistake, repaired in the code before the closed years; it does not touch any order or claim).
