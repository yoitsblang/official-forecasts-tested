# $5 billion was set aside in 2021 for people without a home. Five years later, 78 places haven't drawn a dollar of it

**Written December 28, 2026.** In March 2021 Congress gave states, cities and counties [$5 billion](https://www.congress.gov/crs-product/R48728) to house people who are homeless or close to it. The program is called HOME-ARP. We went through all 654 grants in the government's [public payment data](https://www.usaspending.gov/), which goes up to September 30, 2026.

![The largest places that haven't drawn anything](img/homeless-money-unpaid.png)

## What we found

- **31% of the money has been paid out:** $1.52 billion of $4.95 billion. The research service of Congress [counted 28%](https://www.congress.gov/crs-product/R48728) at the end of June 2026, so our number fits.
- **78 places with $305.9 million haven't been paid anything.** The largest are Philadelphia ($42.1 million), Milwaukee ($20.3 million), Harris County, Texas ($16.8 million), St. Louis County, Missouri ($13.3 million) and Austin ($11.5 million).
- **228 places with $1.2 billion have drawn 5% or less.** Up to 5% can be used for running the program before a plan is approved.
- Small places are further behind: 18% of the grants under $2 million show nothing, against 6% of those over $5 million.
- It isn't a hole in the data. 72 of the 78 places do show payments on their ordinary housing grants of 2021 to 2024.

### Connecticut

| Place | Promised | Paid out |
|---|---|---|
| State | $37,104,631 | $12,521,543 |
| Hartford | $5,250,443 | $1,553,674 |
| New Haven | $4,860,131 | $79,363 |
| Bridgeport | $4,678,144 | $33,837 |
| Waterbury | $3,253,242 | $0 |
| New Britain | $2,224,748 | $376,139 |
| Stamford | $1,593,430 | $0 |

Connecticut as a whole stands at 25%, below the country. Stamford's ordinary housing grants are untouched as well, which is [a finding of its own](96-stamford-home-money.md).

## What the places say

- **Milwaukee** is still choosing projects. It [took a second round of applications](https://city.milwaukee.gov/cdga/funding-opportunities) for shelters in June 2026 and reopened the one for rental homes on August 31, 2026.
- **Philadelphia** [says it asked for proposals](https://www.phila.gov/media/20260916125558/Annual-Action-Plan-Year-52-September-03-2026.pdf) in the year to June 2026 and will go on awarding money.
- **Waterbury** [gave notice in May 2026](https://www.waterburyct.org/filestorage/103431/106810/106812/FONSI_-_NOI-RROF_-_693_East_Main_05-20-2026.pdf) of a new building with a center for homeless people and 22 single rooms. $1.1 million of this money is meant for it.
- **Asheville, North Carolina** opened a round in March and [no builder applied](https://www.yahoo.com/news/us/articles/asheville-got-4-7m-prevent-131818347.html).

## What we don't know

- How much of the money is already promised to projects. A building is paid for while it goes up, so a place can have a finished plan and still show $0.
- What was paid after September 30, 2026.

Nobody has missed a deadline. The money can be used [until September 30, 2030](https://www.congress.gov/crs-product/R48728). What isn't used by then is lost.

## How we checked

The rules were written down before we pulled the national list. A second counter, who got only the rules, started over from the government's data. All numbers here came out the same to the cent. Of the 654 grants, 643 went to states, cities and counties, and 11 to firms that give them advice. All 78 without a payment are places.

As a test, the second counter set New York City's payments to zero in a copy of the data, and the count found it.

[All 654 grants](../results/homearp_places.csv), [the totals](../results/homearp_summary.json), the [rules](../plans/homeless-money.md) and the [code](../code/augur/homearp.py) are here. If you see a mistake, please open an issue.
