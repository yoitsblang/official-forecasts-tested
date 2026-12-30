# F514. The file doctor: how many errors are left in a state's open data?

Plan written 05:35 PM, December 29, 2026, before any file was opened for it.

**Question.** Public files contain slips: a year pasted twice, a number ten times too large, two rows swapped, a total that doesn't add up. A search finds some. Nobody says how many it missed. Here we plant slips of a known kind in real files, measure how many our search catches, and use that to estimate how many are left.

**Data.** Every table on Connecticut's open-data site with 20 to 60,000 rows (643 are listed). Lists of people, companies or licenses without repeated numbers drop out by themselves, because nothing in them can be compared.

**What the search does.** It works out by itself which column names the unit (town, facility, agency), which one is time, and which are numbers. Then:
1. *Copied period:* two periods with the same numbers for nearly all units, where the numbers normally move.
2. *Ten times:* a value about 10, 100 or 1,000 times (or a tenth, ...) its own neighbours before and after, in a series that is otherwise calm.
3. *Swapped rows:* two units that trade places for one period.
4. *Shifted rows:* a stretch of numbers that slid down one row.
5. *Broken sum:* the search learns which columns add up to another one in nearly every row, and lists the rows where they don't.
6. *Lost period:* a period missing between two that are there.
7. *Flipped digits:* a broken sum whose gap is a multiple of 9 and disappears when two neighbouring digits trade places.

**Practice and exam.** Files are split in two halves by a hash of their id. All settings are chosen on the practice half. The other half is opened once.
**Planting.** In each usable table one slip of each kind is planted at a random place, 20 times, and the search runs on the changed copy. The catch rate is the share found at the right spot.
**False alarms.** Every real hit is read by hand against the file, its description and its neighbours, and sorted into *slip*, *real event*, *rule of the file*, *can't tell*.
**Left over.** Slips found divided by the catch rate, per kind, with a range from drawing files again. Kinds caught less than 20 times in 100 get no estimate.

**Guesses, with the chance from our own record (finding 137)**
A. On the exam half at least 60 of 100 planted "ten times" slips are caught. (first guess about a share: 55)
B. Broken sums are the kind caught best. (direction: 60)
C. At least 10 real slips that no earlier finding of ours has are found on the whole site. (count, "at least": 42)
D. The estimate of what is left is at least twice what we found. (size, "at least": 25; first written here as 37 from memory, corrected before any file was opened)
E. Fewer than half of the first list of hits are real slips. (share: 55)

**Limits.** Planted slips are cleaner than real ones, so real catch rates are lower and the number left is a lower guess. Only slips of these seven kinds count. A slip that everyone copied into every column can't be seen. A slip isn't fraud.
**After.** Each checked slip goes to the office that keeps the file, as a question, before the file is named in public.

