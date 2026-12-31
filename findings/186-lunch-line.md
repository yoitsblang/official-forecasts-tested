# For nine years, city school districts crowded just above the line that halves their internet bill

**In plain words.** A federal fund called E-Rate pays part of the internet bill of schools. How much depends on the share of pupils who qualify for free or cheaper lunch. At 50% (49.5% is rounded up) a city district's own part of the bill falls from 40% to 20%. So we counted how many districts report a share just below that line and how many just above. If the line played no role, the two numbers would be about the same.

They aren't. **From 2017 to 2025, 585 city forms said 48 or 49%, and 1,044 said 50 or 51%.** Then, in 2026, it was gone: 84 below, 74 above. We don't know why.

![City districts around the 50% line](img/lunch-line.png)

| City districts, year | 48 or 49% | 50 or 51% |
|---|---|---|
| 2017 | 69 | 118 |
| 2018 | 60 | 116 |
| 2019 | 74 | 117 |
| 2020 | 68 | 108 |
| 2021 | 65 | 109 |
| 2022 | 51 | 113 |
| 2023 | 62 | 120 |
| 2024 | 67 | 125 |
| 2025 | 69 | 118 |
| **2026** | **84** | **74** |

**Why we think the line itself is behind it**
- **It's weaker where less is at stake.** In the country the same step takes a district's part from 30% to 20%. There we count 1.2 districts above for each one below, against 1.8 in the city.
- **It's not in the government's school statistics.** We found the same districts in the federal lunch counts for four of those years. On the internet form 126 city districts stand just below the line and 208 just above. In the federal count of those same districts it's 195 and 199.
- **It sits at 49.5%,** exactly where the discount changes, and not at 50.0%.
- **It's there when the form is first filed.** The fund's later checks neither make it nor remove it.

**This doesn't show cheating.** Counting carefully pays off near the line, and that's allowed. Schools may send surveys to families or look for brothers and sisters of pupils who already qualify. [Advisers openly recommend](https://e-ratecentral.com/Resources/Educational-Information/Application-Tips/Discount-Rate-Optimization) taking extra care near the steps. Finding children who really qualify would give the same picture. The data can't tell the two apart, and we name no district.

**What it's good for.** The FCC [asked in 2026](https://docs.fcc.gov/public/attachments/FCC-26-41A1.txt) whether lunch numbers are still a good way to set the discount. Here is one fact for that: the big step rewards those who count hardest. A discount that rises little by little would take that reason away. And a district at 48 or 49% may want to check whether it has missed children who qualify, by the rules.

**What this doesn't say**
- The money is small for a national program: roughly 2 to 3 million dollars a year, with a range of about 1 to 5, and most of it from a few very large districts.
- Not every step shows it. There's nothing at 20%, and at 75% we saw it only in cities and only up to 2019.
- The match with the federal counts was made by number, or by name, state and size. Where we could check, the name was right 89 times in 100. And the two counts can differ for good reasons.
- We first saw the crowding in 2020 to 2026 and then tested it on 2017 to 2019, which we hadn't looked at. One guess (at least 25% extra just above the line) missed narrowly: it was 23%. We had added 2026 to the other years and didn't notice that it was different. The second count did.

Data: [E-Rate applications](https://opendata.usac.org/d/9s6i-myen), school districts with 200 or more pupils, the current form, one row per district and year, read December 31, 2026. Federal counts: [NCES, Common Core of Data](https://nces.ed.gov/ccd/). The rule: [47 CFR 54.505](https://www.law.cornell.edu/cfr/text/47/54.505). A second program, written from the rules alone, found the same crowding. Code: [lunchline.py](../code/augur/lunchline.py) and [lunchline_federal.py](../code/augur/lunchline_federal.py), plan and all results: [lunchline.md](../plans/lunchline.md), counts: [lunchline_counts.csv](../results/lunchline_counts.csv).
