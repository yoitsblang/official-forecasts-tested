# New York's tax-break projects: 99.5 percent of what was due is reported as paid, but the table can't prove it

**Counted December 30, 2026.** When a company gets a property tax break from an industrial development agency in New York, it usually agrees to pay part of the tax anyway. That payment goes to the county, the town or city, and the school district. Each agency reports every year what each project should have paid and what it did pay. We found no place that adds the two up for the whole state, so we did.

**For 2021 to 2024 the agencies reported $3.52 billion due and $3.50 billion paid. That is 99.5 percent.**

![Payments due from tax-break projects by year, with the small part reported as not paid](img/pilot-payments.png)

## The numbers

| Year | Due | Reported paid | Share |
|---|---|---|---|
| 2021 | $840.9 million | $831.8 million | 98.9% |
| 2022 | $855.5 million | $854.0 million | 99.8% |
| 2023 | $885.2 million | $883.4 million | 99.8% |
| 2024 | $933.7 million | $927.1 million | 99.3% |

- Of 12,277 yearly payments, 119 were clearly short: more than 5 percent and more than $1,000 under what was due. Together that is $20.9 million, and ten of them make up 78 percent of it.
- At least $4.9 million of the $20.9 million looks like typing, not missing money. In those three rows an amount due is the amount paid with one digit too many.
- Of the short part, about $15.6 million was due to towns and cities, $3.4 million to schools and $1.9 million to counties.
- About one in four projects that were short one year were short again the next.

## Why this is good news with a catch

In 97 percent of the rows the two amounts are exactly the same, down to the cent. Fifty-two of 101 agencies never report a difference of more than a dollar. That fits companies that pay their bills. It would also fit an agency that types the bill into both columns. The table can't tell the two apart, because it holds no receipts.

So the fair sentence is: agencies *reported* payments equal to 99.5 percent of what they *reported* as due. We asked the state's Authorities Budget Office on December 30 how the paid amount is filled in, and told it about eight amounts that look mistyped. It answered the same day: every figure is reported by the agencies themselves, the office has not checked them, and questions about a figure go to the agency that filed it. So the eight amounts are neither confirmed nor explained, and how the paid column is filled in stays open.

## An idea that didn't work

We also tried to find typing mistakes by looking for numbers that jump for one year and are one digit away from the usual size. It found 135 of them. Then we tried the same search on numbers with random digits, and it found just as many. A six-digit number has about 60 neighbors that differ by one digit, so one of them is nearly always close. We threw that list away.

What does work is stricter: the amount due turns into the amount paid *exactly*, to the dollar, by one digit. Chance gives that less than once in this table. It happened eight times.

## How we did it

Eight guesses were written down before the counts. Six held in the main count. In the digit test one held, and one met its number but means nothing, so we count it as a miss.

A separate AI agent counted everything again from the rules, without seeing our numbers, and got the same 99.46 percent and the same eight amounts.

The table is [Industrial Development Agencies' Project Data](https://data.ny.gov/d/9rtk-3fkw). The plan is in [`plans/pilotdue.md`](../plans/pilotdue.md), the programs in [`code/augur/pilotdue.py`](../code/augur/pilotdue.py) and [`digitexact.py`](../code/augur/digitexact.py). No company is named here, and short means the reported payment is below the reported amount due, nothing more.
