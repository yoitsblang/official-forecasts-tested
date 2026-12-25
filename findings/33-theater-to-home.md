# In theaters now. When can you watch it at home?

**In plain words.** Nobody tells you on opening night when a film can be rented or bought online. We looked it up for the 301 films that made at least $5 million in US theaters and opened between January 2024 and September 2026.

- **The middle film is at home after 32 days.** It was 32 days in 2024, in 2025 and in 2026.
- **Eight of ten (80%) are at home within 50 days,** 92% within 65.
- **The studio tells you most.** Half of Universal's films arrive within 18 days. Not one of 15 Disney films arrived within 50.
- **The biggest films take longer.** Over $100 million the middle wait is 46 days. For the 18 films over $300 million it is 56.
- **It is nearly always a Tuesday** (89%).

![Days from the theater to renting or buying online, by studio. Universal and Focus 18 days, Lionsgate 28, A24, Warner, Paramount and Angel 32, Neon and Sony 36, Amazon MGM 46, Disney and 20th Century 60](img/theater-to-home.png)

**What to do with it.** If you would be just as happy on the couch, look at the studio before you buy the ticket. For most films the wait is about a month; for a Disney film it is two.

**What this does not say.** This is the day to rent or buy a film online. When it joins a subscription such as Netflix or Disney+ comes later and was not counted. The list we used is made of films that did come home, so a film of 2024 or 2025 that never did can be missing. Some concert films, re-releases and foreign films are missing too. The shares are therefore a little too good.

## By studio

| Studio | Films | Middle wait | Home within 35 days | within 50 | within 65 |
|---|---|---|---|---|---|
| Universal | 33 | 18 days | 27 | 32 | 32 |
| Focus | 15 | 18 | 13 | 14 | 15 |
| Lionsgate | 29 | 28 | 21 | 28 | 28 |
| Warner | 29 | 32 | 23 | 29 | 29 |
| Paramount | 21 | 32 | 14 | 20 | 20 |
| A24 | 17 | 32 | 12 | 17 | 17 |
| Angel | 11 | 32 | 6 | 7 | 8 |
| Neon | 10 | 36 | 5 | 10 | 10 |
| Sony | 30 | 36 | 15 | 29 | 29 |
| Amazon MGM | 11 | 46 | 5 | 7 | 8 |
| 20th Century and Searchlight | 18 | 60 | 0 | 2 | 17 |
| Disney | 15 | 60 | 0 | 0 | 13 |

Three of the 301 were not at home by December 25, 2026: Iron Lung, Dhurandhar: The Revenge and Masters of the Universe. They count as "not yet" in the shares above and are left out of this table. The studio is the first company named in Wikipedia's list of American films.

## Can you say it on opening weekend?

Fairly well. Our forecast uses only films that had already come home: the same studio, the same size and the newest ones count more. 69% of its dates were within 7 days. Its mean miss was 11.8 days, against 14.1 for "the middle of the studio's last ten films" and 15.5 for "the middle of the last year". It beat the studio rule by 2.3 days (1.5 to 3.2).

For the 56 films where it was surest of "at home within 35 days", it said 87% and 86% were. It uses the final box office, which is not known on opening weekend. Without it the mean miss is 12.7 days, still better than both simple rules.

## The test

The rules were [written down](../plans/theater-to-home.md) first. We practiced on 234 films of July 2021 to December 2023, wrote eight claims, then opened 2024 to 2026 once.

| Claim | Result | |
|---|---|---|
| The middle wait is 28 to 46 days | 32 | held |
| At least 65% at home within 50 days, at least 80% within 65 | 80 and 92% | held |
| Films over $100 million wait at least 10 days longer than films under $25 million | 46 against 32 days | held |
| Disney waits longest of the six big studios, at least 50 days; Universal or Lionsgate shortest, at most 32 | 60 and 18 | held |
| At least 70% arrive on a Tuesday | 89% | held |
| 2026 is within 10 days of 2024 | 32 and 32 | held |
| The forecast misses by at least 5% less than the studio's last ten films, and is better on "within 35 days" than both simple rules | 16% less; better | held |
| Its range for 8 of 10 films holds for 72 to 90% | 90.6% | **failed**: the ranges are a bit too wide |

**A second count** from the raw pages, made without seeing our code or numbers, came to 32 days, 80.4%, 92.0% and 88.6% Tuesdays. It checked 15 random pages by eye; all 15 were read correctly. It found a fault in ours: three films with $5.0 million each were missing, because their pages give the theater date only as plain text. The numbers above are after the repair. Before it, with 298 films, they were 32 days, 80.2% and 91.9%, and the same seven claims held.

It also doubted some of the source's dates. For seven films the theater date looks like the one from another country, for example Paddington in Peru. Without six of them (the seventh was not in the count anyway) the shares are 81 and 93%. Three films were left out because the home date stands before the theater date. For ten well-known films we compared the dates with those we remembered from the news: all ten were the same.

## Films in theaters now

[Our dates for 20 films](../live/filmhome/2026-12-25.json), stored on December 25, 2026. Six small ones were added a few minutes later, after the repair, and are marked. Some of the larger ones:

| Film | Opened | Middle date | 8 in 10 between |
|---|---|---|---|
| Avengers: Doomsday | December 18 | February 16 | February 4 and 23 |
| Dune: Part Three | December 18 | January 19 | January 12 and February 2 |
| Hexed | November 25 | January 17 | December 27 and January 31 |
| Godzilla Minus Zero | November 6 | January 5 | December 29 and February 24 |
| The Further Mis-Adventures of Cliff Booth | December 11 | January 12 | December 29 and February 2 |

Eight of the 20 already had an announced day when we stored them. The forecast does not use it.

## Details

Theater day, home day and US gross come from the film pages of dvdsreleasedates.com, read on December 25, 2026, one page every two seconds. "Home day" is the site's "Digital HD Release Date". Dates that the site only estimates do not count. Code: [`filmhome.py`](../code/augur/filmhome.py), tables: [`filmhome_exam.json`](../results/filmhome_exam.json) and [`filmhome_tables.json`](../results/filmhome_tables.json).
