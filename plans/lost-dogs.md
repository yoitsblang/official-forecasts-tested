# F357: your dog is lost and somebody brought it to the shelter. How many days do you have? (plan of December 27, 2026)

**Use:** a shelter must keep a stray for its owner for some days (the hold), then it may give it to somebody else. Owners do not know the number, and shelters write "please come soon". What is the chance that the dog is already with somebody else, or dead, if you come on day 2, 4, 6?

**Idea:** Gemini's candidate C39 (`gemini/g177/plan_C39_stray_hold.md`): Austin only, 2018 to 2024, 84% of reunions within 72 hours, a step on day four. New here: many cities with one ruler, the owner's question instead of the shelter's, and the hold read off the data before looking it up. A first search (December 27) found no count of several cities by day.

**Data (open, no names):** Austin (`9t4d-g238` with `wter-evkm`; newer `gsvs-ypi7`), Dallas (one file per fiscal year), Sonoma County (`924a-vesw`), Norfolk (`vfm4-5wv6`), Montgomery County (`e2zi-m2b7`), Riverside County (`9k7b-e6f8`), and others that turn up with arrival day, exit day, kind of arrival and kind of exit.

**Years:** practice = arrived before January 1, 2025. Exam = arrived January 1, 2025 to November 30, 2026, not downloaded until `## Claims for the exam` stands below and is committed. A place without enough later rows has no exam.

**Rules fixed now**
- Dogs that came in as strays, arrival and exit known, 0 to 365 days apart. Day = calendar days between arrival and exit (0 = same day). Time of day is not used, because most places give none.
- Exits: *owner* (returned, reclaimed), *other* (adopted, transferred, rescue, foster, put down, sent elsewhere), *died or lost* counted with *other*. Still in the shelter counts as there.
- For each place and day k: gone(k) = share of all stray dogs that left to *other* by the end of day k; among dogs still there at the start of day k the chance to be claimed later.
- **Hold day** = the day from 1 to 14 on which the daily chance of an *other* exit makes its largest rise over the day before, among dogs still there. Read off the data first, written down, then compared with the law or the shelter's own page.
- Not to be claimed: that waiting causes the loss. Dogs with a tag or a chip are fetched sooner and are not the same dogs.
- Ranges: arrival months resampled.

## Added on December 27, 2026, about 7:00 AM: read off the data first, then the laws

Largest rise of the daily *other* exit, practice years, written down before any law was looked up: Austin day 4, Dallas day 4 (dogs with a chip day 6), Montgomery County day 6 (small), Norfolk day 11 (second rise on day 6), Riverside day 4, Sonoma no clear day. Added afterwards with the same code: Long Beach day 6, Louisville day 5, San Jose no clear day.

Rules found after that: Austin 72 hours (city pages). Dallas 3 days without identification, 5 with (10 before June 27, 2018), none for puppies (city page; Kremer and others 2021, PMC8185155). Virginia not less than 5 days counted from the day after arrival, 5 more with identification (Code 3.2-6546). California 6 business days, or 4 if the shelter opens one evening or weekend day, not counting the day of arrival (FAC 31108). Louisville 5 days (news). Montgomery County 5 days, cut to 3 by Bill 27-24, passed March 18, 2025, signed March 31, 2025.

**Dallas dog by dog:** the file has the day each hold ends. Dogs held to day 3, 4, 5, 6, 10, 11 have their largest rise on exactly that day (+0.16 to +0.35).

**Known before us:** Dallas alone, 91% of reunions within 5 days (Kremer and others 2021); three shelters in Melbourne, most within 4 days. Not found: the chance that the dog is already gone, day by day, in several cities; any count of what a shorter hold does to reunions of dogs.

## Second question, rules fixed before its first count: does a shorter hold cost dogs their way home?

