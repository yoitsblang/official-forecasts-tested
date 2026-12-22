# How the tests are done

1. **The rule comes first.** What is scored, against whom, on which dates, and what counts as a pass is written down before the data is joined. See `plans/`. Times there are the times of commits in a private working copy, which outsiders cannot check; the sealed forecasts in `live/` are the part you can check.
2. **Only the past.** Every forecast for a date uses a model fitted on earlier dates only, refitted every six or twelve months.
3. **Same information.** Nothing is used that was not public when the official forecast came out. Where we were unsure, we knew less, not more.
4. **Simple rivals.** The official number, the official number with its recent lean removed, today's value, and the average. Beating the official number alone is not enough.
5. **One look.** Then attempts to break it: everything one day or one week older, scrambled later readings, without the easiest places, an untouched year, fake inputs that must gain nothing.
6. **Ranges.** 95% ranges come from resampling whole weeks, storms or seasons, because neighbouring hours are not independent.
7. **Ties are ties.** If the range touches zero, or a simple rival does as well, it is not counted.

**What "closer" means.** 1 minus (our average miss / their average miss). 10% closer means the average miss is a tenth smaller. For odds it is the same with the squared or log miss.

**What hindsight is worth.** We ran the cheats on purpose. US electricity demand: honest 27.3% closer, allowed to learn from the future 28.2%, a random half of the hours (the beginner's mistake) 29.8%.
