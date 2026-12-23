# Which bridges will close? Four in ten that did were not labelled "poor"

**In plain words.** About 1,000 of the 620,000 US highway bridges go from open to closed each year in the federal record. The public label for a bridge is Good, Fair or Poor. We asked whether the same public record can say better which ones close. It can, clearly, but most closings still come as a surprise.

- **5,848 bridges closed in the records of 2020 to 2025. 2,382 of them, 41%, were not labelled poor the year before.**
- **A list of 5,000 bridges a year:** ours held 1,828 of the closings. The official condition rating, with weight-limited bridges first among equals, held 1,169.
- **A list as long as the poor label, about 41,000 a year:** ours held 4,175, the label 3,466.
- **Five years ahead:** of the 1,000 bridges a year we called riskiest, 1 in 3 closed. By the official rating it was 1 in 9.

![Closings found by our forecast and by the official rating, and how often bridges with certain signs close](img/bridge-closings.png)

The label was made to describe condition, not to forecast closings. That is why we compare with the finer 0 to 9 rating behind it, too.

## The signs anyone can look up

| In the federal record | Closed within a year, per 1,000 bridges |
|---|---|
| Any bridge | 1.6 |
| Weight limit posted | 9.5 |
| Labelled poor | 14 |
| Condition rating 3 or less | 32 |
| Poor, weight limit, and inspected every year instead of every two | 32 |
| Holds at most about 6 tons | 45 |
| Inspected at least twice a year | 48 (only about 400 bridges) |

## Bridges you may know

