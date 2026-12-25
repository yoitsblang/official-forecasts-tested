# F321: How long until a film in theaters can be watched at home?

Written December 25, 2026, 10:24 AM. Seen so far: the layout of two month lists and one film page of dvdsreleasedates.com (the new Hunger Games: theaters November 20, digital December 29, 2026). No waits counted.

## Question
From the day a film opens in US theaters, how many days until it can be bought or rented online? How sure can someone be on the opening weekend: ticket now, or couch in a month? And which day for the films running now?

## Data
dvdsreleasedates.com: the monthly lists of digital releases since 2018 (as far as the site has them) and the page of each film (theater date, US gross, digital date, disc dates). One page every two seconds. Distributor: the yearly lists of American films (F320). Dates the site itself estimates are not used as outcomes.

## Definitions
- **Film:** theater date known and US gross of at least 5 million dollars (it ran near you). Smaller films apart.
- **Wait:** days from the theater date to the first digital day (buy or rent). Streaming inside a subscription comes later and is not in this source.
- Films with a digital day before or on the theater day count as "same day" and are shown apart.
- Films without a digital day yet: kept, as "longer than so many days".

## Split
By theater date. Practice: July 2021 to December 2023. Exam: January 2024 to September 2026, opened once, claims before that. Then sealed days for films in theaters now and the big ones of early 2027.

## Forecast
Known on the Monday after the opening: distributor, gross so far (from the source only the final gross; so size enters as a class: under 25, 25 to 100, over 100 million, and is called what it is, a stand-in), month, weekday, genre, the last waits of the same distributor. Judged against (a) the middle wait of the last year, (b) the middle of the same distributor's last ten films. Score: middle miss in days, and whether 8 of 10 ranges hold.

## What could fool us
- The source may drop or add films; a digital day may be replaced by a later one (a "sing-along" or extended version). Check 30 by hand against news.
- Final gross is not known at the opening. A version without it is shown as well.
- Studios changed their rules in these years (Universal: 17 or 31 days). Practice may be stale; the distributor's last ten films carry that.

## Practice, films of July 2021 to December 2023 (11:05 to 11:12 AM; `augur/filmhome.py`)
234 films with a US gross of 5 million or more and a digital day.
- Middle wait: 55 days (2021), 46 (2022), 32 (2023). At home within 35 days: 17, 38, 57%; within 50: 40, 74, 76%; within 65: 66, 90, 89%.
- Fixed slots: 18, 21, 25, 32, 46, 53, 60 days; 77% on a Tuesday. By studio since 2022 (middle): Focus 18, Universal 20, Lionsgate 21, Warner 32, Paramount 46, Sony 46, 20th 46, A24 53, Disney 60. By gross: 32, 32 and 46 days (over 100 million).
- Forecast (weights by studio, size and age; half-life 180 days, chosen among 18 settings), 167 films April 2022 to December 2023: mean miss 15.7 days, last year's middle 19.6, the studio's last ten 17.2. Better than the studio's last ten by 1.5 days (0.2 to 2.9). Within a week 49, 32, 44%. "At home within 35 days", squared error 0.200 against 0.263 and 0.216. Range for 8 of 10: holds 84%.
- Seen after the exam window: digital days of about 25 films of October and November 2026 (while writing the reader). They are not in the exam.

## Claims (written 11:08 AM, before any wait of a film opened after December 31, 2023 and before October 1, 2026 was read)
Films opened January 1, 2024 to September 30, 2026, US gross 5 million or more:
1. The middle wait is 28 to 46 days.
2. At least 65% can be watched at home within 50 days, at least 80% within 65.
3. Films over 100 million wait at least 10 days longer (middle) than films under 25 million.
4. Disney has the longest middle wait of the six big studios (Disney without 20th, Universal without Focus, Warner, Sony, Paramount, Lionsgate) and at least 50 days; Universal or Lionsgate the shortest, at most 32.
5. At least 70% of the digital days are Tuesdays.
6. No drift: the middle wait of 2026 is within 10 days of that of 2024.
7. Our forecast has a mean miss at least 5% below "the studio's last ten" and a lower squared error for "at home within 35 days" than both simple rules.
8. Its range for 8 of 10 holds 72 to 90%.

## Counting rules for the exam (committed 1:59 PM, before the film pages of 2024 to 2026 were read by the code)
- Main count for claims 1 to 4 and 6: all films of the window with a gross of 5 million or more. A film with no digital day by December 25, 2026 (none given, only estimated, or still ahead) counts as not home yet. Beside it the count of films with a digital day alone, as in practice (there all 234 had one).
- A film whose digital day lies before its theater day is left out and named.
- Claims 5, 7 and 8: films that are at home. Our forecast wins claim 7 only if both parts hold.
- Known gap: the films come from the site's lists of digital releases (and of new films for 2026 and 2027). A film of 2024 or 2025 that never came home would be missing here, so the shares are a little too good.
- Second version without the gross, since the final gross is not known in the opening week.

## Result (exam opened once at 2:03 PM, December 25, 2026)
- 298 films, 295 at home. Middle wait 32 days; 58.4, 80.2 and 91.9% within 35, 50 and 65 days; over 100 million 46 days against 32 under 25 million; Disney 60, Universal 18; 88.8% Tuesdays; 32, 32, 32 by year. Forecast: mean miss 11.8 days against 14.1 (studio's last ten) and 15.6 (last year); squared error for "within 35 days" 0.174 against 0.203 and 0.245. Range for 8 of 10 holds 90.5%.
- Claims 1 to 7 held. Claim 8 failed (90.5%, at most 90 claimed): the ranges are too wide.
- Second count, blind: 301 films, 298 at home, 32 days, 58.8, 80.4, 92.0%, 88.6% Tuesdays. The three films more were a gap in our reader: most pages give the theater date only as plain text. Repaired; then ours gives exactly the same (`exam.json`; the first run is kept as `exam_first.json`). No practice film of 5 million or more was affected.
- Source: about seven theater dates look like those of another country; Gabby's Dollhouse has a wrong year. Without six of them 81.4 and 92.9%.
- Sealed: 20 films in theaters (`ledger/world2027/filmhome_2026-12-25.json`), six of them added after the repair. Score with a fresh `python -m augur.filmhome get` in April 2027.
