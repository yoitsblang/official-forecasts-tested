# F576 Connecticut's school report cards and alcohol tax, recomputed from their own rules

Written 07:08 AM, December 30, 2026, after reading the tables' notes and column names, before any value was looked at.

**Why.** The state gives every school a score. It decides categories and extra support. The notes say how the score is made, so anybody can check whether each school's score follows from its own numbers.
The alcohol tax table shows gallons and tax by month; the rates are in the law, so the same can be done.
**Data.** data.ct.gov h28j-iix5 (10,982 rows, one per school or district and year) and k4mh-b7t8 (81 months). New York's old job table ej35-turb (16,538 rows) and car insurance complaints h2wd-9xfe (2,589).
**Checks.** 1. Points of all indicators add up to the total. 2. Possible points add up. 3. Score = points / possible. 4. The same rate must give the same share of points in the same year for the same indicator (the formula is found from the rows themselves).
5. A gap flag must follow from the two rates and the hurdle. 6. Tax = gallons times the rate in the law. 7. New York: weekly wage = total wages / jobs / 52; complaint ratio = upheld / premiums.
**Guesses (chance from our own record)**
A. In at least 99% of the school rows the points add up to the total. (share 57)
B. At least one school or district has an indicator whose points don't follow from its rate, by more than rounding. (exists 62)
C. No school's category changes because of a mistake. (direction 67)
D. In the alcohol table at least 95% of the monthly amounts follow the legal rate within 1%. (share 57)
E. New York's tables hold at least one clear slip. (exists 62)
**Limits.** A difference may come from rounding, small-number hiding or a rule not in the notes. Schools aren't named outside before the state has answered.

## What came out (07:12 AM, December 30, 2026)
- A held: in all 10,982 rows the points and the possible points add up.
- B failed: in 146,649 checked indicators no school's points differ from its rate by more than rounding. The only exceptions, 1,606 fitness scores, follow a step rule: half the points below 90% participation, a quarter below 70%, none below 50%. The formulas were found from the rows; the state's guide (tenth edition, October 2026), read afterwards, gives the same ones.
- C held: since 2017-18 all 5,343 school ratings of categories 1 to 3 follow from the score and the flags. In the two years before, the state used quartiles.
- D held: all alcohol taxes follow one rate per year, all sums are right; the beer rate falls from $7.20 to $6.00 a barrel in July 2023.
- E failed: New York's old job table and its insurance complaint table hold no slip; one year of complaint ratios is rounded more.
**Not planned, seen on the way:** since 2017-18 schools lost fitness points 711 times (of 5,530 school years) because too few students took the test, 1.5 points of the total score in the middle. In 40 cases the school would have been one category higher, if the untested students had done as well as the others.
No blind second count: the state's guide is the outside check of the formulas.
