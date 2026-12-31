# F683. Two New York State sites and the word "Saint" (December 31, 2026)

**What we had already seen before this plan.** Study F681 (names sorted two ways) flagged New York's table of children in foster care (data.ny.gov hfc5-3hsu) for 2016. We compared it with the state's other site, the Kids' Well-being Indicators Clearinghouse (nyskwic.org). The two differ in 2016 and in 2015, for the same six counties. A second count from the rules alone (G349) found the same, plus a larger slip in the 2005 admissions and a wrong year in one column. So those are findings, not predictions.

**What is still open, written before looking.** The second site has 86 other topics by county (births, deaths, school, crime, poverty). We read all their years, one page a second, and test each year for the same slip: six counties (St. Lawrence, Saratoga, Schenectady, Schoharie, Schuyler, Seneca) carrying each other's numbers because "St." was filed as "Saint", or as in the state's county codes.

**Test.** For each topic and year, the distance (in logs) between the six counties' numbers and the same counties' middle value over the two years on each side, as shown and after moving back. A hit needs: at least 5 of 6 counties closer after moving back, the sum of distances less than half, and none of the 719 other orders better. Topics whose numbers are mostly under 10 are left out.

**Guesses.**
- A. At least one more topic has the slip in some year: 45%.
- B. If so, most often in 2015: 60%.
- C. Fewer than 5 topics have it: 80%.

**Before anything goes public.** My own program repeats the second count's results from the raw files. The slips are in the states' tables, not the counties'. No child's care changed.

## Results (December 31, 2026)
75 of 82 topics could be tested (1,981 topic-years). The slip is in foster care admissions (2015), discharges (2015) and children in indicated abuse reports (2015 and 2016). Guess A right, B right (three topics, all in 2015), C right. The first test looked only at years nearby and missed 2015 of the abuse reports, because 2016 is wrong too. A second comparison with all other years was added after that. The written test flags discharges and abuse reports but not the admissions, where another order fits a little better, so it can miss cases. The second count (G349) agrees on all of it and found the 2005 slip, the swapped pair of 2015 discharges and the column of 2017.
