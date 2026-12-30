# F582. Why a subway station's month sometimes shows only one way of paying

Plan written 08:17 AM, December 30, 2026, after the MTA explained its rule and before the rule was tested.

**What we had seen.** The MTA's monthly station table agrees with its hourly tables for most stations. In 967 station-months it is lower and matches MetroCard alone or OMNY alone. In 1,058 more the station has riders in the hourly table and no monthly row (December 2021 to November 2026).

**What the MTA says (December 30, 2026).** The monthly table takes a way of paying only if there is data for it on every day of the month. If one of the two has a gap, the month shows only the other. If both have one, there is no row.

**Test.** Twelve months drawn by lot (seed 582) out of the 60. For each station and way of paying we count the days with at least one row in the hourly table. Rule: add up the ways of paying that have every day of the month. None: no row. Then compare with the monthly table, to within 1%.

**Guesses, with the chance from our own record**
A. The rule gives the right number, or rightly no row, in at least 98 of 100 station-months. (share: 57)
B. It explains at least 90 of 100 station-months that looked odd to us. (share: 57)
C. Most gaps are of one day or a few: in at least half of the odd station-months the missing way of paying lacks at most 3 days. (share: 57)

**Use.** Anybody who looks up one station (a shop, a landlord, a reporter) can tell from the hourly table whether the monthly figure is whole.

## Results (08:57 AM, December 30, 2026)
Twelve months, 5,088 station-months. The download had to be split into steps of four days; nothing else changed.
- **A held:** the rule gives the monthly number to within 1%, or rightly no row, in 5,088 of 5,088.
- **B held:** all 351 odd ones are explained (179 with one way of paying, 172 without a row).
- **C held:** 272 of the 351 (77.5%) lack one to three days.
Example looked up afterwards, not part of the draw: Wall St (4,5), August 2025: no taps on August 17, 23 and 24.
