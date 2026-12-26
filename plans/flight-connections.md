# F339: your flight leaves late. Do you still make the connection? (registered December 26, 2026)

Why: a delayed passenger does the sum "layover minus delay" and panics or relaxes. The sum is wrong in two ways: planes make up time on the way, and the next flight is often late too. Nobody at the gate tells you the chance.
Data: Bureau of Transportation Statistics, On-Time Performance of marketing carriers, monthly files, every US domestic flight of the reporting airlines with scheduled and actual times. Searched in `research/FINDINGS.md`, all plans and `augur/`: never used here. US government, public domain.
Seen before writing: only that the files exist (June 2024, August to October 2026) and their size. Read elsewhere: papers on delays that spread through the day and on schedule padding; one web search found no public table of connection chances.

## Unit and outcome
A possible connection: flight 1 of an airline lands at an airport where this airline has at least 50 departures a day; flight 2 of the same airline leaves from there on the same day, 30 to 180 minutes (by schedule) after flight 1 should arrive, and does not go back to where flight 1 came from. For each flight 1 one flight 2 is drawn at random in each half hour of layover.
**Made it**: flight 2 really left at least 30 minutes after flight 1 really arrived at the gate (getting off, walking, doors that close 10 to 15 minutes before departure). 20 and 45 minutes are shown too. If flight 1 is cancelled or diverted after leaving, or flight 2 is cancelled: not made; cancelled flight 2 is also shown apart.
Known at the moment of the question: flight 1 has just left the gate, with its delay. Nothing later is used.

## Questions
- **A.** How much of a delay is made up until arrival at the gate? By delay, distance, airline, hour, airport.
- **B.** The chance to make the connection by layover and delay, against the sum "layover minus delay".
- **C.** How often is flight 2 late too, and how much does it save?
- **D.** Which airlines and hubs are better at the same layover and delay? Do they keep their place?
- **E.** What layover is needed at booking for a 90 or 95% chance (delay not yet known)? How does it change with the hour of the day and the month?

## Split
Practice: January 2023 to December 2024. **Exam, once: January 2025 to October 2026.**
Rulers for the chance: (a) the sum: made if layover minus delay is at least 30, as a yes or no and with the share that each side had in practice; (b) a table by layover minus delay in steps of 10 minutes; (c) ours. Log loss, whole days resampled.

## What could fool us
- We do not see passengers, only pairs of flights. Airlines sometimes hold a plane for people, and rebook them before they land.
- Airlines do not sell every pair. Layovers below their minimum are not sold.
- The gate and the terminal are not in the files. The walk differs by airport.
- Days with storms make both flights late together, so pairs are not independent: whole days are resampled.
- Schedules have grown longer over the years.

## If it holds
A page "Will I make my connection?", a public finding. Claims after practice and before the exam. Then a blind second count.

## Claims (written after practice on 2023 and 2024, before the exam)
Each must hold in 2025 and in January to October 2026. Ranges leave room for drift. "Late" is a first flight that left 15 to 299 minutes late. "The sum" is layover minus delay; it says yes from 30 minutes. In brackets: 2023 / 2024.
1. When the sum says no, 29 to 40% still make it (34.9 / 34.0).
2. When the sum says yes, 3 to 7% miss it (4.4 / 4.7).
3. Of those saved, 55 to 75% are saved because the next flight leaves late, the rest by time made up on the way (64 / 66).
4. A late flight makes up 2.5 to 7 minutes on average, and 35 to 48% make up 10 or more (4.7, 40.9 / 4.2, 41.0).
5. After a late first flight the next one is late (15+) at least 8 points more often than after any flight (34.8 against 23.3 / 35.2 against 23.7).
6. With 0 to 9 minutes left by the sum 31 to 45% make it, with 30 to 39 minutes 79 to 90%, with 50 to 59 minutes 92 to 99% (37.6, 85.9, 95.6 / 37.4, 84.7, 95.1).
7. At booking: 30 to 44 minutes of layover 72 to 83%, 60 to 74 minutes 88 to 94%, 90 to 104 minutes 92 to 97% (78.1, 91.7, 94.7 / 77.8, 91.2, 94.4).
8. The same 60 to 74 minutes are at least 4 points safer for arrivals from 9 to 11 than from 18 to 20 o'clock (5.6 / 6.3).
9. Airline and hub pairs keep their place: rank correlation with 2024 at least .8 (.95).
10. At the same minutes left Southwest is at least 6 points better than American (12.9 / 11.9).
11. The forecast fitted on 2023 and 2024 has at least 14% less error than the sum and at least 4.5% less than the table, interval above zero (19.1, 6.6).
12. The hub's departure board at that moment is worth at least 1.5% less error (3.2).
13. The small forecast for the page has at least 3.5% less error than the table (5.8), and each tenth of its chances is within 5 points of what happened.

## Result of the first exam, and Part 2 (registered December 26, 2026, before any of its results for 2025 or 2026)
First exam: 13 of 13 claims held. A break test found that some drawn onward flights use the same plane as flight 1 (Southwest 16% at 30 to 59 minutes): nobody can miss those. Without them the first number falls from 34 to 32% (2025) and from 37 to 35% (2026). From here on pairs on the same plane are left out.
**Part 2: where is the plane of your next flight right now?** Airline apps show it ("where is my plane coming from"). For flight 2 we take the last arrival of the same plane (tail number) at the hub up to 10 hours before, and what is known of it at the moment flight 1 leaves the gate: not due out yet, late at its gate (with the delay so far), on its way (with its departure delay), or at the hub.
Seen so far: January 2023 only (with 0 to 29 minutes left: 94% make it if the plane is due after the departure time, 40% if it is there more than 70 minutes before).
Weak point: the file has the tail number that really flew. If an airline swaps planes to save the schedule, we see the new plane, a passenger may still see the old one. So a late plane helps a little less in real life than here.
Practice: fit on 2023, judge on 2024. Exam once: 2025 and January to October 2026, fit on 2023 and 2024. Claims before it. These years have been opened for Part 1, never for the plane's place.

### Claims of Part 2 (after practice on 2024, before the exam). Each in 2025 and in 2026. In brackets: 2024
14. With 0 to 29 minutes left by the sum and the next plane due at the hub after its own departure time, at least 90% make it (95).
15. The same minutes, but the next plane due 50 or more minutes before departure: 33 to 47% (40).
16. With the sum 1 to 30 minutes below zero: at least 80% if the next plane comes after the departure time (86), 5 to 17% if it is 50 or more minutes early (10).
17. The full forecast has at least 8% less error with the plane's place than without it (10.7), and at least 13.5% less than the table (16.6).
18. The small forecast for the page has at least 10.5% less error than the table (13.5), each tenth of its chances within 5 points.
