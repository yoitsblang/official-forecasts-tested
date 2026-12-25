# F316: "Ground stop until 5:15, extension unlikely." Is that true?

Written December 25, 2026, 9:14 AM, after reading four notices of July 15, 2024 and that day's list, and before any count of outcomes. That day stays out of the exam. A helper had also looked at lists of 24 days in 2023 and 2025 to count notices, not outcomes, and at the outcomes of July 15, 2005, July 13, 2012 and July 15, 2024.

## The promise
When an airport can't take more planes, the FAA's command center holds flights to it on the ground. Each notice gives a stated end and a "probability of extension": LOW, MEDIUM or HIGH. The FAA's guide for its status page explains them as under 30%, 30 to 60% and above 60%. Airlines and apps pass the stated end on to passengers.

## Data
Notices of the command center, https://www.fly.faa.gov/adv/ (public, one request at a time, no more than two a second). Lists per day with ground stops and delay programs (number, airport, title, time sent); the text of every ground stop notice that is not a cancellation. Years 2022 to 2026, older ones later if useful.

## Definitions
- **Notice:** a ground stop notice in force (not proposed, not a cancellation) for one US airport with a stated end and a label.
- **Went on:** before any cancellation, a later ground stop notice for the same airport is sent no later than 15 minutes after the stated end and its own stated end is at least 5 minutes later.
- **Slowed instead:** not "went on", but a delay program for the airport (not proposed, not cancelled) is sent between the notice and 15 minutes after its stated end.
- **Ended early:** a cancellation at least 10 minutes before the stated end, without either of the above.
- **Free by then:** neither "went on" nor "slowed instead".
- **Real end of a stop:** the time of the cancellation, or the last stated end in the chain if nothing else comes.
- Main table: the first notice of each stop. Second table: all notices. Days are drawn again as a whole for the ranges, because one storm makes many notices.

## Questions
1. How often does a stop go on for LOW, MEDIUM and HIGH, and does each lie in the FAA's own band?
2. When a stop goes on, how many minutes after the first stated end is it really over (middle, 8 in 10)?
3. Can we do better from what is known when the notice is sent (label, airport, hour, month, reason, planned length, how often extended already, other stops at that hour, delay program already on)? Compared with the share that each label had in the past.

Practice: 2022 and 2023. Exam: January 2024 to December 24, 2026, opened once, model learning only from earlier months. Claims are written below before that.

## What could fool us
- Notices that only change the list of held regions repeat the same end; they are not extensions.
- A stop can lapse without a cancellation; then the stated end counts.
- Stops that turn into delay programs: passengers still wait, though the "stop" is over. Shown separately.
- The label may be meant for the regions in that notice only.
- Times are in UTC, days change at midnight UTC; chains must run across days.

## Practice, 2022 and 2023 (run at 11:01 AM; `research/groundstops/practice.py`)
6,855 notices in force, 3,771 of them the first of a stop.
| First notices | n | Went on | Free by the first end | If it went on, over by (10, 50, 90%) |
|---|---|---|---|---|
| LOW | 427 | 23% | 58% | 8, 40, 130 minutes |
| MEDIUM | 3,261 | 40% | 46% | 14, 60, 180 |
| HIGH | 83 | 53% | 31% | 28, 80, 247 |

All notices: LOW 22%, MEDIUM 43%, HIGH 62%. Forecast (LightGBM, each month learned from earlier months, July 2022 to December 2023): squared error 8.2% below the past share of the label (range 5.5 to 10.4%), first notices 7.9%, later ones 8.4%; chances honest except the highest class (79% said, 70% came). Airports, first notices: Las Vegas 13% (149), San Francisco 15% (65), JFK 48% (144), Orlando 51% (144), Dallas Love 54% (68), Dallas-Fort Worth 49% (126), LaGuardia 43% (346), Newark 37% (303).

