# About half of Connecticut's new companies miss their first yearly report. We expect about 27,000 to miss the next one, on March 31, 2027

**In plain words.** Anyone who registers an LLC in Connecticut must send the state a short report every year between January 1 and March 31, for the first time in [the year after the company was formed](https://codes.findlaw.com/ct/title-34-limited-partnerships-partnerships-professional-associations-limited-liability-companies-and-statutory-trusts/ct-gen-st-sect-34-247k/). There is [no late fee](https://portal.ct.gov/-/media/sots/business-services/bsd-forms/llc-2017/annual-report-frequently-asked-questions.pdf). But a company that is behind can't get a certificate of good standing, and once it is more than a year behind the state [can close it](https://codes.findlaw.com/ct/title-34-limited-partnerships-partnerships-professional-associations-limited-liability-companies-and-statutory-trusts/ct-gen-st-sect-34-267g/), three months after a warning.

We looked at every LLC in the state's open business register, five years in a row.

| First report due March 31 of | New LLCs | Missed it | Filed later that year | Filed nothing that year |
|---|---|---|---|---|
| 2022 | 43,684 | 24,791 (57%) | 8,854 | 15,937 |
| 2023 | 44,704 | 24,215 (54%) | 5,779 | 18,436 |
| 2024 | 47,777 | 25,567 (54%) | 7,270 | 18,297 |
| 2025 | 45,994 | 27,758 (60%) | 9,506 | 18,252 |
| 2026 | 50,059 | 23,847 (48%) | 6,613 | 17,234 |

![First reports of new LLCs in Connecticut](img/first-report.png)

**What happens next.** Of the new companies that filed nothing in the whole year, the state had closed 66.5% (first report due 2023) and 65.2% (2024) by the end of the following year. In the middle case that was 16 to 19 months after the missed deadline, and always after a warning. Of those that were late but still filed the same year, it closed none by then. So being a few months late did no harm in this count; never filing did. And some are only days late: in 2026 48% had not filed by March 31, 43% by April 30 and 34% by the end of December.

Of the closed ones, 14.8% and 10.8% have been brought back so far.

**The good news.** 2026 was the best year of the five, for new and old companies alike. Of all open LLCs, new and old, 67% missed the date in 2022 and 37% in 2026. Part of that is the state's own clean-up: it has closed many companies that had been silent for years.

**Our forecast, written down on December 30, 2026.** The register shows 348,892 open LLCs. About **136,000 will not have filed by March 31, 2027** (110,000 to 165,000). Of the 53,771 that were registered in 2026, about **27,000 will miss their first report** (45 to 60%). We'll count again in April.

**How good the forecast is.** The total is hard: in the test on 2026 our model said 148,625 and it was 121,208, because 2025 had been an unusually late year and the model had learned from it. That's why the range is wide. It is better at telling who: among companies that had filed on time in 2025, the tenth it was most worried about missed the 2026 date in 38.8% of cases, against 15.4% on average and 25.0% for a list simply sorted by how late they filed the year before.

**What we got wrong.** We guessed that new companies always do worse than older ones. In 2022 and 2023 they didn't. After practice we guessed that more than half would miss their first report again in 2026; it was 48%. And we had seen the monthly totals of 2026 before the test, so our guess about that year's total doesn't count.

**What this doesn't show.** Missing the report doesn't mean a company is in trouble. Many were probably registered and never used, and some owners think a company ends by itself when they stop. We can't see which. Nor do we know why so few reports came in during January 2025. We name no company.

A second program, written separately from the rules alone, gave the same shares for all five years (48 to 60% for new companies). Its own simple forecast for 2027 is 131,000 in all (108,000 to 160,000) and 27,500 new ones.

**If you started an LLC in Connecticut in 2026,** the report can be filed at [business.ct.gov](https://business.ct.gov) from January 1. If you no longer need the company, it has to be [dissolved with a form](https://portal.ct.gov/-/media/sots/business-services/bsd-forms/llc-2017/annual-report-frequently-asked-questions.pdf); staying silent doesn't end it.

Data, read December 29, 2026: [business register](https://data.ct.gov/d/n7gp-d28j) and [filing history](https://data.ct.gov/d/ah3s-bes7). Code: `code/augur/marchreport.py`; results: `results/marchreport_exam.json`. Plan with the guesses made before each count: [plans/marchreport.md](../plans/marchreport.md).
