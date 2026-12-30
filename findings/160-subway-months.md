# Why a subway station can lose most of its riders on paper: a few days without one way of paying

**In plain words.** The MTA publishes two tables of subway riders: one by the hour and one by the month. For most stations they agree. In 2,025 station-months between December 2021 and November 2026 they didn't: the monthly number was far lower, or there was no row at all. We asked the MTA. **Nothing is broken: it is a rule, and we tested it.**

**The rule, in our words.** The monthly table counts a way of paying (MetroCard, or OMNY, the tap) only if the hourly table has data for it on every day of that month. If one of the two has a day without data, the month shows only the other. If both have one, the month has no row.

**The test.** We drew 12 of the 60 months by lot and counted, for each station and each way of paying, the days with data. Then we added up only the complete ones and compared.

| | Station-months | The rule gives the monthly number, or rightly no row |
|---|---|---|
| All | 5,088 | 5,088 |
| Those that had looked odd | 351 | 351 |

"Gives the number" means within 1%. In 272 of the 351 odd ones only one to three days were missing.

**An example.** The Wall St station of the 4 and 5 trains was nearly empty on the weekend of August 23 and 24, 2025. The hourly table has 5 and 8 MetroCard riders on those two days and no taps at all. Sunday the 17th has no taps either. So all 244,239 taps of August are left out, and the monthly table shows 40,163 riders instead of about 284,400. In July and September it shows about 334,000 and 338,000.

![How many days were missing](img/subway-months.png)

**What to do with it.** If you look up one station (for a shop, a lease or an article) and a month suddenly drops, add up [the hourly table](https://data.ny.gov/d/5wq4-mkjj) for that month before you believe the drop. The MTA says itself that the hourly table is the more reliable one for single stations. For the whole city it hardly matters: about 2% of the riders.

**Our own mistake.** We first took this for a possible error in the table and told the MTA so. It wasn't one. The table's overview does say that the two are similar but not the same; it doesn't say yet how far a single station can be off.

**What this does not show.** We tested 12 months, not all 60. The Staten Island Railway and the tram are left out. A day without data can be a closed station, or a day nobody paid that way; we didn't look up the reasons.

Data: [monthly table](https://data.ny.gov/d/ak4z-sape), hourly tables [2020 to 2024](https://data.ny.gov/d/wujg-7c2s) and [from 2025](https://data.ny.gov/d/5wq4-mkjj). Code: `code/augur/subwaymonths.py`. Plan with the guesses made before the test: [plans/subwaymonths.md](../plans/subwaymonths.md). Thank you to the MTA's open data team for the clear answer.
