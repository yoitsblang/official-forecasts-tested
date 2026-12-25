# Does a missing medicine come back when its maker says? (Claude, started December 25, 2026)

**Written before any promise was compared with what happened.** Seen so far: the field names, today's counts (1,608 lines, 1,112 current, about 292 with a date in the text), fifteen of today's lines, the first lines of three archived copies, and the dates on which copies exist.

## Question
The FDA's drug shortage list carries the maker's own words, such as "Estimated recovery: February 2027". How often is the medicine back by then, and can a small forecast say which dates to believe?

## Known before
Chicoine and Griffin (PLOS ONE, 2025): release dates given to one large US hospital system during COVID were unreliable. A first search found no test of the dates on the FDA's national list. A second, closer search comes before anything is made public.

## Data
The FDA's own download (`Drugshortages.cfm`, one line per package), 150 different copies kept by the Internet Archive, October 2019 to December 2026 (`augur/drugshort.py`). Months without a copy are gaps, not guesses.

## What counts
- **Package:** the first NDC number in the line; without one, company + drug + text.
- **Promise:** a current line whose availability or related text names a day, month or quarter for recovery, next delivery, release, resupply or availability. Recovery wins over next delivery when both are there. Not promises: dates for discontinuing, running out, expiry, or "as of".
- **Due:** the last day of the period named (month end, quarter end). "Early", "mid" and "late" get the whole month. This favors the maker.
- **First promise:** the first copy in which a package shows a date after a copy (or a listing) without one. A later, different date is a move, counted apart.
- **Looked up** in the first copy 0 to 45 days after the due day; no copy in that window, no row.
- **On time:** the line says Available, or the shortage is marked resolved. **Partly:** limited availability. **Late:** unavailable. **Never:** marked as being discontinued. **Gone:** no longer listed; counted apart, with both extremes shown.
- **Weight:** packages of the same company, drug and first copy share one vote. Ranges come from drawing whole companies again.

## Fairness checks, named now
1. Old text: a line may say "unavailable" only because nobody updated it. Repeat with lines updated on or after the due day.
2. Partly counted as on time.
3. Gone counted as on time, and as late.
4. Without the largest company; recovery dates and next-delivery dates apart.

## The forecast
Known on the day of the promise only: days until due, kind of date, months since the first listing, injection or not, how many packages of the same drug from other makers are available, the company's open dates, and the company's own kept share among dates already past.
**To beat:** (a) the share kept so far, (b) the company's own past share mixed with (a), 20 votes' worth.

## Test
- Practice: promises first seen October 2019 to December 2021. Exam: first seen October 2022 or later and due by November 2026, opened once. The gap in the copies divides them.
- Claims are written here after practice and before the exam.

## If it holds
Chances for every date open today, sealed. No medical advice anywhere: a chance is not a reason to change a treatment.

## Reading rules (added December 25, 2026, before any promise was compared with what happened)
Written from the wording of three copies (October 2019, October 2022, December 2026), read as text only.
- Older copies have no fixed status words, so `state` in `augur/drugshort.py` sorts the text into back, limited, out and never; what it can't sort is "?" and is shown, never dropped quietly.
- A promise needs a line that is out or limited that day. "Inventory is available, more lots in November" is not one.
- "Until February 2020" counts as a recovery date. A year alone ("sometime in 2023", "end of 2022") is too vague and is left out.
- Next delivery with two dates takes the earlier one, recovery the later one. "Week of" adds six days.
- October 2019 is the first copy, so promises in it may be older than we can see. They stay in, and are shown apart if they change the result.
- Closest work found in a second search: one hospital system (PLOS ONE 2025) and a paper that used 476 archived copies of the list for a simulation (ShortageSim, 2025). Neither scores the dates.

## Claims (set December 25, 2026, from the practice years only; no promise after 2021 compared with its result)
Practice, 697 packages, 430 votes, 43 companies: listed as available in the first copy after the due day 23% (19 to 28), out 55%, limited 19%, being discontinued 2%, gone 1%. Only promises we saw appear: 24%. Only lines updated since the due day: 32%. Half a year after the due day 54%. The forecast **failed**: it was worse than the plain share (squared miss 0.185 against 0.176), and so was the company's own record (0.178). It is dropped, not repaired; no forecast by company will be sealed.

Exam: first promises seen October 2022 or later, due by November 30, 2026.
1. Between 13% and 33% are listed as available in the first copy 0 to 45 days after the due day.
2. Half a year after the due day at most 65% are listed as available.
3. Of those still out or limited after the due day, at least half already carry a new, later date.
4. Knowing the company does not help: its own past share mixed in lowers the squared miss by less than 0.005 against the plain share. (The claim most likely to fail: the list has five years more of history by then.)

Reported whatever they show: the four fairness checks, promises we saw appear, recovery and next delivery apart, by year, days until back.

**What it can and can't say.** The list says what the maker reported, not what a pharmacy had. A package can arrive on time, sell out and be missing again on the day of the copy. So the sentence is "listed as available again", not "the maker lied".

## After the exam (December 25, 2026; written with the results known)
Opened once at 7:07 AM. Claim 1 failed (33.8%), claims 2, 3 and 4 held (61.7%, 50.8%, 0.0000). A separate agent rebuilt everything blind and got the same 23% and 34%.
Changed because of it: the public page counts days after the due day over **all** first promises (`curve`), since the first copy usually comes only 8 to 12 days after the date. That curve is a description, not a claim made beforehand. Stored for 2027: the open dates with the shares of 2022 to 2026 for each kind of date (`forward`), nothing by maker.
