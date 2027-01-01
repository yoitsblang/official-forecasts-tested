# We went through California's local books looking for something wrong. The money adds up. The tables have slips.

**In plain words.** We [told California's State Controller](199-pension-dip.md) that one of its pension numbers is off by $97 billion, and the office agreed. So we asked the next question: is that one slip, or is something wrong with these books? The Controller has a [public site](https://bythenumbers.sco.ca.gov/) with 102 tables on what every city, county and special district in the state takes in and spends. We downloaded all of them.

We didn't find any sign of cheating. We found books that fit together very well, and a few mistakes that sit in the tables, not in the money.

![State fuel money of 482 California cities, what the formula gives against what each city says it got](img/california-books.png)

**The best test we could think of.** The state hands out most of its street money from fuel taxes by population, so every city gets about the same per person. The cities write down what they got. If money went missing on the way, or a city made up its numbers, the two wouldn't fit.

Over eight years the formula gives $10.42 billion. The cities say they got $10.40 billion. Of 482 cities, 474 are within 15% and 451 within 5%. With the two mix-ups below put right, it's 476.

**The two dots that are way off** aren't missing money. In the Controller's table, Mountain View (about 82,000 people) and Mt. Shasta (about 3,300) have each other's population in 2016, 2018 and 2021 to 2024. So if you look up 2024, Mountain View spends $123,791 a person and Mt. Shasta $175. Really it's about $4,600 and $4,700. The same happened to Imperial and Imperial Beach in 2016, 2019, 2021 and 2023. The fuel money itself fits the right numbers, and that's how we know which is which. The state's own [population list](https://dof.ca.gov/media/docs/forecasting/Demographics/estimates/E-1_2026_Press_Release.pdf) has 86,944 for Mountain View and 3,145 for Mount Shasta in 2025.

**What else fits**
- The totals for each city, spending and income: we compared 10,998 of each with the detailed ledger. All the same, to the dollar.
- For counties, 1,308 of each. Income all the same. Spending is a little different for 21 counties in 2025, $27 million out of $138 billion. It looks like one table was updated and the other wasn't yet.
- Hotel tax and utility tax of the cities: 5,169 numbers, all the same but one.

**What doesn't**
- The pension number for 2016-17: $207.6 billion in one table, $304.8 billion in the other. Every year after that matches exactly.
- One line in the property tax table for 2008-09: $2.6 billion of voter-approved school taxes in a single city. The year before and the year after it's about $2.3 million. With one more line like it, it makes up 36% of that whole table for the year.
- A fresh one in the same table, for 2025-26: homeowners' tax relief on voter-approved taxes in one small county, $740 million over a handful of lines. The year before it was $67,000.
- **More and more cities hand their books in late.** 80 cities for 2018-19, 199 for 2024-25. That's 2 out of 5. Of the cities over 100,000 people it was 1 in 20 and is now 2 in 5. 21 cities were late all seven years.
- 27 special districts didn't hand anything in for 2018-19, and 59 for 2024-25. 36 districts skipped three years or more. Most of the ones that keep skipping are small, like cemeteries and small water districts.

**What others say.** The [State Auditor](https://www.auditor.ca.gov/wp-content/uploads/2025/09/2024-001.1-Report_faea2a.pdf) checks the Controller's own yearly report. For 2023-24 it found $6.1 billion of mistakes in one check of school money. The Controller says $5.2 billion of that was a single entry recorded twice, and that all of it was corrected. The auditor calls it weak controls. It doesn't say anyone did it on purpose, and neither do we.

**What this can't show**
- The cities, counties and districts fill in these reports themselves. If somebody writes the same wrong number everywhere, it adds up and we don't see it. This is not an audit.
- We also found 72 numbers over $10 million that jump by about ten times or more from the years around them. A jump can be normal, like a big loan paid off or a sale. For 8 of them the books show the matching move on another line. 5 more fit a loan on the [State Treasurer's list](https://debtwatch.treasurer.ca.gov/): three pension loans (Tulare County $251 million, San Luis Obispo County $137 million, Arcadia $90 million), one stadium loan that replaced an older one, and one district loan. The other 59 are open: we didn't check them against the places' own reports.
- We also tested if people often type one digit too many. If they did, jumps of exactly ten times would pile up. They don't: 56, where 75 would be normal by chance. So single slips happen, but we see no pattern of them.
- Late isn't the same as dishonest. A district that filed nothing may have closed.
- The tables don't show money moved between a city's own funds, so we couldn't test that.
- Not that the Controller hid anything. We can only see these mistakes because the office puts everything out in the open.

Data: all 102 tables as downloaded December 31, 2026. Our guesses are in the rules. A second program, written from the rules alone, got the same numbers, and it found the small county's line that we had missed. Code: [caaudit.py](../code/augur/caaudit.py) and [cachecks.py](../code/augur/cachecks.py), rules: [caaudit.md](../plans/caaudit.md), numbers: [caaudit_count.json](../results/caaudit_count.json).
