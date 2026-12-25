# Will the show come back?

**In plain words.** You finish a season and wonder whether there will be another one. We took every scripted English-language show on [TVmaze](https://www.tvmaze.com) that started since 2010 and followed what happened after each of its seasons.

- **Of the first seasons that ended in 2024, 22% had a second one within two years. In 2012 it was 43%.** For later seasons it fell from 62% to 44%.
- **Part of that is waiting, not ending.** Seasons are further apart now. Given three years instead of two, first seasons fell from 45% (ended 2012) to 31% (ended 2023), later ones from 63% to 49%. So the fall is real, but smaller than it looks at two years.
- **It is not only because more shows are planned as one season.** First seasons of nine episodes or more also fell, from 55% (ended 2012 to 2015) to 38% (2022 to 2024). The list does not say which shows were planned that way, so some of the fall may still come from it.
- **A long wait is a bad sign.** Of seasons that came within a year of the one before, 61% were followed by another within two years. After a wait of more than two years: 22%.
- **A chance worked out on the day a season ends beats the simple rule**, in each of six years it had not seen. It is not a crystal ball: it is right a bit more often, and it was too hopeful.

![Share of finished seasons followed by another within two years, by year: first seasons fall from 43% to 22%, later ones from 62% to 44%](img/tv-renewals.png)

## Where shows come back

Seasons that ended 2019 to 2024. The last column gives them three years (ended 2019 to 2023). Small groups can be off by ten points.

| Where it ran | Seasons | Another within two years | Within three years |
|---|---|---|---|
| CBS | 105 | 69% | 69% |
| The CW | 92 | 65% | 66% |
| NBC | 89 | 64% | 64% |
| ABC | 138 | 52% | 53% |
| Paramount+ | 123 | 50% | 59% |
| BBC iPlayer | 291 | 43% | 53% |
| Apple TV | 137 | 39% | 51% |
| Hulu | 123 | 32% | 37% |
| Prime Video | 193 | 31% | 39% |
| Netflix | 426 | 29% | 37% |
| HBO | 79 | 25% | 37% |
| Disney+ | 61 | 25% | 35% |

TVmaze gives the place a show runs today. A show that moved counts for its last home.

| Season that just ended | Came back within two years |
|---|---|
| First | 30% |
| Second | 42% |
| Third | 46% |
| Fourth | 49% |
| Fifth | 56% |
| Sixth or later | 65% |

The longer a show has run, the safer it is, because the weak ones are already gone.

## The test

The forecast sees only what was known 30 days after the last episode: season number, episodes, gaps, genre, and the past record of the channel or service. It never sees ratings or popularity, because the list shows today's values. Three claims were [stored](../plans/tv-renewals.md) after practice on seasons that ended 2013 to 2018. Then 4,326 seasons that ended 2019 to 2024 were opened once.

| Claim | Result | |
|---|---|---|
| Smaller misses than the past share for the same season number, and than that share mixed with the channel's record, in at least five of six years; at least 0.015 smaller than the second in all | six of six; squared miss 0.215 against 0.248 (the better of the two simple rules: 0.236) | held |
| Of the 600 later seasons we call the most endangered, at least 40 fewer come back than of the simple rule's 600 | 171 against 263 | held |
| Said and happened agree within 8 points in every fifth of the list | off by 6, 8, 8, 8.3 and 8 points, always too hopeful | **failed**, by a hair |

Why it was too hopeful: it learns from answers that are at least two years old, and fewer shows came back every year.

We counted the rows a second time with separate code: the same 4,326 seasons and the same shares in every year. A plain model with five facts gets 0.228, so most of the gain does not hang on our choice of model. This second count was done by us, not by somebody who had not seen the first.

## What is weak

- "Did not come back within two years" is not "cancelled". HBO shows the difference: 24% within two years, 37% within three (seasons ended 2019 to 2023).
- TVmaze is kept by volunteers. Small web shows are in it too, and an anthology that starts a new story counts as coming back.
- Renewals are often announced before a season ends. Somebody who reads the news knows more than this forecast.

## Stored

On December 25, 2026 we stored a chance for [76 shows](../live/tv/tv_2026-12-25.json) whose last season ended one to six months ago and that have no word yet, with the lean of the test taken out. Shows without word by then are more often finished than others, so these chances are, if anything, too high. They will be checked in December 2028 at the latest.

**Related work.** We are not the first to see it. The research firm Luminate counts renewals every year and also reports [fewer renewals at the streaming services](https://www.tvtechnology.com/insights/analysis/study-renewals-for-streaming-shows-continue-to-decline). Others have built forecasts of [how long a show will run](https://towardsdatascience.com/can-we-predict-the-life-span-of-a-tv-show-212762ae7b8d/). In a short search we found no open data set that follows every season since 2010 with both a two-year and a three-year window. That does not prove there is none.

Data: TVmaze, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). The stored list and the exam file contain its show names and dates and are shared under the same license. Code: [tvshows.py](../code/augur/tvshows.py). Numbers: [tables](../results/tvshows_tables.json), [exam](../results/tvshows_EXAM.json).
