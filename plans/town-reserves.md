# F540. How much reserve money does a Connecticut town need?

Written 12:01 AM, December 30, 2026. Seen so far: only the column names of the state's table.

**Why.** Towns are told to keep two months of spending in reserve (the national finance officers' association says at least that much). Each town argues every spring about how much is enough. The table shows what the reserves of all 169 towns really did, so one can count how deep they fell.

**Data.** Municipal Fiscal Indicators, one row per town and fiscal year, 2014 to 2023 (data.ct.gov ej6f-y2wf): total fund balance of the general fund and total expenditures with transfers out.

**One case.** A town and a start year. The fall is the largest drop of the balance below its start within the next three years, divided by the start year's spending; zero if it never dropped. Years with a missing or zero balance are left out, and rows that don't fit (balance change against the reported net change by more than 2% of spending) are looked at by hand and counted.

**Practice:** starts 2014 to 2016 (years up to 2019). **Exam:** starts 2019 and 2020 (years up to 2023). The virus years brought federal money, so the exam may be easier. That's said next to the result.

**Guesses, with the chance from our own record**
A. In 90% of the exam cases the fall is 8% of spending or less, so about one month. (first size: 57)
B. The 90% number from practice protects 87% or more of the exam cases. (share: 55)
C. At the end of fiscal 2023 at least half of the towns held more than twice the practice number. (share: 55)
D. A town that fell in the three years before falls again more often than others, at least 1.3 times. (direction: 60)

**Limits.** Many falls are planned: a town pays for a roof out of savings instead of borrowing. A fall therefore isn't trouble, and a high balance isn't waste: it helps the credit rating and pays for storms. Ten years without a deep recession can't show what a deep recession does. No town is called careless or greedy.

## Practice and exam (12:02 AM, December 30, 2026)
Practice: 510 cases, 62% never fell below their start; 90% fell by 2.7% of spending or less. Exam: 340 cases.
- **A held.** The 90% number is 2.3%, about nine days of spending, far under 8%.
- **B held.** The practice number protects 91.8%.
- **C held.** At the end of fiscal 2023 the middle town held 19.5% of a year's spending. 97.6% of towns held more than twice the practice number, 94.1% even when only the unassigned part counts.
- **D failed,** the other way round. Towns that had fallen before fell again (by more than 2%) in 6.9% of cases, the others in 12.4%.

## The missing recession: a second test, written before its numbers were read
2014 to 2023 had no deep recession, so the answer above may be too rosy. The state's older yearbooks (PDF, fiscal 2003 to 2013) hold the same two lines per town. Starts 2007, 2008 and 2009, three years each. (Only Stamford's page for 2006 to 2010 was seen while looking for the lines.)
F. The practice number, 2.7%, protects fewer than 85% of these cases. (first size: 57)
G. The 90% number of these cases is 5% of spending or less. (first size: 57)

## The recession test (12:03 AM, December 30, 2026)
The yearbooks were read by position on the page: 170 rows each (169 towns and the City of Groton), and where two books share a year 679 of 680 balances are the same.
- **F held.** The practice number protects only 75.9% of the 510 cases that start in 2007, 2008 or 2009.
- **G held.** The 90% number is 4.9% of spending, about 18 days. The deepest fall of all was 12.5%.
Over five years from 2007 the 90% number is 7.1%.
So the answer from calm years was too rosy, and the recession answer is still far below what most towns hold today: the middle town 19.5%, against 10.6% in 2010. All together .77 billion, or 16.2% of a year's spending, twice the share of 2010 (8.1%).
One thing the numbers can't show: in a recession towns also raise taxes and cut spending to protect the reserve. Without that the falls would have been deeper.

## Second count (12:08 AM, December 30, 2026)
A second counter, from the rules alone, got the same numbers for every period (90% points 4.9%, 2.7% and 2.3%; 16.15% held in 2023; $1,065 million in 2010 and $2,774 million in 2023, with the City of Groton as a row of its own).
Its correction: "nine in ten towns" was wrong. These are cases, three start years per town. By town, with the worst of the three starts, 138 of 169 (82%) stayed within 5%, and the 90% point is 7.4%. So the middle town of 2023 holds 2.6 times that, not four times.
Also: leaving out the change of accounting rules in 2011 gives 6.2% by town, one case in ten lost more than 41% of its own reserve, and since towns raised taxes and cut spending, the fall is not the size of the shock.
