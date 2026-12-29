# The government let its claims behind thousands of COVID loans run out. Then it filed them again

*December 29, 2026. Counted by two separate programs. The figures below are the ones both agree on. The Small Business Administration was written to the same day.*

In 2020 and 2021 the U.S. Small Business Administration (SBA) lent small companies hundreds of billions of dollars in COVID disaster loans. For loans over $25,000 it filed a public claim on the company's equipment, stock and unpaid bills. If the company fails, that claim decides who is paid first.

Such a claim [lasts five years](https://www.law.cornell.edu/ucc/9/9-515). The lender has to renew it in the last six months. If it doesn't, the claim ends. The lender can file a new one, but under the ordinary rules the new one counts only from its own day. Anyone who filed in between now stands ahead.

**In Colorado, where every filing is public, the SBA's claims on about 2,500 businesses ran out and were filed again months later.** The middle gap was 178 days. For more than 700 businesses it was over a year.

![Colorado: what happened to the SBA's claims after five years, and new claims by month](img/disaster-loan-claims.png)

## What the records show

| | Colorado |
|---|---|
| SBA claims filed from April 2020 to December 28, 2021 | 32,280 |
| Renewed in time | 21,361 (66%) |
| Ended by the SBA itself | 1,031 (3%) |
| **Ran out** | **9,888 (31%)** |
| New SBA claims since October 2025 | 3,032 |
| … of these filed on just three days | 2,917 |

The new claims came in three batches: 1,481 on November 24, 2025, 917 on August 11, 2026 and 519 on September 23, 2026. These aren't new loans. Each of the 2,500 businesses already had an SBA claim that had run out, nearly always from 2020 or 2021. The loans we could match by name come to at least $291 million when they were made.

For at least 336 of the 2,500 businesses, about one in eight, somebody else filed a claim after the SBA's first one and before its new one, and that claim still stands.

**Connecticut looks the same.** Its file drops a claim a year after it ends, so less can be seen. But 1,966 new SBA claims have appeared there since October 2025, nearly all on six days. At least 1,476 of them match a COVID loan that was already more than five years old, together at least $266 million when made. In at least 183 cases the old claim is still in the file, ended, with a gap before the new one.

## More are about to end

The next claims to end are those from the first half of 2022. By June 30, 2027 that is about 1,590 in Colorado and about 1,000 in Connecticut that haven't been renewed yet. That alone isn't late: the SBA usually renews about three weeks before the end. But for these there is still time.

The SBA knows the job is big. In March 2025 it [asked for a contractor](https://samdaily.us/archive/2025/03-March/09-Mar-2025/FBO-07364878.htm) who "must file timely and correct UCC continuation statements". By then the first loans were a month from turning five. We found no report that says claims ran out. There may be one.

## What we don't say

- Not that money was lost. We can't see what is still owed. The dollar figures are the loans as they were made.
- Not that all 9,888 were mistakes. About 7,400 weren't filed again. Those loans may be paid or written off, or the claim may have been missed. The files don't say.
- Not that the others in between will be paid first in each case. We can't see what their claims cover. Many may be for one leased machine, which often comes first anyway. The SBA also told [its inspector general](https://www.oversight.gov/sites/default/files/documents/reports/2025-08/SBA%20OIG%20Report%2025-23.pdf) that its claims mostly stand behind other lenders already.
- Not why it happened. We asked.
- Not that every new claim was right. Of the 917 filed in Colorado on August 11, 2026, the SBA cancelled 102 on October 19. About one new claim in ten has no older one under the same name.
- Not how many there are in the whole country. We looked at two states. A few of the claims belong to ordinary SBA loans.

## How we did it

The claims come from the open data of the [Colorado Department of State](https://data.colorado.gov/d/wffy-3uut) and the [Connecticut Secretary of the State](https://data.ct.gov/d/xfev-8smz), both as of December 28, 2026. The loans come from USAspending. We matched them by name, so some are missing. The loan file for Colorado stops at September 2021, which makes the dollar figure low.

We found this in Connecticut first. Then we [wrote down three guesses](../plans/disaster-loan-claims.md) before opening Colorado's records: new claims at least 5% of all the COVID claims (it was about 9%), at least 80% of them on ten days or fewer (96% on three), and at least 70% belonging to an old COVID loan (73%). All three held.

The second program also checked 15 random Colorado cases line by line. All 15 showed the same thing: an old claim, no renewal, the end after five years, then a new claim. No business is named here.

Run it yourself: `python -m augur.sbaliens get`, then `count`.