| Bridge | What happened | Our rank before | Rank by the official rating |
|---|---|---|---|
| Linwood Avenue, Shreveport | [closed in June 2022](https://www.shreveportla.gov/DocumentCenter/View/20870/06162022---Linwood-Bridge-to-Close) after an inspection | **386** | 4,504 |
| Charles Anderson Bridge, Pittsburgh | [closed in February 2023](https://www.cbsnews.com/pittsburgh/news/charles-anderson-memorial-bridge-to-remain-closed-until-full-rehab-project-is-complete) after an inspection | **1,262** | 17,330 |
| Fern Hollow Bridge, Pittsburgh | [fell in January 2022](https://www.ntsb.gov/news/press-releases/pages/nr20240221.aspx) | **5,557** | 21,943 |
| Washington Bridge, Providence | [closed in December 2023](https://dot.ri.gov/projects/WashingtonBridgeClosure) | 46,518 | **30,043** |
| West Seattle Bridge | [cracked and closed in March 2020](https://www.seattle.gov/transportation/westseattlebridge) | 338,270 | **76,505** |

Out of about 615,000, always from the last yearly record before the event. The last two are misses. Damage that is not in the record cannot be forecast from it, and neither can a ship: Baltimore's Key Bridge was in fair condition.

## How it was tested

The forecast learned from closings up to 2019 and was then frozen. The plan with six claims was written before the later years were opened. Five held:

| Claim | Result | |
|---|---|---|
| First 5,000: at least 1.4 times the official order | 1.56 times (difference 6 to 18 points) | held |
| As long as the poor label: at least 5 points more | 12 points (8 to 17) | held |
| Bridges not labelled poor: at least twice the official order | 2.9 times | held |
| Number expected within 15% | 5,579 expected, 5,848 closed | held |
| Record of 2026, in a new format: ours ahead | 25% against 24%, could be luck | **failed** |
| Five years: at least 28% of the riskiest 1,000 close | 33%, by the official order 11% | held |

The chances mean what they say: where we said 3%, 3.3% closed; where we said 7%, 6.6%. Only at the very top we were too sure (26% said, 19% closed).

**The old federal score does worse.** For decades the 0 to 100 "sufficiency rating" decided which bridges could get federal replacement money. We rebuilt it from the coding guide (its worked example, 37.4, comes out). For the records of 2025 and 2026 the 5,000 lowest scores held 19% of the closings, the plain condition rating 24%, ours 29%. This comparison was added after the test.

**Why the load limit matters.** The safety board found that Fern Hollow's posted limit of 26 tons was wrong, that it should have been about 3, and that the bridge should then have been closed. With 3 tons in the record, our forecast would have ranked it 666th instead of 5,557th. Added afterwards. A forecast is only as good as the inspection behind it.

**Old news in the file?** Records lag: a bridge that closed in February is still open in that year's file. So we repeated the test with a record one year older, in which every closing comes after the record used. The first 5,000 held 29% of the closings, against 20% for the official order; among bridges not labelled poor 20% against 7.5%. The lead stays. This test was added afterwards.

**Second check.** A separate agent rebuilt everything from the raw tables with its own code and its own model, without seeing our results. With a list as long as the poor label it found 72% of the closings against 59% for the label (lead 10 to 17 points), and it was ahead in every year from 2020 to 2026. Further:

- A plain statistical formula on the same record reaches 63%, a stronger one 67%. So part of the gain is simply using more of the record than the label does.
- When the closings are shuffled among bridges with the same rating, weight limit and year, the lead over a plain table of past rates disappears, as it should.
- With every state given its own list, as long as its own poor list, the lead is 8 points instead of 13. About a third of the gain comes from knowing which states close more bridges.
- For 2026 it found a clear lead on the long list (69% against 60%), but none that is certain on the short one.

## What this does not say

- **A bridge on the list is not unsafe because of it.** 94 of 100 bridges on the 5,000 list do not close within the year. One that is off the list is not certified safe.
- **A closing is not always a danger.** Three years later 40% of the closed bridges were gone from the record (removed, or replaced under a new number), 34% were open again and 26% were still closed. Busy bridges mostly close to be rebuilt; two thirds of all closings are on roads with fewer than 400 vehicles a day.
- Short closings between two yearly records are missed. States record differently.
- In 2026 the federal record moved to a new format, and our edge on the short list nearly vanished that year. Part of that may be Puerto Rico and Kansas, where bridges long rated 0 switched to "closed" in one go. That is an explanation after the fact. In the copy we used, the status of about 11,300 bridges in Michigan is blank that year, so closings there are missed. For the new lists we filled it from 2025.

## The lists for 2027 and 2028

Two chances for each of the 620,485 bridges open in the 2026 record are sealed in [live/bridges](../live/bridges/bridges_2027.json), each with its first 5,000 bridges and the first 5,000 of the official order:

- **Closed in the record of 2027**, due in the summer. Part of these closings has happened by now, but is in no federal file yet.
- **Still open in 2027 and closed in the record of 2028.** Nearly all of this lies ahead.

**How far to trust the numbers in the lists.** We tested both chances together on the years before, after sealing. Of the 1,000 bridges a year ranked riskiest, 1,092 of 6,000 closed within two records, against 384 by the official order. But the chances at the very top run too high:

| Our rank | We said | Closed within two records | By the official order |
|---|---|---|---|
| 1 to 100 | 47% | 29% | 4% |
| 101 to 500 | 27% | 20% | 7% |
| 501 to 1,000 | 18% | 15% | 7% |
| 1,001 to 2,000 | 13% | 12% | 6% |
| 2,001 to 4,000 | 8% | 8% | 8% |
| any bridge | 0.3% | 0.3% | 0.3% |

So use the order, and read the top percentages as too high. The sealed file stays as it is.

## Has this been done?

Many studies forecast condition ratings, and some the weight limits. We searched for studies that forecast closings, or that check how many closed bridges had been called poor, and found none. That does not prove there are none.

**Data.** [BridgeSpan](https://zenodo.org/records/24915907) by Talukder and Sajib (CC BY 4.0), a yearly copy of the National Bridge Inventory. Checked against the [official records](https://data.transportation.gov/d/pced-83j4) of 2024 and 2025: the same number of closed bridges, 3,527 and 3,587. Score: [coding guide of 1988, appendix B](https://rosap.ntl.bts.gov/view/dot/54178/dot_54178_DS1.pdf). Code: [bridges.py](../code/augur/bridges.py). Plan: [plans/bridges.md](../plans/bridges.md).
