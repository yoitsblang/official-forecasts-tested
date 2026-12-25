# F317: "Full containment expected August 15." Is it?

Written December 25, 2026, 9:18 AM, before any outcome was looked at. Seen so far: the list of columns and how often each is filled in.

## The promise
For every larger wildfire in the US the team in charge files a daily report (form ICS-209). It carries an expected containment date and, on many, the projected final cost. News, county offices and people waiting to go home pass the date on.

## Data
ICS-209-PLUS, wildfire part, 1999 to 2020 (St. Denis and others, Scientific Data 2023; figshare 19858927, checksum equal). One row per report. Reports of 2021 to 2025 stand at wildfire.gov/application/sit209 and may be used later as a second untouched test.

## Definitions
- **Report used:** a wildfire with an expected containment date on or after the day of the report, less than 100% contained at that report, not a "final" report. Fires that are only watched ("monitor", "confine", "point protection") are shown apart from full suppression, where the method is given.
- **Contained:** the first report of the same incident with 100% contained. The day of that report counts.
- **Kept:** contained on or before the expected day plus one day (reports are filed in the evening or the next morning).
- **Early:** contained at least two days before. **Late:** contained later than the day plus one. **Never seen:** the reports stop below 100%; if the last report is older than the expected day we don't know, and it counts as unknown, shown apart; if reports go on past the day, it counts as not kept.
- **First date:** the first date given for a fire. **Moved:** a report with a later expected date than the report before.
- One vote per fire in tables of first dates; tables of all reports give each fire weight one.
- **Cost:** projected final cost in a report against the cost to date in the last report of the fire, only where that last report is at 100% or final.

## Questions
1. How often is the first expected containment date kept, and how late are the others (middle, 8 in 10)?
2. Does the date get better as it comes closer, and what is a date worth that was already moved?
3. How often are dates set to the end of a season (October 31, November 1, December 31 and so on)? Those are not forecasts and are shown apart.
4. Is the projected final cost right? Share of fires that end up more than a quarter above the first projection, and total paid against total projected.
5. Can we say better from what stands in the report (days ahead, acres, growth since the last report, percent contained, state, month, people on the fire, times moved, fuel, growth potential)? Compared with the reported date itself, and with the share kept so far at the same distance.

Practice: fires that started 1999 to 2013 (the old form). Exam: 2014 to 2020 (the new form), opened once, learning only from fires that were over before. Claims are written below before that.

## What could fool us
- Teams stop reporting once a fire is quiet, often before 100%.
- The old and new forms differ; a level found in one need not hold in the other. That is why the exam is the new form.
- Large fires file many reports; small ones one or two. Hence one vote per fire.
- "Contained" is a line around the fire. It does not mean out, and it does not mean people may go home.

## Changes and practice notes, December 25, 2026, 09:20 AM (no outcome after 2013 has been looked at)
- **Source, corrected 09:21 AM:** from 2014 on the date stands in the column ANTICIPATED_COMPLETION_DATE. The official guides (2017 and 2023, block 43 "Anticipated Incident Containment or Completion Date") say: "For Wildfire incidents, this is the expected containment date." So it is the same promise. The column EXPECTED_CONTAINMENT_DATE is empty from 2014 on, in the raw forms too.
- **Cost:** in the cleaned file the "projected final cost" is a copy of the cost to date in all 22 years. The raw forms in the same publication (ics209plus-source.zip) have the real projection (EST_FINAL_COSTS until 2013, PROJECTED_FINAL_IM_COST after); it is joined from there.
- Practice stays 1999 to 2013, exam 2014 to 2020.
- **Practice, cleaned file, 9,946 fires with a first date ahead:** 70% contained by the day plus one (80% if the containment day entered in the 100% report counts instead of the day of that report). One day ahead 77%, 4 to 7 days 64%, 8 to 14 days 53%, 15 to 30 days 41%. Fires of 1,000 acres or more with a date a week or more ahead: half are kept, 39% are over at least two days early; 8 in 10 lie between 11 days early and 44 days late.
- The final 100% report often comes days after the line was closed. So the main table uses the day entered in that report when it lies between the report before and the report itself; the day of the report is shown next to it.
- The test for readers is the fire that makes the news: 1,000 acres or more, first date at least a week ahead.
- **Closest work found:** Donovan and Noordijk 2005 (planning form WFSA, season 2002, size and cost), arXiv 2512.09835 (predicts days to containment in California, does not test the official date). No test of the ICS-209 dates or cost projections found in two searches.

## Claims, written 09:24 AM, before any outcome of 2014 to 2020 was looked at
Two readings of "contained": the **entered day** (the date standing in the 100% report, if it lies between the report before and that report; a date left standing by mistake makes this too kind) and the **report day** (the day of the 100% report; paperwork makes this too strict). The truth lies between.
"News fire": 1,000 acres or more at the report, date at least 7 days ahead. First date per fire, one vote per fire. In brackets: practice 1999 to 2013.
1. **News fires:** kept by the entered day 48 to 66% (58), by the report day 40 to 60% (50); a week or more late 23 to 40% (31).
2. **Distance:** first dates one day ahead are kept at least 20 points more often than first dates 15 to 30 days ahead (86 against 51, entered day).
3. **A moved date is no better:** on news fires the first date after a move is kept within 10 points of the first date of all (55 against 58).
4. **Forecast:** on all reports of news fires our chance has a smaller squared error than the share kept so far at the same distance, gain 3 to 14%, 95% range by fire above zero (9.4%, 4 to 13).
5. **Cost, first projection of 1 million dollars or more:** middle of paid over projected 0.85 to 1.20 (1.00); within a quarter 33 to 55% (45); at least double 8 to 24% (15).
6. **Small projections burst, big ones don't:** summed over fires first projected under 5 million dollars the bill is at least 1.5 times the projection, also without the three largest overruns; for those projected at 5 million or more the sum is 0.6 to 1.2 times (2.4 and 0.8).
