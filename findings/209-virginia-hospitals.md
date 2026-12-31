# Virginia's table of hospital infections shows 2020 three times

**In plain words.** Virginia has a [public table](https://data.virginia.gov/dataset/vdh-pud-hai-acute-hospital-specific-report) that tells you, for 77 hospitals in the state, how many patients caught certain infections there, and if that's better or worse than expected. It covers 2019 to 2024. But the lines for 2021 and 2022 aren't from 2021 and 2022. They're the lines for 2020 again, all 939 of them, down to the last digit.

So if you look up a hospital's 2021 or 2022, you get its 2020.

![Infections in Virginia by year, for bloodstream infections, MRSA and C. difficile: the statewide table against what the table by hospital holds](img/virginia-hospitals.png)

**How we know which year is real.** The same office has other tables with the same infections, one for each kind. There, every year has its own numbers. For 2020 the two match in all 939 lines. For 2021 and 2022 only about 2 to 4 of 100 lines have the same number of days, which is what chance gives you. 2019, 2023 and 2024 are fine too.

**What it changes**
- **2021 was a bad year, and the table doesn't show it.** Bloodstream infections from central lines: 396 in the state, up from 308. The table by hospital has 308 again. MRSA in the blood: 230, not 187. Not everything was worse: C. difficile, a gut infection, went down to 688, and the table still says 744.
- Each line also has a rating: better, same or worse than expected, or no conclusion when the numbers are too small. For 2021 the rating is different from the real one in 216 of 926 lines, at 61 of the 77 hospitals. For 2022 it's 171 of 896 lines, at 59 hospitals. In 99 and 123 of those both sides have a real rating; in the rest one of the two is "no conclusion".
- For 2021, 17 lines were really "worse" than expected. The table shows 13 of those as something else, and it shows 18 as "worse" that weren't. For 2022 it misses 21 of 24 and shows 19 that weren't.

**Who it matters to**
- Anyone picking or comparing hospitals in Virginia with this table, and anyone following how the pandemic years went.
- If you use it: throw out 2021 and 2022 and take them from the state's tables on [device infections](https://data.virginia.gov/dataset/vdh-pud-hai-acute-device-associated-events), [lab-identified infections](https://data.virginia.gov/dataset/vdh-pud-hai-acute-laboratory-identified-events) and [surgery](https://data.virginia.gov/dataset/vdh-pud-hai-acute-surgical-site-infections). The right numbers are all there.

**What's already known.** The table has no note about this. The state's [yearly report page](https://www.vdh.virginia.gov/haiar/reporting/acute-care-hospitals/) now shows 2022 to 2025, worked out against a newer yardstick, and says older years can be asked for by mail. We searched for a mention of the repeated years and didn't find one.

**What this doesn't say**
- Not that any hospital reported wrong numbers, or that anyone hid something. The right numbers are public, one table over. It looks like a slip when the table was put together.
- Nothing about any one hospital. We don't name any.
- The state's own page may have been right all along. We only checked the open tables.

**A small one, from the same search.** New York has a [table of radiation readings](https://health.data.ny.gov/d/h55x-hu6n) from spots around nuclear sites. For 2001, the third quarter is the second quarter again at all 20 spots with a reading in both. In no other pair of quarters in a row are more than a third the same.

Data: Virginia's tables as downloaded December 31, 2026 (last updated November 16, 2026). In our [earlier search for copied years](206-copied-years.md) we missed this one: that test looked for two equal years next to normal ones, and three in a row hid each other. Our guesses are in the rules, and we got the main one wrong: we thought the numbers were 2022's (55%) and gave 2020 only 15%. A second program, written from the rules alone, found the same. Code: [hospitalyears.py](../code/augur/hospitalyears.py), rules: [vainfect.md](../plans/vainfect.md), numbers: [vainfect_count.json](../results/vainfect_count.json).
