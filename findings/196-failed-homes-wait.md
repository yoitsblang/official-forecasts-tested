# Four in ten failed apartment buildings with federal aid weren't inspected again within 15 months

**In plain words.** HUD helps pay the rent in about 27,000 apartment properties. Inspectors score each one from 0 to 100. Under 60 is a fail: broken alarms, leaks, bad wiring, blocked exits. A property that fails is due again after one year, and [the rule](https://www.law.cornell.edu/cfr/text/24/5.705) gives three months of slack. So 15 months is the outer edge. We checked how long it really took, for the properties on HUD's list today.

**From October 2023 to July 2025, 913 inspections ended in a fail. Within 12 months 31% of these properties had been inspected again, within 15 months 59%. The other 41% waited longer. For 100 of them the file shows no new inspection at all.**

| Score | Inspections | Seen again within 12 months | Within 15 months | Failed the next time too |
|---|---|---|---|---|
| **Under 60, failed** | **913** | **31%** | **59%** | **22%** |
| 60 to 79, passed, also due in a year | 1,603 | 18% | 47% | 11% |

**It matters:** more than one in five failed again.

**It has got better.** Of those that failed early in 2024 only 28% were seen within 15 months, of those that failed in spring 2025 76%. In April 2026 we counted 2,935 properties more than half a year overdue, whatever their score, and in the newest file about 1,000.

**What it's good for**
- **For HUD:** the failed ones first. There are only about 500 a year.
- **For tenants:** look up your building's [score and dates](https://www.hud.gov/stat/mfh/inspection-scores). If it failed over a year ago and nobody has come, write to HUD's regional office and your member of Congress, with the date.

**What this doesn't say**
- A new inspection isn't the only check. Owners must send proof of repairs, and dangerous faults have to be fixed within a day. This file doesn't show that.
- HUD's list isn't complete. For a year in between, its inspector general counted 589 failed apartment properties, and this file shows 488. Properties that left the program are one likely reason. From two older copies we could add 69 failures that the newest file no longer has. With them it's 56% within 15 months.
- The dates are the days the score was released, not the day of the visit.
- The government shutdown of October and November 2025 isn't the reason. Failures whose 15 months ended before it did no better: 53%.
- 37 of the 913 have a score of 0, which can mean that the inspector wasn't let in. Without them it's 60%.
- The share swings a lot from quarter to quarter.
- No building and no owner is named.

Earlier work: [HUD's inspector general](https://www.hudoig.gov/reports-publications/oae-report/hud-did-not-effectively-implement-requirements-timing-inspections) reported in August 2026 how many properties hadn't been inspected under the new rules, and [GAO](https://www.gao.gov/assets/gao-19-254.pdf) found in 2019 that about 20% of inspections were late. Neither says how soon failed buildings are seen again.

Data: [HUD, multifamily inspection scores](https://www.hud.gov/stat/mfh/inspection-scores), newest regular inspections from mid-October 2026. A second program, written from the rules alone, got the same numbers and found most of the limits above. Code: [failedhomes.py](../code/augur/failedhomes.py), plan: [failedhomes.md](../plans/failedhomes.md), numbers: [failedhomes_count.json](../results/failedhomes_count.json).
