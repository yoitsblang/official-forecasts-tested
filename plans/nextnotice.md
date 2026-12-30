# F599. Which companies will the state warn next, half a year before the letter?

Written 12:41 PM, December 30, 2026. **Already seen:** the number of notices by month (15,774 in the second quarter of 2025, 31,771 from July to September 2026), that a closing follows after 91 to 98 days (F595), and how agents matter (F596). **Not seen:** who gets a notice, by missing reports, age or kind of company.

**Why it matters.** An accountant who hears about it with the notice has three months. If the state follows a simple rule, the list can be made half a year earlier, when one missing report is still cheap to fix.

**Data.** Filing history ah3s-bes7 (yearly reports with report year and filing date, notices), company register (type, date of registration, state of formation). Everything as it stood on the cut-off day; nothing filed later is used.

**Cut-off days.** Practice: May 31, 2025, outcome = a notice from June 1 to September 30, 2025. Exam, once: June 30, 2026, outcome = a notice from July 1 to September 30, 2026. The rule and its numbers are fixed after practice and committed before the exam.

**Who.** Companies in the register that had no closing, dissolution or merger certificate before the cut-off (or came back after it), registered before the cut-off.

**Method.** First by hand: share with a notice by last report year and year of registration. If a plain rule reaches 80% / 80%, the rule is the model. Only if not: a small decision tree on last report year, registration year, type, home state, earlier notices.

**Guesses** (first-look chances from my own record)
A. In practice a plain rule exists: a group in which at least 80% got a notice and which holds at least 80% of all notices (exists, 62%).
B. In the exam the rule, moved forward by the time between the two rounds, still catches at least 70% of the notices (model, 65%).
C. In the exam at least 70% of the flagged companies got a notice (model, 65%).
D. More companies meet the rule for the next round (cut-off today) than got a notice in 2026 (direction, 67%).

**Trying to break it.** Compare with the lazy rule "every company with a report overdue on that day". If the lazy rule is as good, say so.

**After it.** A sealed private list for the next round with a date to score it. No company named in public. Nobody contacted without a clear yes.

## Practice (2025 round), written 12:54 PM, December 30, 2026, before the exam file was opened
17,423 of 426,545 open companies got a notice June 1 to September 30, 2025. The strongest sign is the calendar year of the last yearly report: two years back (2023) 69%, one year back 1.5%, same year 0.0%, three and more years back about 10%. Whoever already got a notice after that last report gets no second one (12 of 3,587).
- LLC, last report in 2023, no notice since: 13,445 companies, **94.7%** got a notice; they are 86% of all LLC notices.
- All kinds: 16,303 companies, 84.7%, and 79.2% of all notices. So guess A just misses for all companies (79.2, not 80) and holds for LLCs.
- Companies that never filed a report get few notices (1,635 of 85,839).
- The field report_year is empty or old for reports since 2023; the filing date is used instead.

**The rule, fixed now (R):** open on the cut-off day; LLC, stock company, B corp or LLP; last yearly report filed in the calendar year two years before the cut-off; no notice since that report. **R-LLC:** the same for LLCs only.
**Lazy rule (L):** open and last yearly report filed before January 1 of the year before the cut-off.
**Exam, opened once:** cut-off June 30, 2026 (file 2026-07-01), notices July 1 to September 30, 2026. For R last report in 2024. Chances after practice (exam guesses in my own record hold 82% of the time): B at least 70% of the notices caught 60%, lowered because this round is almost twice as big; C at least 70% of the flagged noticed 85%; R-LLC at least 85% noticed 70%.

## Exam (2026 round), opened once, 12:56 PM, December 30, 2026
31,673 of 454,561 open companies got a notice July 1 to September 30, 2026.
| | flagged | got a notice | share of all notices caught |
|---|---|---|---|
| Rule R | 18,242 | 88.3% | 50.8% |
| R-LLC | 16,940 | 91.2% | 51.4% of LLC notices |
| Lazy rule | 27,625 | 60.8% | 53.1% |
- **C held** (88.3%, asked 70%), **R-LLC held** (91.2%, asked 85%). **B failed** (50.8%, asked 70%).
- **Why B failed:** a group that hardly counted in 2025. Companies founded two calendar years before (2024) that never filed any yearly report: 14,482, of which 12,863 (88.8%) got a notice. In 2025 the same kind (founded 2023) got one in 3.5% of cases. So the state widened the round. Seen after the exam; it is a new claim that only the 2027 round can test.
- Both groups together: 32,724 companies, 28,967 noticed (88.5%), 91.5% of all notices.

## Half a year ahead, and the sealed forecast for 2027, 01:18 PM, December 30, 2026
Same two groups, but as the files stood on January 1, 2026 (practice for the forecast, not an exam):
- last yearly report in 2024: 30,136 companies, 53.5% got a notice July to September 2026 (LLCs 57.0%, stock companies 22.0%); 35.9% filed a report before July 1 and 3.6% closed themselves.
- founded in 2024, never a report: 18,696 companies, 68.8% got a notice (LLCs 75.7%); 19.5% filed before July 1.
- both: 48,832, 59.3% noticed, 91.2% of all notices of the window.

**Today** (state of December 30, 2026; only companies the register calls active): last report in 2025: 21.5 thousand (18,350 LLCs); founded in 2025 and never a report: 17.4 thousand (15,263 LLCs).
**D failed:** the rule flags about 21,500 companies, fewer than the 33,418 with a notice in the 2026 window. More owners are up to date than a year ago (last report in the current year: 320,087 against 289,834).

**Forecast, sealed:** each company gets the share its group and kind had in 2026.
`38935 expected 23037 f83fb37fba974d303b5c7e00e43816febecb1a7a29148776d0da9c7f04714e45`
- Number of these companies with a notice June 1 to September 30, 2027: middle 23,000, 80% range 11,000 to 27,000. The low end is the year in which the state leaves out companies that never filed, as in 2025.
- The state includes never-filed companies again (at least 40% of that group noticed): 75%.
- At least 50% of the flagged LLCs with a last report in 2025 get a notice: 70%.
Score: October 2027, `sealed_F599.csv`. The list stays private.
Second count G311 of the exam: group 1 identical; group 2 differs only by rejected and reserved entries.
