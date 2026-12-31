# About 30,000 small-business accounts pay at least half again as much for electricity as the usual price in their state

**In plain words.** In some states a shop can buy its electricity from an outside seller instead of the local utility. The federal government collects what each seller charged. Most small businesses with an outside seller pay about the same. But a few sellers charge far more, and they do it again the next year.

| Small-business accounts with an outside seller, 2025 | |
|---|---|
| States with such sellers | 13 |
| Accounts | 376,306 |
| **With a seller at 1.5 times the state's middle price or more** | **29,948** |
| What they paid on top of the middle price | **$58.1 million** |
| Per account | about $1,900 |

![Who was dear again](img/shop-electricity.png)

**Dear stays dear.** Of 24 sellers that charged 1.5 times the middle price in 2024, 21 did so again in 2025. Of the 130 others, only 10 did. So last year's price tells you a lot about next year's.

**We had seen this in Connecticut first.** There, one seller took about twice the utility's rate from 810 business accounts in 2025 ([finding 136](136-shop-power.md)). This count shows it isn't just Connecticut. In dollars, Ohio, New York, Illinois, New Jersey and Pennsylvania are ahead.

**Check your own bill in two minutes.** Find the line called "supply" or "generation" and the name next to it. If it isn't your utility, divide the dollars by the kilowatt hours. Then look up your utility's standard price for small businesses. If yours is much higher, ask the seller when you can leave and what it costs.

**What this doesn't say**
- The federal report counts accounts, not companies. A shop can have several.
- We don't know the contracts. A higher price can include green power or a price fixed for years.
- "Extra" means against the middle outside seller, not against the utility. In states with few sellers the middle rests on one or two of them.
- Texas isn't in here, because its sellers report in another way. Town and county buying groups are left out.
- We counted sellers whose business customers use under 50 megawatt hours a year on average. Small shops with big sellers are missing.

This isn't the first look at the subject. A [2025 study for Massachusetts](https://www.synapse-energy.com/sites/default/files/Overcharged%20-%20Suppliers'%20Retail%20Premiums%20are%20Inflating%20Massachusetts%20Electric%20Bills%2025-121.pdf) and others found that outside sellers often cost more. What we add is the count for small businesses across states, and how reliably a dear seller stays dear.

**Our forecast, written down on December 30, 2026:** when the report for 2026 comes out, late in 2027, at least 70% of the sellers that were dear in 2025 will be dear again, and at most 15% of the others. We're 75% sure. The count itself had no guess written before it.

Data: the federal [yearly electricity report, form EIA-861](https://www.eia.gov/electricity/data/eia861/), 2024 and 2025. A second program, written separately from the rules alone, got the same numbers and showed us that town buying groups had to come out. Code: [shoppowerus.py](../code/augur/shoppowerus.py), plan: [shop-power-us.md](../plans/shop-power-us.md), counts: [count.json](../results/shoppowerus_count.json).
