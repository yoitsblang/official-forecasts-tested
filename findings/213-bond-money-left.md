# 19 California school districts report more bond money left than their books hold

**In plain words.** When a California school district borrows money to build, it has to tell the state every year how much of it is still unspent. The state puts those numbers in a [public database](https://debtwatch.treasurer.ca.gov/). The same district also sends its whole set of books to the state's Department of Education. Two reports, two offices, one pile of money. So we checked them against each other for June 30, 2025.

![Each dot is a district: what it says is unspent, against its Building Fund](img/bond-money-left.png)

**What came out**
- **In most districts the money is there.** About 600 districts say they have $17.0 billion left. Their Building Funds, where this money normally sits, held $20.8 billion. Of the 357 districts that report more than $1 million, 95% don't claim more than the fund can cover, and three in four are within 25% of it.
- **19 districts say they have clearly more than the fund holds**, $481 million more together. Clearly means over 10% and over $1 million. If you also count their three other building accounts, 14 are left, with $356 million. If you leave out two or three funds that look like loan payments by their name, it's 17 districts.
- **The warning sign is a number that stands still.** Of the districts with a loan whose balance didn't move at all from one year to the next, 16% have such a gap. Of the others, 4%.

**The biggest gap, looked at closely.** One district's reports say $169 million is left. Its books say $17 million. Here the books are right: a state audit found that the district had spent over $355 million of that bond by the end of 2025, and the yearly reports only add up to about $180 million.

The reason can be read from the reports. What they call construction spending is the payment on the loan. Take away the loan money paid back that year, and the rest gets smaller each year by about 5% of what was paid back, just as interest does. So the buildings were paid for and never showed up as spent. We checked the other loans in the database for the same mix-up, leaving out loans passed on to private borrowers, and found no other district.

In a second district the fund held almost exactly the newest loan, sold about five weeks before. An older loan still shows $47 million, with nothing spent in the last year. That money looks spent too. The report just wasn't updated.

**What it's good for**
- **If you live in one of these districts:** the "unspent" number in the state's database isn't proof that the money is there. The district's yearly bond audit is the better source.
- **If you file these reports:** compare the total with Fund 21 before sending. It takes a minute. The next ones are due January 31.
- **For the state:** the two files can be compared by a small program each year.

**What this doesn't say**
- No money is missing, as far as we can see. In the two cases we could follow, the report was behind, not the books.
- For the other 17 we don't know which side is right. Money can sit with a trustee or the county, or in another account, and a loan sold in May may be booked later.
- The districts aren't named here. The state's office gets the list, so it can ask them first.
- The database starts with loans sold in 2017, and we can only see districts that filed. By the state's [own count](https://www.treasurer.ca.gov/sites/default/files/cdiac/DebtLine_June2026.pdf), about 61% of the yearly reports due came in.

**Guesses that were wrong.** We started out looking for old loans that nobody spends. There's less of that than we thought: of loans five years or older, about 2% is left ($1.9 billion, all kinds of public bodies). We also expected 20 or more districts with a gap, and other districts with the loan payment mix-up. Both wrong.

We looked for an earlier check of these reports against the school books and found none. There may be one.

Data: both files downloaded January 1, 2027. A second program, written from the rules alone, found the same 19 districts and the same sums. Code: [oldbonds.py](../code/augur/oldbonds.py), rules, guesses and all results: [oldbonds.md](../plans/oldbonds.md).
