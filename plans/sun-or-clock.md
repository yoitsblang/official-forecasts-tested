# Three questions to the outage and crash records
Registered 2026-12-23 17:07 UTC (time of the commit; first written as 12:09 by mistake), before any result. Seen so far: file sizes, how many jumps and crashes there are, the share of fatal crashes at traffic lights by year (8 to 11%), the daily weather columns. Data: EAGLE-I (Oak Ridge, homes without power per county every 15 minutes), FARS (every fatal US crash), NOAA's forecast weather of the evening before. Code: `augur/calm.py`, `augur/calm_look.py`.

Split: counties by a hash of their code (A, B); **explore** on one half, freeze the claims here, then one look at the **closed** half. Explore freely, count everything tried.

## Q1. What cuts the power when the weather is calm?
- A cut: a jump of 10 or more homes and at most 1% of the county's customers from one quarter hour to the next. Calm day: strongest forecast gust under 10 m/s, no rain, snow, ice or lightning.
- Idea: people follow the clock, animals (and dew and light) follow the sun. In March and November the clock jumps an hour against the sun. Fit one number, 0 = the morning rise follows the clock, 1 = it follows the sun, from the three weeks before and after each change only. Second: does the sun part care about weekends (people do, animals do not)? About warmth, trees, season?
- Explore: A counties, 2018 to 2021. Closed: B counties, 2022 to 2025.
- Rivals for the explanation: people's morning demand (follows the clock), planned work (weekdays), reporting habits of the utility (clock), dew and fog (before and around sunrise, not hours later).

## Q2. Do power cuts kill at traffic lights?
- Fatal crashes at a traffic light against those elsewhere, by the share of the county's homes without power in the quarter hour before the crash. Weather and traffic hit both kinds, a dark light only one.
- Explore: odd years 2015 to 2023. Closed: even years 2016 to 2024.
- Placebos: stop signs instead of lights; the outage of the same hour one to three weeks earlier.

## Q3. After a fatal crash, is the same spot safer or more dangerous?
- Pairs of fatal crashes within 500 m, by days between them, against the gaps of one year (same season, same place) and against pairs 3 to 5 km apart (same weather, same holidays).
- Explore: A counties, 2001 to 2024. Closed: B counties.

Anything that passes goes through: second program written apart, other cut-offs, single states left out, and a search for earlier work.

## Explored on the open half, then frozen (2026-12-23 17:10 UTC), before the closed half
Tried on the open half: the ruler L on all days, both clock changes, weekdays, weekends, four seasons; groups by month, trees, region, homes, warmth, holiday, year, April 2019 and 2020, size of the cut. A first ruler was wrong (5-minute steps on 15-minute data gave a false 0.00 everywhere); the repaired one finds planted answers 0, 0.3, 0.7 and 1 exactly. Working days mix in crews that start at 8 to 10 by the clock, so the claims use weekends and big holidays ("free days") only.

Claims for the closed half (B counties, 2022 to 2025), all on calm free days:
1. **Sun, not clock.** Within 21 days of a clock change L is at least 0.7 and its 95% range (counties redrawn) lies above 0.5. (Open half: 1.00.)
2. **Rise.** One to three hours after sunrise small cuts are at least 2.5 times as frequent as one to four hours before it. (3.8.)
3. **Season.** The sun part a day is at least 1.5 times as large in October and November as in July and August, and at least 1.2 times as large in May and June. (2.5 and 1.9.)
4. **Share.** The sun part is 15 to 30% of the small cuts. (22%.)
5. Q2: with 10% or more of the homes out, fatal crashes at traffic lights are below their usual number, and further below than those elsewhere. (0.59 against 0.82; few cases, weak.)
6. Q3: in the first 84 days after a fatal crash the same 500 m are more dangerous, not safer, than half a year to a year later (ratio to the ring above 1.02 on average); no dip in the first two weeks. (1.07.)
Claims 1 to 3 together are the finding. If 1 fails, there is none.

## Closed half, one look, 17:10 UTC: claims 1 to 4 passed, 5 failed, 6 passed
1. L = 1.10 (0.95 to 1.35), 6,543 cuts. 2. 4.4 times (4.2 to 4.7). 3. October and November 2.0 times July and August (1.75 to 2.4); May and June 1.8 times (1.6 to 2.1). 4. 26% (23 to 28%).
5. **Failed:** with 10% or more of the homes out, crashes at lights 0.89 of the usual number (22 against 24.9), elsewhere also 0.89. No sign that dark lights kill more, none that they kill fewer.
6. First 84 days 1.06 on average, first two weeks 1.10; no dip.

