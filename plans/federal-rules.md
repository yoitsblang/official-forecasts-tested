# When will a federal rule really come out?

Written December 24, 2026, before the forecaster was scored on any edition after spring 2016. Code: `augur/rulecal.py`. Data: `AUGUR_DATA/lateness/rules`.

## Question
Twice a year every federal agency lists the rules it is writing and the month in which it means to print the next step (Unified Agenda, reginfo.gov, 60 editions since fall 1995).
How good are those dates, and can a forecaster that learns from 30 years of kept and broken promises do better?

## Earlier work found
- Copeland for ACUS (2015): dates of 'economically significant' rules in one edition (spring 2013), often "wildly wrong".
- GAO-01-1024R (2001): errors in dates and stages of the calendar.
- Blog counts for single agencies (EPA, July 2026: eight of nine dates missed).
- Nou and Stiglitz (2016): which rules are left out of the calendar.
- No tested forecaster of the dates found in three searches. That is "not found", not "does not exist".

## Data and rules
- A promise = an open rule in one edition whose next printed step (proposal or final rule) has a month. 143,801 promises, 60 editions.
- What happened = first day after the edition went online on which that step, or a later one, was printed: Federal Register documents by rule number (RIN), joined with the steps later editions report as done. The two agree within 4 days for 82 to 90% of steps since 2008.
- Left out: umbrella numbers with more than 4 prints in the 3 years before (known on the day); rules already printed in the five months before the release (4%; they count as promises kept).
- Release days: American Action Forum's table to spring 2017, later ones from posts of the GW Regulatory Studies Center and AAF; five later days (fall 2020, spring 2022, spring 2023, spring and fall 2024) are from memory and could be off by a few days.
- The forecaster sees only what was known on release day: the entry, its history in earlier editions, the White House review desk (OIRA dates), the agency's own record, and where the president stands in the term. Trained afresh for each edition on earlier ones.

## Rivals
1. the agency's own month; 2. past share by step and distance; 3. the same moved by the agency's record; 4. **the card**: past share by step x review desk x earlier slips x distance x new or old, moved by the agency's record (the strongest simple rule I could think of).

## Seen before this was written
- Editions fall 2008 to spring 2016 in full (used to build and choose). There: out within 12 months squared error .1785 ours, .1924 card, .2058 record; months of error 5.4 ours, 6.1 card, 11.7 agencies; 200-name lists 76%, 67%, 46%.
- For ALL editions: average share printed within 12 and 24 months and share on time, from the later calendars, and one-way tables of editions 2008 to 2024 by slips, desk, step, priority. So the broad level after 2016 is known to me; no forecast was scored there.
- Tried and dropped: a score from the words of title and summary (.1802 against .181, nothing). Fixed on the way: half-watched stretches were counted only when a rule came.

## Exam: 18 editions, fall 2016 to July 2026, outcomes to December 23, 2026, one look
1. Agencies: fewer than 20% of promises are kept by the end of the promised month, the early ones counted as kept.
2. Out within 12 months (promises of 12 months or less, editions to September 2025): our squared error is below the card's, and the 95% interval of the gap (resampling rules) is above 0.
3. Months of error (watched for 24 months, never = 24; editions to December 2024): ours is at most 60% of the agencies' and below the card's.
4. Lists of 200 per edition, printed within 6 months: ours finds at least 1.4 times the agencies' 200 soonest, and more than the card.
5. In each of three presidencies (editions 2017-07 to 2020-12, 2021-06 to 2024-12, 2025-09) our error under 2 is below the card's.
6. Said and came differ by at most 5 points over all of 2.
Also shown without a claim: our forecast without the review desk (only what the calendar prints), results by department, and the slips table.

# Results (added December 24, 2026, after the one look at 15:22 UTC)
All six claims held.
1. 13.6% kept with the early ones counted, 10.5% without.
2. 0.1685 against the card's 0.1860; gap 0.0175 (0.0159 to 0.0190). Each rule once: 0.1828 against 0.2025.
3. 5.0 months, agencies 12.0 (42%), card 5.8.
4. 200 per calendar within 6 months: 2,475 of 3,600 against 1,546 (1.6 times), card 2,090. (`exam.json` also holds the July 2026 calendar, followed for 5.7 months.)
5. 0.176 / 0.195, 0.164 / 0.180, 0.155 / 0.164.
6. Said 35.2%, came 34.3%.
Without the review desk: 0.1750, 5.3 months, 60% in the lists.

Correction: the plan says 18 calendars; from fall 2016 to July 2026 there are 19. Eighteen could be followed for 12 months, 17 for 24.

Blind rebuild by a separate agent, own code: 9.6% on time, 14.5% with the already printed ones; 33.4% and 46.2% within 12 and 24 months; own forecaster 0.1777 against 0.1991 for the best simple table, ahead in 18 of 18; lists 71.6% against 45.1%. Limits it set: among rules that came, the agencies' month is closer (5.7 against 8.4 months; ours 5.4 against 8.0); always "never" also beats the agencies in months (7.3); count first listings too (20.1% on time).

After the exam: a mid-season version (174 days after release) was tested on 24 calendars, 2013 to 2024: 0.1621, card 0.1714, said 26.5%, came 27.2%. A correction for the first six months of the same calendar did not help (0.1594 either way) and was not used. A flaw in "cleared by the White House" was found after the first list was stored; the version without it gives 0.1615. Two lists are stored: `rules_2026-12-23.json` (d4788b0bcc66) and `rules_2026-12-23b.json` (be56083937a5). To score: `python -m augur.rulecal get 2026-12 2027-03`, then `settle 2026-12-23 2027-03-23`.
