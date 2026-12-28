# Who spent millions in recovery money and has no federal audit on file for it?

**Written December 28, 2026.** A government that spends $750,000 or more in federal money in a year needs a "single audit" and must hand it to the [Federal Audit Clearinghouse](https://www.fac.gov) within nine months. (The limit is $1 million for years that began on October 1, 2024 or later.) The pandemic recovery money of 2021 counts. We put the Treasury's list of who got $10 million or more next to the Clearinghouse's list of audits.

![Recovery money spent since the newest federal audit on file](img/recovery-no-audit.png)

## What we found

- Of 1,943 cities, towns and counties with $10 million or more, **44 are far behind**: an audit they needed for 2024 or earlier isn't on file, and nothing newer is either. The last of those audits were due by September 30, 2025.
- Those 44 were given $1.43 billion. **They've spent about $858 million since the newest audit on file.**
- 24 of them are two or more years behind. The picture shows the 14 with the most money.
- York, Pennsylvania handed in its audit for **2020** in November 2026. East Cleveland, Ohio and two Arkansas counties, Saline and Jefferson, also have nothing newer than 2020. For Greer, South Carolina and Garfield County, Oklahoma we found no audit at all from 2016 on.
- It bunches up. Rhode Island has 3 of its 8 on the list and Arkansas 6 of 23. California and Texas together have 4 of 344. **Connecticut has none**, though [Stamford](82-stamford-federal-audits.md), Danbury and Hamden were still missing their 2025 audits.

Some are catching up. Mount Vernon, New York handed in 2021 in May 2026, and Faulkner County, Arkansas handed in 2022 in September 2026.

## Why it matters

These audits are the main check on whether the money was spent by the rules. The money has to be spent by December 31, 2026. For some places the auditors will be looking at purchases made three or four years earlier, by people who may have left.

The government's own watchdog, the GAO, [told the Treasury in December 2023](https://www.gao.gov/products/gao-24-106027) to review these audit reports regularly and on time. In 2026 its page still listed that advice as open. We found no public count of who is missing. In Plymouth County, Massachusetts a local newsletter, [Respectfully No](https://respectfullyno.substack.com/p/in-plymouth-countys-salary-lawsuit), wrote in November 2026 that the books haven't been audited since fiscal 2022.

## Forecast, sealed December 28, 2026

| | Chance |
|---|---|
| 8 to 17 of the 44 hand in a newer audit by March 31, 2027 | 80% |
| 15 to 27 of them do by June 30, 2027 | 80% |
| Plymouth County, Massachusetts still has nothing newer than fiscal 2022 on June 30, 2027 | 57% |
| Brockton, Massachusetts still has nothing newer than fiscal 2021 that day | 66% |
| York, Pennsylvania still has nothing newer than 2020 that day | 64% |
| East Cleveland, Ohio still has nothing newer than 2020 that day | 70% |
| Cleveland County, Oklahoma hands in fiscal 2023 or newer by then | 58% |

In the past, 40 to 61% of governments this far behind handed in something newer within six months.

## What this doesn't show

- **Not on file isn't the same as never audited.** Brockton, for one, has published ordinary financial audits up to fiscal 2025. Those don't replace the federal one.
- It says nothing about whether money was misused.
- The years come from the Treasury's figures. A government can report spending later than it happened. Burien, Washington and Coryell County, Texas reported $10 million in one go, so they may not have needed the audit in that year.
- Someone who filed under a very different name could be missing from our match. We looked up every name on the list by hand. Holyoke, Massachusetts is left out as unclear.
- States were left out, because some audit two years at once or each agency on its own.

## How we checked

The rules changed several times after our first look, and each change is written down in the plan. The numbers up to now were partly known when the rules were written, so this part is a description. The forecast was sealed before the outcome.

**Second count.** A separate AI helper got the rules and the raw files, without our numbers. It found three places we had missed. We had taken the city of Benton's audits for Benton County's, for one. We fixed the matching for everybody and counted again. Now both counts have the same 44 names and the same $857.9 million.

The [rules](../plans/recovery-no-audit.md), [all 44 and the totals](../results/noaudit_audit.json) and the [code](../code/augur/noaudit.py) are here. Sources: [U.S. Treasury](https://home.treasury.gov/policy-issues/coronavirus/assistance-for-state-local-and-tribal-governments/state-and-local-fiscal-recovery-funds/public-data), [Federal Audit Clearinghouse](https://www.fac.gov/data/download/current/). If you see a mistake, please open an issue.
