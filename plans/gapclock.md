# F572 The gap clock: how long firms last, read from the missing numbers

Written 06:24 AM, December 30, 2026, after looking at the size and columns of the car licence list and before matching any number to a date or counting any gap.

**Why.** Many offices publish only the licences that are valid today. Firms that closed are simply gone, so nobody can work out from the list how long a new firm lasts. But licence numbers are usually handed out in order. A number that is missing from today's list is (mostly) a firm that ended. If we can tell when each number was handed out, the gaps give the share still in business for every year of start.
**Idea.** The date comes from a second public list, the state's company register: a firm can't get a licence before it exists, and many are founded shortly before. So among neighbouring numbers the newest founding dates mark the time the numbers were given out.
**Test on trades where the truth is known.** Connecticut's big licence table (ngch-56tr) keeps ended licences too, with issue dates. We hide everything but the valid ones (number and firm name), run the gap clock, and compare with the truth.
**Rules.**
1. Trades: the 26 of study F566. Usable if the number and the issue date run in step (rank correlation at least 0.95 among all rows) and at least 300 valid firms exist.
2. Usable trades in alphabetical order of code; the odd ones are practice, the even ones the exam. Tuning only on practice. The exam is opened once.
3. Date of a number: a high share point of the founding dates in a window of neighbouring valid numbers, made to rise steadily. Share point and window are tuned on practice.
4. Estimate: valid numbers divided by all numbers in the range that belongs to an issue year. Truth: of the licences really issued in that year, the share valid today. Issue years 2008 to 2024 with at least 40 true issues.
5. Habit to beat: the practice trades' true average for that issue year.
**Guesses (chance from our own record)**
A. At least 13 of the 26 trades are usable. (count "at least" 45)
B. Exam: the middle error of the share still valid is 10 points or less. (size 31)
C. Exam: it beats the habit on the average error. (model 65)
D. Exam: the middle error of the date is six months or less. (size 31)
E. Ranking the exam trades by the share valid of those issued five years ago: correlation with the truth 0.7 or more. (size 31)
F. Then, on the car list: used car dealers last shorter than repair shops. (direction 67)
**Known traps.** Numbers used up by applications that were never granted look like closed firms. Numbers can be shared between kinds of licence. Firms change names. A new company can take over an old licence, which makes the founding date too young.
**Limits.** A licence that ended isn't a failed business. No firm is named.

## Fixed before the exam (06:26 AM, December 30, 2026)
- Practice only: window 41 neighbouring valid numbers, share point 0.80. Middle error 3.2 points there, average 4.4, dates 2.7 months off.
- One gate, seen from the input alone: at least 60% of the valid firms must have a founding date in the register. Practice trades below it (retail dairy, frozen desserts, and trades run by people) failed or gave nothing. Exam trades below it are named and not scored.
- Habit: the average true share of the practice trades that pass the gate, by issue year.
- Usable: 17 of 26 trades (A held). Practice CFO, DCFH, FDR, HCA, HOD, LGB, LIR, MCO, RDS; exam DCCC, ECD, GRF, HIC, LCA, LIP, LRW, NHC.
- The first download of contractors (HIC) was cut at our own limit and was fetched again in full before the exam.

## Exam result (06:28 AM, December 30, 2026)
Scored trades: ECD, HIC, LCA, LIP, LRW, NHC (DCCC and GRF fell below the gate). First run stopped on one founding date in the year 1 after printing ECD; impossible dates were dropped and nothing else was changed.
- A held (17 of 26). B held: middle error 3.7 points. C held: average error 5.8 against 11.5 for the habit. E held: rank correlation 0.80 over six trades.
- D failed: the dates were 34 months off in the middle, because the contractor numbers (HIC) jump. In the other five trades the middle error by trade was between 0 and 10 months.

## Second clock, the month wheel (written 06:28 AM, December 30, 2026, before it was tried)
Seen on the car list: a licence runs two years, so the month in which it ends is the month in which it was handed out. Along the numbers those months go round like a hand on a dial. Counting the turns back from today dates every number without the company register.
Method: the most likely steadily rising line of months through all valid numbers. A number costs nothing if its end month fits, a little if it is one or two months off, and a capped amount if it is further off; a founding date after the supposed issue costs the same capped amount. Tuned on LIR and LGB, then tried once on LCA, LIP and LRW, whose results with the first clock are already known.
G. Middle date error on LCA, LIP and LRW is 3 months or less. (size 31)
H. For used car dealers the two clocks differ by 12 months or less in the middle. (size 31)
For guess F the clock with the smaller date error in this test decides.
Practice (LIR, LGB): middle date error 1.9 and 0.8 months, nearly the same for caps 2 to 4. Fixed: cap 3, step 1.

## Results of the second clock and the car list (06:29 AM, December 30, 2026)
- G held: middle date error LCA 1.7, LIP 0.7, LRW 2.9 months.
- H held: for used car dealers the two clocks differ by 2.7 months in the middle, new dealers 4.9. For repair shops 83 months: most repair licences go to old firms, so founding dates say little there and the month wheel decides.
- Car list, month wheel: used dealer numbers handed out in 2020 to 2022: 133 of 223 still valid (60%), repair shops 143 of 201 (71%). Numbers of 2014 to 2018: 240 of 544 (44%) and 131 of 303 (43%).
- F, "used car dealers last shorter": true for the younger numbers, gone for the older ones. Counted as unclear.
- A blind count is running. Nothing is public before it agrees.

## Second count (blind, 06:41 AM, December 30, 2026)
Own code, rules only. It agrees.
- Test: middle error 1.9 points, average 3.9, habit 12.1 (its first run: 2.1 and 5.1; it improved the line and the turn count after its first look at the truth). Month wheel 1.5, 0.5 and 3.0 months.
- Cars 2020 to 2022: repair shops 142 of 199, used dealers 133 of 224, new dealers 52 of 68. 2014 to 2018: 132 of 309, 239 of 541, 43 of 88. Groups since 2015 are within one point of ours.
- **F failed.** The gap of 2020 to 2022 comes from chains with four or more licenses that got new numbers. Checked again by us: without them 60.5% against 59.5%. Yearly loss 7.5% and 7.4%.
- New limits: 12 to 14% of the numbers in the three liquor trades never became a license, so shares come out low there. Contractor numbers include a block used years earlier.
