# Did every state grant reach every Connecticut town? We checked 5,170 of them

**Found December 29, 2026.** Connecticut publishes what each town is granted, and it also publishes the payments that leave the state's accounts. We put the two side by side for ten yearly grants, all 169 towns and seven fiscal years (July 2019 to June 2026). That is 5,170 amounts, together **$3.0 billion**.

**The money arrived.** Only one grant on the list was never paid, and that one was held back on purpose.

![One published column against the payments](img/town-grants.png)

## What came out

| What we found | Amounts |
|---|---|
| Paid to the dollar | 5,027 |
| Off by $1 to $11 | 8 |
| Paid together with the share of a fire, sewer or tax district | 21 |
| First paid too little, then the exact rest | 3 |
| Paid in full, plus something extra | 29 |
| Right payment, but the public table shows another town's amount | 81 |
| Not paid | **1** |

**The one that wasn't paid** is Killingly's $94,184 from the casino fund in fiscal 2023. We didn't know why at first. It turned out to be public knowledge: a state law keeps this grant from towns whose schools use a Native American mascot without a tribe's consent, and Killingly had kept its team name ([news report, November 2022](https://news.yahoo.com/killingly-just-lost-94k-revenue-094234926.html)). For us it was a good test. The check found the one real exception among thousands without being told that there was one.

**The three that were short at first** are Norwalk, Groton and Winchester. Their property tax grant in November 2022 was paid at a lower rate. On January 13, 2023 the state sent the missing part, $3.07 million in all, to the cent.

**The extra** is mostly one payment of about $4 million in September 2020 to 28 towns, for a grant that helps towns with business tax breaks. It isn't in the published table. It looks like a second half for the year before.

## Eight towns that start with "East"

The payments are right, but the [public table](https://data.ct.gov/d/5w85-2euh) mixes up some towns. In four of its columns, East Granby, East Haddam, East Hampton, East Hartford, East Haven, East Lyme, East Windsor and Eastford hold each other's numbers. New London, New Milford and Newington do the same in two columns. In one column for a veterans' grant, 39 towns in a row are off by one.

It looks as if two lists were joined that were sorted in a slightly different alphabetical order. Is "Eastford" before "East Granby" or after "East Windsor"? A computer and a person can disagree on that.

It matters if you use the table. Eastford, a town of about 1,600 people, appears to get $548,433 for state-owned property in fiscal 2021. It got $32,004.

We told the state office that publishes the table on the same day and sent it the rows.

## Added the same evening: school aid and road aid

The first check left out the two best-known grants. We did them next, with a [plan of their own](../plans/school-road-aid.md) and a second count.

| Fiscal 2020 to 2026 | Listed | Paid |
|---|---|---|
| Road aid | $440.00 million | $440.00 million |
| School aid (Education Cost Sharing) | $15.516 billion | $15.511 billion |

**Road aid is exact.** Every town got the listed amount in every year, to the cent.

**School aid fits in total, but only 1 in 6 yearly amounts is equal to the dollar.** The reason is April. In towns that get three payments a year, October and January were each exactly a quarter of the listed amount, 946 times out of 946. April is where it differs. [The law](https://www.cga.ct.gov/current/pub/chap_172.htm#sec_10-263) lets the state settle earlier over- and underpayments through a later grant, and the [list](https://portal.ct.gov/SDE/Fiscal-Services/Education-Cost-Sharing-Grant-ECS-MBR/Documents) says that it leaves those settlements out. For most towns the difference is under 1%. A small town with little school aid can notice it: in fiscal 2022 one town got no April payment at all.

So if your town's school aid came out different from the list, look for the settlement of an earlier year. The public files don't show it line by line.

## How we did it

For each grant we looked for the payment label whose amounts match, then compared town by town. Whatever didn't fit, we searched for in all payments of that office to the same town, in the same and the next year. We wrote down three guesses first: a match for at least 40 grant years (missed by one, it was 39 of 43), at least 97 in 100 amounts equal to the dollar (held), and at least three grant years with something that doesn't fit (held).

A second count was made from scratch by a separate AI agent that saw only the rules. It used the same 5,049 amounts and 121 more that we had left out. It reached the same result, and the table above follows it.

**Limits.** The table at the top covers ten grants from one state office. School aid and road aid were added later. Hartford and a few others also got $62 million in fiscal 2025 from a separate school reform account that isn't on the school aid list, and we left it out. We checked that the money was sent, not whether each amount was worked out correctly, and not how it was spent.

Sources: [grants to municipalities](https://data.ct.gov/d/5w85-2euh) and the [state checkbook](https://data.ct.gov/d/ajdm-rvz7), both from Connecticut's open data portal. The plan is in [`plans/town-grants.md`](../plans/town-grants.md). School aid list: [education department](https://portal.ct.gov/SDE/Fiscal-Services/Education-Cost-Sharing-Grant-ECS-MBR/Documents). Road aid lists: [transportation department](https://portal.ct.gov/dot/programs/town-aid-road-grants/archive?archived=true).
