# F698. California: borrowed money that still isn't spent
Written 11:37 AM, January 01, 2027, before any balance was opened.
**First idea, closed.** "Does every loan on the Treasurer's list show up in the city's books?" can't be tested for recent years: the Controller's public city ledger has lines for new loans only from 2003 to 2016, none since 2017. Seen in the line names; no amount was compared.
**Question now.** Since January 21, 2017 every public body in California that sells debt has to report each year how much of it is spent (Government Code 8855(k), yearly debt report, due January 31). How much money borrowed five or more years ago was still unspent in the newest report? People pay interest on it the whole time.
**Seen before.** The state's own summary for 2023-24 (read today): $426.7 billion of proceeds in the reports, $355.9 billion spent; school districts have the largest amount left; about 61% of reports came in. That summary goes by type of issuer. We saw nothing there about the AGE of the unspent money. Column names of two datasets on debtwatch.treasurer.ca.gov (yearly reports; spending by fund). No balance seen.
**Data.** The site's own full export of "adtrs", "adtr-expend" and the loan list, downloaded January 1, 2027.
**Count.** Loans marked sold, not conduit debt (that's private borrowers' money). Age = June 30 of the report's year minus the closing date. Newest report year with nearly complete filing = 2024-25 (due January 31, 2026). Unspent = the balance at the end of that year, by fund.
**Ordinary reasons, taken out first.** Reserve funds have to stay until the loan is paid off: any fund with "reserve" in its name (also DSRF, debt service, capitalized interest, escrow, refunding) is not counted as unspent project money. Programs that lend money out again. Balances of a few dollars: under $100,000 not counted in the number of loans.
**Slips.** A balance that hasn't moved for three reports or more, a balance larger than the loan, or an end that doesn't equal start minus spent: counted apart. Every loan over $50 million in the result is looked up by hand in an outside paper (the district's bond audit) before a claim.
**Claims, with our chance**
A. Project money from loans five years old or older adds up to $3 billion or more: 50%.
B. School districts (kindergarten to grade 12) hold the largest part of it among the types: 60%.
C. At least 10% of those old balances (by number, over $100,000) didn't change at all over the last two reports: 65%.
D. At least 20 loans are ten years... not possible, reports start with sales of 2017. Instead: at least 50 loans sold before July 2019 still have a quarter or more of their project money: 50%.
E. At least 1 in 50 reports has an end that doesn't equal start minus spent by over $1,000: 45%.
**What it can't show.** Why the money waits (permits, lawsuits, the pandemic, plans in phases), and not that anybody did something wrong. The federal tax rule expects most of the money to be spent within three years, but a slower project isn't by itself a breach. We name no district in public; the office gets the list.
**Before going public.** Blind second count, search for earlier work again.

## First count (11:43 AM, January 01, 2027)
54,900 yearly reports, 9,970 of them for 2024-25. Not conduit: 8,180 reports, $58.9 billion unspent, $47.3 billion of it project money. Five years or older: 3,246 loans, 240 with more than $100,000 of project money left, $1.88 billion (about 2% of what they started with).
A failed ($1.88 billion, not 3). B failed (joint authorities $516 million, school districts $381 million). C held: 85 of 240 balances didn't move from 2024 to 2025, $0.87 billion; 62 didn't move over three reports. D failed (39). E failed (0 of 46,037; the site adds it up itself).
So old money is mostly spent. What's left is the question whether the balances that never move are real.

## Second part, written before any school ledger was opened: do the balances exist?
Every California school district sends its books to the state's Department of Education (SACS files, year 2024-25). Bond money for buildings sits in Fund 21 (Building Fund). Test for each school district (K-12; joined by name and county): all project money that its general obligation bond reports call unspent on June 30, 2025, against the ending balance of Fund 21 on the same day. If the reports claim more than the fund holds, by over 10% and over $1 million, one of the two is wrong.
Ordinary reasons: a bond fund kept with a trustee or in another fund (35, 40, 49); charter schools; sales closed in the last weeks of June; money lent between funds. So we also compare with Funds 21 + 35 + 40 + 49 together (the kind reading).
F. At least 20 districts claim more than Fund 21 holds (10% and $1 million): 60%.
G. Even in the kind reading at least 10 do: 50%.
H. Among districts with a balance that hasn't moved for two reports (over $100,000), the share with such a gap is at least twice that of the others: 60%.
I. The sum of all reports is within 15% of the sum of Fund 21 for the same districts: 45%.

## Result of the second part (11:57 AM, January 01, 2027)
609 issuers, first joined wrongly for four pairs of districts that share one set of books (the state's list calls them "Common Administration District"). Joined again: 604, 597 with books. The four pairs then agree with the reports to within 1 to 7%, which shows that the comparison works.
Reports say $17.02 billion, Fund 21 holds $20.82 billion, kind reading $30.52 billion.
F failed after the repair: 19 districts (before it 21), gap $481 million. G held: 14, $356 million. H held: 15.9% of 44 with a balance that hasn't moved, 3.8% of 313 others. I failed: 18% apart.
**Largest gap by hand (district kept out of public text).** Reports: $169.4 million left. Fund 21: $16.9 million. The district's oversight committee (local paper): about $17 million. A report of the California State Auditor from 2026: over $355 million of this bond spent by December 2025; the reports add up to about $180 million. So the reports are wrong, not the books. Why: in the reports the yearly "construction" spending is the loan's own payment. Example: 2024 spending $6,146,713.50, principal paid $3,470,000; 2025 $6,381,987.50 and $3,890,000. The rest ($2,676,713.50, then $2,491,987.50) falls by about 5% of the principal paid, as interest does. Second loan of the same district: rest 5,107,226, then 5,082,926, a fall of 24,300 = 5.0% of the 485,000 paid.

## Third part, written before counting: how many loans report their own payments as spending?
Rule: not conduit; spending of the project funds in a year minus the principal paid that year = rest. The rest looks like interest if it's 2% to 6% of the balance owed at the start of the year and moves from one year to the next by a factor of 0.80 to 1.02. A loan counts if that is so in three reports in a row (two steps) or more, and the spending is over $100,000 each year. Loans whose spending lines only name debt service or interest are left out (that is honest labelling).
Check against chance: the same rule with the principal payments shuffled among loans of the same size group.
J. At least 20 loans fit: 50%. K. At least 10 different public bodies: 50%. L. Shuffled, fewer than a fifth as many fit: 75%. M. Their reports together still show at least $100 million unspent for 2024-25 (beyond the first district's): 35%.

## Result of the third part (11:58 AM, January 01, 2027)
Only 2 loans fit, both of the first district (5 and 6 reports in a row; $121 million still shown as unspent). Shuffled: 0 to 2. J, K, M failed, L can't be judged with so few. So paying the loan and calling it construction isn't a habit in California; it's one district's reports (a third loan of the same district has only two such years so far).
What the other gaps have in common is simpler: a report with no spending entered at all (the balance is carried over unchanged).
Second count G361 by a helper with the rules only.

## Second count G361 (12:05 PM, January 01, 2027)
A helper with the rules only, own code and own joining: 614 issuer names, 603 entries in the books, none left over. $17.03 billion, Fund 21 $20.83 billion, all four funds $30.58 billion. 19 districts over, $480.9 million; 14 in the kind reading, $356.1 million; 7 of 44 with an unmoved balance (15.9%), 12 of 314 without (3.8%). The same as ours.
Its remark: our list of left-out funds misses names like "interest and sinking", "tax collection" and "repayment". Without those: 17 districts, $465.5 million, kind 12, $343.1 million. Both numbers go on the page.
