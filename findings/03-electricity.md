# Tomorrow's electricity demand, wind and sun, against the grid operators

**What was done.** Grid operators publish a forecast for every hour of tomorrow. One recipe learned each operator's habits from its own past misses. **No weather data was used.** The same settings were then applied to places never looked at before.

| Who | What | Forecasts | Closer by | 95% range |
|---|---|---|---|---|
| 43 US operators | demand tomorrow, 2018 to 2024 | 2,501,654 | 26.1% | 25.7 to 26.6 |
| 26 European countries | demand tomorrow, 2016 to 2026 | 2,359,291 | 22.6% | 22.2 to 23.2 |
| Brazil, 25 areas | demand tomorrow, since 2022 | 1,086,936 | 11.8% | 11.0 to 12.6 |
| Australia, 5 states | demand tomorrow, since 2020 | 302,746 | 4.9% | 4.3 to 5.4 |
| New York, Southwest, Midwest | demand 1 to 5 days ahead | 4,494,095 | 27.5 to 18.2% | see results |
| 25 European countries | wind power tomorrow | 1,517,307 | 9.9% | 9.5 to 10.3 |
| 23 European countries | solar power tomorrow | 808,351 | 29.5% | 28.5 to 30.6 |
| New York, Southwest | solar power tomorrow | 270,630 | 7.4% | 6.3 to 8.5 |
| Southwest Power Pool | wind power tomorrow | 86,952 | 1.2%, a tie | 0.1 to 2.4 |

Demand: closer in all 99 places on four continents, clearly in 97.

**Say this with it.** A large part is a standing lean. Taking off each operator's average miss of the last 28 days already gives 21.0 of the 26.1 points in the US and 22.9 of the 29.5 for European sun. On top of that simple fix ours adds 6.5% (US demand), 8.9% (Europe since 2020), 6.3% (Brazil), 2.1% (Australia), 8.6% (European sun). A tougher check by another AI in December 2026: a plain straight-line rule, refitted every day for each operator on its own last year, gets most of the gain. On top of that ours adds 4.8% in Europe, about 2.3% in the US, 0.8% in Australia, and in Brazil nothing we can prove (0.8%, −0.5 to 2.1). Where an operator already forecasts well, the gain is small: Bonneville 1.9%, Duke Carolinas 2.2%, TVA 2.5%. Some filed forecasts are plainly broken and flatter us. Some operators use better numbers in house than the ones they file.

**Where the US gains come from** (added December 25, 2026, after an independent audit). The row on demand one to five days ahead is mostly New York: for tomorrow 31% closer in its 11 zones, 14% in the Midwest, 3% in the Southwest Power Pool, whose fifth day is a tie. A plain regression fitted again every day gets about nine tenths of it. For the sun, New York's "what happened" is the operator's own estimate of rooftop panels. On the metered sun of the Southwest Power Pool we beat the official number by about 13%, but not a simple 28-day scaling of it (0.6% closer, inside the noise).

**Real days (operator, ours, happened, thousand MWh).** Los Angeles 2022-05-15: 54, 69, 72. PacifiCorp East 2022-09-20: 151, 131, 131. Netherlands 2019-06-29: 192, 271, 271. Spain, sun, 2026-08-07: 254, 295, 301. Losses: Duke Florida in Hurricane Milton 2024-10-10: 105, 138, 82. Netherlands 2019-12-14: 262, 310, 253.

**A model frozen in 2018 still works.** Fitted on data to the end of 2018 and never touched again, it was 22.9% closer over the next eight years.

Code: `code/augur/eurogrid.py`, `usgrid.py`, `usiso.py`, `uswind.py`. Sealed forecasts: `live/usgridcalls`, `live/ussuncalls`.
