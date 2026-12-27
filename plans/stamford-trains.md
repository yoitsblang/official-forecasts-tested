# Is it always the same train? Lateness train by train on the New Haven Line (F369)
Written December 27, 2026, before any count by train number was made. Seen before: only totals by line, period and month (audit: the railroad's published on-time share matches its own list of late trains almost exactly; New Haven Line 96 to 98%, morning peak of November 2026 91%).

## Why
Metro-North publishes one number for a line, by month and time of day. A rider takes the same train every day. Question: does the record of that one train tell more about its next day than the line's number does, and which trains from and to Stamford hide behind "97% on time"?

## Data
- List of late, cancelled and ended trains: data.ny.gov `crxu-7hda` (day, train number, departure, arrival, period, minutes late), about 7 days behind.
- Timetables: the railroad's GTFS files as kept by the Internet Archive (December 2024 on) and the present one. A train counts as run on a day when the timetable that was in force has its number on that day.
- Check: trains counted by month and line against the railroad's own number of scheduled trains (`jt9p-47ua`). Months that differ by more than 3% are left out.

## Outcome
Bad day = late by 6 minutes or more at the last stop (the railroad's own line), cancelled or ended on the way. The list says nothing about the delay at Stamford itself, nor about seats.

## Forecasts for train n on day t, using only list entries of days up to t - 8
0. **Line's number:** share of bad days over the 90 days before, by period (morning peak, evening peak, off-peak, weekend) and direction. Kinder to the railroad's statistic than the published month, which is older.
1. **The train's own record:** its share over the 365 days before (days in the timetable), pulled toward 0 with a weight chosen in practice; a number that is new starts with the line's number.
2. **Both plus the plain facts:** hour, weekday, month, number of stops, minutes of travel; a small model, whole weeks left out.

## Units and split
New Haven Line trains that stop at Stamford. Practice: days from March 1, 2025 to December 31, 2025. Exam: January 1, 2026 to December 20, 2026, opened once after the claims are committed; days without a timetable are left out.

## Score
Log score against forecast 0 and the area under the curve; ranges with whole days drawn again (trains of one day share their trouble). In plain words: bad days among the tenth of trains with the worst forecast, against the average; how much of this year's worst twenty were last year's worst twenty.

## What could fool us
- One bad week (storm, broken wire) makes many trains bad at once: whole days resampled, and counted again without the worst 5% of days.
- A number can move to another time in a new timetable: the record counts only while departure moves by 10 minutes or less.
- Trains with few days: pulled to the line.
- Chance: with several hundred trains some look bad by luck; the test is the next year, not the same one.

## Practice (March to December 2025, seen December 27, 2026, about 2:28 PM)
276 days, 57,761 trains with a stop at Stamford, 2.0% bad. (While building the longer history the overall bad share of 2026 was printed, 2.5 and 2.8% by half year; nothing by train or hour.)
- Weekday trains to New York that pass Stamford between 7 and 9 went wrong 4.6 to 4.9% of the time, between 5 and 6 2.0%, at 11 1.2%. Out of New York the worst hours at Stamford are 7 to 9 PM, 3.1 to 3.5%.
- Forecasts tried: the train's own share pulled to the line's number (gain 1.6%), a small tree model (0.0), a longer history back to 2022, bad days capped (worse), and two that stay: **hour** (trains near that hour, same direction) and **own** (hour, pulled to the train's own record).
- Against the line's number: hour +1.4% (-0.3 to 3.2), own +2.0% (0.3 to 3.7), without the worst 5% of days +2.3% (1.2 to 3.4). Area .614 against .568. Own adds 0.6% to hour (0.2 to 1.0).
- Worst tenth of trains by forecast: 4.7% bad, best half 1.3%.
- More than half of all bad trains (57%) fall on the worst tenth of days; 76% of days have at least one.

## Claims for the exam (2026), written before 2026 was opened by train or hour
1. `own` scores at least 1% better than the line's number, range above 0.
2. Area under the curve at least .59 and at least .02 above the line's number.
3. Worst tenth of trains by forecast: at least 1.7 times the average share of bad days.
4. Best half: at most 0.8 times the average.
5. Weekday trains to New York passing Stamford from 7:00 to 8:59: at least 1.6 times as often bad as those from 5:00 to 5:59.
6. The train's own record adds something to the hour: better than 0, range above 0.
7. Without the worst 5% of days claim 1 still holds.
8. At least 40% of all bad trains fall on the worst tenth of days.

## Change of one rule, before the exam (December 27, 2026)
The rule "leave out months whose count differs by more than 3% from the railroad's number of scheduled trains" would drop April to December 2026. Reason, seen in monthly totals only: from April on the railroad's number is larger than any timetable we have, and from August on the Waterbury branch is missing in the late list (0 entries) and on weekdays in the timetables, while the railroad's number still grows. The late trains themselves are found in our timetables (99 to 100% in all these months). Waterbury trains do not stop at Stamford. New rule: a day counts when a timetable covers it and at least 90% of that day's late, cancelled or ended trains (branches with a stop at Stamford) are in it; days with a special storm timetable fall out by that. The old rule's months (January, March, June) are reported beside it.

## Exam (opened once, December 27, 2026)
323 days, 67,006 trains, 2.5% bad. **8 of 8 claims hold**: own +3.7% against the line's number (2.2 to 5.2), area .673 against .604, worst tenth 8.0%, best half 1.2%, 7 to 9 AM 8.8% against 2.4% from 5 to 6, own adds to hour 1.8% (1.4 to 2.2), without the worst days +5.2%, 47% of bad trains on the worst tenth of days.
**Correction to the change of rule above:** the reason given there was wrong. The railroad's number was larger because it counts substitute buses as trains (F371); the timetables were right. With the first rule and buses counted (February, July, August out), looked at afterwards: 264 days, +3.65% (2.0 to 5.1).
Blind count G192: HOLDS, +3.45% (2.6 to 4.3), same ten worst trains. The own record adds 0.6% (0.4 to 0.9) to a well-tuned hour, nothing at ten minutes and more; our 1.8% flattered it.
January 2027 sealed: `ledger/mnrtrains/seal_2027-01.json`, score with `python -m augur.mnrtrains later 2027-01` after a new download of the list (about February 10).
