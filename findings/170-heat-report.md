# "Heat complaints fall 62% after a violation." The last winter in that number seems to have been counted before it began

**In plain words.** When a New York apartment has no heat, the city can write a violation, go to court or make the repair itself. The City Comptroller's [2025 heat report](https://comptroller.nyc.gov/reports/turn-up-the-heat-2025-update/) says these steps now work much better than before: after a violation, heat complaints fell 62% by the next winter, against 40% in earlier years. We rebuilt the numbers from the city's open data. We get almost exactly the report's figures, but only if the data stop in October 2024. By then the winter of 2024-25 had only just begun, so almost no complaints had come in yet, and that looks like a success of nearly 100%.

With the whole winter counted, the improvement is gone:

| Fewer heat complaints the next winter | Report, 2017-2021 | Rebuilt | Report, 2022-2024 | Rebuilt, data to October 1, 2024 | **With the whole winter** |
|---|---|---|---|---|---|
| After a violation | 40% | 38% | 62% | 61% | **26%** |
| After a court case | 39% | 40% | 63% | 63% | **30%** |
| After a city repair | 31% | 30% | 58% | 57% | **30%** |

![The report's numbers and the whole winter](img/heat-report.png)

**How sure we are.** The report says its data were "accessed in October 2024". We don't know how the office added them up; we only know that this way gives its numbers. We found the way by trying about eight on violations and court cases, and one of those can always fit by luck. So we wrote the rule down and then downloaded the city's repair orders, which we hadn't seen: all three pairs came out within two points of the report. A second program, written separately from the rules alone, gave the same numbers.

**The report also gives a number for the Heat Sensor Program** (63% before, 46% now). We didn't test that one.

**Would the complaints have fallen anyway?** Partly. A building that has a terrible winter often has a better one next, with or without the city. The report compares each building only with itself. We compared buildings with a violation to buildings in the same borough that had the same number of complaints in the same winter, and about as many the winter before, but no violation:
- Winters 2021-22 to 2024-25: 7% fewer complaints the next winter than the others (range 1% to 13%). Winters 2017-18 to 2020-21: 14% fewer (6% to 21%).
- With buildings matched more closely, or of a similar number of apartments, most of that goes away too.

This doesn't show that violations are useless. They go to the worse cases, which can hide an effect, and tenants also stop calling when they give up.

**What goes with a bigger drop: a new boiler.** 709 buildings with at least five complaints in two years took out a permit for a new boiler. Against similar buildings without one: about the same in the first year, about a fifth fewer complaints in the second (0.79 times, 0.68 to 0.92) and about a third fewer in the third (0.67, 0.58 to 0.78). Still, 80% of them had at least one heat complaint in the second year. Owners who buy a boiler may differ in other ways, and a permit isn't a finished job.

**What we got wrong.** We guessed that buildings without a violation would improve at least half as much as those with one. In the newer winters they didn't (3% against 18%), because the two groups are of very different size. That is why the comparison above is only between equals. And we first thought that five or more violations make a clear difference; with closer matching that went away.

**What could be done with it.** The report's 2025 table can be brought up to date now that the winter is over: 26%, 30% and 30%. That is no jump, but it isn't proof of a decline either: in buildings with complaints and no violation the drop also shrank, from 12% to 2%, so the later winters were simply harder.

Data, read December 30, 2026: [complaints](https://data.cityofnewyork.us/d/ygpa-z7cr), [violations](https://data.cityofnewyork.us/d/wvxf-dwi5), [court cases](https://data.cityofnewyork.us/d/59kj-x8nc), [repairs by the city's own staff](https://data.cityofnewyork.us/d/sbnd-xujn) and [by contractors](https://data.cityofnewyork.us/d/mdbu-nrqn), [boiler permits](https://data.cityofnewyork.us/d/rbx6-tga4). A winter is October 1 to May 31. Code: `code/augur/heatreport.py` and `code/augur/heatfix.py`; results: `results/heatfix_report.json`. Plan with the guesses made before each count: [plans/heatfix.md](../plans/heatfix.md).
