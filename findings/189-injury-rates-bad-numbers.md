# The highest injury rates in America's workplace file are mostly bad numbers

**In plain words.** An injury rate is the number of injuries divided by the hours worked. OSHA publishes both for about 400,000 workplaces, and it [picks some of its inspections](https://www.osha.gov/sites/default/files/enforcement/directives/CPL-02-01-067.pdf) by that rate. If someone types 20,000 hours instead of 200,000, the workplace looks ten times as dangerous as it is.

**We took the 200 highest rates of 2024 among workplaces with 20 or more workers. None of them reports even 110 hours a worker for the whole year. The middle one reports 5.** A full-time worker has about 2,000. With normal hours, 140 of the 200 wouldn't count as high at all.

| Year | Workplaces with a high rate | High only because hours and workers don't fit | Of the top 200 |
|---|---|---|---|
| 2021 | 35,089 | 2,583 (7%) | 127 |
| 2022 | 37,502 | 1,448 (4%) | 117 |
| 2023 | 40,189 | 1,694 (4%) | 126 |
| 2024 | 40,187 | 3,829 (10%) | 140 |
| 2025 | 36,775 | 1,745 (5%) | 146 |

"High" is our own yardstick: at least twice the usual rate of the industry, and at least 5 cases with lost or restricted days for every 100 full-time workers. OSHA uses its own line, which its directive doesn't give. "Don't fit" means under 500 hours a worker in a year.

- **It's mostly the hours.** For 593 of the 2024 workplaces we have a normal report from the year before. In 514 of them the hours fell to a third or less while the number of workers stayed about the same. In 18 it was the number of workers that jumped.
- **But not always.** In 2024 two store chains make up almost 1,500 of the 3,829. Their hours look normal and their number of workers looks too high. Then the rate may be real. Without them 2024 looks like the other years.
- **The opposite mistake is rarer:** about 300 a year report far too many hours, which hides a high rate.

**What it's good for**
- **For an employer:** divide your hours by your workers. If it's nowhere near 2,000 for full-time staff, check the form. That's free, and it can keep you from looking dangerous by mistake.
- **For OSHA:** a question on the form, "is this right?", when the two numbers don't fit.
- **For anyone who ranks workplaces with this file:** look at the hours first.

**What this doesn't say**
- We don't know if any of these places was inspected because of it. OSHA says it contacts some employers about figures that can't be right, and it may clean its own list first.
- Some workplaces really have few hours for each worker, for example with many people who work only some weeks.
- We name nobody.
- Of our three guesses one held (3 to 10% of high rates), one was about half right (normal numbers in a neighboring year), and one failed (the opposite mistake is much rarer than we thought).

Earlier work: OSHA's [guide](https://www.osha.gov/sites/default/files/ITA_data_users_guide.pdf) warns that hours aren't checked. [A study in the safety engineers' journal](https://bcspshift.com/shift-articles/does-oshas-injury-tracking-application-data-provide-reliable-representation-of-u.s.-company-injury-and-illness-metrics) and [a public project](https://github.com/priyatham9/ehs-osha-analysis) looked at impossible hours before us. What we add is how many workplaces look dangerous only because of them.

Data: [OSHA, Injury Tracking Application](https://www.osha.gov/Establishment-Specific-Injury-and-Illness-Data), 2021 to 2025, read December 31, 2026. A second program, written from the rules alone, found 9.6% for 2024 (we have 9.5%) and saw that the number of workers can be the wrong one. Code: [injuryfiles.py](../code/augur/injuryfiles.py), plan: [injurytypo.md](../plans/injurytypo.md), numbers: [injurytypo_hours.json](../results/injurytypo_hours.json).
