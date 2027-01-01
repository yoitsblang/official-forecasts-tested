# What a school bond costs to sell in California, and a question worth asking first

**In plain words.** When a school district borrows money by selling a bond, it pays advisers, lawyers, a rating agency, sometimes an insurer, and the bank that sells the bond. What's a normal price? The state collects these fees for every sale. We turned 1,674 sales since 2018 into a price table by size, and looked at whether it matters how the bond is sold.

![Fees by size of the loan, and interest by auction compared with a negotiated sale](img/school-bond-fees.png)

**The price table, 739 sales from 2022 to 2025**

| Size of the loan | Sales | Cheapest quarter paid under | Middle | Dearest quarter paid over |
|---|---|---|---|---|
| $1 to 5 million | 96 | 5.2% | 6.5% | 7.9% |
| $5 to 10 million | 81 | 2.6% | 3.2% | 3.7% |
| $10 to 25 million | 180 | 1.4% | 1.8% | 2.2% |
| $25 to 50 million | 163 | 0.9% | 1.0% | 1.3% |
| $50 to 100 million | 126 | 0.6% | 0.7% | 0.9% |
| over $100 million | 93 | 0.4% | 0.6% | 0.7% |

**What came out**
- **Small loans are expensive to sell.** Of a loan under $5 million, about one dollar in fifteen goes to fees. Above $100 million it's about one in 180. The table hardly changed between 2018 and 2025.
- **Fees well above normal add up to about $5.3 million a year.** That's what 110 sales paid beyond a quarter more than usual for their size, year, insurance and kind of sale.
- **The way a bond is sold goes with a bigger difference than the fees.** About 85% of the sales were negotiated with one bank. The others were auctions, where banks bid against each other. Auctions had 0.14 percentage points less interest in 2022 to 2025 (95% range 0.07 to 0.21), compared with bonds of the same month, rating, size and length. In 2018 to 2021 it was 0.20.
- **It also shows inside the same district.** 76 districts sold both ways since 2018. Their auctions came out 0.15 points lower, and lower in three out of four districts.

To give a feeling for the size: on a $50 million loan over 25 years at 4.2%, 0.14 points are about $48,000 a year.

**What it's good for**
- **Boards and bond oversight committees:** put your offer next to the table. If it's in the dearest quarter, ask which fee does it.
- **Before the vote:** [state law](https://california.public.law/codes/education_code_section_15146) has the board give its reasons for the method of sale and an estimate of the fees, in public. After the sale it has to show what it really cost. So "why not an auction this time?" is a question the board should have an answer to.

**What it doesn't show**
- **It's no proof that an auction would have saved a given district money.** Districts choose the method. Simple, strong loans tend to be auctioned, and difficult ones are negotiated for good reasons. We compared like with like as far as the list allows, but it doesn't show everything.
- Earlier research doesn't agree. [One study of school bonds from 2004 to 2014](https://hkubs.hku.hk/event/should-governments-prohibit-negotiated-sales-of-municipal-bonds) found 0.17 points less interest where state law pushes districts to auctions, but also that most districts negotiate when they may. [A study for the securities industry's trade group](https://www.sifma.org/research/white-papers/a-comprehensive-evaluation-of-the-comparative-cost-of-negotiated-and-competitive-methods-of-municipal-bond-issuance) found no general advantage for auctions.
- High fees aren't wrong by themselves. Insurance costs money and can lower the interest.
- In 2022 and 2024 taken alone, the gap could be chance.

**How we tested it.** Practice on 2018 to 2021, guesses written down, then 2022 to 2025 opened once. Of eight guesses, four held: the price of loans from $5 to 10 million, the $5 million a year, and both interest results. Four failed. The dearest quarter doesn't always pay one and a half times the cheapest. Auctions have neither lower fees nor clearly higher ones. And districts that paid a lot once do so again less often than we thought. We then tried to break the interest result with the market rate of the day, only plain tax-free bonds, the speed of repayment, only strong ratings, and without the biggest counties. For each of the two periods as a whole it stayed between 0.13 and 0.25 points. A second program, written from the rules alone, got the same number of sales, the same price table and nearly the same gaps (0.13 and 0.15).

That small loans cost more per dollar has been known since at least [a 2015 report](https://escholarship.org/uc/item/0qh2n6n3) by Marc Joffe. We found no newer price table by size. There may be one.

Data: [DebtWatch](https://debtwatch.treasurer.ca.gov/) of the California State Treasurer, downloaded January 1, 2027; fees as reported by the districts or their advisers. Code: [bondfees.py](../code/augur/bondfees.py), rules, guesses and all results: [bondfees.md](../plans/bondfees.md).
