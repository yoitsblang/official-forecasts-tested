# Connecticut's paid batteries ran in the grid's busiest hour every year. The big ones mostly aren't connected yet

**Found December 29, 2026. Two independent counts agree.** Electricity customers in Connecticut pay for a program that puts batteries into homes and businesses. The batteries are meant to help when the grid is under the most strain. We compared their output, quarter hour by quarter hour, with the demand on New England's grid.

![Battery power in the busiest hour, and where the business projects stand](img/battery-hours.png)

## What we found

| Busiest hour of the year | Demand in New England | Batteries gave | From homes |
|---|---|---|---|
| September 7, 2023, 5 PM | 23,475 megawatts | 0.2 megawatts | nearly all |
| July 16, 2024, 6 PM | 24,255 | 1.2 | 70% |
| June 24, 2025, 6 PM | 25,898 | 3.1 | 89% |
| July 2, 2026, 6 PM | 25,289 | 8.1 | 91% |

- **They were on in the busiest hour in all four years.** They were also on in 35 of the 40 busiest hours, taking the ten busiest summer days of each year.
- **The five misses were about timing.** Three times in 2024 the busiest hour came before the batteries were switched on. Twice in July 2025 it came after they had stopped.
- **It grows fast.** The output in the busiest hour went up more than 40 times in three years. It's still tiny: 0.03% of what New England used in that hour.
- **Homes do nearly all of the work.** Yet the program is just as much about businesses. 51 business projects with 93 megawatts are on the state's list. Seven of them, with 1.1 megawatts, are marked complete. An eighth, with 7.7 megawatts, was switched on on September 30, after the summer.
- **38 business projects with 75 megawatts are still being installed**, and about two thirds of that was approved more than two years ago.

## Why the business batteries are waiting

It isn't the batteries. The finished business ones gave more of their full power in the 2026 peak hour than the home ones did.

The Connecticut Green Bank, which helps run the program, names the reason in its [plan for this budget year](https://www.ctgreenbank.com/wp-content/uploads/2026/09/FY-27-Comprehensive-Plan-June-2026.pdf): getting connected to the grid. It says that the utilities take longer than the standards allow, that the cost of upgrades becomes known late, and that some projects have stalled or been withdrawn. The state's regulator counted [134 megawatts of active business projects](https://energystoragect.com/wp-content/uploads/2026/12/260805-120226.pdf) at the end of June 2026. The list has 93 today.

The goal is 580 megawatts by 2030. The state's own count of what's [installed is 27](https://www.iso-ne.com/static-assets/documents/100042/ct_dgfwg_12072026.pdf).

## What this doesn't show

- **No money is gone.** A business gets its grant only [once the battery is installed and works](https://www.ctgreenbank.com/wp-content/uploads/2026/05/CGB_BOD_Draft_Meeting-Minutes_042426.pdf). About $25 million is set aside for the unfinished ones.
- **Long waits are allowed.** The program's rules give a large project two to three years, and more if it's extended.
- **They didn't pick out the busiest days.** The batteries run on most summer weekday evenings. Moved seven days back, the same hours still find them on 32 times out of 40.
- **The busiest hour depends on who measures.** We used the figures that the grid operator reports to the U.S. Energy Department. One of the operator's own later measures puts the 2025 peak an hour earlier, before the batteries started that day. For 2024 there's an hour of difference too, but the batteries ran in both.
- Five business batteries, 4.4 megawatts, have a start date before the summer of 2026 but aren't marked complete, and they don't seem to be in the output file. If they ran, businesses did more than we show.
- Business output is missing before September 2023, so the 2023 split says little.

## How we checked

We wrote the [rules and four guesses](../plans/battery-hours.md) first. Two held: the batteries were on in the busiest hour every year, and in at least 32 of the 40. Two failed. We thought that the hours were badly chosen, with less than 70% of the day's best output in the peak hour. It was more than that every year. And we thought that businesses would give twice as much as homes in 2026. It was one tenth.

A second counter saw only the rules and got the same hours and the same megawatts. Sources: the state's files of [battery output](https://data.ct.gov/d/jjyf-pk6e), [events](https://data.ct.gov/d/fp4w-6kus) and [projects](https://data.ct.gov/d/uy2c-bbdw), and the [hourly demand](https://www.eia.gov/electricity/gridmonitor/) that the U.S. Energy Information Administration publishes. The code is in `code/augur/batteryhours.py`.

The regulator has ordered a public page that marks each year's busiest hour next to the batteries' output, due by April 2027. If its numbers differ from ours, we'll correct this page.
