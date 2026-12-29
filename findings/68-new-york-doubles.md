# New York's data site counts CUNY's students three times and a fraud report five times

**Found December 27, 2026.** After [Connecticut](65-doubled-files.md) we checked New York State's open-data site, [data.ny.gov](https://data.ny.gov/), in the same way: is any whole block of records in a file more than once? We went through more than 960 of its 1,039 files in full. Eighteen have blocks that are. The rest are very small files or too large for the site to count. A web search found no earlier report of it.

![What four files show, and the real number](img/new-york-doubles.png)

**Update, December 29, 2026.** The MTA's open data team has taken the repeats out of the Long Island Rail Road elevator file. We checked: every month is there once now. They also told us that the subway turnstile files are retired, because turnstile counts don't measure ridership well; for riders they point to the hourly ridership files. The other files in the table are as we found them on December 27, unless a line says otherwise.

## What is in there more than once

| File | What repeats | File shows | Really |
|---|---|---|---|
| [Fraud checks in welfare and food stamps](https://data.ny.gov/d/uubd-eei2) | January to March 2026, **five times** | 60,315 new cases checked | 12,063 |
| the same | April to June 2026, twice | 28,906 | 14,453 |
| the same | July to September 2017, three times; three more quarters (2021, 2022, 2024) twice | | |
| CUNY enrollment, [by college](https://data.ny.gov/d/487n-fp4r) and [in total](https://data.ny.gov/d/366h-mnau) (two files) | fall 2019, **three times** | 813,726 students | 271,242 |
| [Airport passengers](https://data.ny.gov/d/vpv5-zd4k) | 1997 to 2022 three times, 2023 twice | 147.6 million boarding in 2022 | 49.2 million |
| [Complaints about auto insurers](https://data.ny.gov/d/h2wd-9xfe) | 2024, twice | 10,302 | 5,151 |
| [Closed welfare cases](https://data.ny.gov/d/4x9s-7y8g) | July and August 2017 twice, October 2020 to March 2021 three times | 13,146 closed for money reasons, December 2020 | 4,382 |
| [Youth in state custody](https://data.ny.gov/d/9vgs-jnha) | 2016, twice | | |
| [Oil and gas wells](https://data.ny.gov/d/qcf2-zajk) | 1993, twice | 43.6 billion cubic feet of gas | 21.8 billion |
| [Elevators of the Long Island Rail Road](https://data.ny.gov/d/9hjt-526f) | January 2021 to June 2022, twice (**corrected December 29**) | percentages, no sum | |
| [Power Authority rates](https://data.ny.gov/d/2x8p-pewm) | two dates (October 2019, April 2025), twice | prices, no sum | |
| Subway turnstiles, [2015](https://data.ny.gov/d/ug6q-shqc), [2016](https://data.ny.gov/d/ekwu-khcy), [2018](https://data.ny.gov/d/bjcb-yee3), [2019](https://data.ny.gov/d/xfn5-qji9), [2020](https://data.ny.gov/d/py8k-a8wg) (five files) | 18 whole weeks, twice; 13 of them in 2020 | | |
| Thruway trips by entrance and exit, [spring 2018](https://data.ny.gov/d/u86z-3xmg), [2020 by the hour](https://data.ny.gov/d/r8tn-bjyq), [April to September 2020](https://data.ny.gov/d/rd33-n4tx) (three files) | 11 whole days, twice | 739,042 vehicles on September 22, 2020 | 369,521 |

Two more things turned up:

- In the insurance file, **2015 and 2016 are the same**: all 158 companies with the same numbers. One year must be a copy of the other. We can't tell which.
- The subway files for 2015 to 2020 also **miss 21 whole weeks**. The hourly Thruway file for 2020 misses 57 days between January 1 and December 13, most of them in October, November and December.

## Why we call it an error

- The state's own guide to the fraud file says there is "one record for each quarter" for each district. For early 2026 there are five.
- The site keeps the time each row was loaded. The CUNY rows came in three loads within two hours. The airport file got its whole history again in 2024, 2025 and 2026.
- The Thruway proves itself wrong. Two of its files cover the same days of September 2020. For eight days one file shows exactly twice the vehicles of the other, and with each record counted once they agree to the vehicle.
- One copy fits the years around it. CUNY had 274,906 students in 2018 and 261,134 in 2020.

## What this does not show

- **No sign of fraud.** These look like uploads done twice. We don't know that any state report used the doubled numbers.
- Some copies differ a little. In six other quarters of the fraud file every district is there twice with different numbers, which looks like a correction added without taking the old rows out. A sum over the file counts both. In the youth file for 2016, the counts for Black and white youth are swapped between the two copies.
- Turnstile counters are running totals. Riders worked out from the difference between two readings are not doubled, but counts and averages of rows are.
- We looked only for repeats and gaps. A number can be wrong in other ways.

**If you use these files:** keep one row for each period and place, not just each different row. Where one field changed, dropping exact copies is not enough.

**Second count.** A separate Claude got the file names and the question, not our code or numbers. It found the same blocks. It also corrected us: we had first dropped only exact copies, which left 12,310 for early 2026 instead of 12,063. And it found the copied insurance year. The three Thruway files turned up later and were checked against each other instead.

Code: [`nyaudit.py`](../code/augur/nyaudit.py) prints the table for the small files, [`ctportal.py`](../code/augur/ctportal.py) scans a whole site (set `AUGUR_PORTAL=ny`). Plan and log: [plan](../plans/new-york-files.md). Numbers: [`nyportal_audit.json`](../results/nyportal_audit.json).