## Settings fixed on the practice half (05:48 PM, December 29, 2026)
543 files have 20 to 60,000 rows (100 are smaller or larger). Changes made while practising: one kind added, *scrambled labels* (three or more units with each other's numbers, in any order). Learned sums must hold in 95% of rows. Differences of rounding don't count. A gap that keeps coming back is a rhythm. Numbers that stand still for three periods are a rule. A tenfold value must fit both neighbours more tightly the calmer the series is.
Catch rates in practice: broken sum 99%, copied period 90%, lost period 82%, flipped digits 78%, tenfold 58%, shifted rows 31%, scrambled labels 31%, swapped rows 26%.
Everything in `augur/filedoctor.py` stays as committed here for the exam half.

## Second exam: New York State (written 06:05 PM, December 29, 2026, before any New York file was downloaded)
The same code, unchanged since the practice half, runs on every table of data.ny.gov with 20 to 60,000 rows (1,039 are listed). No setting may be touched. All files count as exam.
Guesses, with the chance from our own record:
F. For broken sums, copied periods, lost periods and flipped digits, the catch rate in New York is within 15 points of Connecticut's exam rate for at least three of the four. (first guess about a model: 57)
G. The order of the eight catch rates is nearly the same as in Connecticut (rank correlation at least 0.7). (direction: 60)
H. At least 6 real slips are found. (count, "at least": 42)
A single reader sorts the New York hits; a second count follows only if one of them becomes a finding of its own.

## Results, Connecticut (written 06:20 PM, December 29, 2026)
Exam half opened once, code unchanged. Catch rates, exam (practice): broken sum 99.5% (98.8), flipped digits 84% (78), lost period 84% (82), copied period 84% (90), tenfold 57% (58), shifted rows 28% (31), scrambled labels 28% (31), swapped rows 27% (26).
The search gave 290 hits in 543 files. They were sorted into 117 cases by one reader, and again by a second reader who saw only the hits and the files. The two agree in 87 of 117 cases. Of the first reader's 40 slip cases the second keeps 38. The two it threw out (a grant file with an audit adjustment, a school score out of 100 one year and out of 800 the next) were looked up again: the second reader was right. Only slips that both readers see are counted.
**20 separate slips stay, 13 of them in the exam half.** They explain 141 of the 290 hits.
- A (tenfold caught at least 60 in 100): **missed**, 57.
- B (broken sums caught best): **held**.
- C (at least 10 new real slips): **held**, 20.
- D (left over at least twice what we found): **missed**. Found divided by catch rate gives about 30 slips in all, so about 10 left (range 4 to 17), half of what was found and not twice.
- E (fewer than half of the hits real): **held, barely**, 141 of 290 (49%). By the first reader alone it would have been 149 (51%).
The 10 left over are a lower guess. Real slips are messier than planted ones, and one of the 20 (a table that holds another table's numbers) is of a kind the search doesn't know. It was only seen because the wrong numbers happened to be very large.

## Third exam: the federal health agency (written 06:55 PM, December 29, 2026, before any of its files was downloaded)
The same unchanged code runs on every table of data.cdc.gov with 20 to 60,000 rows. Guesses, with the chance from our own record:
I. At least 4 real slips are found. (count, "at least": 42)
J. The share of tables with a real slip is lower than in Connecticut (20 in 543). (direction: 60)
One reader sorts the hits. Anything that looks like a slip goes to the agency as a question first.

## Second exam: New York State (07:18 PM, December 29, 2026)
786 tables, opened once, code unchanged since the Connecticut exam. Planted slips found in New York (Connecticut exam): broken sums 98.9% (99.5), copied periods 91.7 (83.5), lost periods 90.0 (83.9), flipped 88.7 (84.1), tenfold 48.7 (57.1), slid 30.8 (28.4), scrambled 22.9 (27.7), swapped pairs 16.4 (27.3).
- **F held:** all four within 9 points.
- **G held:** rank correlation of the eight rates 0.90.
- **H held, far above the guess of 6:** 185 alarms in 53 tables were read by hand. Sure, because the table's own sums or its neighbours prove it (11): a block of one year that stands one place too low behind a pasted subtotal; one year in which seven counties hold each other's rows; one county's totals filed under another; two boroughs exchanged; figures that contradict their own total; last year's numbers printed again; a month copied for most regions; a month ten times too small; a digit missing. [Shortened until the offices have answered.] Likely (4): two years of cargo with a digit too many, one tax payment 100 times too small, two old assessment ratios with a moved decimal point. The rest are real events (the pandemic, a flooded park, closed stations), first years, rounded numbers, amounts that really did change, or can't be told.
- By kind the best alarms were broken sums, copied periods and rows that move together. Single tenfold jumps were mostly real events (90 alarms, 6 or 7 slips).

The seven offices were told on December 29. No table is named in public before they have had time to answer.

**Repair before the CDC exam:** the planting stopped with an error when a test row had no number in the total column (`max` of nothing). It now returns 0 there. No result of Connecticut or New York changes, since those runs finished.

## Third exam: the federal health agency (December 29, 2026)
541 tables of the right size, 1,026 hits in 40 tables, sorted by one reader. Planted slips found: broken sums 89.0%, flipped 86.8, copied 85.2, lost 77.8, tenfold 60.1, scrambled 31.0, slid 30.2, swapped 24.0. The order of the eight kinds is nearly the same as in Connecticut and New York.
- **I (at least 4 real slips): held, just.** (1) and (2) a table of payments to states: one year holds the numbers of the year before it, and the year before holds the same numbers shifted from Georgia down (an outside list of the same payments proves both); (3) a state's hospital beds ten times too high for one week, carried into the regional and national totals; (4) a yearly total that isn't the sum of its two parts in two rows.
- **J (fewer tables with a slip than Connecticut's 20 in 543): held,** 3 in 541.
- Not slips, but traps for a reader: percentages of 888 and 999 that stand for "no value" in two survey tables, and hospital totals that include reports the parts leave out.
The first slip shows a gap in the search: only three of its 34 shifted states raised an alarm. That led to the neighbor test (F522).

## Second blind reader for New York and the health agency (08:06 PM, December 29, 2026)
A second reader who knew only the rules sorted all 185 New York and 1,026 health agency alarms (G283).
- **New York:** 19 sure and 12 likely slips. All 11 that the first reader called sure are among the 19, and so are two the first reader had called likely (two cargo years). So **13 slips are shared by both readers.** The six others are sure to the second reader only. Three of them were checked again by hand and hold: a county table with one column of one year shifted by a place for more than half of the state, one tax credit figure with a digit missing, and a table of station riders where one way of paying is left out in scattered months. The first reader had read these alarms too quickly.
- **Health agency:** 6 sure cases, 5 separate events. The first reader's four slips are all confirmed. New: a survey table where 22 rows of one quarter carry the year before, and a week missing from a vaccination table.
- Besides, the second reader saw five slips in the same tables that raised no alarm at all. A person who looks at the whole table still beats the search.

H (6 real slips in New York) and I (4 in the health agency) stand with both readers.
