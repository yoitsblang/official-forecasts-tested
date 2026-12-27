# Connecticut's public files count the same thing twice: police stops, prisoners, children in care

**Found December 27, 2026.** Connecticut puts its public records on one site, [data.ct.gov](https://data.ct.gov). We read the site's 643 data files and looked for blocks of records that were entered more than once. **20 files have them.** A web search found no earlier report of it.

![Two of the files, as shown and as they should be](img/doubled-files.png)

## The ones that matter most

| File | What is in there twice | The file shows | Each record once |
|---|---|---|---|
| [Traffic stops, racial-profiling project](https://data.ct.gov/d/nahi-zqrt) | every stop of 2018 | 1,016,722 stops | 508,361 |
| the same, Stamford police | every stop of 2018 | 31,010 stops | 15,505 |
| [Index of marriages 1897-2001](https://data.ct.gov/d/fy7b-hj53) | grooms from "Mathieu" to Z, three times | 3,322,380 rows | about 1,806,510 |
| [State real property](https://data.ct.gov/d/meyk-xprb) | every property | $24.6 billion assessed | $12.3 billion |
| [Housing production](https://data.ct.gov/d/6urm-da9a) | the September 2026 version was left in when December's came | $18.1 billion of projects, 56,376 homes | $9.4 billion, 29,425 homes |
| Children entering state care, by [race](https://data.ct.gov/d/pzq4-rqam), [age](https://data.ct.gov/d/dwa8-rgn8), [gender](https://data.ct.gov/d/sjxh-skrh) | fiscal 2017 | 4,650 children | 2,325 |
| Children leaving care, by [race](https://data.ct.gov/d/2s8m-2xqm), [age](https://data.ct.gov/d/8j4j-nxky), [gender](https://data.ct.gov/d/cu87-7qvx) | fiscal 2017 | 4,242 | 2,121 |
| [Adoptions, by age](https://data.ct.gov/d/csij-ajuj) | fiscal 2013 | 1,100 | 550 |
| [Prison population by day](https://data.ct.gov/d/n8x6-s299) | all of December 2016 and June 2017 | 29,572 people on December 15, 2016 | 14,786 |
| [Prison population by quarter](https://data.ct.gov/d/f8ar-pgu4) | the quarter to September 30, 2019 | 26,148 | 13,074 |
| Daily lists of [sentenced](https://data.ct.gov/d/um73-fxm4) and [pre-trial](https://data.ct.gov/d/b674-jy6w) inmates | single days; February 18, 2022 five times | 28,200 sentenced that day | 5,640 |

The other five are closed COVID-19 files with a day or a week in them more than once ([1](https://data.ct.gov/d/ekim-wqrr), [2](https://data.ct.gov/d/vjim-iz5e), [3](https://data.ct.gov/d/ybkg-w5x2), [4](https://data.ct.gov/d/iygb-ftks), [5](https://data.ct.gov/d/a56x-q36a)).

## Two more mistakes in the same files

- **Half a year of police stops is missing.** The traffic-stop file has nothing at all from April to September 2015. For October 2014 to September 2015 it holds 249,400 stops; the state's own [report on that year](https://imrp.dpp.uconn.edu/wp-content/uploads/sites/3351/2021/09/May-2016.pdf) counts 586,849. So the state had them, and the public file does not.
- **Prison numbers copied from the quarter before.** For the quarter to September 30, 2019, all 14 prisons have exactly the population of the quarter to June 30. The state's daily file gives an average of 12,985 people for that quarter, not 13,074. One prison, Northern, is listed with 193 people; the daily file says 79.

## Why it matters

- **Police stops.** The file exists so that anyone can check police for racial profiling. With one year in it twice, the state seems to have made a million stops in 2018, and a statistical test takes the evidence for that year to be twice as strong as it is.
- **Children in care.** A chart of the file shows the number of children taken into care doubling in 2017 and falling back in 2018. That never happened: it was 2,328, 2,325 and 2,211.
- **Family history.** A marriage of a Mr. Smith is found three times, one of a Mr. Lee once.

## How we know it is a mistake

- In the 2018 traffic stops, every record is there an even number of times, with the same incident number and the same minute. In all other years not one complete record repeats. The state's own [report on 2018](https://assets.website-files.com/6076e3f57e39855392637f16/608969ac86055d0bd5d5e680_2018-Connecticut-Racial-Profiling-Report.pdf) counts 508,361 stops, 15,505 of them in Stamford: exactly our numbers with the repeats taken out. So the report is right and the public file is wrong.
- For state property, the site's own log of October 16, 2024 says 6,813 rows created and none deleted. The office's own spreadsheet has 6,813 properties worth $12,296,643,294.
- The marriage index came in two parts, split where an Excel sheet is full (1,048,575 rows and a header). The second part was loaded on May 29, 2025, again on October 6, 2025 and again on November 23, 2026.

The usual cause: new data were added without taking the old ones out.

## What this does not show

- It does not show that anyone meant to mislead, and not that money was paid wrongly. We found no sign that payments used the doubled property list, and the official 2018 traffic-stop report used the right number.
- Some other files hold repeated rows for good reasons, for example lists without a case number. Those are not counted here.
- Five of these files describe closed COVID-19 counts and will hardly be used again.
- It has nothing to do with the known case of [false stop records by state troopers](https://news.yahoo.com/ct-police-falsified-thousands-reports-191200233.html). That was about what officers entered. This is about how the file was put on the site.
- Our plan spoke of whole loads that repeat. While reading we also found repeated years, months and days inside one load, and we count those too.

**If you use these files:** drop complete repeats before counting. For state property leave out the columns `location` and `exempt_code_desc`; for housing keep only the newest load (`:created_at`).

**Second count.** A separate Claude got 14 file numbers and the question, not our answer. Ten were files we had marked, four were files we thought clean. It found the same ten and cleared the same four, and its counts agree with ours on every figure both of us worked out. It also found the two extra mistakes above, which we had missed; we then checked them ourselves. The state property file had its own separate count before, with the same result. The other nine files were counted only by our code.

Code: [`ctportal.py`](../code/augur/ctportal.py). `python -m augur.ctportal verify` asks the site again and prints every number above. Rules, written before the scan: [plan](../plans/doubled-files.md). All results: [`ctportal_audit.json`](../results/ctportal_audit.json).
