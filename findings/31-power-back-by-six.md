# "Estimated restoration: 6 PM." Is the power back by then?

**In plain words.** When the lights go out, the power company's map shows a time when they should be back. We followed 123,763 unplanned outages at Pacific Gas and Electric (PG&E, northern California) from January 2021 to April 2022, in copies of its outage map taken about every ten minutes, and compared the first time shown with what happened.

- **The first time is right for 84% of customers.** The company speaks of "more than 91%". By its own rule we get 91% too. That rule gives the company a second try, see below.
- **But only two of three outages are completely over by then.** A big outage comes back section by section. When 1,000 or more customers are out, 90% of them are back by the first time, and in about half of these outages someone is still waiting.
- **Small neighborhood outages do worse:** with 2 to 99 customers out, 70% are back by the first time.
- **A new time is no safer than the first.** When the time was moved, 57% of the outages were over by the second one. 95% of the moves go later.
- **The warning comes late.** Of the outages that ran over, 57% got a new time before the old one had passed, 26% only afterwards, 17% never. The middle one came ten minutes before the old time ran out.

**What to count on.** Take the wait the map promises, from now to the time shown. Share of customers who are back (outages with more than one customer):

| | All sizes | 2 to 99 customers out |
|---|---|---|
| after half that wait | 61% | 44% |
| at the time shown | 84% | 70% |
| after twice the wait | 94% | 86% |
| after three times the wait | 97% | 92% |

So if it is noon and the map says 3 PM, most people are back well before. To be nearly sure, plan until 9 PM.

**If the time has passed and you are still in the dark:** half get power within two more hours, 69% within four, 84% within eight, 91% within twelve.

![Share of customers whose power was back in time: 84% by the first time shown, 91% by the company's own measure, 96% by the last time shown](img/power-back-by-six.png)

**What this does not say.** It is one company, up to 2022. "Back" means the map no longer counts the customer; we can't see your switch. **If someone in the house depends on powered medical equipment, plan for the long end, not for the time on the map.**

## Where 91% comes from

In December 2025 PG&E's chief operating officer spoke of ["more than 91% accuracy systemwide"](https://sfstandard.com/2025/12/22/san-francisco-blackout-what-we-know-pge/). How that was counted was not said. An [earlier report to the regulator](https://www.cpuc.ca.gov/-/media/cpuc-website/divisions/safety-and-enforcement-division/documents/epss-reports/epss-december-monthly-metric-summary-20230127.pdf) (page 5, for one kind of outage) explains the company's measure: customers restored before the automatic time **or within two hours of the first time set by hand**.

| Counted this way | Customers | More than one customer out | 2 to 99 out |
|---|---|---|---|
| Back by the first time shown | **84%** | 84% | 70% |
| The measure from that report | 91% | 91% | 83% |
| Back by the last time shown | 96% | 97% | 91% |

So the figure is believable, and it is a fair way to judge the crews' own estimates. It is just not what a family reads on the map: when the automatic time passes and someone sets a new one, the first is forgotten. The last time shown is nearly always right for a simple reason: it is moved until it is.

## By size

| Customers out | Outages | Customers back by the first time | Nobody left waiting | More than 2 hours late |
|---|---|---|---|---|
| 1 | 94,694 | 75% | 76% | 12% |
| 2 to 99 | 23,064 | 70% | 67% | 21% |
| 100 to 999 | 4,840 | 77% | 60% | 29% |
| 1,000 or more | 1,165 | 90% | 53% | 38% |

The last two columns count whole outages and follow a changed number but not being swallowed by a bigger outage, which is why the first line differs by a point. The first time is nearly always set by a computer (94%), about three hours ahead, whatever the size.

It is also rarely the hour: 20% of outages with more than one customer ended within an hour of the time shown, a third more than two hours before it, 23% more than two hours after.

## Can it be done better?

A little. We forecast how long each outage would last from what the map itself shows (promised wait, place, customers, hour, how many other outages are open, how the last day went). The error was 7% below a plain table of what usually comes of such a promise, 8% for outages with more than one customer. The middle miss was 0.9 hours, the map's 1.9. Most of that comes from simply expecting less than the map says for small outages: the plain table gets to 1.0.

## The test

The rules were [written down](../plans/power-back-by-six.md) before any time was compared. We practiced on June 2019 to December 2020, wrote eight claims about whole outages, then opened 2021 and 2022 once.

| Claim | Result | |
|---|---|---|
| More than one customer: 58 to 70% over by the first time | 66% | held |
| 1,000 or more: 45 to 62% | 53% | held |
| One customer: 69 to 79% | 76% | held |
| Late ones over within two more hours: 28 to 45% | 34% | held |
| A second time holds less often than a first | 57 against 66% | held |
| Our forecast is at least 3% better than the plain table | 7 and 8% | held |
| Its middle miss is at most 65% of the map's | 47% | held |
| February to April 2024, one customer: 60 to 85% | 85% | held, at the edge |

**The share of customers was not among the claims,** and our first count of it was wrong. It took an outage as late for everybody when it was late for anybody, and gave 58%. A second, separate count from the raw files, made without seeing our numbers or code, showed that large outages shrink long before they end. The numbers above follow each customer count from copy to copy. The practice years give the same picture: 83% by the first time, 90% by the company's measure.

**What the second count confirmed.** With the same rule for outages that change their number it found 65% where we have 66% (more than one customer), 76% where we have 76% (one), 51% where we have 53% (1,000 or more), 57% for second times and 95% of moves going later. It also found that outages are swallowed by bigger ones nearby. Following those too, 63% of outages with more than one customer were over by the first time, still inside the claim.

## Details

- **Data:** [simonw/pge-outages-pre-2024](https://github.com/simonw/pge-outages-pre-2024), 66,011 readable copies of the outage list, June 2019 to April 2022 with gaps (the largest in our test: late June to early November 2021), and [simonw/pge-outages](https://github.com/simonw/pge-outages) for 2024, which holds only outages shown at a single point. Thanks to Simon Willison for keeping them.
- **Over:** between the last copy with the outage number and the first without it; we take the middle. The two ends give 63 and 68% of outages instead of 66%, and 83 and 85% of customers instead of 84%.
- **Followed on:** when a number leaves the map, its customers often go to a new number a few steps away, or into a bigger outage. We follow both. If customers also moved to other numbers wherever that is possible, the share back by the first time would be 83%.
- **A falling count** can also be a better estimate and not power coming back. We can't tell the two apart.
- **Storms:** outages blamed on weather often got no time at all, so this is mostly about ordinary days.
- **Left out:** planned work, shutoffs for fire weather, outages that came onto the map more than an hour after they began, and first times less than 30 minutes ahead.
- **Set by hand:** the archive has a field for the automatic time; when it is empty we take the time as set by hand. That is our reading, not the company's.
- Code: `poweron.py`, `poweron3.py` (customers), `power_chart.py`.
