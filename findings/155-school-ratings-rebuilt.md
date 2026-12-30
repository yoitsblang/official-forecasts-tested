# We rebuilt 5,343 Connecticut school ratings, and every one was right

**Finished December 30, 2026.** Connecticut rates its schools every year. The score counts test results, growth, attendance, graduation and more, and it decides which category a school lands in. We rebuilt the ratings from the state's public table to see whether each one follows from the school's own numbers. It does.

![Fitness test participation and what it does to the points](img/school-scores.png)

## What we checked

- **All 10,982 rows add up**, for schools and districts from 2014-15 to 2024-25. The points of up to 22 parts give the total, and the total divided by the possible points gives the score.
- **146,649 single parts follow from their rates.** We worked out the formulas from the rows alone and read the [state's guide](https://edsight.ct.gov/relatedreports/Using_Accountability_Results_to_Guide_Improvement.pdf) afterwards. They match.
- **All 5,343 ratings in categories 1 to 3 since 2017-18 follow from the score and the warning flags.** Not one is off. Categories 4 and 5 are set by other rules and weren't rebuilt.

That's worth saying out loud. We look for mistakes in public tables, and most of the time a finding means something is wrong. This table is clean.

## A small thing that costs schools points

One rule stands out. The physical fitness test counts for up to 50 points, but only if enough students take it:

| Students who took the test | Points kept |
|---|---|
| 90% or more | all |
| 70% to under 90% | half |
| 50% to under 70% | a quarter |
| under 50% | none |

So a school where 89% took the test loses half of its fitness points, and one with 90% loses nothing. Since 2017-18 schools lost points this way **711 times**, out of 5,530 school years. In the middle that took 1.5 points off the final score.

**In 40 cases a school in category 2 or 3 would have been one category higher**, if the students who weren't tested had done as well as the others. In 16 of the 40, between 85% and 90% had been tested, so a few make-up days might have been enough. In 2024-25 it cost 93 of 909 schools points and four schools a category.

## What this doesn't show

- It doesn't show that a school's rates themselves are right. We can't see the tests, only what the table does with them.
- Untested students may do worse than tested ones, so 40 is an upper figure.
- High school participation is an estimate by the state, not a count.
- A rating says little about how good a school is for one child.

We name no school. Each school's numbers are in the state's table. We guessed beforehand that at least one school's points wouldn't match its rate, and that was wrong.

We checked the state's alcohol tax table the same way: 81 months, ten kinds of drinks and measures. Every amount follows one rate per year, and every sum is right.

Data: [school accountability](https://data.ct.gov/d/h28j-iix5), [alcohol tax](https://data.ct.gov/d/k4mh-b7t8). Plan: [schoolscore.md](../plans/schoolscore.md). There was no blind second count. The state's own guide served as the outside check.
