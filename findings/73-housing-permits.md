# Connecticut's housing permits: the state counts 2,562 more homes for 2025 than the Census Bureau, and most of the gap is in towns listed as reporting every month

**Found December 28, 2026.** Two official counts say how many new homes Connecticut towns allowed. For 2025 the [Census Bureau's town file](https://www2.census.gov/econ/bps/Place/Northeast%20Region/) has 7,272. The [state's own survey](https://data.ct.gov/d/stm9-38x4) has 9,834. We compared them town by town.

![Homes allowed in 2025, federal and state count](img/housing-permits.png)

## What we found

- **The gap is 2,562 homes,** 26% of the state's count.
- **92% of it (2,352 homes) is in 146 towns the Census file lists as reporting all 12 months.** So towns that didn't answer don't explain it.
- **91% of it (2,320 homes) is in buildings with five or more homes.** Single houses mostly agree.
- In 56 of those 146 towns the two counts are exactly the same. In 16 the federal one is lower by 50 homes or more. In none is it higher by 50 or more.
- The biggest gap is West Hartford: 1 home in the federal file, 295 in the state's.
- 2022 to 2024 look alike: the federal count is lower by 10%, 25% and 13%.

## Why it matters

In November a Las Vegas research center, using the Census numbers for January to August 2026, [ranked Connecticut last in the country for housing permits](https://www.ctpublic.org/news/2026-11-13/ct-ranks-last-in-u-s-for-housing-permits-state-officials-question-data-accuracy). The state's housing commissioner said the early federal numbers run low, sometimes by 30%. The center's research director said it's a survey and not everyone responds.

Neither remark covers what we see for 2025. We used the final yearly file, not an early one, and it's still 26% lower. And most of the gap is in towns the file lists as having answered.

## What this does not show

- **Not which count is right.** Nothing here proves the Bureau missed these homes or that the state counted too many.
- **Not why.** Both say they leave out homes made inside existing buildings, but a town may have told the state about some anyway. A big project can also land in different years.
- **Not that Connecticut isn't near the bottom.** We didn't check other states' own counts.
- 2018 to 2021 can't be used. The state's file gives the Census Bureau as a source for those years, so the two aren't independent.

## Also in the numbers

Stamford allowed 1,564 homes in 2025, the most of any Connecticut town in any year since 1990. The federal file has 1,561, so here the two agree. From January to November 2026 it was 81, and none in a building with five or more homes.

## How we checked

The rules were written before the town comparison was run. Our first guess, that the gap sits in towns that didn't report, was wrong. Places that belong to one town were added up. The comparison by building size uses a [second state file](https://data.ct.gov/d/wmfh-25km) and was added after the first look.

**Second count.** A separate Claude got the rules, not our code or results. It got the same totals within one home, and the same shares, 92% and 91%. It also found the source label that rules out 2018 to 2021.

Code: [`ctpermits.py`](../code/augur/ctpermits.py). Rules and results: [plan](../plans/housing-permits.md). Numbers: [`ctpermits_audit.json`](../results/ctpermits_audit.json) and the [list by town](../results/ctpermits_list_2025.csv).
