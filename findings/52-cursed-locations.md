# Is there such a thing as a cursed restaurant location? The next one there does fail more often

**In plain words.** Everybody knows a corner where one restaurant after another closes. We followed Chicago's business licenses since 2002 to see whether that is more than a feeling.

- **After a place that was gone within three years, the next one is gone within three years in about half the cases.** 53% of those opened in 2014 to 2016 and 48% of those opened in 2021 to 2023. After a place that lasted five years or more it was 37 and 29%.
- **After three or more fast closings in a row it is about 60%.**
- **It is not just the neighborhood.** Compared with the nearest other openings of the same time, places at such an address still went more often, by about 26 to 30%. The history of the house next door told us next to nothing in our count, and a little in the second one.
- **It mostly wears off.** Once one place has lasted five years, the next one there does much better, though perhaps not quite as well as at an address without a fast closing.
- **An owner who already has another place does better:** gone in 30 and 23%, against 43 and 37% for the rest.

![Share of new food places gone within three years, by how long the last one at the address had lasted: no place before 32 and 30%, five years or more 37 and 29%, three to five years 40 and 37%, one short 47 and 47%, two short in a row 57 and 44%, three or more 63 and 59%](img/cursed-locations.png)

**What to do with it.** Before you sign a lease, look up who held the license at that address and for how long. Many cities publish it. One fast closing is a reason to ask why. Several in a row are a reason to want lower rent or a short lease. It is not a verdict: about half of the places that follow a fast closing are still there after three years.

## The test

The [plan](../plans/cursed-locations.md) was written before any closing was seen. We practiced on openings of 2006 to 2013, wrote ten claims, then opened 2014 to 2016 and 2021 to 2023 once: 5,106 new food places. Openings of 2017 to 2020 lived through the pandemic and are kept apart; there the ratio of claim 2 was 1.46.

| Claim, must hold in both periods | 2014 to 2016 | 2021 to 2023 | |
|---|---|---|---|
| Gone within three years: 30 to 50% | 40% | 35% | held |
| After a short life 1.3 times as often gone as after a long one or more | 1.44 (1.28 to 1.64) | 1.66 (1.44 to 1.91) | held |
| After two or more short ones: 1.4 times or more | 1.64 | 1.71 | held |
| Long, one short, two or more short: in this order | 37, 47, 60% | 29, 47, 49% | held |
| **Against the 12 nearest openings: after short lives 1.08 times or more, after a long life 0.95 or less** | 0.98 after a long life | 0.88 | **failed** |
| Restaurants alone: 1.25 or more | 1.45 | 1.51 | held |
| After half a year to two years of vacancy: still 1.08 times the nearest | 1.30 | 1.32 | held |
| Owner with another place: 0.85 times as often gone or less | 0.70 | 0.63 | held |
| Shops without food: weaker, 1.03 to 1.40 | 1.27 | 1.27 | held |
| The past of the address improves the forecast | yes | yes | held |

**Nine of ten held.** The failed one: in 2014 to 2016 places that followed a long life did no better than their neighbors. The bad sign after a fast closing was there, the good sign after a long life was not.

**We tried to break it.** The ratio stays when the license before had already ended (1.45 and 1.65), when an address never held two licenses at once (1.46 and 1.66), and for the first place of an owner (1.39 and 1.63). With the history of a neighboring address in place of its own it falls to 1.05 and 1.06. With area, kind and year held equal, 52 against 38% and 46 against 30% are gone.

**Second count.** Another AI, which did not see our code, plan or results, worked from the raw license table and made its own choices. It found 1.61 (1.40 to 1.85) and 1.76 (1.49 to 2.07). With area, kind, chain and vacancy held equal and accounts of the same owner merged, 1.30 and 1.33 are left. Made-up data in which every address has the same chance give 0.95 and 0.98, so the method does not create the effect. Three of its results speak for caution:

- A neighbor's history gave 1.20 and 1.33 in its version, more than in ours. Part of the effect is the area.
- For 2021 to 2023, with only predecessors that had closed before March 2020, the ratio is 1.34, and the range reaches down to 1.00. Part of the recent effect may come from the pandemic.
- For places with an alcohol license it saw no effect, but had only 26 and 36 cases.

## What this does not say

- **Not why.** A bad spot, too high a rent, a poor kitchen, a difficult landlord: the licenses do not tell. A location that is always poor and a "curse" look the same here.
- "Gone" means the license was not renewed. Licenses run for about two years, so the door may have closed earlier. Some owners retired, moved or sold.
- One city. We found many stories about cursed locations and no count, but may have missed one.
- We name no address and no business.

## Details

Source: [City of Chicago, Business Licenses](https://data.cityofchicago.org/Community-Economic-Development/Business-Licenses/r5kz-chrr), 2002 to December 2026. An address is house number and street. Left out: addresses with several food places at a time, sales under the same name, and places that follow one from before the records. Code: [`cursed.py`](../code/augur/cursed.py), [`cursed_break.py`](../code/augur/cursed_break.py). Tables: [`cursed_practice.json`](../results/cursed_practice.json), [`cursed_exam.json`](../results/cursed_exam.json), [`cursed_break.json`](../results/cursed_break.json).
