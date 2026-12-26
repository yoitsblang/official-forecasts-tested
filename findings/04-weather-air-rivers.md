# Weather, air and rivers

All tests: rules first, only earlier dates to learn from, one look, then attempts to break the result.

| Official forecast | What | Forecasts | Closer by | 95% range |
|---|---|---|---|---|
| State and local air agencies | tomorrow's air quality index | 208,341 | 24.4% | 23.6 to 25.3 |
| National Weather Service river centers | river level 1 to 3 days ahead, 116 rivers | 321,498 | 12.0% | 11.2 to 12.9 |
| National Weather Service odds | gusts of 35 mph tomorrow, 63 airports the model had never seen | 225,029 | 10.8% | 9.7 to 11.9 |
| NOAA Storm Prediction Center | reports of damaging wind, next day | 2,179 days | 9.6% | 8.4 to 10.9 |
| National Weather Service guidance | highs and lows, 127 airports | 1,366,818 | 8.6% | 8.3 to 8.9 |
| National Weather Service odds | thunder tomorrow, 63 airports never seen | 225,029 | 7.6% | 6.9 to 8.3 |
| NOAA Space Weather Prediction Center | chance of a strong flare tomorrow | 6,177 days | 6.7% | 5.0 to 8.5 |

**After the change of May 5, 2026.** The Weather Service replaced the model behind these odds that day. Another AI repeated the airport test on the 28,762 windows since then: gusts 14.2% (12.0 to 16.3) and thunder 4.9% (3.3 to 6.8) still hold. For rain nothing is left (−0.6%), so we make no claim for rain. In the first weeks after the change our chances were also badly off in single ranges, because we had learned from the old model.

- **Air quality.** Agencies missed by 11.4 points on the typical forecast of 2023, ours by 8.1. Outside California on smoke days over 100 there is almost no gain (39.8% caught against 41.2%).
- **Rivers.** The first score was 15.6%. Twelve gauges turned out to measure the sea and twelve more had a fixed gap between two zero points; without them it is 12%. **On fast rises ours is 3.8% worse.** This does not see a flash flood coming. **At the peak itself the official number is better** (added December 25, 2026, after an independent audit): on 1,744 river crests of two feet or more it was 5.8% closer than ours (4.5 to 7.0), on 720 crests of four feet or more 8.5%, and closer at 83 of 107 gauges. Both guess peaks too low, by 1.4 feet and 1.8 feet. Ours earns its 12% on steady and falling water. For a flood, use the official forecast.
- **Highs and lows.** Typical miss 2.22 against 2.03 degrees Fahrenheit; 127 of 127 airports better.
- **Rain.** We were 4.7% closer until the Weather Service upgraded its blend in May 2026. Since then it is a tie. We count it as a tie.
- **Damaging wind (added December 25, 2026).** We count what people report to the Weather Service, as NOAA's own outlook does. Of 277,087 such reports since 2015, 80% are fallen trees, branches or wires without a measurement, and only 15% are measured gusts of 58 mph or more. There are far more reports where more people live. An audit of our first version, which has no storm model in it, found that its lead of 6.0% shrinks to 2.2% when only measured gusts count. The version in the table (9.6%) was checked on December 26, 2026, on 11,758 cases with a measured gust of 58 mph or more nearby. **As it stands it has no lead on measured gusts:** rescaled to them it is 0.4% behind the outlook rescaled the same way (range 0.0 to 0.8). It is good at saying where damage will be reported. Taught again from the start on measured gusts only, the same method does have a lead: 4.8% (4.1 to 5.6) against a version of the outlook that also knows where such gusts were measured before.
- **Not counted.** Tornadoes (2.5% closer) and large hail (4.6% closer) failed our rule about honest odds.

Real cases (official, ours, happened). High at Corpus Christi 2023-01-31: 55, 44, 40 F. Low at Brownsville 2022-02-25: 52, 45, 43 F. Flint River near Molena 2024-02-14, two days ahead: 30.8, 26.1, 26.8 feet. Losses: high at Baton Rouge 2024-01-15: 47, 37, 51 F. East Cache Creek near Walters 2025-04-28: 19.6, 16.4, 27.8 feet.

Code for temperatures and rivers: `code/augur/ustemp.py`, `rivers.py`. Sealed forecasts: `live/`.
