# F481: did Connecticut's paid batteries run when the grid needed them most?

Written 11:54 AM, December 29, 2026. Seen before: the list of battery events (how many a year, and their hours: until 2024 mostly 3 to 8 PM, since 2025 mostly 5 to 8 PM), and the enrollment totals. Not seen: any battery output, any hourly grid demand next to it.

**Question.** Electricity customers in Connecticut pay for the Energy Storage Solutions program. Home and business batteries get money to run when demand on the grid is highest. New England shares out the cost of its power plants by each customer's use in the one highest hour of the year. Did the batteries run in that hour, and in the ten highest hours of each summer?

**Sources.** Battery output for each 15 minutes: data.ct.gov jjyf-pk6e (negative = giving power). Events: data.ct.gov fp4w-6kus. Enrollment: uy2c-bbdw. Grid demand by hour for ISO New England: U.S. Energy Information Administration, form 930, reported demand.

**Rules.**
1. Year by year 2023 to 2026, summer = June to September. Hours in Eastern local time, named by their start.
2. Peak hour = the hour with the highest demand of the whole calendar year. Top ten = the ten highest hours from ten different days.
3. Battery output in an hour = minus the average of the four quarter hours, homes and businesses apart and together. "Running" = giving at least 25% of the highest hourly output reached in that summer.
4. Also: share of the event hours that fall on the ten highest days, and output per hour of the day on those days.
5. Compare with a fixed plan that needs no forecast: 5 to 8 PM on every weekday of the summer.
6. Placebo: the same ten days moved by seven days.

**Guesses, written first.**
A. Batteries were running in the year's highest hour in all four years.
B. In at least 32 of the 40 top hours they were running.
C. On the peak day, output in the peak hour is under 70% of the best hour of that same day in at least two of four years, because the event window doesn't sit on the peak.
D. Businesses give more than twice as much as homes in 2026.

## Results (December 29, 2026)
Second count by a helper that saw only the rules: same hours, same megawatts.

| Year's highest hour | Demand | Homes | Businesses | Total | Best hour that day |
|---|---|---|---|---|---|
| 2023-09-07 17:00 | 23,475 | 0.186 | 0.002 | 0.188 | 0.188 |
| 2024-07-16 18:00 | 24,255 | 0.815 | 0.358 | 1.173 | 1.173 |
| 2025-06-24 18:00 | 25,898 | 2.780 | 0.352 | 3.132 | 3.132 |
| 2026-07-02 18:00 | 25,289 | 7.393 | 0.718 | 8.111 | 10.045 |

- A holds (4 of 4). B holds (35 of 40). C fails (81% or more of the day's best in every year). D fails (businesses gave a tenth of what homes gave).
- Placebo: the same hours seven days earlier, 32 of 40. The batteries run on most summer weekday evenings.
- Business projects: 51 with 93.3 MW. Complete 7 (1.13 MW), pending payment 1 (7.71, switched on September 30, 2026), completion papers handed in 2 (9.80), pending dispatch software 3 (0.15), in installation 38 (74.52, of which 48.7 MW approved more than two years ago).
- Five business systems (4.43 MW) have a start date before summer 2026 but aren't complete and don't show in the output.
