# The Connecticut town with the most new companies in 2026 is Glastonbury. 85% of them have the same address

**Found December 28, 2026.** Connecticut's business register has a town for every company. Counts of new businesses by town are made from it. By that count the top town this year isn't Stamford, Bridgeport or Hartford. It's Glastonbury, with about 35,000 people. We looked at why.

![New companies by town and the lead of the Hartford region](img/one-address.png)

## What we found

- From January 1 to December 27, 2026, 3,181 new companies gave Glastonbury as their town. **About 2,710 of them have one street address**, where an office rents out business addresses and handles mail.
- Without that address Glastonbury has about 470 and is number 25. Stamford is first with 2,660.
- The next busiest address in the state has 375 new companies this year. The three behind the leader have 14%, 11% and 7% of its number.
- It's growing. Of the companies that have this address today, 1,281 were registered in 2024, 1,774 in 2025 and 2,710 in 2026 so far.

## It changes the picture of whole regions

The state's data partner CTData [publishes new companies per region](https://www.ctdata.org/blog/connecticut-business-activity-trends/) from the same register. It reported in 2025 that the Hartford region had passed the Stamford and Danbury region: 10,447 net new companies against 8,536 in 2024.

We rebuilt those numbers from the raw files and came within about 1% (10,334 and 8,572). Then we took the one address out:

| Year | Hartford region's lead, as counted | Without the one address |
|---|---|---|
| 2018 | −267 | −438 |
| 2020 | 522 | 97 |
| 2022 | 2,002 | 1,222 |
| 2024 | 1,762 | 709 |
| 2025 | 2,302 | 769 |

**The Hartford region is still ahead. But by this count, one mailbox address makes up 60% of its lead in 2024 and 67% in 2025.** In 2021 and 2022 it was 39%. Without the four busiest addresses in the state (three are in that region, one is in Fairfield) the lead of 2024 shrinks from 1,762 to 468.

## What this doesn't show

- **It doesn't show that anyone did something wrong.** Renting a business address is legal and common, and many owners do it to keep their home off a public register. We don't name the address, the office or any company.
- It doesn't show where the owners really are. Some may well live or work nearby.
- The published numbers aren't wrong. They count what companies wrote down, and CTData says so.
- The register shows today's address. A company that moved is counted where it is now, so the older years are less sure. If about 170 of the companies had come to the address later from elsewhere in the region, its share of the 2024 lead would fall below half.
- **The lead depends on what counts as a stop.** The published numbers seem to leave out companies that the state itself closed for not filing reports. Counted in, the Hartford region's lead of 2024 is only 122, and without the one address the Stamford and Danbury region is ahead by 317. Without reinstated companies the address makes up 48.5% of the lead instead of 60%.
- The four busiest addresses are all outside the Stamford and Danbury region, so taking them out can only lower one side. As a fairer test we took the ten busiest addresses out of both regions: the 2024 lead is then 495.

## Why it matters

A town can look like a boom town, or a region can pull ahead, because of one mail room. Anyone who uses these counts to talk about growth, or to decide where help should go, should look at the addresses first.

## What would help

A mark in the public file for addresses that many companies share, or a second count without them.

## How we checked

The first count was made before the rules were written down, so this is a description and not a test of a forecast. The rules for the regional part were fixed after a rough look and before the careful count.

**Second counts.** Two separate AI helpers got the rules and the raw files, without our numbers. The first one checked the towns and found the same ranking. It also proved us wrong once: we had written that no other address has even a tenth as many new companies, and two do. The second one rebuilt the regions. It got a 2024 lead of 1,770 with the address, 713 without it, and 472 without the four busiest ones. It also found the points about closed companies and about the top ten addresses.

The [totals](../results/ctnewco_audit.json) and the [rules](../plans/one-address.md) are here. If you see a mistake, please open an issue.
