# "The heat is back." The building's past tells whether that will last

**In plain words.** When a flat in New York City has no heat, people call the city. The city often closes the case because a tenant says that the heat is back. We followed 136,000 such building-wide cases from January 2024 to September 2026.

- **In 68% of these cases the same building was reported again within 30 days,** in 47% within a week.
- **That is not 68% of the buildings.** A few buildings report all the time. With each building counted equally it is 39%.
- **The week after "fixed" looks like the week before the call.** 47% of the cases have a report from the building in the week after, 43% had one in the week before.
- **The past year of the building is the best guide.** No report in the year before: 28% come back within 30 days. More than 30 reports: 90%.
- **The reason for closing hardly matters.** A tenant says it is fixed, the inspector finds nothing, or nobody opens the door: at the same history these are nearly the same. Only a written violation stands out, and then the trouble comes back *more* often, because the inspector had seen it.
- **A landlord's certificate is weak news too.** Owners can certify that a violation was corrected. In flats the same violation was written again within a year in 21% of the cases with a certificate and 27% without one. For mice and roaches there was almost no difference.

![Reported again within 30 days after a tenant said that the heat is back, by the building's reports in the year before: none 28%, 1 to 3 48%, 4 to 30 71%, more than 30 90%](img/repairs.png)

**What to do with it.** Before you rent in New York, look up the address in the city's public complaint records and count last winter's heat reports. If your case was closed as fixed and it is cold again, report it again. A closed case does not count for you.

## The test

The [plan](../plans/repairs-new-york.md) was written before any repeat was counted. We practiced on cases closed in 2022 and 2023, wrote eleven claims, then opened January 2024 to September 2026 once. A repeat is any new report of heat or hot water trouble in the same building after the closing hour. "Year before" leaves out the last two weeks before the case.

| Claim, in each year | Result (2024, 2025, 2026) | |
|---|---|---|
| "Said fixed": again within 14 days 47 to 62%, within 30 days 59 to 74% | 59, 60, 55%; 70, 70, 65% | held |
| The week after is not better than the week before | 46 and 43, 49 and 45, 45 and 42% | held |
| Within 30 days: 18 to 34% with no report in the year before, 85% or more with more than 30 | 29, 30, 23%; 92, 91, 87% | held |
| In winter, at the same history, "said fixed" and "no access" within 6 points; violation at least 10 points above "said fixed" where there is no history | at most 2; 20 points | held |
| Certified violations in flats again within a year 15 to 26%, not certified 19 to 31% (2024, 2025) | 22, 20%; 27, 26% | held |
| Certified mice and roaches 24 to 40%, mold 12 to 24% | 31, 31%; 17% | held |
| Other troubles in flats closed with "no violation": again within a year 22 to 33%, "said fixed" 20% or less | 27, 28%; 15, 15% | held |
| Our forecast has 20% less error than reason and month, 7% less than the building's year before, order .78 or more | 27, 27, 26%; 12, 12, 14%; .82 | held |
| The forecast is honest within 6 points in every tenth | 3 at most | held |
| A tenth of the buildings makes 38 to 54% of the cases | 43, 43, 41% | held |
| **Middle time until closing: heat 1.5 to 3 days, every other group 5 to 21 days** | 2.0; 7 to 13, but one new group 2.1 | **failed** |

**Ten of eleven held.** The last one failed on a small new group ("line of travel") that hardly existed when we practiced.

**We tried to break it.** Leaving out the first 24 hours after the closing, in case calls about the same outage run on: 67%. Counting only new building-wide cases as a repeat: 61%. Each building once a winter: 51%. Size matters much. Where two flats or fewer ever show up in the city's records it is 30%, with more than 50 flats 90%. Among cases of equal size the building's history still decides.

**Second count.** Another AI, which did not see our code, plan or results, worked from the raw files. Within 30 days: 70, 70 and 65%. With each building equal in each year: 48, 46 and 42%. By history: 22 to 29% and 87 to 92%. Certified violations in flats: 21 and 20%, not certified 26%. It also looked at single flats. There the same flat reported heat trouble again within a week in 16 to 18%, and in the week before in 15 to 16%.

## What this does not say

- **It does not say that two of three repairs fail.** A new report can be a new outage or another flat. No new report does not prove that it is warm.
- Large buildings have more people who can call. The numbers are about buildings, not about one household.
- "Violation, then more trouble" is no cause. An inspector writes a violation when it is really cold inside.
- A violation is only written again if an inspector comes back. If the old one is still open, the inspector may not write a new one. So the comparison with and without a certificate is rough. In common parts, like halls and front doors, there is no difference at all (50 and 48%).
- The city keeps only the last status of a case, and it changed the wording of its reasons in autumn 2024. We read all wordings.
- One flat made more than 3,000 reports in one year. Such callers are in the count by cases, not in the count by buildings.
- Known before: that heat complaints gather in few buildings, and the city keeps a list of buildings with many false certificates. In one search we found no public table of what happens after a case is closed.

## Details

Source: New York City open data, Department of Housing Preservation and Development: [complaints and problems](https://data.cityofnewyork.us/d/ygpa-z7cr) (4.3 million rows used) and [violations](https://data.cityofnewyork.us/d/wvxf-dwi5) (5.4 million). First reports only, marked duplicates count as repeats but not as cases. No addresses or owners are named here. Code: [`repairs.py`](../code/augur/repairs.py). Tables: [`repairs_practice.json`](../results/repairs_practice.json), [`repairs_exam.json`](../results/repairs_exam.json), [`repairs_break.json`](../results/repairs_break.json).
