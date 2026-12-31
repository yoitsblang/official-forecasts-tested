# Connecticut's nursing homes were under the state's staffing minimum on one day in six

**In plain words.** Connecticut law asks every nursing home for at least [3.0 hours of hands-on care](https://portal.ct.gov/-/media/departments-and-agencies/dph/facility-licensing--investigations/blast-faxes/2024/blast-fax-2024-3a--amendments-to-policies-and-procedures-implementing-30-staffing-revised.pdf) for each resident each day, by nurses and nurse's aides. Every home also sends its payroll hours to Medicare, day by day. We divided the hours by the residents for a whole year, July 2025 to June 2026: 192 homes, 67,657 days.

**On 17% of the days the home was under 3.0. On weekends it was 25%.** 43 homes were never under. 50 homes were under on 90 days or more.

![Days under the minimum](img/ct-staffing.png)

| July 2025 to June 2026 | Days under 3.0 |
|---|---|
| All days | 17.2% |
| Monday to Friday | 14.2% |
| Saturday and Sunday | 24.7% |
| Days under 2.7 (clearly short) | 4.5% |
| If office nurses and directors counted too | 7.6% |

- **A few homes make up most of it.** 19 homes hold almost half of the short days.
- **Most of the time it's close.** The middle short day misses by 0.18 hours, about 11 minutes a resident. In a home with 100 residents that's 18 hours, or a bit more than two aides on a shift.
- **Inspectors rarely write it up.** 78 homes were under on 30 days or more. The federal inspection file has a citation for too few staff since July 2025 for 3 of them. The state can also cite under its own law, and [cited three homes since June 2026](https://www.yahoo.com/news/us/articles/nursing-home-facility-under-scrutiny-090000285.html). Those aren't in the federal file.
- **The industry sees it differently.** Its association [said in July 2026](https://cthosp.org/?p=22817) that homes are "overwhelmingly in compliance". On five days out of six, that's what the payroll says too. On the sixth it isn't.

**What it's good for.** The hours are public and come every three months. The state could look at them before it picks a day to visit, and go on a Saturday. A family can ask a home a simple question: how many hours of care for each resident last weekend?

**What this doesn't say**
- It isn't a finding that a home broke the law. The state decides which hours count. We used its definition: registered nurses, practical nurses and aides, [without directors](https://cga.ct.gov/2024/rrdata/pr/2024REG2024-026-PUB.PDF). Office nurses are left out because the law says "hands-on". If you count them and the directors, it's 7.6%, and 16 homes instead of 50 on 90 days or more.
- The hours are what the homes report. Unpaid extra hours of salaried nurses may be missing.
- Connecticut isn't worse than its neighbors. By the same yardstick Massachusetts has 15%, Rhode Island 16%, New Jersey 21% and New York 25%. They have rules of their own.
- April to June 2026 looks better (13%), but 21 homes hadn't sent their hours for that quarter, and they had been short more often. For the homes that did, it went from 16% to 13%.
- It says nothing about whether anyone was harmed. We name no home.

**What didn't work.** We guessed that weekends would be at least three times as bad as weekdays (it's 1.7 times), and that days would pile up just above 3.0. They don't.

Data: [Medicare, Payroll Based Journal, daily nurse staffing](https://data.cms.gov/quality-of-care/payroll-based-journal-daily-nurse-staffing), read December 31, 2026. A second program, written from the rules alone, gave the same 17.2%. Code: [ctstaffing.py](../code/augur/ctstaffing.py), plan: [ctstaffing.md](../plans/ctstaffing.md), numbers: [ctstaffing_count.json](../results/ctstaffing_count.json).