## Extra check, written 17:13 UTC before looking: the squirrel boom of 2018
New England had a much reported squirrel boom in the fall of 2018, after a rich acorn year in 2017. If the sun part is squirrels, then in Maine, New Hampshire, Vermont, Massachusetts and New York the sun part of September to November, measured against the clock part of the same months, is highest in 2018 of all eight years. If it is not, that counts against the squirrel reading (not against the sun).

## The extra checks (17:13 UTC)
- **2018 squirrel boom: failed.** In New England and New York the fall of 2018 had one of the lowest sun parts of the eight years, not the highest.
- **People are no clean clock on weekends:** electricity use on weekend mornings moves 35 of about 50 minutes with the sun within 10 days of the change, on working days only 10 to 15. So the weekend result alone cannot tell animals from people.
- **Deciding test, written before looking:** split working days on their own (their clock part is free, so it can hold the crews). People follow the clock on working days. If the sun part belongs to people it should shrink to a third or less on working days; if it belongs to nature it should be 0.75 to 1.25 times that of free days. Anything between is undecided.
- **Result of the deciding test:** sun part on working days 144 per 1,000 county-days against 124 on free days, 1.16 times (nature: 0.75 to 1.25). Monday to Sunday 149, 153, 151, 153, 149, 134, 134, while the clock part falls from about 660 to 445. A made-up clock-locked wave of 124 leaves only 39 in the sun part.

