# What do a nursing home's stars say about harm next year?

**In plain words.** The US government gives every nursing home one to five stars. We took the stars as they stood in July 2025 and looked at who was cited by inspectors for actual harm to a resident (level G or worse) in the twelve months after. **Of the homes with five stars, 1 in 7 was. Of those with one star, 1 in 3.**

| Overall stars, July 2025 | Homes | Cited for harm, August 2025 to July 2026 |
|---|---|---|
| 1 | 3,145 | 35.3% |
| 2 | 3,034 | 27.9% |
| 3 | 2,833 | 22.1% |
| 4 | 2,665 | 17.3% |
| 5 | 2,733 | 13.6% |

So the stars do point the right way. Can the public record point better? Yes, by a little, and it takes no secret data: past citations by kind and date, the size of the home, who owns it, and how its neighbours do.

## The test

Take two homes in the same state, one later cited for harm and one not. How often is the right one ranked riskier? 50% is a coin. Rules written first, choices made on 2023, one look at the year above. Then a second builder, who saw neither our code nor our numbers, did it again from the raw files.

| Ranking by | First build | Blind rebuild | Riskiest tenth later cited (first, rebuild) |
|---|---|---|---|
| Overall stars | 63.1% | 63.3% | 36%, 34% |
| Health inspection stars | 63.4% | 63.6% | 36%, 35% |
| The government's finer score under the stars | 64.3% | 64.6% | 39%, 39% |
| A formula fitted on all the government's numbers | 64.9% | 65.2% | 40%, 39% |
| **Ours** | **66.2%** | **67.2%** | **43%, 44%** |

Lead over the stars: 3.1 points (95% range 2.1 to 4.4), rebuild 3.9 (2.9 to 5.0). Over the fitted formula: 1.3 (0.5 to 2.3), rebuild 2.0 (1.3 to 2.8). Ahead in 32 of 44 states, rebuild 41 of 50.

## Read this before you use it

- **Much of the lead is size.** A big home has more residents who can be hurt and more visits, so it is cited more often. That does not make it more dangerous for one person. Among homes of about the same size in the same state the first build is ahead of the fitted formula by only half a point (63.6 against 63.1), the rebuild by 1.5. Give the formula the number of beds and the owner, and the rebuild's lead in pairs is no longer clear (0.7, from -0.1 to 1.5).
- **A citation is what an inspector found and wrote down.** It is not every harm, and states differ a lot in how strict they are.
- **The stars were not made to forecast.** They sum up inspections, staffing and other measures. The fair sentence is "better at ranking future citations for harm", not "better than the stars".
- It is one year.

## Three things that did not work

**Our first try.** Two days earlier a simpler version, which knew only a home's own past citations, lost to the stars.

**Nine years of daily payroll.** Homes report every nurse's hours for every day. We expected that to matter most. In the first build it added 0.6 points (0.2 to 1.0); in the rebuild nothing that could be told from chance (0.2, from -0.2 to 0.5). We do not claim it helps.

**Christmas.** When Christmas falls on a weekday, homes have 15 to 18% fewer nurse hours per resident than on the same weekday in the weeks around it. That held for every weekday Christmas from 2017 to 2025. Floor nurses fall by about the same; registered nurses including directors and office staff by 36 to 40%. We asked whether the homes that thin out most at Christmas are the ones later cited for harm. **They are not** (odds times 1.011 for ten points less staff, range 0.995 to 1.028; ordinary days gave the same).

## What was there before

Studies have linked stars, staffing and ownership to quality for years. We searched for a published forecast of serious harm citations scored against the stars on a later year and did not find one, which does not mean there is none.

No home is named here. If you are choosing one, visit, and read its inspection reports on [Medicare's Care Compare](https://www.medicare.gov/care-compare/). Not advice.

Plan: [plans/nursing.md](../plans/nursing.md). Code: `nursingget.py`, `nursingold.py`, `nursing.py`. Scores: [results/nursing_exam.json](../results/nursing_exam.json).
