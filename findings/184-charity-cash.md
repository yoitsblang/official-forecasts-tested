# Almost a third of US charities with a million dollars in cash earned next to nothing on it

**In plain words.** Many charities keep their money simply in the bank. In 2024 a safe Treasury bill paid about 5%. We looked at every US charity with at least $1 million in cash and hardly any other investments, and worked out what that cash earned. For almost a third it was less than 1%.

| US charities with $1 million or more in cash and almost no other investments | |
|---|---|
| Charities, newest tax filing | about 21,850 |
| **Earned less than 1% on their cash** | **about 6,970 (32%)** |
| Cash they hold | **$36.7 billion** |
| Of these, earned nothing at all | about 2,600 |
| The middle charity of the whole group | 2.2% |

![Share under 1 percent](img/charity-cash.png)

**What it costs.** For the middle charity among the 6,970, getting 3.5% would bring about $71,000 more a year. That's a salary, or a lot of meals.

**It's a habit.** Of those under 1% in one year, 58% were under 1% again the next year. Of the others, 4% were. Charities did get better: of those whose year ended in December, 43% were under 1% in 2023 and 30% in 2024.

**Connecticut:** 100 of 266, with about $278 million in cash. At 3.5% they'd get about $9 million more a year together.

**What a treasurer can do.** Ask the bank three questions. What does this account pay today? Is there a money market or sweep account for the part we don't need this month? Is all of it insured, since the usual limit is $250,000 per bank?

**What this doesn't say**
- **Some of the cash is needed soon.** In Connecticut, 61 of the 100 hold less than half a year's income in cash. That's money for wages and rent. But it can still sit in an account that pays.
- Some banks give free services instead of interest. The tax form doesn't show that.
- Interest can be booked in another line. We read 15 random cases and found no sign of it in 14; one is open. If every bit of "other income" were really interest, about a quarter of the 6,970 would drop out.
- The money is top-heavy. The two largest, big health systems among them, hold about $6 billion of the $36.7 billion, and their cash may be pooled elsewhere.
- We only see the cash on two days, at the start and at the end of the year.

**Two of our three guesses were wrong.** Before counting we expected at least 40% to be under 1%, and at least 70% of them again a year later. It was 32% and 58%. The guess that Connecticut has at least 100 held, just barely. We first counted all kinds of nonprofits, then kept only charities, because credit unions and insurers book interest elsewhere.

We don't name any charity.

Data: the IRS's [yearly extracts of form 990](https://www.irs.gov/statistics/soi-tax-stats-annual-extract-of-tax-exempt-organization-financial-data), files of 2023 to 2025. Newest filing with a tax year ending June 2024 or later. A second program, written separately from the rules alone, got 21,833 charities and 6,969 under 1%; ours had 21,856 and 6,979. Code: [idlenon.py](../code/augur/idlenon.py), plan: [idlenon.md](../plans/idlenon.md).