## Claims (written 11:02 AM, December 25, 2026, before any outcome after December 2023 was read; July 15, 2024 is left out)
For first notices, January 1, 2024 to December 24, 2026:
1. LOW goes on in 16 to 30%. (Inside the FAA's own "under 30%".)
2. MEDIUM goes on in 35 to 48%. (Inside "30 to 60%".)
3. HIGH goes on in less than 60%, so less often than the FAA's "above 60%".
4. At least 80% of all first notices say MEDIUM, so the label rarely tells a traveler anything.
5. When a first notice goes on, the stop is over 45 to 75 minutes (middle) after the first stated end.
6. With LOW, travelers are free by the first stated end (no extension, no delay program) in 50 to 65% only.
7. Las Vegas and San Francisco together go on in under 25%, JFK, Orlando and the two Dallas airports together in over 42%.
8. Our forecast, all notices: squared error at least 4% below the past share of the label, and the 95% range over days lies above zero.

## Exam code (committed 2:00 PM, December 25, 2026, before any notice of 2024 or later was read by it)
`python -m augur.groundstops exam`. A notice belongs to the UTC day it was sent; December 24, 2026 is left out because its outcome can run past the data. A dry run on 2022 and 2023 gave the practice table again (6,853 notices without the last day, first notices 23, 40 and 53%, forecast 8.1% better, 5.5 to 10.9).

## Data complete (3:20 PM, December 25, 2026, before the exam)
Every day from January 1, 2022 to December 24, 2026 is loaded, every notice has its text. The FAA's list is empty on 12 days, asked twice; August 24 and 25, 2025 and February 9, 2026 lie in the exam years. They stay as days without notices.

## Exam, opened once (3:21 PM, December 25, 2026): seven of eight claims held
11,728 notices, 6,443 of them first ones, on 1,030 days. `exam.json`; ranges by drawing whole days.

| Claim (first notices) | Result | |
|---|---|---|
| 1. LOW goes on in 16 to 30% | 16.6% (13.2 to 20.2), n 553 | held |
| 2. MEDIUM 35 to 48% | 37.7% (36.0 to 39.3), n 5,797 | held |
| 3. HIGH less than 60% | 77.4% (68.2 to 85.7), n 93 | **failed** |
| 4. At least 80% say MEDIUM | 90.0% | held |
| 5. If it goes on, over 45 to 75 minutes after the first end | 60 (8 in 10 between 15 and 208) | held |
| 6. LOW: free by the first end in 50 to 65% | 63.7% (59.5 to 67.8) | held |
| 7. Las Vegas and San Francisco under 25%, JFK, Orlando, Dallas over 42% | 9.7 and 47.8% | held |
| 8. Forecast at least 4% better than the label's past share | 13.5% (11.4 to 15.7) | held |

So all three labels lie in the FAA's own bands (under 30, 30 to 60, over 60%): they are honest. In practice HIGH had 53% of 83; that was chance or has changed. What the label lacks is information: nine of ten notices say MEDIUM, and within MEDIUM the airports run from 6% (San Francisco) to 65% (Baltimore). Free by the first stated end: LOW 64%, MEDIUM 45%, HIGH 10%.


## Second count, blind (arrived 3:31 PM, December 25, 2026)
A separate agent, from the same saved notices, without our code or results: 6,491 first notices, went on LOW 16.1, MEDIUM 37.7, HIGH 77.7%; free 64.5, 45.4, 9.6%; 89.9% say MEDIUM; over by 15, 60, 203 minutes; its forecast 15.3% better than the label (13.1 to 17.6), 15.0% on first notices. A plain table with label, first or later, thunderstorm yes or no takes about half of that gain. Checked by eye: 45 of 50 clear, all five others cancelled and issued again within minutes; counted as "went on" MEDIUM would be 39.7%.
New from it: 88% of the free ones were lifted early (middle 16 minutes); in 15% of the free ones a delay program was already running; allowing for reason, season and the rest BWI +15 points, TEB +6, LGA +5, MSP -15, SFO -14, LAS -12.
