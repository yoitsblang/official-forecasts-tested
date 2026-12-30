# $25 million in small town grants, announced three to six years ago, shows no payment yet

**Found December 29, 2026. Two independent counts agree.** Connecticut's Small Town Economic Assistance Program pays for roads, roofs, parks and town buildings. The governor announces the winners in a list. We went back to the lists of 2020, 2022 and 2023 and looked for each grant in the state's payment records. Of 240 grants, 71 don't have a single payment.

![Paid and not yet paid, by year of the announcement](img/small-town-grants.png)

## What we found

| Announced | Grants | Total | Paid so far | Grants with no payment | Their total |
|---|---|---|---|---|---|
| 2020 | 95 | $11.4 million | 83% | 13 | $1.6 million |
| 2022 | 85 | $31.8 million | 59% | 29 | $11.4 million |
| 2023 | 60 | $24.5 million | 43% | 29 | $12.3 million |
| **Together** | **240** | **$67.7 million** | **57%** | **71** | **$25.3 million** |

- **Six years after the 2020 list, 13 grants still show nothing.** The state's rules for that round gave a project two years from its contract, three at the most. One of the 13, a public wifi project, seems to have been handed back by the town.
- **The 2022 round is slower than the 2020 round was.** Four years after the announcement, 31 of 85 grants had no payment. In the 2020 round it was 20 of 95. The 2022 grants are larger, up to $500,000 instead of $128,205, and their contracts may run up to five years.
- **It depends on who runs the grant.** In the 2022 round, 70% of the money run by the economic development department has been paid, 63% at the transportation department and 34% at the environmental department.
- The 2025 list ($30 million, 48 grants) is too new to judge. 9% of it has been paid.

## What this doesn't show

- **The money isn't lost.** The town builds first, pays the bills, and then asks the state for the money. A town may send one bill at the very end.
- **No payment doesn't mean no project.** Farmington [opened](https://patch.com/connecticut/farmington/new-splash-pad-pickleball-courts-dedicated-farmington) its new courts and splash pad at Westwoods in May 2026, and its $500,000 grant from 2022 still shows no payment. Suffield closed a road in late 2025 to [replace the bridge](https://patch.com/connecticut/suffield/major-suffield-bridge-project-require-road-closure-next-week) that its grant is for. At least five others had gone out to bid.
- **We can't say that any town is late.** The clock starts when the contract is signed, not at the announcement, and the signing dates aren't in the public files. Some contracts for 2022 grants were numbered as late as 2026.
- For 12 of the 29 unpaid grants of 2022 we found nothing public about where the project stands. That can simply mean that nobody wrote about it.
- One payment to Berlin and one to Salem could belong to either of two grants. Depending on that, it's 28 or 29 for 2022 and for 2023.
- The state's list doesn't mark grants that were given back.

## Why it matters

Under the rules, money that isn't used before the contract ends goes back to the program. A town that's short of staff can lose a grant that it already won. Nobody can see that coming from the public list, because it shows only what was awarded.

One extra column would fix it: paid so far, and the date the contract ends. The payments are already public. They're just in another file, without the project's name.

If you live in one of these towns, the question to ask at town hall is short: when does the contract for our grant end, and has the bill gone to the state?

## How we checked

We wrote the [rules and four guesses](../plans/small-town-grants.md) before looking at any town. Two guesses held: more than a quarter of the 2022 grants show nothing, and less than 60% of the 2022 and 2023 money has been paid. One failed narrowly: we expected 15% of the 2020 grants to show nothing, and it's 14%. One was mixed: we expected the transportation department to be slower than economic development, which is true for 2020 and 2022, but the two are equal for 2023.

A second counter saw only the rules. It put three towns' payments on a different one of their grants than we did. The contract numbers and amounts show that it was right, so we corrected ours.

Sources: the state's [list of awards](https://data.ct.gov/d/chzq-5cez), its [payment file](https://data.ct.gov/d/ajdm-rvz7) up to December 29, 2026, the rules for [2020](https://portal.ct.gov/-/media/opm/igpp/grants/steap/2020-steap-guidelines-rev-07152020.pdf) and [2022](https://portal.ct.gov/-/media/opm/igpp/grants/steap/2022-steap-program-guidelines.pdf). The code is in `code/augur/smalltown.py`.

**Answer, December 29, 2026.** The budget office says its list shows awards only. Payments and status aren't part of it, and several state agencies run the grants. That's right, and it's how we did it: the payments on this page come from the state's separate payment file, and we joined the two ourselves. The state hasn't checked or confirmed that match.

If you work for a town on this list and know where the project stands, please open an issue. We'll add it.
