# When a company says sales grew, check what happened to last year's number

**In plain words.** A yearly report shows this year's sales with last year's beside them. But last year's number can be a different one from what the company reported a year ago. Usually that's because it sold or closed a business since, and the rules say to take that business out of both years. We looked at how often this flips the direction. In 2,143 reports, sales were no higher than the number first reported for last year. In 168 of those, about 1 in 13, the report shows growth. The opposite, a rise that turns into a fall, happened in 8 of 6,659.

![Change in sales as shown, against the change from last year's first number](img/last-year-changed.png)

| | Reports | Flipped by the changed number | Share |
|---|---|---|---|
| Sales no higher than last year's first number | 2,143 | 168 now show growth | 7.8% |
| Sales no lower than last year's first number | 6,659 | 8 now show a decline | 0.1% |

In the middle case the report shows sales up 4%. Against last year's first number they are down 10%.

**This is mostly how the rules work, not a trick.** In 153 of the 168 reports there's also a line for businesses that were sold or closed. Taking such a business out of both years is required, and it's a fair way to see how the rest is doing. But it only ever makes last year smaller, so the flip nearly always goes one way. "Sales grew 4%" then means: what we kept grew 4%. The company as a whole got smaller.

**Is it a bad sign? We found no sign of that.** We compared each case with companies that showed the same growth and hadn't changed anything. A year later both groups had grown about the same (5.5% and 5.6% in the middle), and about as many had shrunk (25% and 23%).

**We tried to make it go away**
- Split the companies into two halves: 8.7% and 7.0%.
- Years to 2017: 11.4%. Since 2018: 5.5%. So it has become rarer. In 2014 the rules were changed so that fewer sales of a business count.
- Only clear cases, down by more than 1% but shown as up by more than 1%: 135 of 1,892. The opposite: 7 of 6,355.
- For operating profit it's 77 against 26. For net profit it's 13 against 9, which is too close to say anything.

**What it's good for**
- **Reading a report:** look up last year's report and compare its number with the one shown now. If they differ, look for "discontinued operations" or "recast" in the notes.
- **For anyone who works with company data:** a growth rate can come out with the wrong direction if you take two years from two different reports. [One project](https://github.com/fionamaruijie/recast) shows how that happens.

**What's already known.** That last year's numbers get changed is well known. [One study](https://www.quantivexresearch.com/research/rewritten-histories) counted it for net profit: about 7% are changed later, and 56% of the changes go down. [Others](https://digitalcommons.memphis.edu/facpubs/10880) looked at how sold businesses are used to make profits look better. We searched for a count of how often sales growth exists only because of the changed number, and found none. There may be one.

**What this doesn't say**
- No company did anything wrong. We name none.
- These are 785 American companies we had data for, many of them large. They weren't drawn at random, and most still exist. So 1 in 13 is for these, not for every company.
- We only compare numbers filed under the same label in both reports. When a company changed the label, we left the year out. That happened a lot in 2018, when the rules for sales changed.
- A few of the changes come from mergers, corrected mistakes or the new rules for sales. We left out plain typing slips, such as thousands instead of millions. In one of the 168, probably two, and in one of the 8, the number itself didn't change, only what the company put under that label.

Data: yearly reports (10-K) in the [SEC's company facts files](https://www.sec.gov/search-filings/edgar-application-programming-interfaces), as saved December 18, 2026. A second program, written from the rules alone, found the same 168 and 8 (it counted 8,820 reports instead of 8,802, because it treats zeros a little differently). Code: [lastyear.py](../code/augur/lastyear.py), plan: [lastyear.md](../plans/lastyear.md), numbers: [lastyear_count.json](../results/lastyear_count.json).
