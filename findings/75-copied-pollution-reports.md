# 415 water pollution permits have two different months on file with nearly the same numbers

**Found December 28, 2026.** Sewage plants and factories that release water into rivers have to measure it and report the numbers, mostly every month. EPA puts [all of these reports online](https://echo.epa.gov/tools/data-downloads). We looked for months that are copies of each other.

![April and May 2026 at one plant](img/copied-reports.png)

## What we found

- **463 pairs of months look like copies.** They come from 415 permits in fiscal 2018 to 2026. At least 90% of the detailed numbers are the same. In about half of the pairs every single number is.
- It's rare and it doesn't go away. About 15,000 permits a year have enough numbers to compare, and 41 to 67 of them have a copy, every year.
- Real months aren't like this. In 92 of 100 comparisons in 2025, two months of the same permit shared none of these numbers. And 87% of the copies are neighboring months, when chance would give about 18%.
- In the picture, all 35 numbers of a Tennessee town's plant are the same in April and May 2026, from the flow to the bacteria count.
- **In 47 pairs the later report came in on or before the last day of its own month.** So that month wasn't even over.
- Bridgeport, Connecticut's largest city, is one of them. Its East Side plant has the same 32 numbers for July and August 2019. EPA's file has both reports arriving on August 15.
- The largest copy is an umbrella permit of a public utility in Florida: 313 numbers for February 2026, and the same 313 for March. Both came in on April 30. It looks as if March's report was also filed under February.

## Why it matters

These numbers are how the public, the states and EPA know whether a plant keeps to its limits. If May is a copy of April, nobody can tell from this file what went into the river in May.

A computer could catch it on the spot: warn when every number is the same as last month's, and don't take a full month's report before the month is over. [Connecticut's guide](https://portal.ct.gov/-/media/deep/water_regulating_and_discharges/industrial_wastewater/netdmr/ctdeepnetdmrfaqspdf.pdf) says the online form shows a report once its month "has begun". We didn't find this problem in EPA's [list of known data problems](https://echo.epa.gov/resources/echo-data/known-data-problems).

## This has been seen before, at coal mines

We aren't the first to look for copies. In 2010 environmental groups in Kentucky went through the reports of two coal companies and [said forms were copied from one quarter to the next](https://sej.org/headlines/groups-accuse-2-ky-coal-companies-fraud-pollution-reports). In 2014 they [found it again](https://appvoices.org/2014/11/17/frasure-creek-false-reports/) at one of the two, which [settled in 2015](https://www.lpm.org/news/2015-12-08/kentucky-coal-company-settle-water-pollution-violations-case). What we add is a count for the whole country. We found no earlier one. If you know of one, please open an issue.

## What this does not show

- **Not that anyone made up numbers.** A wrong file picked, a wrong month typed or a form that saved the old numbers would look the same.
- **Not where the copy was made.** It could be the plant, the lab, the state's system or the transfer to EPA.
- Not that every pair is a mistake. In 32 pairs the flow is different while the lab results are the same. There, one sample may have been used for two months. 75 pairs have no flow in them, so we can't tell.
- Not that a river was harmed.
- We didn't compare September with October, because EPA's files are split there. So the count is a little low.

## How we checked

We set the rules on fiscal 2025, wrote down what we expected, and then opened 2026 once. All three claims held. One of them held only by a hair, because it depends on where pairs that match exactly half are counted. The older years came last, as a plain count.

**Second count.** A separate Claude got the rules and EPA's files, not our code or numbers. For 2025 and 2026 it got the same counts as we did: 70 pairs at 68 permits, and 59 at 55. It compared more than 100,000 random pairs of different permits, and none came close to a match. It did find about 20 pairs of permits a year with matching reports. Most have one owner. A few look like a report that was filed under the wrong permit.

It also found a false match in our list, a farm field permit where one number was repeated 24 times. So we added a rule after the test: at least five different numbers have to match. That took out 30 pairs, and all totals on this page are after that. The older years were counted once. The second counter then checked every line of our list against EPA's files.

The [list of 188 pairs](../results/dmrcopy_copied_public.csv) names 173 public sewage plants. Private companies are in the totals, not in the list, and so are the less certain pairs.

Code: [`dmrcopy.py`](../code/augur/dmrcopy.py), [`dmrraw.py`](../code/augur/dmrraw.py), [`dmrtwins.py`](../code/augur/dmrtwins.py), [`dmrfinal.py`](../code/augur/dmrfinal.py), [`dmrpublic.py`](../code/augur/dmrpublic.py). Rules and results: [plan](../plans/copied-pollution-reports.md). Numbers: [`dmrcopy_audit.json`](../results/dmrcopy_audit.json).
