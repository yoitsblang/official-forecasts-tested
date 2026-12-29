# F442. When a federal service contract in Connecticut runs out, does the work come up again, and does the old firm keep it? (rules written December 28, 2026, before any outcome was computed)

**Why:** lists of contracts that run out soon are sold to companies for a lot of money. They usually say when, not how likely. If the odds hold up, a small local firm (cleaning, snow, lawn, guards, repairs, trash, transport) could see for free which federal jobs near it come up next and where the old firm rarely keeps the work.

**Data:** USAspending, contract types A to D, place of work in Connecticut, Massachusetts or Rhode Island, service codes (first letter of the product or service code), signed since October 1, 2015. No research (letter A).

**A job** = a contract with a term of 270 days or more and more than $10,000. **It ran out** = its last listed end date.
**It came up again** = another contract with the same four-digit service code, the same buying agency (sub-agency) and the same county, not the same contract number, started between 60 days before and 180 days after the end.
**The old firm kept it** = one of these belongs to the same company name (letters and digits only, without the endings INC, LLC, CORP, CO, LTD, LP).

**Placebo:** the same search with the window moved by one year ahead of the end (420 to 180 days before): how often does a similar contract start anyway? The difference is what the end itself adds.

**Practice:** jobs that ran out from October 2018 to September 2022. **Exam, opened once:** October 2022 to March 2026 (180 days before the last data).

**Chances to be tested:** a simple table by kind of service (first letter plus second digit where there are at least 40 cases), size of contract, and whether the firm had held the same kind of job at that place before. Compared by Brier score with one number for all.

**Guesses**
1. The work comes up again in 40 to 65% of cases, against 20 to 40% in the placebo window.
2. Where it comes up again, the old firm gets one of the new contracts in 45 to 65% of cases.
3. The table beats the single number for "came up again" by at least 5% in the exam.
4. Firms that had held the job at least twice keep it at least 10 points more often than first-timers.

**For the list of what runs out next:** the last possible date with all options is read from each contract's own page (a contract with options left is usually extended, so it is not listed as open). Firm names stay on a private page; nothing is sent to a firm.

## Addendum (December 28, 2026, before any outcome was computed; Massachusetts and Rhode Island still loading)

- In Massachusetts one defense office signs about 9,000 tiny service orders a quarter (code R706, logistics support). The source gives at most 9,900 rows a request, largest first, so in those quarters only the smallest orders are cut off.
- So that a tiny order never counts as "the work came up again", the new contract must also be worth more than $10,000. The same holds in the placebo window. This makes the cut harmless as long as the smallest row that was kept is under $10,000; that is checked for every file.
- Code R706 is left out as a job.
- From Massachusetts 2019Q3 on, code R706 is already left out when loading (it saves nine tenths of the requests).

## Practice result and a new, narrower test (December 28, 2026, about 11:20 PM; the exam years were not opened)

**The first idea fails in practice.** Of 4,955 jobs that ran out from January 2021 to September 2022, a similar contract started around the end in 56.8% of cases, and in 57.4% in the window a year earlier. The end date of a contract says nothing by itself: the same offices sign similar contracts all the time. So "expires soon" lists, taken over all services, sell noise.
**Where the end does mean something:** everyday work on a site. With a tighter match (same four-digit code, same agency, same zip code, yearly size within a factor of four, start 60 days before to 120 days after the end) the end adds 21 points for housekeeping codes, 2 for professional support, 1 for medical.

**New test, whole country, five kinds of site work only:** cleaning S201, trash S205, guards S206, grounds S208, snow S218. Contracts over $10,000 signed since October 1, 2015, place of work in the United States.
- A job, "ran out" and the tight match as above. Control windows: the same search shifted by one year earlier and one year later.
- The old firm kept it = one of the matching contracts belongs to the same name.
- Practice: jobs that ran out October 2018 to September 2022. Exam, once: October 2022 to March 2026, one year of data after the end isn't needed for the main window, and the later control window is used only for ends up to December 2025 minus one year.
- Chances: additive table of kind, yearly size (under $25,000, 25-100, 100-500, over 500), earlier contracts of the same firm at the same place (0, 1, 2 or more), term (up to 1.2 years, to 3.2, longer).

