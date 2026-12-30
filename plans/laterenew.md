# F575 In which trades do licenses lapse before they are renewed?

Written 07:06 AM, December 30, 2026. Seen before: how many active licenses of each kind end on which day, and the answer for one trade, home improvement
contractors (12.2% renewed more than 30 days late). **Not** seen: any renewal day of any other kind.

**Why.** Many Connecticut licenses of one trade all end on the same day. Whoever renews late has a gap, and in some trades work done in the gap can cost money.
Nobody seems to publish which trades forget most. A small firm, a trade school or a bookkeeper can use that.
**Data.** The state's license table, data.ct.gov ngch-56tr, counted on the state's own server: kind, first day, start of the current period, end day, status. No names are read.
**Rules.** Kinds with at least 300 active licenses of which at least 70% end on one and the same day. The day before the current period of most on-time holders is the
last common end day. Counted are licenses first issued at least 31 days before that day. Late: current period starts more than 30 days after it. Kinds whose start day
never moves (over 99.5% on one day) are listed as "can't be seen", not as "never late".
**Guesses (chance from our own record)**
A. In at least half of the kinds that can be seen, 5% or more renewed late. (share 57)
B. Licenses held by businesses are renewed late more often than licenses held by persons, middle against middle. (direction 67)
C. Electricians and plumbers are late less often than the 12.2% of home improvement contractors. (direction 67)
D. People at their first or second renewal (first issued within three years) are late more often than older holders, in at least 70% of the kinds. (share 57)
**Limits.** A renewal sent on time and booked late looks late here. A person can hold a license without working. The table shows today's period only, so one cycle. No holder is named.

## What came out (07:12 AM, December 30, 2026)
50 kinds with enough holders and at least 59 days since the common start day (one more, investment companies, isn't a trade): 157,310 holders, 5,764 (3.7%) renewed more than 30 days late so far. 27,449 more weren't renewed, for many reasons.
Kinds had different time to be late, so they are compared over the same days: 31 to 59 days after the start, and 31 to 180 days for those old enough.
- A failed: nine of 50 kinds are at 5% or more, not half.
- B held weakly: 1.05% of business licenses against 0.54% of personal ones, 31 to 59 days late, middle against middle.
- C held: contractors 4.1%, electricians 1.1%, plumbers 1.3% over the same days.
- D failed narrowly: newer holders were later in 31 of 45 kinds (69%), not 70%.
**Second count (blind, own code):** the same shares for every kind; 5,764 late. Business against personal 0.88% to 0.54%, which turns on how cottage food is sorted, so B isn't a finding. Newer holders later in 61% of its kinds.
**Its weak point, tested:** the table has no payment day. Only 5.6% of late starts fall on a weekend, and there is no big batch on one day, so they look like real days of renewal. Slow handling of a renewal sent in on time can't be told apart. Salespersons of home improvement firms are left out of the ranking: their start day may show a change of employer.
