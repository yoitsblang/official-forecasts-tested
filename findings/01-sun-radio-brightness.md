# The Sun's radio brightness, one to three days ahead

**What it is.** F10.7 is the strength of the Sun's radio hum at a wavelength of 10.7 cm, measured at noon in Penticton, Canada. Satellite operators use it to work out how much the upper atmosphere will drag on satellites. Every evening the US Air Force and NOAA issue one joint forecast for the next three days.

**What was done.** 9,543 of those evening reports, October 2000 to December 2026, were read. A small model learned how the official number usually misses, from earlier years only. Rules were written down first and scored once.

| Days ahead | Official miss | Our miss | Closer by | 95% range | Years closer |
|---|---|---|---|---|---|
| 1 | 3.69 | 3.22 | 12.7% | 11.2 to 14.2 | 21 of 23 |
| 2 | 5.41 | 4.78 | 11.6% | 10.2 to 13.1 | 22 of 23 |
| 3 | 6.96 | 6.25 | 10.3% | 8.9 to 11.7 | 22 of 23 |

Average miss in solar flux units, about 8,349 days, 2003 to 2025. The best simple rival (the average of the official number and today's value) is beaten too, by 6.6, 8.5 and 8.8%.

**Checks.** Official typing errors removed (a 5 where 105 was meant): 12.9, 11.6, 10.4%. The year 2026, downloaded only after the first look, 348 days: 13.8, 17.1, 14.3%.

**Real days, three days ahead (official, ours, happened).** 2024-10-11: 250, 220, 214. 2024-08-16: 270, 243, 225. 2024-03-27: 210, 186, 175. 2025-12-14: 165, 143, 119. Losses: 2024-08-18: 220, 201, 231. 2024-04-23: 200, 182, 214.

**Limits.** Part of the gain exists because the official number is rounded, often to the nearest 5, and reacts late when a bright region turns away from us. Reports from 1996 to October 2000 have another layout and were not read. **Earlier work.** A temporal convolutional network in *Annales Geophysicae* ([2024](https://doaj.org/article/37cb254273094dfd9e1f888a3a98e3eb)) also reported beating NOAA's forecast at two and three days, and [neural network ensembles](https://ar5iv.labs.arxiv.org/html/2306.02169) (2023) work on the same problem. So the idea is not new. What is here is a measurement against the forecast as issued over 23 years, an untouched year, simple rivals, and code.

Code: `code/augur/solarflux.py`. Numbers: `results/solarflux*.json`. Sealed forecasts: `live/fluxcalls`.
