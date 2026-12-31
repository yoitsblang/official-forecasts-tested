# The licensed jobs that Connecticut is running out of

**In plain words.** Some work may only be done by people with a state license: sprinkler systems, septic tanks, running a public water system. We counted how many people held each license on the same day in 2016 and in 2026. A few of them are shrinking fast, and hardly anybody new is coming in.

| License | July 1, 2016 | July 1, 2026 | Change |
|---|---|---|---|
| Residential real estate appraisers | 770 | 513 | **down 33%** |
| Water distribution operators, all classes | 519 | 355 | **down 32%** |
| Fire sprinkler contractors | 492 | 354 | **down 28%** |
| Nursing home administrators | 720 | 563 | **down 22%** |
| Septic tank cleaners | 290 | 227 | **down 22%** |
| Water treatment operators, all classes | 467 | 380 | down 19% |
| Septic system installers | 2,180 | 1,852 | down 15% |
| Fire sprinkler fitters | 741 | 635 | down 14% |

![Licenses in 2016 and 2026](img/licenses-shrinking.png)

**Sprinkler contractors are the clearest case.** By December 30, 2026, 332 were left. Half of them have held the license for almost 38 years or longer. Only 37 new licenses have been given out since July 2021, so about 7 a year for the whole state.

**What it's good for.** Schools and career advisers can see where a license is worth having. A building owner can see why the sprinkler or septic company takes so long. And the state can see it coming, because the numbers sit in its own table.

**Crane operators show it can turn.** They fell from 760 in 2016 to 421 in 2023. Since then they've grown again, to 471.

**Most big drops in this table aren't real.** 44 of the 210 credentials with 100 or more holders in 2016 had lost at least 20% by 2026. We threw out many of them:
- Casino employees look down 69%, but thousands of active records just show an old end date.
- Temporary nurses fell from 697 to 134 in one year. Connecticut had joined the nurses' agreement between states in October 2025, which is probably why.
- Interior designers and plant nurseries look much smaller on July 1, but the number active today is about the same.
- Marijuana producers' employees went to zero because the license got a new name.
- Sheet metal workers fell by about a third, but the law counts sheet metal as part of heating work too. Heating licenses grew. So we don't call that one a shortage.

**What this doesn't say**
- A person with a license may be retired, and a company needs only one licensed contractor for many workers. So this counts licenses, not hands.
- Fewer people can also mean less work or bigger companies. We didn't measure waiting times or prices.
- Water operators were kept on the list during COVID, until May 9, 2023. The drop that year was partly catching up. Comparing 2016 with 2026 is still fair.
- "38 years" is a minimum. Many licenses carry the date when the state began its records.
- The state only keeps the latest end date, so people who renew late could add a few to 2026.

Data: [State licenses and credentials](https://data.ct.gov/d/ngch-56tr), all 2,694,134 rows, read December 30, 2026. The law on the building trades: [chapter 393](https://www.cga.ct.gov/current/pub/chap_393.htm). Before counting we guessed that at least 15 credentials had lost 20% (they had), and that in at least 5 the usual holder had 20 years or more (they had). A second program, written separately from the rules alone, got the same numbers and found most of the false drops. Code: [trades.py](../code/augur/trades.py), plan: [trades.md](../plans/trades.md), counts for every year: [count.csv](../results/trades_count.csv).
