# Seven in ten of Connecticut's river discharge permits are overdue for renewal

*December 29, 2026. Counted by two separate programs, which agree. The state's environment department and the City of Stamford were asked about it the same day.*

Anyone who puts treated wastewater into a river or Long Island Sound needs a permit. It says how much of what may go in. Federal law gives it five years at most, so that the limits are looked at again and brought up to date. If the owner asks for a new one in time, the old permit stays in force until the state decides.

In Connecticut that often takes a long time. **On December 20, 2026, 106 of the state's 150 individual permits were overdue.** Overdue is meant the way the Environmental Protection Agency (EPA) uses the word: more than 180 days past the end date with no new permit.

![Share of Connecticut's individual discharge permits that are overdue, 2023 to 2026, and new permits signed per year](img/river-permits.png)

## It has grown every year

| Date | Permits | Overdue | Share | Source |
|---|---|---|---|---|
| October 2, 2023 | 146 | 77 | 52.7% | EPA |
| October 1, 2024 | 148 | 83 | 56.1% | EPA |
| October 1, 2025 | 150 | 95 | 63.3% | EPA |
| December 20, 2026 | 150 | 106 | 70.7% | our count, same rule |

In EPA's table for October 2025 the share for all state-issued permits was 21.1%. Four states were higher than Connecticut: Colorado, Washington, Idaho and South Carolina.

The reason is easy to see in the dates. To renew 150 permits every five years, a state has to sign about 30 a year. Connecticut signed 14 to 20 a year from 2015 to 2021, and 5 to 9 a year since.

## How old they are

- **42 permits ended more than five years ago**, which is a whole extra term. 17 ended more than ten years ago.
- **Power plants have the oldest.** The permits of two large ones on the Connecticut and Thames rivers date from 2001. The nuclear plant in Waterford has one from 2010.
- **Sewage plants:** 68 of 83 are overdue. Hartford's ended in 2020, New Haven's and West Haven's in 2021.
- **Stamford** has two. The one for the sewage plant ended on December 31, 2023. The one for the city's storm drains ended on June 30, 2018. The second is marked as continued, so the city did ask for a new one.

## What we don't say

- Not that anyone is breaking the law. An old permit still counts, and its limits still apply.
- Not that the water is dirty. An old permit can be strict. The point is that nobody has had to check whether the limits still fit.
- Not that the owners are late. Most of these permits are marked as continued, which means the owner applied. For 36 of the 106 the file only says "expired", and we don't know why.
- Not that the department is slow at everything. [It says](https://portal.ct.gov/deep/news-releases/news-releases---2026/deep-highlights-major-progress-improving-efficiency-and-speed-of-its-permitting) that it has cut its pile of applications older than five years, for all kinds of permits together, from 669 to 145. This is one kind of permit where the number went the other way.
- A few old permits may belong to plants that have closed. One does belong to a trash plant in Hartford that stopped in 2022.

## How we did it

We used EPA's [public permit file](https://echo.epa.gov/tools/data-downloads) of December 20, 2026: individual permits only, current version, still in force. The end date decides. As a test we set the rule back to October 1, 2025, and got 94 where EPA has 95.

Then we checked EPA's separate [list of signed Connecticut permits](https://www.epa.gov/npdes-permits/connecticut-final-individual-npdes-permits). It has 95 of the 106, and none of them was renewed there. (One seems to be, but the list has the wrong number on it: a power plant's new permit is listed under the number of Plainfield's sewage plant.) That list stops in June 2026. A permit signed later and not yet typed in would still look overdue.

Our first count was badly wrong. It took the permit version with the highest number as the newest, but in this file the current one is number 0. A share of 95% for the middle state looked impossible, so we went back.

EPA's yearly tables are on its [permit status page](https://www.epa.gov/npdes/npdes-permit-status-reports). It keeps only the newest one there, and the 2024 figures come from an archived copy.

We [wrote down three guesses](../plans/river-permits.md) first: at least a third past their end date (it was 74%), at least a tenth by more than five years (28%), and more than in the middle state (yes). All three held.

Run it yourself: `python -m augur.riverpermits get`, then `count`.
