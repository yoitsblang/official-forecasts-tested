# When a Connecticut town budgets more tax than it has collected in years, it came up short 9 times out of 10

**In plain words.** No town gets every property tax bill paid on time. So each budget assumes a share: say, 98.5% of the bills will be paid this year. Set it too high and money is missing later. Connecticut towns report that share to the state, and in another table they report what was really paid. We put the two side by side.

| Budgets for fiscal 2022 and 2023 | Town budgets | Came up short |
|---|---|---|
| Planned a higher share than in the best of five earlier years | 69 | **62 (90%)** |
| All others | 268 | 47 (18%) |

![Planned and collected](img/town-tax-share.png)

**Most towns are careful.** The usual town plans a little less than it gets. But for fiscal 2026, **44 of 170 plan for a higher share than in any year from 2019 to 2023**, the latest on file. 19 of them are more than half a point above it.

**The money is small, but it isn't nothing.** In fiscal 2023, the shares that came in below plan add up to about $26.6 million across the state, and five towns make up 40% of that. If the 44 towns only repeat their best year, about $12 million of $2.58 billion would come in late or not at all.

**Our forecast, written down on December 30, 2026:** when the state adds the results for fiscal 2024, 2025 and 2026, at least 80% of the towns that planned above their best year will have come up short, and at most 30% of the others. That's 35, 39 and 44 towns. We'll give the result here, right or wrong.

**A check for your own town:** ask the finance board two numbers, the share in the new budget and the best share of the last five years. If the first is higher, ask why.

**What this doesn't say**
- **Coming up short on this share doesn't prove a hole in the budget.** Late payments still arrive, often with interest, and other income can make up for it.
- Part of this is simple logic: whoever plans higher misses more easily. The news is how many towns do it, and how rarely it works out.
- The question came up while we looked at the data. It wasn't in our first plan, which is why the forecast matters.
- A simpler rule does nearly as well. Of the 69 budgets with the biggest step above the last known year, 57 came up short.
- Only two years can be checked so far. Many towns appear in both: counted once each, 35 of 40 came up short.
- Some towns enter exactly 100%, maybe because they take off a reserve elsewhere. Without them it's 46 of 53.
- The state doesn't say in words how each share is worked out. The real share is measured on the tax bill after corrections, so small differences can come from that. Since fiscal 2020 towns report these results themselves.

We don't name towns, because a high number can have a good reason that the table doesn't show. We also checked whether the reported budgets balance: 792 of 848 do, and many of the others look like savings entered in another place. We had guessed 10% wouldn't, and it was 6.6%.

Data, read December 30, 2026: [adopted town budgets](https://data.ct.gov/d/pcg4-s5rc) and [Municipal Fiscal Indicators](https://data.ct.gov/d/ej6f-y2wf). "Higher" and "short" mean by more than 0.05 of a percentage point. A second program, written separately from the rules alone, got the same numbers. The sealed list for fiscal 2026 has the SHA-256 fingerprint `b6d75350206c03daf1259f52632e02b3a4562e7057e75ceaf98fdc44b5cf87e7`. Code: [townbudgets.py](../code/augur/townbudgets.py), plan: [town-budgets.md](../plans/town-budgets.md).
