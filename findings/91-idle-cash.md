# Same town, same $5 million: $7,161 of interest one year, $238,882 two years later

**Written December 28, 2026.** Towns, villages and school districts hold cash all year: tax money, reserves, money saved for a new roof or truck. In a safe account it can earn close to what a 3-month Treasury bill pays. In 2025 that was about 4.3%. We checked what New York's local governments [report to the State Comptroller](https://wwe1.osc.state.ny.us/localgov/findata/financial-data-for-local-governments.cfm), and compared the interest with the cash.

![Interest reported by the Town of Coeymans](img/idle-cash.png)

## What we found

- **Most do fine.** 1,765 counties, cities, towns, villages and school districts had at least $1 million at both the start and the end of fiscal 2025. The one in the middle earned about 3.8%.
- **68 of them still earned almost nothing**: under a tenth of the Treasury bill rate. They're 36 towns, 22 villages and 10 school districts. Together they reported $0.4 million of interest on at least $211 million.
- **At half the Treasury bill rate they would have earned $4.2 million more in one year.** At the full rate it would have been about $9 million in all, but nobody can put every dollar to work.
- **It's not only the 68.** Counting everybody who earned less than half the bill rate, the gap up to that half was $15.5 million in 2025, $33.9 million in 2024 and $83.1 million in 2023. That's **$132 million in three years**.
- **It tends to stay that way.** 33 were at the bottom in all four years from 2022 to 2025. Of 107 that were there in 2024 and could be followed, 63 were still there a year later.
- Eleven of the 68 are in Oneida County. By chance we'd expect about two. The data don't say why.

## It can be fixed

The Town of Coeymans, south of Albany, had $4 to 6 million in all these years. It reported $7,161 of interest for 2023, $85,442 for 2024 and $238,882 for 2025. In February 2025 the town [announced](https://coeymans.gov/news-notice/news-town-of-coeymans-reaches-100000-in-earned-interest-with-new-york-cooperative-liquid-assets-securities-system-nyclass/) that it had passed $100,000 with a pool that invests for local governments.

That pool [has no minimum](https://www.newyorkclass.org/faq) and takes towns, villages, and school and fire districts. It isn't the only way. The Comptroller's [guide](https://www.osc.ny.gov/files/local-government/publications/pdf/investing-and-protecting-public-funds.pdf) also lists certificates of deposit and Treasury bills. We don't recommend any of them. A town has to follow its own investment policy and should ask its lawyer first, as the guide says.

If you live in New York, there's a simple question for the next town or school board meeting: how much cash do we have, and what did it earn last year?

## What this doesn't show

- **It isn't proof of a mistake, and nothing here is illegal.** A bank can give free services instead of interest. Some money is borrowed for a project and has its own rules.
- **We only see cash on the first and last day of the year.** If the real average was half of that, 52 of the 74 in the second count's list would still be at the bottom.
- Some may have booked their interest under another heading. We asked none of them, so we don't name them.
- Interest rates shot up in 2022, so part of the change since then is just banks and towns catching up.
- Governments with less than $1 million, and those that haven't filed for 2025, aren't in here. New York City isn't either.

## How we checked

The rules were written before we opened the New York file. After the first look we took out four school districts that belong to their city, because the city can hold their cash. We had guessed that 10% would be near zero in 2024. It was 6.5%.

**Second count.** A separate AI helper got the rules and the raw files, without our numbers. It found 74 at the bottom for 2025, the same as our first count. Then it tried to break the result. We made two changes because of it. Fire districts are out, since their interest line often includes gains on pension-like funds that aren't in the cash accounts. One city is out because its 2025 report looks unfinished. That leaves 68.

The Comptroller's own auditors look at this too, one government at a time. In [an audit from September 2026](https://www.osc.ny.gov/local-government/audits/school-district/2026/09/11/beekmantown-central-school-district-investment-program-2026m-62), a school district kept an average of $15.9 million in checking accounts that earned $34,046 in 20 months. In the savings accounts it already had, the auditors say, it might have earned more than $1 million extra. We found no earlier count for the whole state.

[The totals](../results/idlecash_summary.json), the [rules](../plans/idle-cash.md) and the [code](../code/augur/idlecash.py) are here. If you see a mistake, please open an issue.