**Practice, Dallas:** on June 27, 2018 the hold for dogs with identification fell from 10 to 5 days; dogs without kept 3. Treated = strays with a chip found by the scan; comparison = strays scanned without a chip. Before = arrived July 1, 2017 to June 26, 2018, after = July 1, 2018 to June 30, 2019. First check that the file's own hold day moved at that date; if it moved at another date, use that date and say so.
Measured for dogs that were still there on day 1 (returns in the field left out): share home, share home on day 6 or later, share dead, live exits to others, mean days in the shelter (cut at 60). Difference of differences, months resampled. Placebo: the same count one year earlier and one year later.

**Exam, Montgomery County:** hold 5 to 3 days in spring 2025, all strays without a known owner. Not opened. Comparison = the other places over the same months.

**What would count as an answer:** the upper end of the loss, not only "no difference found".

## Practice results of the second question (Dallas, December 27, 2026)

The file's own hold day for dogs with a chip goes from day 11 to day 6 in July 2018, and stays on day 4 for dogs without.
Dogs with a chip that were still there on day 1 (2,312 before, 3,127 after): home 40.0% before, 46.5% after; without a chip 10.4 and 11.3. Difference +5.5 points (2.6 to 8.8). Home on day 6 or later 5.8% before, 3.9% after (difference -1.5, -2.7 to -0.3). Days in the shelter 2.6 fewer (2.2 to 3.0). Dead +1.0 (-1.6 to +3.2).
The gain is not called a gain: the placebo a year later moves -4.8 (-8.3 to -0.9), so the comparison itself swings by about 5 points a year. Six months before and after: +3.1 (-0.4 to +6.3); three months: +0.3 (-6.5 to +6.2). What stands: no loss of home-comings larger than about 2 points in the year count, and the late reunions that a longer hold protects are 2 to 6 in 100.

**Owner's question** (new measure `net`): the chance that the dog is already with somebody else, or dead, if the owner first comes on day k. Dogs fetched earlier leave the count on that day. Years 2023 and 2024, on day 3 / 5 / 7 / 10: Dallas 16 / 35 / 49 / 60%, Long Beach 12 / 20 / 30 / 44, Austin 10 / 19 / 30 / 40, Riverside 7 / 12 / 27 / 44, Louisville 5 / 7 / 21 / 35, San Jose 5 / 8 / 14 / 23, Norfolk 8 / 9 / 13 / 21, Montgomery 1 / 2 / 8 / 25, Sonoma 1 / 3 / 4 / 8.

## Claims for the exam

Written December 27, 2026, before any row that arrived on or after January 1, 2025 was downloaded. Exam: `python -m augur.lostdog get exam`, then `exam`, once. Places: Austin (arrivals to March 31, 2025, because the table ends in May), Dallas (table `uyte-zi7f`), Long Beach, Louisville, Montgomery, Norfolk, San Jose, Sonoma. Riverside has no later rows. The chance is how sure I am.

1. Dallas, dogs without a chip: largest rise on day 4 (93%).
2. Dallas, dogs with a chip: largest rise on day 6 (88%).
3. Dallas dog by dog: for every hold day in the file (above 0) with 500 dogs or more, the largest rise is on that very day (85%).
4. Long Beach day 6 and Louisville day 5, both (70%).
5. Already gone on day 5: within 8 points of 2023 and 2024 in at least 5 of the 6 places Dallas, Long Beach, Louisville, Norfolk, San Jose, Sonoma (72%).
6. Already gone on day 7: 38% or more in Dallas and 12% or less in Sonoma (80%).
7. By the end of day 3 at least 70% of all reunions are done in every one of the eight places (70%), 8. by the end of day 5 at least 80% (80%).
9. Montgomery County, arrivals July 2025 to June 2026 (hold of 3 days in force since June 30, 2025): largest rise on day 4, against day 6 in the twelve months before (60%).
10. Same place: already gone on day 6 rises, range above zero (75%).
11. Same place, dogs still there on day 1: the share that gets home on day 4 or later falls by less than 3 points (80%).
12. Same place: the change of the share that gets home, measured against the mean change of Long Beach, Louisville, San Jose and Sonoma, has a range that includes zero (80%), and 13. its middle is above -4 points (75%).

