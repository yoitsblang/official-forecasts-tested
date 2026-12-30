# New York City fined buildings for a missing energy audit every year from 2013 to 2024. Since June 23, 2024 its records show not one new violation

**In plain words.** Large buildings in New York City must hand in an energy audit and a tune-up report every ten years ([Local Law 87](https://www.nyc.gov/site/buildings/codes/ll87-energy-audits-retro-commissioning.page)). Who doesn't gets a violation: [$3,000 in the first year and $5,000 for each further year](https://www.nyc.gov/assets/buildings/pdf/eerdeadline_26-sn.pdf).

The city wrote these violations every year, one big batch a year in recent times. The last batch is from June 23, 2024. Since then two more rounds of buildings have come due, [one on December 31, 2024](https://www.nyc.gov/assets/buildings/pdf/cy24ll87eervios-sn.pdf) and [one on March 31, 2026](https://www.nyc.gov/assets/buildings/pdf/eer_deadline-sn.pdf). As of December 30, 2026 the city's open records show no violation for either of them, and no further-year violation for the buildings that were already behind.

| Issued in | Violations for a missing energy audit | Buildings | Penalties at list price |
|---|---|---|---|
| 2016 | 1,130 | 968 | $4.6 million |
| 2017 | 1,101 | 1,026 | $4.8 million |
| 2018 | 970 | 948 | $4.2 million |
| 2019 | 1,140 | 889 | $4.9 million |
| 2020 | 1,613 | 1,487 | $6.7 million |
| 2021 | 2,048 | 1,757 | $8.9 million |
| 2022 | 1,851 | 1,602 | $8.1 million |
| 2023 | 1,735 | 1,677 | $7.7 million |
| 2024 | 1,472 | 1,455 | $6.6 million |
| **2025** | **0** | **0** | **0** |
| **2026** (to December 30) | **0** | **0** | **0** |

![Violations for missing energy audits by year](img/energy-audits.png)

List price is what the violations add up to when they are written, not what was collected. Many are dismissed later: the building is new, belongs to the city, or an objection was accepted.

**We tried to explain it away.**

- *Maybe the table just isn't kept up.* It is. The same table has violations of the sister laws until this month: missing energy data (403 in December 2026) and missing emission reports (3,307 in November 2026).
- *Maybe they are filed somewhere else now.* The city said that from January 6, 2025 [new ones would appear in its DOB NOW system](https://www.nyc.gov/assets/buildings/pdf/cy24ll87eervios-sn.pdf). That is the system this table comes from. We also searched the older violation table and the table of summonses.
- *Maybe the city's own website shows more.* We looked up three buildings by hand. The website showed exactly what the table shows, the last violation from June 2024.
- *Maybe it always takes this long.* In the rounds of 2016 to 2023 the main batch came two to eight months after the deadline. For the 2024 round it has been two years.
- *Maybe nobody misses it any more.* 827 buildings still have an open violation from June 2024. 492 of them were already on the list in at least three different years. By the city's rule each year without a report brings another $5,000.

**What we can't know.** Why. It may be a decision, a change of computer systems, or a batch that is still being prepared. We found no notice of a pause. Only the Department of Buildings can say, and we will add its answer here if we get one. If the violations come later, owners could face several at once.

**What it means.** If you own or manage a building that is behind, silence doesn't mean the duty is gone: the city's website still shows the old penalties, and [the next round is due by March 31, 2027](https://www.nyc.gov/assets/buildings/pdf/eerdeadline_26-sn.pdf) (blocks ending in 6). A [state audit of the city's climate rules](https://www.osc.ny.gov/files/state-agencies/audits/pdf/sga-2026-24n1.pdf) from April 2026 doesn't mention this law.

**Our guesses, made before the counts.** Right: more than half of the buildings written up in June 2024 still have an open violation (827 of 1,455, 57%). Right: few first violations end with a note that the report was handed in (10%, though the notes are patchy). Wrong: we expected at least 60% of the buildings to be written up again the next year; in the middle year it was 57%.

A second program, written separately from the rules alone, tried to break this and got the same numbers. It also went through every other kind of violation issued since June 2024 and found none this could be hiding under.

Data, read December 30, 2026: [DOB Safety Violations](https://data.cityofnewyork.us/d/855j-jady), [DOB Violations](https://data.cityofnewyork.us/d/3h2n-5cm9), [summonses](https://data.cityofnewyork.us/d/6bgk-3dad). No building or owner is named. Code: `code/augur/energyaudit.py`; results: `results/energyaudit_count.json`. Plan with the guesses made before the counts: [plans/energyaudit.md](../plans/energyaudit.md).
