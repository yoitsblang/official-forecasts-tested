# When a hired fundraiser asks for a charity, the middle campaign leaves it 32 cents of the dollar

**Found December 27, 2026.** Many charities hire companies to call, write or knock for them. In Connecticut those companies must register every campaign and report the money. The state puts it all in [one open file](https://data.ct.gov/d/q7t6-9q4w). It used to publish a yearly summary. We found none for recent years, so we counted.

![What the charity kept of each dollar, and what the contract promised](img/paid-fundraisers.png)

## What the file shows

5,899 money reports, most of them since 2010:

- **In half of them the charity kept 32% or less.** In three of four it kept less than half.
- **In 22% the charity got nothing or lost money.** The campaign cost at least as much as it brought in.
- **It has moved only a little.** Since 2022 the middle report is 36%, and 20% brought nothing or a loss.

This is an old problem. For 1997 the state found that charities got [slightly less than a third](https://www.philanthropy.com/news/phone-solicitors-keep-most-conn-proceeds/) of the money raised by phone. That was a share of all the dollars, so it is not quite the same measure.

Add up all the dollars and it looks far better: 72% reached the charities. That comes from one online donation platform, with 6 reports and 46% of all the money. Without it the share is 49%.

## The promise in the contract says very little

By law the contract must state [the least the charity will get](https://www.cga.ct.gov/current/pub/chap_419d.htm). **In 6 of 10 campaigns that is 1% or nothing** (3,148 of 5,182). Since 2022 it is 7 of 10. The state itself [warns donors](https://portal.ct.gov/DCP/Charities/Consumers-Frequently-Asked-Questions-About-Charities) that this number does not tell them what really reaches the charity. So the thing to look up is the money report of an earlier campaign, not the promise.

In 907 of 4,070 campaigns with a promise between 0 and 90%, the reported result was more than one point below it. In 818 of those the campaign simply lost money. One single campaign is 38% of the dollars missing.

## Gaps in the file

Of 5,889 campaigns that ended before September 2026, 456 have no money figures at all and 308 show zero raised. Reports are due 90 days after the end. An empty field in the public file does not prove that no report was sent.

## What this does not show

- **A low share is legal.** The Supreme Court struck down laws that set a minimum. A first letter to new donors often costs more than it brings, and later gifts from those donors are not in here.
- **The rest did not all go to the fundraiser.** Costs include printing, postage and whatever else the charity paid for the campaign.
- **This is not only Connecticut's money.** For a national campaign the [state's form](https://portal.ct.gov/dcp/-/media/dcp/pdf/campaignreportpdf.pdf) asks for national numbers, and the file does not say which ones are.
- It covers hired fundraisers only, not charities in general. Nobody audited the reports for us.
- We name no charity and no company.

**What went wrong on the way.** Our first count read a "1" in the promise column as 100%. It means 1%. We would have written that over a thousand charities were promised everything and got a quarter. A separate Claude, which had the raw file and the rules but not our result, caught it. After the fix both counts agree. (In 156 campaigns the promise is typed like 0.5. We read that as half a percent. If all of them mean 50%, the 6 in 10 falls by three points.)

Code: [`charity.py`](../code/augur/charity.py). Plan with all changes: [plan](../plans/paid-fundraisers.md). Numbers: [`charity_audit.json`](../results/charity_audit.json).
