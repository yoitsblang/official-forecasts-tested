# Owners complain about a car part. Will it be recalled?

**In plain words.** A recall repair is free, and people who paid for the same repair shortly before can often get their money back. So it helps to know how likely a recall is. We took every complaint that car owners sent to the National Highway Traffic Safety Administration (NHTSA), 2.2 million rows, and looked at each part of each make, model and year with three or more complaints in two years. Then we checked whether that part of that car was recalled in the next twelve months.

- **Usually not.** 4 of 100 were recalled within a year. Even with 20 or more complaints in a year, it was about 10 of 100.
- **The part matters most.** Backup cameras: 19%. Seat belts and the electrical system: 7%. Engine and transmission: 3 to 4%. Accelerator and speed control: 2 of 1,738.
- **New cars get recalled, old ones rarely.** In a car's first two years or so, 9 to 11%. At 13 to 20 years, half a percent.
- **An open federal investigation helps less than we thought.** 10% were recalled, against 4% for similar cases without one. We had claimed three times as often; it was 2.3 times.
- **A forecast can do much better than counting complaints.** Of our 2,000 likeliest cases, 469 were recalled. Of the 2,000 with the most complaints, 200. Part of this lead is easy: parts that were recalled lately are often recalled again. Without them it is 272 against 114.

![Share of cases recalled within a year by part. Backup camera 19%, seat belts 7, electrical system 7, fuel or electric drive 4, body 4, transmission 4, brakes 4, air bags 3, steering 3, engine 3, down to under 1 for lane keeping, wheels and speed control](img/recalls.png)

**The recall may not be about your fault.** For 100 recalled cases with 20 or more complaints, another AI read the recall next to a sample of the complaints. 57 were about the same fault, 32 about another fault in the same part, and 11 could not be told. But 29 of the 57 only followed up a recall that was already out. So for one exact fault the chance is lower than the numbers above.

**What to do with it.** Check your car's 17-character VIN at [NHTSA](https://www.nhtsa.gov/recalls) first; the free repair may already be there. If you pay for a repair, keep the receipt with the exact fault on it. [Federal rules](https://www.law.cornell.edu/cfr/text/49/573.13) make the car company offer refunds for repairs made before a recall, covering at least the year before it reported the defect. It may refuse if the warranty would have paid, unless the dealer turned you down. Don't wait with a car that isn't safe.

## By age and by number of complaints

| Age (year of the snapshot minus model year) | Cases | Recalled within a year |
|---|---|---|
| 0 or newer | 649 | 10.8% |
| 1 | 2,582 | 9.3% |
| 2 | 3,765 | 7.3% |
| 3 | 3,503 | 8.1% |
| 4 to 5 | 6,299 | 5.2% |
| 6 to 8 | 9,910 | 2.4% |
| 9 to 12 | 9,273 | 1.8% |
| 13 to 20 | 5,220 | 0.5% |

| Complaints in the last 12 months | Cases | Recalled within a year |
|---|---|---|
| 0 to 2 | 17,342 | 2.4% |
| 3 to 4 | 10,878 | 3.5% |
| 5 to 9 | 7,267 | 5.2% |
| 10 to 19 | 3,305 | 6.6% |
| 20 to 49 | 1,781 | 8.9% |
| 50 to 99 | 462 | 11.3% |
| 100 or more | 166 | 12.7% |

## The test

The [plan](../plans/car-recalls.md) and its six claims were written before any complaint was joined to a recall. We practiced on 2019 to 2022. Then four later snapshots (January 1 of 2023, 2024 and 2025, and December 19, 2025) were opened once: 41,201 cases, 1,628 recalled.

| Claim | Result | |
|---|---|---|
| With 20 or more complaints a year, fewer than 15% are recalled | 9.6% | held |
| Our top 500 per snapshot hold at least 1.5 times as many recalls as the 500 with most complaints | 469 against 200 | held |
| They beat "open investigation first, then complaints" by at least 15% | 469 against 227 | held |
| Area under the curve at least 0.78 | 0.812 | held |
| In each band of chances, what came is 0.75 to 1.33 times what was said | said 1.0, 3.2, 6.9, 13.4, 30.9%; came 0.9, 3.8, 8.9, 17.7, 30.4% | held, two bands only just |
| With an open investigation, at least 3 times as often as in similar cases without | 2.3 times | **failed** |

**Second count.** A separate program, written without seeing our code or results, started from the same NHTSA files. It found 41,220 cases, 3.95% recalled, 9.6% with 20 or more complaints, 200 hits among the 2,000 with the most complaints, and 2.4 times (1.7 to 3.1) for open investigations. It did not repeat the forecast. It also found:
- **Earlier recalls drive much of this.** Parts recalled in the two years before were recalled again in 16% of cases, the others in 2.5%. Many complaints are about a recall that already exists, for example because parts aren't available.
- The cases are not independent: the 1,629 recalled cases it counted come from 549 recalls, and one recall covers 66 of them.
- The effect of investigations is unsteady: 4.3 times in one snapshot, 1.1 times in the latest.

**Third count (December 26).** Another AI rebuilt the forecast from the raw files and got the same 469 and 200. Then it split the cases, and we repeated the split with the same result:

| | Cases | Recalled | Our top 500 per snapshot | Most complaints | Area under the curve |
|---|---|---|---|---|---|
| Not recalled in the two years before | 36,730 | 2.5% | 272 of 2,000 | 114 | 0.784 |
| Recalled in the two years before | 4,471 | 16.3% | 416 of 2,000 | 354 | 0.600 |

So for a part without a recent recall, our likeliest cases come true in 14 of 100 and not in 23. It is still more than twice as good as counting complaints. For a part that was recalled lately, our order is hardly better than theirs, and our small chances are too small: where we said 2 to 10%, about 12% came. It also read the complaints of 100 recalled cases with 20 or more of them: 57 were about the fault that was then recalled, but in 29 of these the fault had been recalled before.

**Changed after practice, before the exam.** The practice year 2019 was mostly the recall of exploding Takata air bags, which followed a public schedule. All recalls of inflators that can rupture are left out, as outcome and as history. Chances ran too high after that wave, so they are set on the last three years of training snapshots instead of two.

A chance for each of 13,113 cases was sealed on December 25, 2026, for the twelve months after December 24. It expects 629 recalled cases and will be scored in 2027.

## What this does not say

- Not that a car is safe or unsafe. Complaints are not checked, and we did not allow for how many cars of a kind are on the road.
- A recall can cover only cars built in certain months.
- Names must match exactly. 135 cases have a model name that never appears in the recall file.
- Others have forecast recalls before, for example [from posts in owner forums](https://rd.springer.com/chapter/10.1007/978-3-319-18455-5_3). We found no published chance for each car and part.

## Details

Source: complaint, recall and investigation files of NHTSA, downloaded December 25, 2026. Parts are the first level of NHTSA's names, with old and new names joined. Code: [`recalls.py`](../code/augur/recalls.py), tables: [`recalls_exam.json`](../results/recalls_exam.json), [`recalls_tables.json`](../results/recalls_tables.json).
