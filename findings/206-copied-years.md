# Four public tables where one year is just another year again

**In plain words.** In four public tables from Pennsylvania, Washington and Connecticut, a whole year carries exactly the same numbers as the year next to it, for every county, library or school program. Two of the four are certain, because the state's own papers have other numbers for that year. In Pennsylvania's table on career and technical schools, the pandemic school year 2020-21 isn't there at all: it shows 2021-22 instead.

![Four tables, with the year that looks copied in orange](img/copied-years.png)

| Table | What repeats | In how many | Normal in the same table |
|---|---|---|---|
| [Pennsylvania, career and technical education](https://data.pa.gov/d/7ir8-hmn5) | High school students: 2020-21 = 2021-22 | 1,687 of 1,687 programs | about 6% |
| The same table | Every student number: 2015-16 = 2016-17 | 2,464 of 2,464 programs | about 6% |
| [Pennsylvania, births and opioid use disorder](https://data.pa.gov/d/4y4s-y2hd) | Births in the year: 2017 = 2018 | 67 of 67 counties | about 5% |
| [Washington, people on Medicare](https://data.wa.gov/d/9bjy-hi93) | 12 of 13 number columns: 2008 = 2009 | 39 of 39 counties | 0% |
| [Connecticut, public libraries](https://data.ct.gov/d/kf75-36tt) | Card holders, programs, attendance, collection: 1999 = 2000 | all 167 to 178 libraries | about 2% |

**How we know which year is wrong**
- **Pennsylvania, 2020-21: certain.** The state's [report on its career centers](https://www.pa.gov/content/dam/copapwp-pagov/en/education/documents/instruction/career-and-technical-education/administrative-resources/pennsylvania%20career%20and%20technical%20centers%20report%202024.pdf) lists each center by year. The table's 2020-21 number equals the report's **2021-22** number in 67 of 71 centers, and the report's 2020-21 number in none. In the four other years the two agree in nearly every center. For these 71 centers the report has 46,876 students in the pandemic year. The table has 49,034. So the drop of that year is mostly gone.
- **Pennsylvania, births in 2018: certain.** The four quarters add up to the year in every county we can check, except in 2018. There they add up in 1 of 64, and the year's number is the sum of 2017's quarters in all 64. The table's own line for the whole state says 126,359, and the counties add up to 128,541. The table gives a rate for the year in 45 counties, and all 45 are worked out with 2017's births. In 10 of them that moves the rate by more than 5%.
- **Pennsylvania, 2016-17: very likely.** The state's [2020 plan](https://www.pa.gov/content/dam/copapwp-pagov/en/stateboard/documents/about-the-board/board-actions/2020/perkins%20v%20plan%204-year.pdf) has 67,648 high school students for 2015-16 and 67,294 for 2016-17. The table has 67,648 twice. In both years the table also has far fewer students after high school than the plan (22,726, against 75,563 and 72,804).
- **Washington and Connecticut: likely, not certain.** We found no other source for those years. But the numbers stand still for a year and then jump one and a half to two times as far as before. That fits a second year that was never filled in.

**What it's good for**
- **If you use one of these tables:** leave the orange year out, or take it from the state's reports. A chart of Pennsylvania's career schools through the pandemic comes out wrong.
- **If you use any table by year:** check whether two years in a row are the same. It takes a minute. A total that doesn't change at all is the first sign.

**We tried to explain it away.** We read the notes that come with each table and found nothing about it. We also found tables where equal years are right, and left them out: prison beds that count the building's design, aid frozen by law, fees that really didn't change. In the library table the population and a wealth rank repeat in other years too. That can be right, if one official number was used for two years, so we don't count those.

**What's already known.** That public tables hold repeated rows is well known; the federal office for audits [lists such a case itself](https://www.fac.gov/data/reliability/concerns/2024-02-01-duplicate-rows/). We looked for a study of whole years that repeat and found none. There may be one. We've seen it before ourselves, in [Connecticut's list of people on state health plans](200-swapped-towns.md), where 2018 and 2019 are the same.

**What this doesn't say**
- We don't know how it happened, and nobody was trying to hide anything as far as we can see. It looks like a slip when the table was put together.
- We don't know if anybody relied on these years.
- How common it is: we went through 6,076 public tables of states and cities. 887 of them have places and years we could compare, and five have such a year: these four and Connecticut's health plans, above. That's about 1 in 180. Smaller slips, and tables with other layouts, would get past us, and the tables aren't a random pick.
- "Births" here are deliveries in hospitals, stillbirths included, as the table counts them.

Data: the four tables, downloaded December 31, 2026. A second program, written from the rules alone, found the same repeats. Code: [copiedyears.py](../code/augur/copiedyears.py), rules: [copiedyears.md](../plans/copiedyears.md), numbers: [copiedyears_count.json](../results/copiedyears_count.json).
