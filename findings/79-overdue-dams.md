# For 33 of Connecticut's 254 high hazard dams, the records show no inspection after 2022. The rule is every two years

**Found December 28, 2026.** Connecticut calls a dam "high hazard" when its failure would probably kill people. That says who lives below it, and nothing about its shape. [The state's rule](https://portal.ct.gov/-/media/deep/water/dams/ownerresponsibleinspectioninformationpdf.pdf) for these dams: an engineer inspects them every two years.

In January 2024 a dam on the Yantic River leaked and people had to leave their homes. Its owner had [years of notices about missing inspections](https://www.ctpublic.org/news/2024-01-11/private-dam-that-leaked-prompted-evacuation-along-yantic-river-was-out-of-compliance-with-state-regulations). We wanted to know how the records look today.

![High hazard dams by the last inspection on record](img/overdue-dams.png)

## What we found

- The state sends its dam records to the [National Inventory of Dams](https://nid.sec.usace.army.mil/). The copy of November 29, 2026 has **254 high hazard dams from Connecticut. For 33 of them it shows no inspection after 2022.** For 12 the last one is from before 2020.
- At that last inspection 8 of the 33 were in poor condition, 10 fair and 15 satisfactory.
- 16 belong to towns or other local bodies, 5 to the state, 1 to a utility and 11 to private owners.
- By the same measure Massachusetts has 14 of 301, New York 6 of 355 and New Jersey 5 of 224.

## Some had been told

The state writes to owners in January when an inspection is due, and the report has to be in by March 15 of the next year ([section 22a-409](https://www.cga.ct.gov/current/pub/chap_446j.htm)). It [puts the list online](https://portal.ct.gov/deep/water/dams/dam-inspections).

- **8 of the 33 got such a notice in January 2023.** The records show no inspection of them since then.
- 6 more were on the [2025 list](https://portal.ct.gov/-/media/deep/water/dams/2025-noris-list-for-website.xlsx). Their reports weren't due yet when our data end.
- None is on the [2026 list](https://portal.ct.gov/-/media/deep/water/dams/2026-noris-list-for-website.xlsx). That list is mostly dams last inspected in 2024, so dams that are further behind can fall outside it. Some do come back: Fountain Lake Dam was on the lists of 2020, 2022 and 2025, each time with the same last inspection, May 2018.
- We couldn't find the 2024 list.

## The dams owned by the state or a town

| Dam | Town | Last inspection on record | Condition then |
|---|---|---|---|
| Pachaug Pond Dam (state) | Griswold | May 2015 | fair |
| Batterson Park Pond Dike | New Britain | June 2015 | satisfactory |
| Crystal Lake Dam (state) | Middletown | October 2016 | poor |
| Upper Ansonia Reservoir East Dike | Derby | May 2017 | fair |
| Fountain Lake Dam | Ansonia | May 2018 | fair |
| Barber Pond Dam (state) | Bloomfield | November 2018 | poor |
| Merimere Reservoir Dam | Berlin | January 2020 | satisfactory |
| Dooley Pond Dam (state) | Middletown | September 2020 | fair |
| New Milford Reservoir #4 Dam | New Milford | April 2021 | poor |
| Grupes Reservoir Dam | New Canaan | May 2021 | poor |
| Union Pond Dam | Manchester | August 2021 | fair |
| Great Hill Reservoir Dam | Seymour | September 2021 | poor |
| Plymouth Reservoir Dam | Plymouth | October 2021 | satisfactory |
| Pataguanset Lake Dam (state) | East Lyme | November 2021 | fair |
| Highland Lake Dam | Winchester | April 2022 | fair |
| Upper Ansonia Reservoir Dam | Derby | July 2022 | satisfactory |
| Lower Ansonia Reservoir Dam | Derby | July 2022 | satisfactory |
| Lake Winnemaug Dam | Watertown | November 2022 | satisfactory |
| Echo Lake Dam | Watertown | November 2022 | satisfactory |
| Merriman Pond Dam | Watertown | November 2022 | satisfactory |

Paper Mill Pond Dam in Vernon counts as high hazard in the national file and is in our 33. The state's own map puts it in the lowest class, so it isn't in this table. One of the two is wrong.

## What this doesn't show

- **It doesn't show that nobody looked.** An inspection may have been done and never typed in, or never sent on. We can only see the records.
- **It doesn't show that a dam is about to fail.** 15 of the 33 were satisfactory.
- **It doesn't show that an owner broke the law.** The law ties the owner's duty to a notice from the state.
- Several are being worked on. The state lists [Pachaug Pond Dam as a finished repair and Dooley Pond Dam as a project](https://portal.ct.gov/deep/water/dams/state-owned-dams-and-flood-control-systems), and plans to [remove Barber Pond Dam](https://portal.ct.gov/ceq/deep/scoping-notice/barber-pond---need-more-time-notice). There are repair plans for Crystal Lake, New Milford Reservoir #4 and [Grupes Reservoir](https://firstdistrictwater.org/grupes-reservoir-dam-safety-project). We didn't look up all 33.
- The newest Connecticut inspection in the file is from January 13, 2026. The three neighbors have dates into spring 2026. This matters little here, because we only count dams with nothing after 2022.
- 5 more high hazard dams have no date at all. They aren't in the 33.

## What would help

A public page with one line per high hazard dam: last inspection, next one due, notice sent, report in. The state has all four. People who live below a dam could then look it up.

## How we checked

The rules were fixed after a first look at the data, so this is a count and not a test of a forecast. A dam counts only if both its inspection date and the date of its condition rating are 2022 or earlier. With the inspection date alone it would be 40.

**Second count.** A separate AI helper got only the rules and the files and came to the same numbers: 254, 33 and 12. It also found the 2023 list in a web archive, and most of the limits above. Our first draft made more of the 2026 list than it can show. The helper caught that.

The [totals](../results/ctdams_audit.json) and the [rules](../plans/overdue-dams.md) are here. If one of these dams has been inspected and we missed it, please open an issue and we'll correct this page.
