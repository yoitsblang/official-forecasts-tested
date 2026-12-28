# F427: how much interest do American local governments leave on the table?

Written December 28, 2026, 3:50 PM, before the file was opened.

**Source.** U.S. Census Bureau, Annual Survey of State and Local Government Finances, individual unit files: for each government the interest earned in the year (item U20) and cash and securities at the end of the year (all funds outside retirement and insurance trusts; items W01, W31, W61). Newest year available, plus the years before.

**Measure.** Yield = interest earned / average of cash at the end of this year and of the year before (this year's end alone where last year is missing). Benchmark = average 3-month Treasury bill rate over the government's own fiscal year; for Connecticut also the state's own pool for towns (STIF).
"Left on the table" = (half the benchmark - yield) x cash, only where the yield is under half the benchmark. Half, because part of the money must stay in a checking account and year-end cash is often higher than the average of the year (tax bills come in before).

**Rules set before looking**
- Only governments with real reports: rows the Census marks as imputed or carried over are left out.
- Cash of at least $1 million. States are left out of the main count; cities, towns, counties, school districts, special districts are counted apart.
- A yield of exactly zero is shown apart: the interest may be reported elsewhere (for example a school inside a town). It isn't counted as a loss.
- A yield over three times the benchmark is an error or a one-off and shown apart.
- Persistence check: is a government with a low yield in one year still low the next? If not, it is noise and the study ends there.
- Same-year check against the towns' own audits for ten Connecticut towns, or the study isn't published with names.

**Guesses.** (1) The middle yield is between 40% and 70% of the Treasury bill. (2) A quarter of the governments earn under a quarter of the bill. (3) Small governments earn less than large ones. (4) The amount left on the table is over $1 billion a year in the governments that reported. (5) Low yield persists: rank correlation over 0.5 from one year to the next. (6) Connecticut is in the lower half of the states.

**What it isn't.** Not proof of a mistake: money may be tied up by law, held for building projects with their own rules, or earn fee credits instead of interest. Governments are public bodies and may be named; no names of people or banks.

## Change of source, December 28, 2026, 3:57 PM (before any New York number was seen)

The Census files stopped giving cash after 2021, so the national count is dropped. Interest and cash together are in the New York State Comptroller's account-level data for local governments (balance sheets, revenues; fiscal 2019 to 2025).

**Sample.** Counties, cities, towns, villages, fire districts and school districts in New York, without New York City. Fiscal years 2024 and 2025 (those on file), with the year before for the opening cash.
**Cash.** Balance sheet accounts 200 (cash), 201 (cash in time deposits), 230/231 (special reserves), 450/451/452 (investments), petty cash (210) left out. All funds except trust, custodial and fixed-asset groups.
**Interest.** Revenue account 2401 (interest and earnings) and 2402 where used, all the same funds.
**Yield, benchmark, "left on the table", zero, over three times, persistence:** as above. Benchmark: average 3-month Treasury bill over the fiscal year. The threshold for being "asleep": yield under a tenth of the benchmark, with $1 million or more in cash.
**Year-end trap.** Schools close on June 30 and counties and towns on December 31; cash can be unusually high or low that day. So each class is judged by itself, and the main number uses the lower of opening and closing cash.
**Extra guesses.** (7) At least 10% of the governments with $1 million or more are "asleep" in 2024. (8) The money left on the table (up to half the benchmark) is $50 to 300 million a year in New York outside the city.
**Check against real life.** For ten "asleep" governments with the most cash: look at the raw lines of all years; is the interest perhaps booked under another account?

**Change after the first look (4:01 PM).** The school districts of Yonkers, Buffalo, Rochester and Syracuse are left out: they belong to their city, which can hold their cash and book the interest. Found because Yonkers' schools headed the "asleep" list with $114 million and no interest line. "Cash" follows the account list above; repurchase agreements in special reserves (453) belong to it too. Added: what the "asleep" would have earned at the full bill rate on the lower of the two balances; how many stay asleep the next year.

**Second count (G231).** A fresh helper with only the rules and the raw files: 2,062 governments in the 2025 sample (we had 2,060) and the same 74 "asleep". Left on the table up to half the bill rate: 2022 $48.99M, 2023 $84.26M, 2024 $34.56M, 2025 $15.89M (ours: 48.9, 84.3, 34.6, 15.9).
**Changes because of it, for the published numbers (`final`).** Fire districts are out: their interest line often holds gains on service-award investments that aren't in the cash accounts. One city is out for 2025 because its report looks unfinished. That leaves 1,765 governments and 68 "asleep". The published list has totals only, no names of the 68, because none of them was asked.
