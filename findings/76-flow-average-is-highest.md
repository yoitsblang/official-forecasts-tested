# At 123 public sewage plants, the average flow and the highest day are the same number, month after month

**Found December 28, 2026.** Sewage plants report two figures every month for the water that runs through them: the average, and the highest day. In [EPA's file of these reports](https://echo.epa.gov/tools/data-downloads) we looked for plants where the two are always equal. For a plant that measures every day, that would take a month in which every day was the same.

![Marmet's own numbers against the federal file](img/flow-average-is-highest.png)

## What we found

- We took the 4,398 public plants whose flow is listed as measured daily or without a stop, with at least six months in fiscal 2025. At 4,041 of them the two figures were never equal.
- **At 123 they were equal in at least nine of ten months, while the figure itself kept changing from month to month.** In fiscal 2026 it was 118 plants. Of the 2025 plants we could see again, 93 of 116 did it again.
- 93 of the 123 are in Illinois, 18 in Nebraska, 7 in West Virginia. Most are small. Of Illinois plants under 100,000 gallons a day, about one in four does it. Of the 178 Illinois plants with a million gallons or more, none does.

## One plant where we can see what is missing

Marmet, West Virginia, is one of the 123. In 2024 an engineering firm wrote [a report on the town's sewer overflows](https://www.epa.gov/system/files/documents/2025-05/per-for-maryland-avenue-overflow-abatement-outlet-no.-003-reconfiguration-23-0097-100.pdf), and it is on EPA's own website. It prints the flow from the plant's own forms (PDF pages 9 and 10) and, in an appendix, the flow from the official reports (page 137). They don't agree.

- For August 2023 the plant's forms say 482,000 gallons a day on average and 1,346,000 on the highest day. The federal file says 311,000 for both.
- The highest day is higher in the plant's forms in all 12 months, up to 1,385,000 gallons. The highest figure in the federal file for the same time is 704,000. The plant is built for 500,000 on average.
- Marmet's permit asks for a plan when the reported average is 450,000 or more three months in a row. By the plant's forms that happened from July to September 2023, and again from December to April. In the federal file it never happened in those 12 months.

**The likely reason is a mix-up.** West Virginia's [manual from 2007](https://dep.wv.gov/WWE/ee/ww/Documents/npdes_nov2007.pdf) says that to work out pounds of pollution, a plant must use the flow on the day of the sample. For the flow itself it says to add up all days and divide, and to enter the highest day. In 24 of 24 months we checked, Marmet's one flow figure is the one behind its pounds. So it looks as if the flow of the sampling day was put in all the boxes.

## Why it matters

The highest day shows how much rain and groundwater gets into the sewers, and how close a plant comes to its limits. At these plants nobody can read it from the federal file. The fix is cheap: a warning on the form when the two are equal every month.

## What this does not show

- **Not that anyone hid anything or broke a rule.** Marmet's own forms have the higher numbers, and a public report prints them. The permit lets a plant explain high flow from rain instead of sending a plan, and we don't know what the town sent.
- **Not that all these plants measure every day.** The words "measured without a stop" come from the permit, not from the plant. 49 of the 123 are under Illinois' [permit for lagoons](https://epa.illinois.gov/content/dam/soi/en/web/epa/public-notices/documents/bow/ilg580-lagoon-general-permit-2022.pdf), which allows "a single reading once a week" where the hardware can't do more. Even four readings a month would rarely be all the same, though, and that permit asks for both figures.
- Not that Illinois told them to. Of the 196 plants we saw under that lagoon permit in 2025, 147 didn't do this.
- For the other plants we don't know which number was typed twice. Only Marmet has a second set that we found.

We found no earlier report of this. If you know of one, please open an issue.

## How we checked

We set the rule on fiscal 2025, wrote down five claims, and then opened 2026 once. All five held.

**Second count.** A separate Claude got the rules and EPA's files, not our code or numbers. It got the same 123 and 118, and the same split by state and size. It also found the Marmet report, and it made us tone down the wording: we had first read the measuring code as the plant's own statement. We then read the report and both permits' pages ourselves, and checked the report's 12 official figures against EPA's file. They are the same.

The [list](../results/flowmax_equal_public.csv) has 144 public bodies that were on it in 2025, 2026 or both. Four small home owners' groups and districts are only counted. One plant on it, Gothenburg in Nebraska, also seems to have a wrong unit in 2026.

Code: [`flowmax.py`](../code/augur/flowmax.py), [`flowmaxout.py`](../code/augur/flowmaxout.py). Rules and results: [plan](../plans/flow-average-is-highest.md). Numbers: [`flowmax_audit.json`](../results/flowmax_audit.json), [Marmet month by month](../results/flowmax_marmet.csv).
