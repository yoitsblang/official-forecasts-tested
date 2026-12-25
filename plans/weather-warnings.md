# F322: "Flood Warning until 11:15 AM." Is it over by then? And how often does a watch turn into a warning?

Written December 25, 2026, 11:18 AM. Seen so far: the names, sizes and dates of the yearly files, nothing in them.

## Question
A warning from the National Weather Service names the time it ends. How often is it over by that time, called off early, or extended, and by how much? For each kind (flood, flash flood, wind, winter storm, heat, cold, fog, coastal flood ...). And how often does a watch (winter storm, high wind, flood, coastal flood) become a warning or a lesser advisory for the same county?

## Data
Iowa State University's archive of all watches, warnings and advisories, one file a year (https://mesonet.agron.iastate.edu/pickup/wwa/), one row per event and county or zone: first issued, first stated end (INIT_EXP), last issued start and end (ISSUED, EXPIRED), kind, office, last status. Only the tables are used, not the maps.

## Definitions
- **Notice:** one event number of one office, kind and level; counted once per event (a warning for 12 counties is one notice), main table; second table per county.
- **First stated end:** INIT_EXP of the county's first notice. **Real end:** EXPIRED, which moves when the notice is called off or extended.
- **Over in time:** real end no later than 15 minutes after the first stated end. **Called off early:** at least 15 minutes before. **Extended:** later than 15 minutes after.
- Per event: the county that lasts longest decides both ends.
- "Until further notice" (river floods without a stated end) is counted apart, not in the shares.
- A notice replaced at once by another of the same kind in the same county (a new event number starting within 30 minutes of the old end) counts as going on, in a check table.
- **A watch comes true:** a warning of the matching kind (winter storm: winter storm, blizzard or ice storm warning; flood watch: flood or flash flood warning; high wind; coastal flood) is issued for the same county or zone and begins no later than the watch's stated end. Lesser: the matching advisory only.

## Split
Practice: 2016 to 2021. Exam: 2022 to December 24, 2026, opened once with claims written before. Connecticut is shown apart (few cases, given with their number).

## Forecast
Chance that a notice is over by its first stated end, from kind, office, length, hour, month, number of counties. Judged against the past share by kind and length.

## What could fool us
- INIT_EXP may have been filled in differently over the years, or be missing; check the share of empty fields by year.
- Short storm warnings (tornado, severe thunderstorm) can't be extended by rule, they get a new number: the check table with followers matters for them.
- Watches are issued by zone, flood warnings by county: matching needs the same area type; where they differ, by office and time.
- The archive's code for the last status may show only the last action.

## State at 11:31 AM, December 25, 2026 (paused, nothing public, no claims yet)
Loaded: 2016, 2018 to 2021. Missing: 2017 (first try "not a zip file"; the file itself looks fine, try again) and the exam years 2022 to 2026 (not loaded, not seen). The Iowa server drops connections when asked quickly: one file, then a pause of two minutes; the 16:50 job needs the same server.
Practice (`augur/warnend.py`: rows, events, look, watches, followers, forecast, judge), 2018 to 2020: over by the first stated end: winter storm warning 83%, flash flood warning 90%, areal flood warning 73% (else 9 hours longer), river flood warning 67%, wind advisory 84%, fog 78%, heat advisory 88%, coastal flood advisory 85%. Watches, per area: winter storm watch became a warning in 74%, only an advisory in 23%, nothing in 2%; high wind 79%; freeze 94%; fire weather 91%; tornado watch: a tornado warning in 21% of its counties; thunderstorm watch 52%. Another warning takes over within 30 minutes: tornado 28% (2020), thunderstorm 38%. Forecast 4.2% better than the past share by kind and length (3.6 to 4.9; tested on 2020 and 2021).
"Comes true" means that the Weather Service issued the warning, not that the storm did damage: say so.
Flood watches stand on zones, flood warnings on counties: left out of the watch table.

## Practice complete, 2016 to 2021 (2:10 PM, December 25, 2026)
Correction to the state above: the file of 2022 had been loaded at 11:29 AM, just before the pause. It was not opened by any count (no 2022 event in any saved table).
450,401 notices, none without a first stated end. Over by the first stated end: winter storm warning 83% (79 to 86 by year), flash flood warning 89% (91 down to 86), areal flood warning 74% (71 to 79), river flood warning 67% (65 to 69), wind advisory 83%, fog 78%, heat advisory 86%, coastal flood advisory 85%, freeze warning 98%. Extended ones last longer by (middle): winter storm warning 6 hours, areal flood warning 9, flash flood warning 3, river flood warning 24, heat advisory 24.
Watches, share of areas that got the warning: winter storm 75.9% (71 to 79 by year; nothing at all 2.1%), high wind 81%, freeze 95%, fire weather 91%, coastal flood 71%, thunderstorm 50% (46 to 54), tornado 20% (19 to 23).
Another warning takes over within 30 minutes (2019, 2021): tornado 30 and 29% of counties, thunderstorm 38 and 37%, flash flood 21 and 23%.
Forecast, tested on 2019 to 2021: 4.2% better than the past share by kind and length (3.7 to 4.7).

