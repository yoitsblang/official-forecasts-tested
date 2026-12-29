# Small federal jobs like cleaning, trash and mowing: when the contract ends, a newcomer often gets the next one

*December 29, 2026. Public contract records only. Counted twice by separate programs; the second count corrected the first.*

A small firm that looks at federal work often hears that the old contractor always wins again. For everyday work on a site (cleaning, trash, guards, mowing, snow) we checked what happened after 7,535 contracts across the country ran out between October 2022 and March 2026.

![How often the old firm kept the job](img/federal-site-jobs.png)

## What we found

- **When the work clearly came up again, the old firm got it in 48.5% of cases.** So about half went to someone else.
- **It depends on how long the firm has been there.** With no earlier contract at that place since late 2015 it kept the job in 41 of 100 cases, with one earlier contract in 61, with two or more in 70.
- **Trash is the stickiest (65%), mowing and grounds the least (40%).** Cleaning is 46%, guards and snow about 50%.
- **Small jobs change hands most.** Under $25,000 a year the old firm kept 38%.
- **An end date alone says little.** The same kind of work at the same place, by the same agency and of similar size, started again around the end in 38% of cases, against 9% in other windows of the same length. For most of the rest we see no clear follow-on.

| Work | Contracts that ended | Came up again | Old firm kept it |
|---|---|---|---|
| Cleaning | 3,103 | 40% | 46% |
| Trash | 1,397 | 41% | 65% |
| Grounds | 1,952 | 37% | 40% |
| Guards | 698 | 31% | 50% |
| Snow | 385 | 27% | 50% |

## What we don't say

- **Not why the old firm lost or kept a job.** The records don't show whether it wanted the work again.
- **Not that every job is open to everyone.** Many are set aside for small or veteran-owned firms, or go to programs for workers with disabilities.
- **Not that the work ended where we found no follow-on.** It may have moved to a different code, size or contract type.
- "Again" means the same service code, agency and zip code, a yearly size within a factor of four, and a start between 60 days before and 120 days after the end. Nobody read the contracts one by one.

## How we got it wrong first

Our first count said the old firm keeps the job in 77% of cases, and in 92% after two earlier contracts. It counted every yearly order under one umbrella contract as a new win. It also read a placeholder for undisclosed holders as one firm. The second count caught both. With umbrella orders counted once, the two counts agree within half a point.

The rules and guesses were written before the exam years were opened. After the correction one of the four guesses holds, one fails and two are split: the table of chances we built is good at saying who keeps a job, but hardly better than one number at saying whether it comes up again.

A [2026 analysis of federal service contracts](https://www.govconwire.com/articles/yigit-guney-cleatus-federal-recompete-incumbent-win-rate-fy2026) reports in its headline that the old firm kept 58%. We couldn't read the full article. Ours is about small site work only.

[Results](../results/rebid_site_orders.json), the [rules](../plans/small-federal-jobs.md) and the [code](../code/augur/siteorders.py). Data: [USAspending](https://www.usaspending.gov). If you see a mistake, please open an issue.