**Guesses for the exam (written before the national data was loaded)**
1. The work comes up again at least 15 points more often than in the mean of the control windows.
2. For firms with no earlier contract at the place, the old firm keeps the work in under 65% of the cases where it comes up again; for firms with two or more, over 75%.
3. The table beats one number by at least 8% (Brier) for "comes up again" and by at least 5% for "kept".
4. Guards are kept most often, grounds least often.

## Practice of the national test (12:40 AM, December 29, 2026; the exam is opened right after this is committed)

62,995 contracts. 6,691 jobs that ran out January 2021 to September 2022: came up again 59.7%, control windows 39.2%, lift 20.5 points (18.1 to 22.9). Where it came up again the old firm kept it in 81.4%: 59.6% with no earlier contract at the place, 78.4% with one, 94.6% with two or more. The table beats one number by 13.9% ("again") and 22.5% ("kept"). In practice cleaning, not grounds, is kept least often (66.9% against 71.9%), so guess 4 may fail; the guesses stay as written. Code: augur/siteagain.py, unchanged for the exam.

## Exam, opened once (12:42 AM, December 29, 2026)

12,302 jobs that ran out October 2022 to March 2026: the work came up again in 56.1%, control windows 31.2%, lift 24.9 points (21.9 to 27.1). Where it came up again the old firm kept it in 77.3%: 51.7% with no earlier contract at the place, 71.3% with one, 92.1% with two or more.
- Guess 1 (at least 15 points): holds. Guess 2 (under 65% and over 75%): holds. Guess 3 (8% and 5% better than one number): holds, 14.5% (11.1 to 18.8) and 25.5% (22.9 to 28.2). Guess 4: half right. Guards are kept most often (94.8%), but cleaning (63.5%), not grounds (70.1%), is kept least often.
- Contracts that ran longer than 1.2 years changed hands about half the time (kept 48.8%); one-year ones were kept in 89.8%.
- The table leans high in one group: said 56.6%, was 44.3% (2,384 jobs), and 49.3% against 42.2% for "kept".
- Not shown: that a bid was open to everybody; many of these are set aside for small or veteran-owned firms, or go through a program for disabled workers, where a normal firm can't bid. "The same work" is judged by code, agency, zip code and size, not by reading.

## Second count and correction (01:21 AM, December 29, 2026)

A separate count from the rules alone gave the same numbers as the exam (12,302 jobs, 56.1% against 31.2%, kept 51.7 / 71.3 / 92.1%), and showed that they do not mean what we said.
- **Orders under one umbrella contract were counted as separate wins.** A yearly order under a contract the firm already holds is not a new win. Most of the "two or more earlier contracts" cases were such orders.
- **One "firm" was a placeholder** for undisclosed holders and was read as a single company that always keeps its work.

Counted again with all orders of one umbrella contract at one place as one contract, and without the placeholder (`augur/siteorders.py`). The exam years had been seen by then, so this is a correction, not a fresh exam:
- 7,535 jobs (second count 7,525). The work came up again in 37.7%, control windows 8.9%, lift 28.9 points (27.6 to 30.2).
- The old firm kept it in 48.5%: 40.7% with no earlier contract at the place since late 2015, 60.7% with one, 70.5% with two or more (second count 60.4% and 70.4% for the last two).
- Guess 1 holds. Guess 2 fails in its second half (over 75% was guessed, it is 70.5%). Guess 3 fails for "again" (3.1% better than one number, 8% was guessed) and holds for "kept" (6.1%). Guess 4 fails: trash is kept most often (65.4%); grounds is kept least often (39.7%), as guessed.
- The table's "kept" chances run about 6 to 12 points too high.
- The files do not show why the old firm kept a job, whether others bid, or whether it wanted the work again.
