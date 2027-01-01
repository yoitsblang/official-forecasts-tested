# In 2027 about $25 billion of California's public loans can be paid off early for the first time. For most small districts it isn't worth it yet

**In plain words.** When a city or school district borrows, it usually can't pay the loan off early for about ten years. After that it may swap it for a cheaper one, like refinancing a house. The state's yearly reports with the amounts still owed start with loans sold in 2017. So 2027 is the first year in which a whole class of loans opens up and we can look at each one. We estimated for 480 of them whether a new loan would be cheaper after all fees.

![Amount that opens up by month, and the share of loans where refinancing would pay](img/refinance-2027.png)

**What came out**
- **626 loans with a normal ten-year date open up in 2027.** The 555 with a report owed $26.6 billion in June 2025. The busiest month is August, with about $10 billion.
- **At today's rates, 74 of the 480 loans we could estimate would save 3% or more after fees,** together between $520 and $660 million in today's money. If interest rises by half a point, little is left (under $190 million). If it falls by half a point, it doubles. 3% is a common rule of thumb for when the trouble is worth it.
- **Size decides.** Of loans over $100 million, 60% would reach 3%. Under $25 million it's 4%, because the fees eat it up ([finding 215](215-school-bond-fees.md)).
- **Schools and colleges:** 17 of 248 loans, about $40 to $50 million together.

**What it's good for**
- **Your town or district:** [the list](../live/refi2027/loans.csv) shows for each loan the first payoff date, what was owed, and the rate a new loan would have to beat ("worth it below"). If somebody offers a refinancing, compare the offered rate with that number, and ask what the saving is after every fee.
- **If rates fall,** the list shows who should look first.
- Since 2018 federal tax law no longer lets a town swap most loans early with a new tax-free one. It has to wait until about 90 days before the payoff date. So for an August date the work starts in spring.

**How good is the estimate?** The state list doesn't say what interest the old loan pays out, so we work it out from the price, the true cost and the speed of repayment. Against four real loan papers it was 4.16 instead of 4.12%, 4.55 instead of 4.55%, 4.63 instead of 4.48%, and 4.24 instead of 3.94%. So it runs a bit high, by 0.12 points on average. If it's 0.15 points too high everywhere, 64 loans are left and the saving is $520 million.

**How we tested it.** We asked the same question as of June 2024: who would save 3% or more? Of those 38 loans 4 were refinanced in the next twelve months, 10.5%. Of the other 404 it was 4, or 1%. So the estimate points the right way, but with eight cases that's thin. It also shows that most towns with a saving on the table didn't take it within the year. They can have good reasons, such as waiting for a better rate. A second program, written from the rules alone, got the same loans and the same test result. For 2027 it got 71 loans instead of 74 and the same total within 1%, because it rounds the years differently.

**Sealed for later:** the list with its yes and no marks is fixed today. Our claim is that the 74 loans marked yes are refinanced at least three times as often as the others by June 30, 2028. We'll score it in early 2029, when those reports are in.

**Where it falls short**
- It looks at each loan as a whole. A district can also swap only the expensive part, which can pay off when the whole doesn't.
- The new rate is what similar loans cost in 2026. For a single loan it's off by about half a point, which is enough to turn a yes into a no. Use the list for a question, not for a decision.
- Loans sold before 2017, bank loans and loans with unusual dates aren't in it.
- We changed one thing after the test: at first we assumed even repayment, and the real loan papers showed that this made the old interest too high.

That towns refinance late, or at a bad moment, is known from earlier research. We found no open list like this for California. Banks and advisers surely have their own.

Data: [DebtWatch](https://debtwatch.treasurer.ca.gov/) of the California State Treasurer, downloaded January 1, 2027, and ten-year Treasury rates. Code: [refiwave.py](../code/augur/refiwave.py), rules, guesses and all results: [refiwave.md](../plans/refiwave.md).
