# Do most restaurants close within a year? Not in Connecticut: 85 percent still have their permit

**Counted December 30, 2026.** Many people say that most new restaurants are gone after a year. Banks, landlords and people with a dream decide by sentences like that. Connecticut publishes the first and last day of every state license, so we could check it, and compare restaurants with other trades.

**Of 2,769 restaurant liquor permits that began between 2012 and 2021, 85 percent were still in force after one year, 63 percent after three and 48 percent after five.**

![Share of new licenses still in force after three years, by trade](img/trade-survival.png)

## Trade by trade

| Share still licensed after | 1 year | 2 years | 3 years | 5 years | Licenses |
|---|---|---|---|---|---|
| Package stores | 96% | 90% | 85% | 73% | 931 |
| Gas stations | 96% | 88% | 82% | 71% | 1,094 |
| Major contractors | 92% | 80% | 73% | 62% | 1,353 |
| Groceries selling beer | 89% | 80% | 69% | 55% | 750 |
| Restaurants with a full bar | 87% | 75% | 66% | 51% | 2,068 |
| Frozen dessert shops | 88% | 71% | 61% | 48% | 860 |
| Bakeries | 88% | 73% | 61% | 46% | 2,903 |
| Cafes and bars | 81% | 68% | 59% | 44% | 1,092 |
| Home improvement companies | 83% | 67% | 58% | 45% | 18,855 |
| Restaurants with beer and wine only | 82% | 68% | 55% | 39% | 701 |
| Homemaker and companion agencies | 82% | 64% | 54% | 43% | 1,292 |
| New home builders | 87% | 66% | 52% | 36% | 3,265 |

The top and the bottom of this list are solid. In the middle, a point or two means nothing. Don't compare the first-year column between trades: some licenses run two years, so hardly anybody can drop out in the first.

Taken together, restaurants fall off faster than package stores, about as fast as bakeries, and more slowly than companies that repair or build homes.

This fits older work. [A 2014 study](https://arxiv.org/abs/1410.8603) of 81,000 restaurants in the western United States found that 17 percent of independent ones closed in their first year.

## What "gone" means here

- **An ended license isn't a failed business.** The place may have been sold, moved, or changed its legal form. One in five ended full-bar permits, and six in ten ended package store permits, were cancelled because a new permit replaced them.
- **A new license isn't always a new business.** About one in five new full-bar permits followed one with a similar name at the same address.
- **Restaurants without alcohol aren't in the table.** They may do better or worse.
- Some owners stop and say nothing. Their license runs on until its last day.

## The four months that nearly fooled us

In spring 2020 the governor gave every on-site liquor permit [four extra months](https://portal.ct.gov/-/media/Office-of-the-Governor/Executive-Orders/Lamont-Executive-Orders/Executive-Order-No-7W.pdf). In the table, these permits simply end four months later. That pushed many over the next yearly mark, and newer restaurants seemed to last longer than older ones. With the four months taken off again, that difference is almost gone: 65 percent for permits from 2012 to 2016 and 67 percent for those from 2017 to 2021.

Our first count missed this. The second one, by a separate AI agent that saw only the rules, found it. The table above has the correction.

## How we did it

We used the state's [license table](https://data.ct.gov/d/ngch-56tr). A license counts as still there if it is active today or ended after the mark in question. Five guesses were written down first. Four held and one couldn't be decided.

We left out trades with few licenses, many missing dates or a change in the law. The plan lists them: [`plans/tradelife.md`](../plans/tradelife.md). The program is in [`code/augur/tradelife.py`](../code/augur/tradelife.py).
