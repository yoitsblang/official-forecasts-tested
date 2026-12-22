# How high the sea gets at US tide stations, one to three days ahead

**What it is.** NOAA sends its forecast offices water level guidance for the coast (STOFS-2D-Global, before 2023 ESTOFS). We took the midnight run and asked how high the water would get on each of the next three days, then compared with NOAA's own tide gauges.

**Result.** 147 stations, January 2023 to November 2026, about 183,000 station days for each day ahead. Average miss in feet:

| Days ahead | Guidance as sent | Guidance, usual lean removed | Ours | Ours against the lean-free number | 95% range |
|---|---|---|---|---|---|
| 1 | 0.335 | 0.169 | 0.138 | 18.5% closer | 16.1 to 20.7 |
| 2 | 0.347 | 0.184 | 0.159 | 13.9% closer | 11.7 to 16.0 |
| 3 | 0.358 | 0.199 | 0.181 | 9.5% closer | 7.3 to 11.3 |

Against the raw number the gain is 49, 44 and 39%, but **that is not the fair figure**. Most of it is a steady lean at each station that anybody can remove. In 2023 the message sat 0.65 feet too low on the typical day; in 2025 and 2026 only 0.02.

**Checks.** Without the four stations that lean more than half a foot: 18.2, 13.6, 9.1%. With everything we know one day older (2025 and 2026): 11.8, 10.2, 8.2%.

**Flooding.** On 6,079 station days the water passed NOAA's minor flood level. The day before, ours said so 70.5% of the time, the guidance 51.9%, the lean-free guidance 69.7%. False alarms per thousand quiet days: 5.4, 7.5, 10.6. Three days out the lean-free number catches more floods than ours (66.6 against 60.4%) with twice the false alarms.

**Where ours is worse: big hurricanes.** Cedar Key, Florida, 2024-09-26 (Helene): guidance 9.8 feet, ours 8.8, water 12.3. **Do not use this in a hurricane.** Follow the National Weather Service.

**Limits.** Local forecast offices may correct the guidance themselves before they publish; that local product was not scored. **Earlier work.** Learned corrections of this same model exist: a [temporal fusion transformer](https://www.osti.gov/pages/biblio/2519284-correcting-physics-based-global-tide-storm-water-level-forecasts-temporal-fusion-transformer) in *Ocean Modelling* and NOAA's own [2025 conference poster](https://epic.noaa.gov/wp-content/uploads/2025/09/2.-Alipour-et-al-UIFCW25.pdf). The approach is not new. The useful part here is the score against the lean-free number at 147 stations over four years, and the honest hurricane failure.

Code: `code/augur/coast.py`. Numbers: `results/coast.json`. Sealed forecasts: `live/coastcalls`.