## Claims (written 2:10 PM, December 25, 2026, before 2022 was opened and before 2023 to 2026 were loaded)
Notices first issued January 1, 2022 to December 20, 2026 (later ones may still run):
1. Winter storm warnings are over by the first stated end in 78 to 88%.
2. Flash flood warnings in 82 to 90%.
3. Areal flood warnings in 67 to 79%; river flood warnings with a stated end in 62 to 72%.
4. Wind advisories in 79 to 88%, dense fog advisories in 73 to 82%.
5. An extended winter storm warning lasts 4 to 8 hours longer than first said (middle), an extended areal flood warning 6 to 12.
6. A winter storm watch becomes a warning in 70 to 82% of its areas, and nothing at all follows in at most 4%.
7. A tornado watch brings a tornado warning to 16 to 25% of its counties, a thunderstorm watch a storm warning to 45 to 56%.
8. A freeze watch becomes a warning in at least 90%.
9. Winter storm warnings, each year from 2022 to 2025: within 6 points of the average of all exam years.
10. The forecast, learned year by year from earlier years: squared error at least 2.5% below the past share by kind and length, 95% range above zero.

New names since practice: Cold Weather Advisory and Extreme Cold Warning (since fall 2024), Extreme Heat Warning (since spring 2025). They count under their own code in the table and are in no claim. The flash flood watch was folded into the flood watch in 2021.

## Exam, opened once at 2:26 PM, December 25, 2026: nine of ten claims held
410,279 notices, January 1, 2022 to December 20, 2026 (`exam.json`). The blind second count came later, see below.
1. Winter storm warnings over by the first stated end: 83.2%. Held.
2. Flash flood warnings: 83.9%. Held.
3. **Failed.** Areal flood warnings: 65.9%, at least 67 claimed. River flood warnings with a stated end 69.0%, within their band.
4. Wind advisories 83.2%, dense fog advisories 77.2%. Held.
5. Extended winter storm warnings 7.9 hours longer (middle), areal flood warnings 7.0. Held.
6. Winter storm watch: a warning in 81.9% of areas, nothing at all in 1.4%. Held, close to the upper edge of 82.
7. Tornado watch 20.9%, thunderstorm watch 51.4%. Held.
8. Freeze watch 94.2%. Held.
9. Winter storm warnings by year, 2022 to 2025: 81.8, 81.5, 82.9, 85.3. Held.
10. Forecast 4.8% better than the past share by kind and length (4.3 to 5.2). Held.

## Looked at after the exam (not claimed before, so weaker)
- **The flood shares fell over the years** (flash flood 91% in 2016 to 82% in 2026, areal 79 to 65%), also at the same office and length. It is not that floods last longer: forecasters now extend a warning where they used to issue a new one. Counting both, the share of counties still under an areal flood warning after the first stated end is 43 to 50% in every year, with no trend; flash flood 27 to 36% (`still.py`).
- So the fairer number for people at home is "still, or within 30 minutes again, under one after the first stated end", per county or zone, 2022 to 2026 (`still_all.py`): areal flood 46%, river flood 38, thunderstorm 34, flash flood 33, tornado 22, fog 21, coastal flood 20, winter weather advisory 18, wind advisory 16, heat 16, winter storm 12, high wind 9, freeze 3.

## Blind second count (2:35 PM)
Separate agent, raw files only: 410,279 notices, the same share for all eleven kinds, extensions 7.75 (winter storm; ours 7.9) and 7.0 hours; watches 81.9, 20.9, 51.4 the same, freeze 94.4 (ours 94.2), high wind 84.8 (ours 84.5). Twelve notices read by hand, all right. No claim changes. Points it raised: counties added later (with them winter storm 79.6% instead of 83.2; the count by county includes them), warnings that ran out without a closing message (27% of the flash flood ones in time), upgrades that look like an end (1.1% of winter storm warnings), no notice on file from December 31, 2025, 07:56 to January 1, 00:36 UTC.
