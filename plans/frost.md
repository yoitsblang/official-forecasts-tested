# After this day the chance of another freeze is 10 percent. Is it? (written 2026-12-25 before any outcome was looked at)

The government's climate tables (NOAA, U.S. Climate Normals) give for thousands of towns the day after which another freeze (32 F or lower) has a chance of 90, 80 ... 10 percent, and the same for the first freeze of fall. Seed packets, planting
calendars, growers and hundreds of web pages use them. The tables cover 1981-2010 (in use 2011 to 2020) and 1991-2020 (in use since 2021). NOAA's page says there is no way to forecast the last freeze months ahead, so past years are used.
We searched by question and by the name of the data columns (2026-12-25) and found no check of these chances against the years that followed. Trends in frost dates and growing season are well studied; that they move earlier is not our finding.

Data: the two official tables (day for each chance, station by station); daily lowest temperatures of the same stations (GHCN-Daily, quality-flagged values removed).
Spring: last day from January 1 to July 31 with 32 F or lower. Fall: first such day from August 1 to December 31. A station-year counts when at least 90% of the days in the window from 45 days before the official 90% day to 45 days after the 10% day are there, and no gap above 5 days lies in it.
Practice: table of 1981-2010 against 2011 to 2020. Exam, one look: table of 1991-2020 against 2021 to 2026 (fall 2026 as far as the file goes; stations whose window has not ended are left out).

Questions, with what we expect:
- F1 Spring: after the "10%" day a freeze came in fewer than 10% of the station-years (tables too late). Fall: before the "10%" day a freeze came in fewer than 10%.
- F2 The error is not the same everywhere: the share by state or by kind of station (city airport, volunteer) differs beyond chance.
- F3 A table corrected with nothing but earlier years (shift by the station's and its neighbours' trend, spread as before) has a lower loss (mean pinball loss over the nine chances) than the official one in the exam, in both seasons, better in at least 4 of 6 years.
- F4 A forecast made on March 1 (winter temperatures of the region, state of the Pacific) beats the corrected table for the last spring freeze. NOAA says it cannot be done; we expect little, and say so if it fails.
All years share weather: a cold spell in one May hits thousands of stations. Ranges are therefore made by drawing whole years, practice and exam together (16 springs, 16 falls), and each year is printed.
If F3 holds: a table for spring 2027 for every station is sealed, with the F4 forecast on March 1, 2027 if F4 holds.

## Practice (table of 1981-2010 against 2011 to 2020) and what is fixed by it, before 2021 to 2026 is opened
- Check of the method: inside 1981-2010 our count gives 10.7 for the 10% day and 50.7 for the 50% day in spring, 11.8 and 53.5 in fall. Same definition as the table.
- After: spring 8.6 and 43.9; fall 6.5 and 37.4 (32,673 and 31,534 station-years). Fall is off, spring nearly right.
- Corrections (trend or level of the neighbourhood, nine forms tried): spring gains between -1.2 and 0.0%, so NOTHING to correct; fall gains 0.2 to 3.1%. Winter forecast on March 1: 0.7% at best, 6 of 10 years.
- Fixed for the exam: fall = official days moved by the trend of the last 40 years around the station, carried to the year (`("trend", 40, 1)`). Spring = the official days as they are; the trend of 50 years and the winter forecast (50, lam 20) are run only to show whether they fail again.
- Claims now: F1a fall: before the "10%" day a freeze came in fewer than 8% of the station-years 2021 to 2026, before the "50%" day in fewer than 45%. F1b spring: after the "10%" day between 7 and 13%, after the "50%" day between 42 and 55%. F2 as above. F3 fall only: corrected days have a
  lower loss, better in at least 4 of 6 years. F4 expected to FAIL (gain below 2%). Ranges by drawing whole years, 2011 to 2026 together.

## Result (one look, 2026-12-25 02:23) and checks
- F1a HELD (4.4 and 29.8%, 20,999 station-years, 4,527 stations). F1b HELD (7.4 and 47.3%). F3 HELD: 8.6% less loss, 5 of 6 years (2022 lost). F4 FAILED as expected (-0.5%). F2: South 42% by the 50% day, North 24%, West 28% (2021 to 2026); the order of the states is only weakly the same in both editions (0.37), so no state is named.
- Attempts: inside 1991-2020 our count gives 54 (fall) and 52 (spring) at the 50% day; complete stations 30; equal areas 29; without 2026 31; airports 31, volunteers 29.
- Blind rebuild (own code, own rules for missing days): fall 4.2/28.6/75.6, spring 7.4/47.3/89.4; official plus 40-year trend closer in 13 of 16 falls. Its reading: outdated on arrival, not miscalculated.
- Sealed: `ledger/world2027/frost_2027.json` (776ee799bd30).