Not claimed: that the shorter hold brings more dogs home, or that coming late causes the loss of a given dog.

## Exam (opened once, December 27, 2026, about 7:04 AM): 9 of 13

| claim | came | |
|---|---|---|
| 1 Dallas no chip, day 4 | day 4 (16,521 dogs) | held |
| 2 Dallas chip, day 6 | day 6 (3,745) | held |
| 3 Dallas dog by dog | hold days 2, 4 and 6: each on its very day | held |
| 4 Long Beach 6, Louisville 5 | 6 and 5 | held |
| 5 gone on day 5 within 8 points in 5 of 6 | Dallas +8.3, others at most 5.4 | held, 5 of 6 |
| 6 gone on day 7: Dallas 38% or more, Sonoma 12% or less | 55.7 and 9.4% | held |
| 7 day 3: 70% of reunions everywhere | Long Beach 65% | **failed** |
| 8 day 5: 80% everywhere | Long Beach 78% | **failed** |
| 9 Montgomery: day 4 after the cut | day 7; exits now rise from day 5 on, a day earlier than before | **failed** |
| 10 Montgomery: gone on day 6 rises | 2.9 to 8.0% (+1.8 to +8.4) | held |
| 11 late reunions fall less than 3 points | 4.6 to 3.4% (-1.1; -3.0 to +0.9) | held |
| 12 range of the change of home-comings includes zero | -4.6 (-8.7 to +0.2) against four places | held, barely |
| 13 its middle above -4 | -4.6 | **failed** |

**Montgomery stays open.** The law went from 5 to 3 days on June 30, 2025, but the shelter let dogs go only about one day sooner and they stayed as long as before (13.1 and 12.9 days). Home-comings fell 35.1 to 32.2% on their own (-6.6 to +1.5); the part a hold can protect (day 4 and later) fell 1.1 points. So nothing there proves a loss, and nothing rules out a small one.

**Attacks** (`augur/lostdog_break.py`, `break.json`): dogs without an exit counted as still there, foster not an exit, only live exits, first stay only, day 0 left out, 2025 and 2026 apart. The cliff days stay in Dallas, Austin, Louisville and Long Beach (2026 in Long Beach day 7, in Louisville day 6: a day later). Louisville: more than half of "gone" by day 7 is foster care, where an owner may still have a claim (day 7: 8% without it, 18% with it). Dallas: 28% of the strays have no hold (the city's rule names puppies; the file has no ages). Dogs with a hold: gone on day 5 32% (chip 16, none 35), on day 7 46% (chip 41, none 47). Of dogs still there on the day the hold ends, 25% leave to somebody else that very day.

## Blind count G183 (December 27, 2026): HOLDS

Own plan and program, locked before our numbers were opened. The jump is on the same day in all eight places; Dallas dog by dog 1.5% the day before and 25.5% on the day the hold ends. Shares within about a point, except San Jose (theirs first counted puppies listed apart; without them the same) and Austin (theirs runs to April 20: 8 / 18 / 30 / 42).
- **Foster care as still there** (ours, checked): Dallas 15 / 30 / 39 / 45%, Louisville 2 / 2 / 6 / 16. Of 5,599 Dallas dogs in foster care 65 later went home, 3,645 exits were adoptions. The attack above dropped these dogs instead of counting them as there.
- **Dallas 2018:** July to December of 2017 against 2018, before more chips were found: +0.2 points (-3.8 to +4.4) against dogs without a chip. Late reunions -1.6 (-2.5 to -0.7). Its note that our 40.0% counts lost-and-found reports is wrong (these rows were left out); ours leaves out day 0.
- **Montgomery:** home-comings fell before the law (69 to 61 to 52% by half-years from 2024), while the shelter went from 59 to 112 dogs. The law followed the crowding.
- Its words "healthy adults" for the dogs without a hold are not in the file, which has no ages.
