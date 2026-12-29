# $197 million for road projects missed its deadline. Congress gave it one more year

*December 29, 2026. Counted by two separate programs with the same result. Connecticut's transportation department and nine towns and cities were written to the same day.*

In the 2023 budget Congress named 562 road, bridge, sidewalk and trail projects and gave them $1.86 billion. The money had to be committed to each project by September 30, 2026. Whatever wasn't would [expire](https://www.fhwa.dot.gov/specialfunding/hip/20230321.pdf).

**On that day $197,394,110.67 was still not committed. That's 10.6% of the money.** It would have been gone, but four weeks earlier Congress had put a rescue into a [stopgap budget law](https://www.govinfo.gov/content/pkg/PLAW-119publ103/html/PLAW-119publ103.htm) (section 150). It cancels what was left and gives out the same amount again, for the same projects, until **September 30, 2027**.

The extension itself was reported when it passed. We found no source that says how much money it saved, or which projects still need it. There may be one.

![Share of the 2023 road project money committed by state, and Connecticut's projects one by one](img/road-projects.png)

## Connecticut was far behind

By late September 2026 the public grant records show 86% of the 2023 money committed nationwide. **For Connecticut it was 35%: $11.1 million of $31.9 million.** Among the states with at least $5 million in projects, only New Hampshire was lower (11%).

The projects from the 2024 budget have the same last day. Together, up to **$34 million of the $47.7 million** Congress named for Connecticut in those two years shows no commitment yet.

| Project | Budget | Named | Committed | Still open |
|---|---|---|---|---|
| Shoreline Greenway, New Haven | 2023 | $7,000,000 | $0 | $7,000,000 |
| Wall Street, Norwalk | 2023 | $5,500,000 | $0 | $5,500,000 |
| Temple Street, New Haven | 2024 | $4,000,000 | $0 | $4,000,000 |
| Hop River Trail | 2024 | $3,634,000 | $0 | $3,634,000 |
| Broad Street, Windsor | 2023 | $3,000,000 | $0 | $3,000,000 |
| Lafayette Circle, Bridgeport | 2023 | $5,000,000 | $2,460,000 | $2,540,000 |
| Sue Grossman Greenway | 2024 | $2,000,000 | $0 | $2,000,000 |
| Air Line Trail boardwalk, East Hampton | 2023 | $1,400,000 | $0 | $1,400,000 |
| Route 67 trail, Oxford | 2023 | $3,400,000 | $2,025,000 | $1,375,000 |
| Post Road, Fairfield | 2024 | $850,000 | $0 | $850,000 |
| River Road bridge, Essex | 2024 | $1,000,000 | $150,000 | $850,000 |
| Walking and cycling path, Mansfield | 2024 | $1,000,000 | $200,000 | $800,000 |
| Main Street, East Hartford | 2024 | $500,000 | $0 | $500,000 |
| New London Turnpike bridge, Norwich | 2024 | $800,000 | $300,000 | $500,000 |
| Quinnipiac River trail | 2024 | $54,000 | $0 | $54,000 |

Fully committed: Waterbury's signals, Plainfield's river trail and Watertown's Main Street from 2023, Stamford's safer school routes from 2024, and all six projects from the 2022 budget.

Nothing committed doesn't mean nothing is happening. A state trails newsletter from [July 2026](https://media.clear.uconn.edu/projects/cttrails/greenways_Council/Council_News_2026_Vol1-7_July.pdf) says the New Haven greenway was to go out to bid in the fall and be built from spring 2027. In Windsor, voters turned down the Broad Street plan, and the town is [looking for another use](https://patch.com/connecticut/windsor/windsor-explores-new-uses-broad-street-grants) for the grant.

## What we don't say

- Not that Connecticut lost this money. It has until September 30, 2027 to commit it. Once it's committed, it can be paid out for years.
- Not that $34 million is today's exact balance. It is the most that can still be open. The public grant records stop in late September 2026, so anything committed since then is missing.
- For the whole country the same method shows $264 million open where the government's own account shows $197 million. Some projects run through other agencies, such as tribal and transit projects. The account isn't split by state, so we can't correct a single state.
- Not whose fault it is. Design, land, permits and local votes all take time, and we don't know where each project is stuck.
- New Mexico also looks low in the picture (47%), but part of its money goes to tribal projects that are recorded elsewhere.

## How we did it

The projects come from the [Government Accountability Office's lists](https://files.gao.gov/reports/GAO-25-107274/index.html). The highway administration gives the money of each year its own code: Y926 for [2023](https://www.fhwa.dot.gov/specialfunding/hip/20230321.pdf), Y603 for [2024](https://www.fhwa.dot.gov/specialfunding/hip/20240510.pdf). We added up every grant with those codes on USAspending. The $197 million comes from the transportation department's own account file for September 30, 2026, where the rescued money has a line of its own. The next stopgap law, of December 2026, didn't change the date.

We [wrote down the rules first](../plans/road-projects.md). We expected 5 to 15% of the 2023 money to miss the date, and it was 10.6%. We also expected at least four of Connecticut's ten 2024 projects to have nothing committed, and it was six.

Run it yourself: `python -m augur.roadmoney CT`.