## The reporting rival, written 17:15 UTC before looking
Small cuts at night may only be noticed when people wake and call. Then the morning wave would be late news, not new cuts. Three predictions of that rival, each to be checked:
1. Large cuts (300 homes or more: a tripped line that the utility's own equipment reports at once) would show no sun part. If their sun part is under 5% of the cuts or L at the clock changes is not above 0.5, the finding is withdrawn as a statement about cuts.
2. On working days of December and January people wake before sunrise, so the wave would start before sunrise.
3. Short nights leave little to report: May and June would be as low as July and August.
## Result of the reporting rival (17:16 UTC): it does not explain the wave, it may add to it
1. Cuts of 300 homes or more (97,503) also climb after sunrise: about 1,400 an hour before it, 4,800 two to three hours after, 3,500 by midday. Sun part 8 to 11% of them (26% of small cuts). L at the clock changes 0.65 (0.45 to 0.75) for 300 to 999 homes, 0.95 (0.90 to 1.25) for 1,000 to 2,999, weekends of all large cuts 1.00 (0.95 to 1.00). So the wave is real, but part of the small-cut wave could still be late reports.
2. December and January, working days: nothing rises before sunrise (6, 7, 8, 9 a half hour), then 15, 21, 31, 40. The rival expected the rise at waking time, before sunrise.
3. May and June are higher than July and August (33 against 25 at the peak on weekends) with equally short nights.
Second program (`checks/second.py`, plain before-and-after curves, all counties 2018 to 2025): fall, sunrise moves 39 minutes earlier by the clock, the cuts 35 (35 to 40); spring, sunrise 29 later, the cuts 30 (20 to 40).

**Verdict so far:** in calm weather about a quarter of small power cuts belong to a wave that starts at sunrise, peaks about two hours later and is gone by early afternoon, on every day of the week alike. Its hours and months are those of the squirrel outages in the cause records of Lincoln and Omaha (1980 to 1987: May, June and October; 1 to 4 hours after sunrise). Animals are the best reading, not a proven one: the 2018 boom test failed and no cause log was open to us. A blind rebuild by a separate helper is running.

## Blind rebuild (17:37 UTC; a separate helper with its own definitions and code, not told the answer) and what it changed
- Weekends: fall, sunrise 41 minutes earlier, cuts 35 (30 to 40); spring, sunrise 33 later, cuts 29 (20 to 38). Together 86% of the sun's move (75 to 97%). **Agrees.** Working days as a whole follow the clock more (14 of 39 and 4 of 32 minutes) because crews and works are added on top; their earliest part moves with the sun.
- Without any clock change: the western third of a time zone, where the sun rises 33 minutes later, has the wave 31 minutes later (27 to 36).
- **California does not fit:** weekend cuts there follow the clock (7 minutes, -20 to 15, of 40); checked here too, L 0.00 (-0.05 to 0.35), working days 0.00. The rest of the West is too thin. The claim is for the US outside the West.
- Not purely the sun: over the seasons the wave starts 13 minutes after sunrise in midwinter and about 50 in April and May.
- Dew: not settled (no humidity in the files). A flat night speaks against it.
- Range of the working-day ratio redone with equal steps: 1.16 (1.09 to 1.24).

## Locked for the 2026 file (17:38 UTC; the file is not out yet)
`ledger/world2027/sun_outages_2026.json`: fall 2026 earlier 96%, by 20 to 60 minutes 72%; spring 2026 later 87%, by 15 to 65 minutes 74%; at least 3 times as many cuts 1 to 3 hours after sunrise as in the hours before it 97%. Year by year (`checks/years.py`): fall -70, -25, -35, -25, -85, -35, -35, -40; spring 40, -55 (2020), 35, 40, 60, 65, 35. Single years are noisy.

---

# Do natural births follow the sun or the clock?
Registered 2026-12-23 17:19 UTC, before any hour of birth was looked at around a clock change. Data: every birth in Brazil 2014 to 2024 (date, minute, town; health ministry), on disk since December 22; Mexico 2020 to 2025 as the second country. Code: `augur/birthsun.py`. Groups only.

## Known beforehand
Natural births peak in the night and early morning (known since the 1800s); planned ones follow office hours. Studies around clock changes counted births and found no change in number (Sweden, Italy). I found none on the hour. Earlier work here on these files was about scores at shift change (F233, F238), not about clock changes.

## The natural experiment
Ten southern and central states and the capital moved the clock an hour every October or November and back every February, until February 2019. The north and northeast never did (in these years), and nobody has since. If labor is tied to the body and the sun, the birth hour read off the wall clock jumps by an hour on the day of the change. If it is tied to the wall clock, it does not.

## Measure
- Births: vaginal, labor not induced, single, 37 to 41 weeks, in hospital.
- For the 21 days before and after each change: the 24-hour rhythm (first harmonic of births by minute of the clock). R = the part of the rhythm that stays with the sun: 1 = all of it, 0 = all with the clock. From the change of the harmonic, divided by what a pure one-hour shift would give.
- Controls: the states without a change on the same dates; the same states on the same dates in 2019 to 2023, when no clock was changed. Range from redrawing towns.
- Second look at how R fades with days since the change (does the body catch up?).
- Rivals: hospital routine (clock), so also births of mothers with earlier children (fast labors) and births outside hospitals apart; planned cesareans must give R = 0.

Split: **explore** on the six changes of 2014 to 2016. **Closed**: the five of 2017 to February 2019, then Mexico (April and October changes 2021 and 2022).

## Ruler check and first look (2014 to 2016)
Planted shifts of 0, 25, 50 and 100% of the births came back as 0.05, 0.34, 0.56 and 1.11, so R reads up to a tenth too high. First look: natural births in states that moved the clock 0.70 (0.42 to 0.96); induced 0.22; cesarean after labor 0.08, before labor 0.13; states that did not change -0.01 (-0.45 to 0.32); same states in years without a change -0.08 (-0.35 to 0.19). The small 12-hour rhythm gave -0.41: not claimed. How R fades by day is too noisy to claim.

## Claims for the closed half, frozen 17:22 UTC, one look
Brazil, the five changes of 2017 to February 2019:
1. Natural births, states that moved the clock: R at least 0.4 and its range above 0.
2. Cesareans before labor: R between -0.25 and 0.25 (this also guards against hospital clocks that were not changed: those would move every kind of birth).
3. States that did not change: the range holds 0.
Then Mexico, the four changes of 2021 and 2022 (border states left out; Mexico does not note induced labor and speeds up many labors, so a weaker answer is expected):
4. Vaginal births, states that moved the clock: range above 0, and R above that of cesareans.
5. Same states in 2023 to 2025, after Mexico ended its clock changes: the range holds 0.
Code change after the first look: forward and back changes could not be shown apart (empty side); repaired, nothing else touched.

## Closed look, one run (17:22 UTC): all five claims passed
Brazil 2017 to 2019: natural 0.49 (0.18 to 0.84); cesarean before labor 0.09; states without a change 0.01 (-0.33 to 0.41). Mexico 2021 and 2022: vaginal 1.35 (0.64 to 1.99) against cesareans 0.01 (-0.08 to 0.08); same states 2023 to 2025 0.05 (-0.34 to 0.58).
Warning kept: Sonora and Quintana Roo, which did not change, read 1.46 (0.30 to 2.11) on 12,000 births. The range from redrawing towns is too narrow with a few large towns; plain counting noise there is about 1.1 either way. To be redone by redrawing births.

## Next test, written 17:23 UTC before looking: taking the two clocks apart
Total rhythm = a part tied to the sun (S) + a part tied to the wall clock (C). A clock change moves only S, so S = change / (e - 1), with its own size and hour. R above 1 is possible when the two parts pull against each other. Expected from the physiology of undisturbed births (peak near 4 in the morning in English records):
- S of natural births peaks between midnight and 8:00 in Brazil (all 11 changes) and in Mexico (4 changes), with its size above noise in both.
- C of natural births peaks between 8:00 and 18:00 in both.
- S of planned cesareans is under 15% of their rhythm.
If S peaks in the daytime, the reading "body clock" is withdrawn.

## Result of the two-clock test: the expected hour did NOT come out
Sun-tied part of natural births: Brazil 9.6% (noise 2.2) with its peak at 8.0 h (6.7 to 9.0); Mexico 10.2% (noise 2.7), 9.1 h (7.6 to 10.7). Expected was midnight to 8:00. Wall-clock part: 11.1 h in Brazil (as expected), 18.6 h in Mexico (not as expected). Cesareans 10% and 1% of their rhythm (as expected). By the rule above, "the body clock does it" is withdrawn as a claim; that birth hours of natural labors move with the sun stands. Sonora and Quintana Roo redrawn by births: still 0.73 to 5.56, size 25.9% with noise 13.9, kept as an open warning.

## Placebo and persistence, written 17:25 UTC before looking
1. Placebo: 1,000 sets of pretended changes with the same signs, on Sundays more than 28 days from any real one, same states. The real size of the sun part should beat 95% of them in Brazil and in Mexico, or the finding is withdrawn.
2. Persistence (open question, no claim): the sun part by weeks since the change, up to the end of the summer, against the same weeks of years without a change.
3. First children (long labors) against later children (short labors): if labor STARTS by the sun, the sun part of first children peaks later in the day by the extra hours of labor (about 3 to 6). If it is something about the hour of the birth itself (daylight in the ward, visitors, staff), both peak at the same hour.

## Placebo, persistence, first children (17:25 UTC)
- 1,000 sets of pretended changes: none as large as the real one, in Brazil (9.6% against 4.0% for the 95th in 100) or in Mexico (10.2% against 5.3%). Passed.
- Persistence, Brazil: the shift against years without a change is still about 0.45 to 0.65 in weeks 4 to 9 and 0.24 to 0.45 in weeks 10 to 15. No quick getting used to it; a slow fade is possible.
- First children against later children: sun part at 10.6 h against 6.6 h in Brazil (as expected if labor starts by the sun), 9.7 against 8.6 in Mexico (too noisy). A lead, not a result.

## Blind rebuild (17:33 UTC, a separate helper, own method, own code, not told the answer)
- Brazil, natural births: the day-long wave moves 39 of 60 minutes (25 to 55); here 0.61 of an hour, 36 minutes. Planned cesareans -1 (-3 to 1). Induced 11 (-4 to 28). Mexico, all vaginal 58 (25 to 91). None of 20,000 draws of pretended Sundays as large. States that never changed -5 (-19 to 12). Clocks were set: the skipped hour is nearly empty in the records.
- **It found my labels for the two kinds of cesarean swapped** (code 1 = BEFORE labor). Corrected in the code. "Cesarean after labor" above (0.08 and 0.04) is the planned kind, "before labor" (0.13 and 0.09) the other. Claim 2 holds for both.
- **It limits the claim:** only the day-long wave moves; the finer pattern of the hospital's hours stays on the clock. Counting the whole curve the shift is 25 minutes (13 to 37). Pooling induced and unknown births cuts it to 20 (3 to 38).
- First against later children: no clear difference (8 minutes, -22 to 35).
- Unexplained: hospitals that round their times show less.

---

# Does the hour of death follow the sun or the clock?
Registered 2026-12-23 17:27 UTC, before any hour of death was looked at. Data: every death registered in Mexico 2020 to 2025 (date, minute, cause, place; national statistics office), on disk since December 22. Code: `augur/deathsun.py`. Groups only.

## Known beforehand
Natural deaths and heart attacks are most common in the morning (many studies). Studies around clock changes mostly count events (a few percent more heart attacks after the spring change), not whether the hour of the peak moves.

## Test
As for births (research/birthsun): Mexico moved its clocks until October 30, 2022 and never since. States: all but the border states (2, 5, 8, 19, 28) and Sonora and Quintana Roo (26, 23). 21 days before and after. S = part of the daily rhythm that moves with the sun, C = part that stays on the wall clock, R = S over the total.
Groups: all natural causes without COVID; circulatory (I00 to I99); heart attack (I21, I22); natural at home; natural in a hospital; killings; accidents.
Rivals: hospital routine and the hour at which a dead person is found or certified (both would follow the clock); times rounded to the hour (does not move with the season); COVID waves (left out).
Placebo: the same dates in 2023 to 2025, and 1,000 sets of pretended Sundays.
**First look:** April 5 and October 25, 2020, and April 4, 2021. **Closed:** October 31, 2021, April 3 and October 30, 2022. Claims are frozen between the two.

## First look (three changes, 2020 to April 2021)
A reader fault first left out 2021 (a zip in a zip); the look below is the registered one, the partial one before it read .43 for all natural and .55 at home. R: natural 0.69 (0.28 to 1.08), placebo 0.031; natural at home 0.80 (0.45 to 1.21), placebo 0.018; in hospital 0.60 (-0.24 to 1.36); circulatory 0.53 (-0.06 to 1.08); heart attack 0.44 (-0.14 to 1.15); killings 0.59 (0.22 to 1.02) but placebo 0.215; accidents -0.08. Same states 2023 to 2025: natural -0.12 (-0.41 to 0.14), at home 0.02 (-0.31 to 0.30).

## Claims for the closed half, frozen 17:29 UTC, one look (October 2021, April and October 2022)
1. Natural deaths at home: R at least 0.3, its range above 0, placebo at most 0.05.
2. All natural deaths: the same.
Both must pass for "deaths follow the sun" to stand. No claim for the smaller groups; they are shown whatever they say.

## Closed half (17:29 UTC): both claims FAILED
At home 0.29 (-0.19 to 0.71), placebo 0.365; all natural 0.29 (-0.07 to 0.76), placebo 0.398. "Deaths follow the sun" does not stand on Mexico's six changes. The size of the noise (2.5 points on a rhythm of 12) says the test is too small to rule it out either.

## Deciding test on Brazil, registered 17:31 UTC before any hour of death in Brazil was read
Every death in Brazil 2015 to 2019 and 2022 to 2024 (health ministry). Nine changes, February 2015 to February 2019, in the ten states and the capital that moved the clock; about five times Mexico's deaths. Same code and ruler.
- "Deaths follow the sun" needs, for natural deaths at home AND for all natural deaths: range of R above 0, placebo at most 0.05, and the states without a change holding 0.
- "Deaths follow the clock" needs the range of R for all natural deaths to hold 0 and end below 0.5.
- Anything else: undecided, and said so. No further country will be tried for this claim today.

## Brazil, one run (17:32 UTC): "deaths follow the sun" passes its deciding test, in part
All natural: R 0.43 (0.06 to 0.74), placebo 0.004; at home 0.37 (0.12 to 0.67), placebo 0 of 500. States without a change: 0.08 (-0.33 to 0.44) and -0.15 (-0.56 to 0.24). Same states 2022 to 2024: 0.02 and 0.03. The daily rhythm of deaths is small (8% for all natural, 28% at home), so this is a small movement: about two fifths of an hour.
Weak points kept: Mexico's closed half failed on its own (0.29 both, which fits Brazil's size but does not show it); circulatory deaths alone show nothing (0.10, -0.24 to 0.51); the hospital group's control years are not clean (placebo 0.034 in years without a change).
Not claimed, only noted: killings 0.60 (0.29 to 0.93), placebo 0.002, states without a change -0.09. They move with the evening dark in Brazil; Mexico's halves disagree (0.59 and -0.09).

## Blind rebuild (17:40 UTC; the same separate helper, own ruler, own reading of the raw files, not told the answer)
- Brazil, all natural deaths: 22 of 60 minutes (9 to 36) on the day-long wave, 19 (13 to 26) on the whole curve; here 0.43 of an hour, 26 minutes. At home 16 (4 to 27) and 21 (15 to 28). **Agrees.** Without COVID months 13 (5 to 20). No single state or season carries it.
- Mexico: 3 (-13 to 20). **Does not confirm.** Leaving out times on :00 and :30 (45% of them) gives 23, at best a hint: one cut among many.
- Hospital and heart deaths: unsettled. Killings in Brazil 32 (7 to 58), but states that never changed moved too, so not claimed.
- **Not to be claimed:** that a body clock sets the hour of death. Deaths at home may be timed when someone is found, so the household's day could be what moves.
Standing: likely in Brazil, not proven, not confirmed in Mexico.
