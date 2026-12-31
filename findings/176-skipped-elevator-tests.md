# Buildings that skip their elevator's yearly safety test get about a quarter more broken-elevator complaints in the year after

**In plain words.** Every elevator in New York City has to be tested once a year, by December 31. The owner who sends no report gets a violation, and those violations are public. We asked a simple question: when a building skipped the test, what do the people living there go through next?

**They call about a broken elevator more often.** We looked at the 12 months after the violations of a round were written, for buildings with homes in them:

| Test skipped for | Buildings that skipped | Complaints in the next 12 months | Expected | Times |
|---|---|---|---|---|
| 2022 | 1,084 | 829 | 628 | 1.32 |
| 2023 | 890 | 275 | 270 | 1.02 |
| 2024 (the final test) | 690 | 317 | 223 | 1.42 |
| All three | 2,664 | 1,421 | 1,121 | **1.27** (1.13 to 1.43) |

"Expected" is what buildings had that did send the report and had the same number of homes, the same number of elevators and **the same number of elevator complaints in the year before**. Without that last part the gap is much bigger, 1.86 times: most buildings that skip already had trouble.

![Skipped tests](img/skipped-tests.png)

**What you can do with it.** If you live in New York, you can look up whether your building skipped: open [DOB Safety Violations](https://data.cityofnewyork.us/d/855j-jady), search the address and look for "Failure To File ... Cat1 Test Report". For the city it is a free sign of where to look first.

**How sure is it?** We wrote down our guesses before counting. For all buildings together, offices too, we practiced on 2022 and 2023 (1.29 and 1.11 times) and then looked once at 2024: 1.30 (1.14 to 1.49).
- The year 2023 shows almost nothing. So this is a tendency, not a law.
- A few very bad buildings don't make it: counting no building for more than three complaints gives 1.24 (1.16 to 1.33).
- With two more years of history taken into account: 1.21 (1.05 to 1.36). Counting calls to 311 and not the department's records: 1.20 (1.05 to 1.37).
- It is mostly the buildings where every elevator was skipped (1.32). Where only some were, there is no gap (1.04).
- 21.5% of the buildings that skipped had a complaint in the next year, against 18.2% of all the others with homes. So most of them had none.

**Why?** We don't know. An owner who skips the test may skip repairs too. A broken elevator can't be tested either; that is why we only counted complaints after the violation, but one that was broken for very long can still be in here.

**Odd leftovers.** 492 elevators in 383 buildings are listed as active and have a violation for every round from 2018 to 2025, eight in a row. Many may not run anymore. But people complained about an elevator in 42 of those buildings since January 2024, so some of them are in use.

**Written down for 2027** (December 30, 2026): 1.2 times (1.0 to 1.45) for the buildings that skipped the 2025 test, and about 3,800 violations (3,100 to 4,500) for tests skipped in 2026. [Our list](../results/skippedtests_sealed_F615_2027.csv)

A second program, written separately from the rules alone, got the same numbers.

Data, read December 30, 2026: [DOB Safety Violations](https://data.cityofnewyork.us/d/855j-jady), the city's elevator table, [DOB Complaints Received](https://data.cityofnewyork.us/d/eabe-havv), PLUTO for the number of homes. Elevators of the housing authority are left out. Only elevators that are active today are in it. Code: [skippedtests.py](../code/augur/skippedtests.py), plan: [PLAN.md](../plans/skippedtests.md). The Department of Buildings has not been asked for its view.
