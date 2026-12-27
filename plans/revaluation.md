# Who pays more after the next revaluation? Told a year ahead, from home sales (F368)
Written December 27, 2026, before any old value, new value and earlier sale were put side by side for this question. Seen before: F326 (same files, other question: is the new value above a sale price AFTER the revaluation?), so the general rise by town is known, not who rises more than the neighbors.

## Why
Connecticut towns set every home's tax value anew once in five years. The town's total bill hardly changes that day; it is split differently. A home whose value rises more than the town's middle pays more, one that rises less pays less. Owners learn this from a letter in December or January. The state's schedule names Stamford (and others) for October 1, 2027. Question: do the sales of the year BEFORE the revaluation already tell which homes, streets and types will carry more?

## Data
The state's yearly property files 2022 to 2026 (`augur/cthouse.py`; no owner, address, map place or parcel number is loaded). A home is followed from the file before to the file after through town, type, size, year built, land and rooms, only when that combination is unique in both files.

## Outcome
r = log(new value / old value) minus the town's middle. Main number: r in percent. Yes/no: the home's share of the bill rises by 5% or more against the town's middle home.

## What may be used
Only sales dated in the twelve months before October 1 of the year of the revaluation, each against the OLD value of the home sold, plus what is written in the OLD file (type, size, age, land, neighborhood code, old value). Prices are brought to October 1 with the common monthly rise. Sales marked as not qualified are left out; prices under 40,000 dollars too. No new value of the town itself, no sale after October 1.

## Forecasts
0. Everybody rises alike (what an owner hears today). This is the rule to beat.
1. **Pattern:** type, size, age, old value against the town's middle, as they moved in OTHER towns. No sales needed.
2. **Local sales:** in each town: middle by type, then neighborhood, held back when there are few sales, and straight lines for old value, size and age.
3. **Both** together, weights learned in the practice towns with whole towns left out.

## Score
Share of the squared differences explained, 1 - sum (r - forecast)^2 / sum r^2, every town counted alike, whole towns drawn again for the range. Then in plain words: of the fifth of homes we name as most likely to pay more, how many did, and of the lowest fifth.

## Split
Practice: towns revalued in 2022 and 2023. Exam: towns revalued in 2024 and 2025, opened once, claims committed first. Then Stamford 2027 is sealed by type and neighborhood and scored when the 2028 file is out.

## What could fool us
- The town's own assessor uses the same sales: that is the reason it can work, not a leak, but homes that were sold themselves may be handled differently ("sales chasing"). Counted again without the homes that were sold.
- Homes that were rebuilt or changed: the matching key (size, rooms, land) leaves most of them out; differences beyond 100% are cut.
- Neighborhood codes may be redrawn with the revaluation: only the OLD code is used.
- Shops, offices and apartment blocks also take a share of the bill; this study speaks about homes against homes only.
- A mill rate change moves all bills alike and is not forecast.

## Practice (towns revalued in 2022 and 2023, seen December 27, 2026, about 2:20 PM)
47 towns with at least 300 homes followed, 240,606 homes, 11,219 sales of the year before. The typical home moved 4.4% against its town's middle; 22.6% of homes rose 5% or more against it.
- Share explained, whole towns left out: pattern 8.5% (4.7 to 11.9), local sales alone 8.2%, both 12.7% (8.8 to 16.4), better than "all alike" in 41 of 47 towns; towns with 100 sales or more 15.5%. Local sales add 4.7% to the pattern (2.1 to 6.9). 2022: 15.5%, 2023: 11.5%.
- Top fifth of the forecast: 41.7% rose 5% or more, middle fifth 18.4%, lowest fifth 13.2%. Fell 5% or more: 11.7, 16.2 and 36.9%.
- The cheapest third of homes gained 1.4% against the middle, the dearest lost 1.5%; cheap ones rose more in 81% of the towns.
- Stamford 2022, forecast without Stamford's own result: 26.3% explained; right side for 80% of its 50 groups of type and neighborhood with 60 homes or more.
- Tried and dropped: trees (11.7%), and "valued high against similar homes" as a further clue (no gain). Kept: straight lines, `both`.

## Claims for the exam (towns revalued in 2024 and 2025; weights only from the practice towns), written before those towns were built or opened for this question
1. `both` explains at least 7% of the differences, with a 95% range above 0.
2. It beats "all alike" in at least 70% of the towns.
3. Local sales add to the pattern: at least 2%, range above 0.
4. Top fifth: at least 34% rise 5% or more against the town's middle; lowest fifth at most 19%.
5. Top fifth at least twice the lowest fifth.
6. Without the homes that were sold themselves: at least 6%.
7. Towns with 100 sales or more: at least 9%.
8. The cheapest third rises more than the dearest third in at least 60% of the towns.

## Exam (opened once, December 27, 2026)
46 towns, 252,616 homes, 7,032 sales. **8 of 8 claims hold.** Explained 13.4% (9.0 to 17.5), better in 38 of 46 towns; local sales add 3.9% (0.8 to 7.1); top fifth 39.7%, lowest fifth 11.0% rose 5% or more; without sold homes 13.3%; towns with 100 sales or more 17.2%; cheapest third rose more in 80% of the towns.
Blind count G191 (a fresh Claude, rules only): HOLDS, 13.3% (8.3 to 17.7), 39 of 46, 39.6 and 11.1%. Weak: condos (18% followed), towns with few sales, Greenwich.
Sealed: `ledger/reval27/seal_2026.json`, `seal_2027.json`. Score with `python -m augur.reval27 later 2026` when the state's 2027 file is in `cthouse.HOMES`, `later 2027` when 2028 is. Tested on made-up values on December 27.
