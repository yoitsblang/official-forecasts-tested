# F474: discharge permits that ran out years ago and still apply

Written before any outcome was looked at. (The size of the file and its columns were known from an earlier study of the monthly reports.)

## Question
A permit to put treated wastewater into a river lasts at most five years (Clean Water Act section 402). When it runs out and the owner has asked for a new one in time, the old one keeps going. How many permits of Connecticut plants run on one that ended long ago, how old are they, and how does Connecticut compare?

## Data
EPA's public permit file (ICIS_PERMITS in npdes_downloads.zip, December 20, 2026).

## Rules
1. Individual permits only (type NPD), newest version of each permit number, status effective, administratively continued or expired. Terminated and not-needed permits are left out.
2. Old = its end date has passed by December 20, 2026. Very old = by more than five years, one whole term.
3. Major plants (EPA's own mark) are shown separately.
4. Every state counted the same way.
5. The oldest Connecticut ones are checked by hand against the state's own list or notices before anything is said.

## Guesses before looking
- At least a third of Connecticut's individual permits are past their end date.
- At least 10% are more than five years past it.
- Connecticut's share is above the middle state.

## Would make it worthless
A state that renews but doesn't tell EPA. Test: compare with the state's own data for the oldest ones.

## Results (December 29, 2026)
Second program by a helper that saw only the rules. Both: 150 individual permits in force in Connecticut, 111 past their end date, 106 overdue (more than 180 days, EPA's rule), 42 by more than five years, 17 by more than ten. Sewage plants 68 of 83. EPA's own tables: 77 of 146 (October 2023), 83 of 148 (2024), 95 of 150 (2025).

Signed per year, 2015 to 2026: 17, 15, 20, 14, 19, 14, 15, 6, 9, 8, 9, 5.

A first run took the highest version number as the newest permit. In this file version 0 is the current one. That run was thrown away before anything was said.

All three guesses held (74% past the end, 28% by more than five years, above the middle state). A national ranking from this file isn't used: Wisconsin's data stop in 2021, and five states have far more permits here than in EPA's table. The comparison with other states comes from EPA's table of October 2025.

Checked against EPA's list of signed Connecticut permits: 95 of the 106 are in it, none renewed. Millstone's entry of 2013 is a minor change of the 2010 permit. One entry carries the wrong permit number (Plainfield).
