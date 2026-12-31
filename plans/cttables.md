# F681. The alphabet slip: numbers that landed beside the wrong town
Written 2026-12-31 10:13. Seen before writing: Connecticut's table of earned income tax credits by town (data.ct.gov 4vva-amjy, 2011 to 2020). In tax years 2011 and 2013 about 20 towns whose names start with East, New, South or West are far from their own other years, and West Hartford, West Haven and Westbrook look rotated. Not seen: whether the exact rotation explains all of them, and whether other tables have the same slip.
Idea: names can be sorted with the space counted (West Haven before Westbrook) or without it (Westbrook before West Haven). If a list of names sorted one way is laid beside numbers sorted the other way, a fixed group of towns gets a neighbor's numbers.
Test: for each table with places and years, take the towns or counties whose position differs between the two orders. For each year compare every value with the same place's other years, once as shown and once after moving the numbers to the other order. A year has the slip when the moved numbers fit at least three times better (middle of the absolute log differences) and at least 80% of the affected places fit better or equally well, with at least 5 affected places.
Tables: all tables we had stored that have a place column (at least 20 places) and 3 or more years.
Guesses: A (85%) the slip explains the tax credit table: 2011 and 2013 fit after the move, all other years as they are. B (45%) at least one more Connecticut table has it. C (45%) at least one table of another state has it. D (75%) fewer than 1 in 100 tables tested.
Attack: random moves of the same size must not fit; years without the slip must not be flagged.

---

# F682. A year of Medicaid numbers that is a copy
Written 2026-12-31 10:13, after the find (no guesses possible). Table: people served by town and medical benefit plan, Connecticut Department of Social Services (data.ct.gov jv24-edbx). Seen: all 1,177 rows of 2019 equal those of 2018. Six sister tables (by program, race, age, ethnicity, type, gender) change between the two years.
To check in a second count: same finding from the state's file; is it 2018 or 2019 that is real? Rule: compare each plan's sum over towns with the statewide table (vcsk-xwsy). People who move are counted in each town, so the sum should be 1 to 10% above the state's number in every year. The year where this holds for all plans is the real one.

## Results (December 31, 2026)
First count and second count G348 agree. Finding 200. Guess A right (2011 and 2013). Guess B wrong so far. The rest is still being tested.
