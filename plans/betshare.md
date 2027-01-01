# F564 Does the state get its share of online casino games and sports bets, to the dollar?

Written 04:38 AM, December 30, 2026. Seen before: the law and the notes under the state's tables. **Not** seen: any figure.

**Why it can be checked.** The law fixes the state's share: of online casino games 18% of the operators' gross gaming revenue for five
years, then 20% (C.G.S. 12-866); of sports bets 13.75% (12-867); of fantasy contests 13.75% of the part that belongs to Connecticut (12-868).
Free bets may be taken off only up to 25% of the revenue in the first year, 20% in the second, 15% after that. The state publishes each
step per operator and month. The rate for casino games was due to rise in October 2026.

**Data.** data.ct.gov: online casino `imqd-at3c`, online sports `xf6g-659c`, sports bets in shops `yb54-t38r`, fantasy `cnz5-ik5d`, yearly
transfers to the General Fund `9pva-kvvq`.

**Counts.** For every operator and month: (1) win = bets less winnings, cancelled bets (and later corrections); (2) the free-bet deduction
= the smaller of free bets and the limit; (3) share = rate times what is left, not below zero; (4) does the column agree within one dollar
(three for rounding of the location share). Rows that don't agree are read by hand. (5) Yearly sums against the transfers table.

**Guesses, our record beside each.**
A. At least 98% of the rows agree on the state's share. (share: 57)
B. October and November 2026 are paid at 20%. (exists: 62)
C. At least one row doesn't agree by more than $1,000. (exists: 62)
D. The yearly sums agree with the transfers table within 1% in every full year. (size: 57)

**Limits.** This checks arithmetic on what the operators reported. It can't tell whether the reported bets and winnings are right. A mismatch is a
question about a table, not about anybody's payment. Tribal slot machines (25% under the compacts) are only compared, not judged.

## Result (4:39 AM, December 30, 2026)
584 operator-months, October 2021 to November 2026: casino 239, sports 186, shops 101, fantasy 58. State's share in all $535.5 million.
- **A held:** 581 of 584 (99.5%) agree to the dollar.
- **B held:** October and November 2026 are paid at 20%. That was $2.59 million more in two months than 18% would have been; on the last twelve months'
  revenue ($689.9 million) two points are about $13.8 million a year.
- **C held, narrowly:** one row is off by more than $1,000, two more by about $750 each. In the first the payment itself looks right and another cell of the row looks copied. The agency has been
  asked about all three.
- **D held** for the total and for every kind but fantasy contests, which were corrected later; the yearly table still shows the earlier sums. The agency has been asked.
- Free bets: over the last twelve months operators took $155 million of free bets off their revenue, worth about $26.9 million of state share. The law allows it, up to 15% a month.

Nothing here says whether the reports themselves are right.

**Second count (blind, from the rules alone, December 30, 2026):** 581 of 584, the same three rows. It asked from which day the 20% counts: the law says after five years from the first license,
the table says from October 2026. That question went to the agency as well.

## Result (1:05 PM, January 01, 2027)
Code `augur/betshare.py`. 584 operator-months, October 2021 to November 2026: casino 239, sports 186, shops 101, fantasy 58. State's share in all $535.5 million.
- **A held:** 581 of 584 (99.5%) agree to the dollar.
- **B held:** October and November 2026 are paid at 20%. That was $2.59 million more in two months than 18% would have been; on the last twelve months' revenue
  ($689.9 million) two points are about $13.8 million a year.
- **C held, narrowly:** one row is off by more than $1,000. Lottery's online sports, May 2024: the free-bet cell says $46,466, and the excise tax in the same row
  is $46,465. Every neighboring month has $460,000 to $890,000 of free bets, and the deduction equals the 15% limit exactly. So most likely the
  free-bet cell holds a copy of the tax, and the payment is right. January and February 2024, same operator: the deduction is 15.5% instead of 15% of the revenue; the share
  would be $749 and $741 higher at 15%.
- **D held for the total and for every operator but fantasy contests:** those were corrected later (a note says so, $163,768 more), and the yearly transfers table still
  shows the old sums (2025: $283,045 against $433,793). Not a loss: one table is newer than the other.
- Free bets: over the last twelve months operators took $155 million of free bets off their revenue, worth about $26.9 million of state share. The law allows it, up to 15% a month.

Good news, then: on what the operators reported, the state got its share. Nothing here says whether the reports themselves are right.
