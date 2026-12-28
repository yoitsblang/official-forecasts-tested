# New York schools held $811 million more in savings than the law allows. Some of their voters were told otherwise

**Written December 28, 2026.** In New York a school district may keep savings that aren't set aside for anything, but only [up to 4% of its budget](https://newyork.public.law/laws/n.y._real_property_tax_law_section_1318). What's above that is supposed to go toward lowering the school tax. Before every budget vote in May, each district estimates its number on a [public report card](https://www.p12.nysed.gov/mgtserv/propertytax/). We compared those cards with what the districts later [reported to the State Comptroller](https://wwe1.osc.state.ny.us/localgov/findata/financial-data-for-local-governments.cfm).

![Savings above the limit, and the example of Norwich](img/four-percent.png)

## What we found

- **242 of 662 districts were over the limit on June 30, 2025**, by $811 million together. One district, Brentwood on Long Island, holds $106 million of that. The middle one is $1.6 million over.
- **185 districts were over on all four dates we checked**, June 2022 to June 2025.
- **213 of the 242 still raised their school tax for 2025-26**, by $90 million together. In 180 of them the money above the limit was bigger than the whole raise. That money can only be spent once, though, and a tax raise stays.
- **81 districts had estimated 4% or less** a few weeks earlier and then ended up over. Most of them (66) gave a number over the limit on the next card.
- **11 others wrote the old number again.** The next card has a line for the final June 2025 amount. Theirs repeats the estimate, to the dollar or one dollar off, while their report to the Comptroller shows they were over. We found the audits of eight of them. All eight say over.

## An example: Norwich

The city school district of Norwich, in Chenango County, is the clearest case, because its own auditor wrote it down.

| | Card for the next vote says | [Auditor](https://app.fac.gov/dissemination/summary/2025-06-GSAFAC-0000404694) says |
|---|---|---|
| June 30, 2024 | $1,894,221 (4%) | $8,820,331 (18.6%) |
| June 30, 2025 | $1,972,582 (4%) | $12,716,581 (25.8%) |

The auditor's report for 2025 is dated October 15, 2025. The card came out the next spring. The auditor also wrote that the district is "not in compliance" with the 4% law, for the second year.

To be fair to Norwich: the district told its auditor it has big building projects and rising costs ahead, and plans to use the money up. It kept its tax flat for 2026-27. And the same new card openly estimates 14.9% for June 2026. The wrong number is only in the line for the year before. It looks like a line nobody updated. We can't tell why.

## What this doesn't show

- **Being over the limit isn't stealing, and the money isn't missing.** It often comes from careful budgets or state aid that arrives late. The law has no fine that we know of.
- An estimate that turns out wrong isn't a false statement.
- **The reports to the Comptroller can be off.** We found audits for 43 of the 81 districts. In 39 the auditor also has them over the limit. In four the auditor has them at or under it. Morris, for example, has 17.1% in its report and 6.0% in its audit.
- Some districts with wrong lines had *less* than they wrote. Of 31 repeated and wrong numbers for June 2025, 26 were too low and 5 were too high. That looks more like copying than hiding.
- New York City, Buffalo, Rochester, Syracuse and Yonkers aren't in here. They don't vote on school budgets.

The teachers' union NYSUT [counts the estimates every year](https://www.nysut.org/resources/all-listing/2026/may/fact-sheet-26-9-property-tax-report-cards): 182 districts expected to be over for 2026-27. The Comptroller checks single districts. We found no earlier comparison of the estimates with the real balances for the whole state.

**If you vote on a New York school budget:** look for "Adjusted Unrestricted Fund Balance" on the card. Then look for "1318" near the end of the district's yearly audit. The two should match.

## How we checked

The rules and five guesses were written before we opened the cards. Three guesses were right. Two were wrong: we expected at least 20% of the "4% or less" districts to end up over, and it was 17%. We also expected misses above the estimate to be three times as common as misses below. It was 2.3 times. The part about repeated numbers and taxes was added after the first look.

**Second count.** A separate AI helper got the rules and the raw files, without our numbers. It got the same 242, $811 million, 185, 213, 180, 81 and 11.

[The totals](../results/fourpercent_summary.json), the [rules](../plans/four-percent.md) and the [code](../code/augur/fourpercent.py) are here. If you see a mistake, please open an issue.
