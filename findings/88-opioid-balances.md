# Opioid settlement money: 102 of 168 Connecticut towns report a balance that doesn't add up

**Written December 28, 2026.** Drug companies are paying Connecticut's towns for the damage opioids did. Once a year every town tells the state how much came in, how much it spent and how much is left. The state [publishes the answers](https://portal.ct.gov/dmhas/newsworthy/news-items/ct-opioid-settlement-advisory-committee). We took three of those reports and did the sum: last balance, plus what came in, minus what was spent.

![Towns whose reported balance is furthest from the sum](img/opioid-balances.png)

## What we found

- **From June 2024 to June 2026 the sum fails in 102 of 168 towns** by more than $100 and more than 1%. 53 report less than they should have ($2.02 million together), 49 report more ($2.04 million).
- **Watertown** had $140,694 in 2024. It received $80,857 more, reported spending nothing in either year, and now reports $0. The same report says the town "is currently evaluating best use for the funds". That leaves $221,551 without an explanation.
- **Avon** had $149,281 in 2025, received $27,973, spent nothing and reports $0. That's $177,254. A year earlier it wrote that the money had been set aside for a regional program, so the zero may mean "all promised". The report doesn't say.
- **West Haven** is $234,366 short over the two years.
- **The state's own totals skip towns.** The printed total for June 2026 is $17,936,471. The town lines add up to $18,164,675. The difference is exactly South Windsor and Vernon, whose balances were typed with a stray space ("138, 042" and "90, 161.79"). In the 2024 report it's New Haven's $598,997, typed "598.997.16". The 2025 total is right.
- **17 towns spent nothing in all three years.** 14 of them still report money, $786,531 together. Andover writes that it "has not received any funds" and is working on it with the national administrator. (The first report did show $10,000 for it.)
- **Hamden is the only town with no report for 2026.** Hartford spent nothing that year and holds $979,265.

**Stamford** adds up to the cent from 2024 on: $241,876 left. The very first report, of January 2024, is another matter. It gave Stamford $1,033,451 in total and the same amount as left. The next one, for June 2024, shows $282,804 received, all of it spent, and nothing left. The first number looks too high next to other cities. It may have been the total expected over many years. We've asked.

## Why it probably happens

Some towns seem to type what was left from this year's money, not from all of it. In 22 towns the 2025 balance is exactly that year's money minus that year's spending, so the older money dropped out. Several of them, such as Naugatuck, put it back a year later. In others, such as Plainfield and Woodbury, the balance wasn't lowered by what they spent. Interest may explain a few of the towns that report more.

The state's form could catch most of this by filling in last year's balance itself.

**What the state's office says (December 29, 2026):** the towns report these numbers themselves. The state doesn't oversee what towns spend, and the money doesn't pass through the state. The office will check the totals and update them as needed. Hamden is listed on page 14 of the 2026 report as not reporting.

## What this doesn't show

- **It doesn't show that money is gone.** A gap is a mistake in a report until shown otherwise. The towns' own books weren't checked.
- The first report (January 2024) covers a different stretch of time, so it isn't part of the count.
- The 2026 numbers are printed as pictures. We read them with software and checked them by eye. What came in matches the printed total to the cent. What was spent is $6.14 off, and we couldn't find out why.

## How we checked

The rule was written down before the count, but after we'd seen the summaries and Avon's line. Two of our four guesses were right: at least 20 towns off from 2025 to 2026 (68 are), and at least $500,000 short. Two were wrong. We expected 30 or more towns with no spending in three years (17), and town lines within 1% of the printed totals (4% off in 2024, 1.3% in 2026).

**Second count.** A separate AI helper got the reports and the rule, without our numbers. It found the same 102 towns, the same sums to the cent, and the same skipped towns. It also cleared up a mistake of ours: Marlborough's balance in 2025 is negative.

[All towns, all three years](../results/ctopioid_table.json), [the totals](../results/ctopioid_audit.json), the [rule](../plans/opioid-balances.md) and the [code](../code/augur/ctopioid.py) are here. The reports: [2024](https://portal.ct.gov/-/media/dmhas/publications/osac/osac-municipal-proceeds-report-pa-2392--2025.pdf), [2025](https://portal.ct.gov/-/media/dmhas/publications/osac/municipal-settlement-proceeds-report-2025-final.pdf), [2026](https://portal.ct.gov/-/media/dmhas/publications/osac/municipal-survey-responses-fy26-final.pdf). In March 2024 the [Hartford Business Journal](https://hartfordbusiness.com/article/many-ct-towns-cities-still-deciding-how-to-spend-opioid-funds/) wrote about the many towns that hadn't spent anything yet. We found nobody who had checked the sums. If you see a mistake, please open an issue.
