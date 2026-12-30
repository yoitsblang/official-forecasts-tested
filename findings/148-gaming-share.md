# Connecticut's share of online casino games and sports bets, recomputed: 581 of 584 payments agree to the dollar

**Counted December 30, 2026.** Connecticut takes a fixed share of what online casinos, sports betting and fantasy contests earn from players. The law sets the rate, and the state publishes every step for each operator and month. So anyone can work out the payment again. We did, for every month since play began in October 2021.

**581 of the 584 monthly payments agree to the dollar. The state's share comes to $535.5 million so far. The step from 18 to 20 percent for casino games, due in October 2026, arrived too.**

![The state's monthly share of online casino games, with the step to 20 percent in October 2026](img/gaming-share.png)

## What was checked

| | Rows | State's share | Rate |
|---|---|---|---|
| [Online casino games](https://data.ct.gov/d/imqd-at3c) | 239 | $414.7 million | 18%, and 20% from October 2026 |
| [Online sports bets](https://data.ct.gov/d/xf6g-659c) | 186 | $111.7 million | 13.75% |
| [Sports bets in shops](https://data.ct.gov/d/yb54-t38r) | 101 | $6.8 million | 13.75% |
| [Fantasy contests](https://data.ct.gov/d/cnz5-ik5d) | 58 | $2.3 million | 13.75% of Connecticut's part |

For each row we took the bets, subtracted winnings and cancelled bets, took off the free bets as far as [the law](https://www.cga.ct.gov/2026/sup/chap_229b.htm) allows, and applied the rate.

Three rows don't agree. The differences are small, and at least one looks like a copying slip that left the payment itself right. We asked the state's gaming division about them on December 30 and will add the answer here.

## Two numbers worth knowing

- **The higher rate brings about $13.8 million a year.** That is two percent of the $689.9 million that casino games brought in over the last twelve months, after free bets. October and November 2026 alone brought $2.59 million more than the old rate would have.
- **The free-bet deduction was worth about $26.9 million of state share in the last twelve months.** Operators may take the free bets they hand out off their revenue, up to 15 percent in a month. They took off $155 million. The law allows it. If players had been given nothing, they might also have bet less, so this isn't money the state would simply have kept.

## What this doesn't show

- It checks the arithmetic on what the operators reported. It can't tell whether the reported bets and winnings are right.
- Slot machines at the two casinos follow a separate agreement and aren't in here.

## How we did it

Four guesses were written down before we looked at any figure. We expected at least 98 percent of the rows to agree, the new rate to be there, and at least one row to be off by more than $1,000. All of that held. The fourth was that the yearly table agrees with the monthly ones. It does, except for fantasy contests, which were corrected later.

A separate AI agent worked out the payments again from the rules alone, without seeing our numbers. It got 581 of 584 and the same three rows.

The plan is in [`plans/betshare.md`](../plans/betshare.md), the program in [`code/augur/betshare.py`](../code/augur/betshare.py).
