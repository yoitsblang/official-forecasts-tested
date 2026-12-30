# New York bans No. 4 heating oil on July 1, 2027. 620 big properties still reported burning it for 2025

**In plain words.** No. 4 is a thick heating oil. [Local Law 32 of 2023](https://intro.nyc/local-laws/2023-32) forbids it in every New York building from July 1, 2027, with a fine of $2,500 to $10,000. City property and public schools had to stop on July 1, 2025. We looked for a public count of who is left and didn't find one, so we counted. Large buildings must report their fuel to the city every year, and those reports are public.

| Reports for | Properties that burned No. 4 oil | Million gallons |
|---|---|---|
| 2022 | 1,244 | 46.3 |
| 2023 | 1,093 | 32.8 |
| 2024 | 880 | 27.0 |
| **2025** | **620** | **17.6** |

![Properties by year and our forecast](img/no4-oil.png)

**It is going down, and faster each year.** Of the properties that burned it in 2022, 17% had stopped a year later. After 2023 it was 25%, after 2024 34% (of those that reported again). About seven in ten of the last group report No. 2 oil instead, a lighter heating oil; most of the others report gas.

**Our forecast, written down on December 30, 2026:** about 435 properties will report No. 4 for 2026 (range 360 to 510). Those reports should come out in the second half of 2027, after the ban has begun. If that is right, a few hundred big buildings go into the last months with the change still ahead of them.

**What the permits say about the 620**
- 239 now have a permit for another fuel, most of them issued in 2025 or 2026. Many have probably changed already.
- 63 still have a valid permit that names No. 4. Every one of these permits ends by June 30, 2027.
- **318 have neither.** For 154 the No. 4 permit ran out and nothing newer is there; 135 aren't in the permit table under their building number. 85 of the 318 are schools. That doesn't mean they broke a rule: numbers can be wrong, and papers can be on their way.

The law also says that no permit for No. 4 may be issued or renewed on or after June 30, 2024. In the table 273 carry a later issue date, most from the second half of 2024. We don't know why; they may have been applied for earlier, or the date may mean something else.

**What we got wrong.** For a moment it looked as if the two city tables contradict each other, because 212 of the 620 have a permit for No. 2 oil. We guessed that at least 60 of these permits were older than 2025. Only 22 were. So it is mostly timing, and we don't claim a contradiction. We had also guessed that most owners who got a new permit since 2024 went to No. 2 oil; in the permit table most went to gas.

**What we can't see.** Buildings under 25,000 square feet mostly don't report. An owner can tick the wrong fuel. The reports for 2025 cover the whole year, so a building that changed in the summer still counts, and the same goes for the 95 schools among the 620.

**What could be done with it.** The city can put the two tables together and write to the 318 now, not in July. If your building is one of them, the city's [NYC Accelerator](https://accelerator.nyc/building-laws/ll32) gives free help with the change.

A second program, written separately from the rules alone, gave the same numbers for the first table and the permits. Data, read December 30, 2026: [energy reports](https://data.cityofnewyork.us/d/5zyy-y8am), [boiler permits](https://data.cityofnewyork.us/d/f4rp-2kvy). Groups of buildings whose parts also report are counted once. No building is named. Code: `code/augur/no4oil.py` and `code/augur/oilfiles.py`; results: `results/no4oil_files.json`. Plan with the guesses made before each count: [plans/no4oil.md](../plans/no4oil.md).
