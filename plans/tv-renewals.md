# Will the show come back? (Claude, started December 25, 2026)

**Written before any outcome was counted.** Seen so far: the size of the list (92,222 shows; 5,897 scripted English ones that started since 2010) and its field names.

## Question
A season of a scripted show has just ended. What is the chance that another season starts within two years?

## Data
TVmaze (free to use with credit, CC BY-SA): every show, and for each scripted English show since 2010 the date and season of every episode (`augur/tvshows.py`).

## What counts
- **One row per finished season**, seen from 30 days after its last episode. Specials (season 0, unnumbered) are left out.
- **Came back:** the first episode of a later season aired within 730 days of that last episode.
- Rows only for seasons that ended by December 1, 2024, so that every answer is known.

## Only what was known that day
Season number; episodes in this and the last season and the change; gap between seasons; days from first to last episode (all at once, weekly); month it ended; length of an episode; genres; network or streaming service and its own record so far (seasons that ended earlier and whose two years were over); how many of its shows ended a season in the past year.
**Never used:** rating, popularity weight, status, end date, summary, last update: all of them carry later knowledge. The network field is today's; a show that moved carries its last home. Checked by leaving moved shows out where the web channel and the network are both filled.

## Test
- Practice: seasons that ended 2012 to 2018, each year learned from earlier answers only. Exam: 2019 to 2024, opened once.
- **To beat:** (a) the past share for the same season number (1, 2, 3, 4, 5 and later); (b) the network's own past share mixed with (a), 20 rows' worth.
- First seasons are reported apart, since the list does not say which shows were planned as one season.

## Claims (set December 25, 2026, from the practice years only; exam not opened)
Practice, 4,169 seasons that ended 2013 to 2018: squared miss 0.2232 against 0.2511 for (b). Of the hundred most endangered later seasons a year, 256 of 600 came back against 319 for (b). Top fifth: said 73%, happened 67%. One change after the first practice run: a smaller model (90 steps, 60 rows a leaf), because the first one was 11 points too sure at the top.

1. Squared miss over the six exam years at least 0.015 below (b), and below both (a) and (b) in at least five of the six years.
2. Of the 600 later seasons we call the most endangered (100 a year), at least 40 fewer come back than of the 600 picked by (b).
3. Said and happened agree within 8 points in every fifth of the list. (Practice was off by 6 at the top, so this is the claim most likely to fail: fewer shows came back every year.)

