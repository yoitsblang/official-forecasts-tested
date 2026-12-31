# F629. Trades that are running out of licensed people, Connecticut

This is the public copy. The rules and guesses were written on December 30, 2026, 10:45 PM Eastern, before any count, in a larger working file.

**Question.** Which Connecticut licenses, still required by law, have clearly fewer holders than ten years ago?

**Data.** The state's table of licenses and credentials (data.ct.gov, ngch-56tr), 2,694,134 rows, read December 30, 2026. A license counts as held on July 1 of a year if its first day is on or before that day and its last day on or after it. Rows without one of the two dates are left out.

**Guesses before the count**
- A. At least 15 business or trade credentials with 100 or more holders in 2016 have lost 20% or more by 2026. (65%)
- B. In at least 5 of them the people left have held the license 20 years or more in the middle. (55%)
- Danger: law changes end or rename credentials; a missing last day. Only trades where the work still needs the license count.

**Checks decided before the result was used:** does a neighboring credential take over the people? Does the count of licenses active today agree with the count for July 1? A second program, written from the rules alone by someone who hasn't seen the numbers.
