# F423. School and library internet money that was approved but not collected (E-Rate)

Written December 28, 2026, 3:25 PM, after reading the column descriptions and USAC's news briefs of June and August 2026, before any amount was looked at.

**Background.** The federal E-Rate program pays part of the internet and network costs of schools and libraries. First a request is approved (a commitment). Then the school or its supplier has to send an invoice before a deadline. What isn't invoiced in time is not paid. For funding year 2025 (July 2025 to June 2026) the invoice deadline for monthly services was October 28, 2026. For one-time purchases, delivered by September 30, 2026, it should be January 28, 2027 (120 days later); the per-row deadline is used, not this rule. Since June 2026 a single 120-day extension can be asked for up to 15 days after the deadline.

**Known before.** GAO (2009): more than a quarter of the $19.5 billion committed for 1998 to 2006 was never paid out. So "a big share is never collected" isn't new. New could be: how it is now, what can still be collected in the next weeks, and Connecticut by applicant.

**Data.** USAC open data: FRN Status (qdmp-ygft, 2016 on; only the "Current" version of each funded request), invoices (jpiu-tj8h), Category Two budgets (6brt-5pbv).

**Questions**
1. Committed, not paid, deadline still ahead: nation, Connecticut, Stamford, by applicant and deadline.
2. Committed, not paid, deadline passed: per funding year and kind of applicant, as a share.
3. Unused Category Two budget in Connecticut, for the cycle 2021 to 2025, which has ended.
4. Normal: of the money open at the same point a year earlier (December 28, 2025, funding year 2024 one-time purchases), how much was still paid afterwards?

**Guess before looking.** 2: 12 to 20% of commitments of the years 2016 to 2023 were never paid. 1: $300 to 900 million open in one-time purchases of 2025 nationwide, $3 to 12 million in Connecticut. 4: about half of what was open a year ago was still paid. 3: Connecticut used 60 to 75% of its Category Two budget.

**Limits set in advance.** Not paid isn't waste: a school may have paid less than planned, cancelled, or used another fund, and the money goes back into the program. It's called "not collected", not "lost by mistake". Private schools and suppliers aren't named.

## Result (December 28, 2026; numbers in audit.json, made by `python -m augur.erate count`)

| | Guess | Found |
|---|---|---|
| Never collected, funding years 2017 to 2023, deadline passed | 12 to 20% | **13.6%**: $2.297 billion of $16.946 billion (2016 has only 11 rows and is left out) |
| Open one-time purchases of 2025, nation | $300 to 900 million | $67.7 million due January 28, 2027; $301.5 million at any date. Wrong for the January date |
| Same, Connecticut | $3 to 12 million | $0.86 million due January 28 and $1.19 million due February 25, all kinds and years. Wrong |
| Of the money open a year earlier, paid later | about half | 46.6% (year 2023) and 43.1% (year 2024) |
| Connecticut's Category Two budget used, 2021 to 2025 | 60 to 75% | 67.6%; $35.6 million of $109.7 million unused, before the discount |

- Open nationwide with the January 28, 2027 deadline: $180.1 million in 6,193 requests; $56.1 million of it in 2,404 requests that haven't been paid a cent.
- Connecticut is better than most: 9.5% never collected.
- 99% of Connecticut's January 28 money shows no extension request. All of the February 25 money already shows one, so that date is probably final.
- A second count without pandas from the raw files gives the same totals. For all 141 open Connecticut requests of $1 or more the commitment agrees with a different USAC table (avi8-svp9).
- Not new: GAO found the same pattern in 2009, and consultants and USAC warn about it every year.

## Addition, December 28, 2026, 5:10 PM: the January 28 deadline in the whole country

Written after the amounts were known, so it describes and doesn't test. Untouched = nothing paid so far.

- 6,193 requests, $180,113,471.85 open. Untouched: 2,404 requests, $56,145,300.93, 1,794 applicants.
- Same moment in earlier years (one-time deadlines in January or May, amounts from the invoice file): of the untouched money 59.9% (funding year 2022), 65.9% (2023) and 61.7% (2024) was paid later. Of all open money 47.9%, 49.2% and 43.7%.
- **Second count.** A fresh helper with only the rules and the raw files got the same totals, splits and states. For past years it used other groups and got 45 to 75% of the untouched money.
- **Corrected after it:** "extension: Yes" doesn't prove that a date is final, and funding year 2021 can't be used for the comparison because its deadline was a year later.
- **Forecast.** On July 1, 2027, of the $56,145,300.93 in these 2,404 requests (list kept, sha256 3f2922d0f360526b67c8ac283fa72d7be8aeb161a216268065d9622359f8fa1a), 40% is still unpaid, 80% range 30 to 52%.
