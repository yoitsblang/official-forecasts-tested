# Is the town's value of your house too high? Connecticut, homes after a revaluation (F326)
Written December 25, 2026, about 3:00 PM (the commit has the time), before any sale price was compared with a value in the property files. Seen before: the middle ratio of assessment to price by town and year for ten towns in the sales list up to grand list 2018 (it falls or rises between revaluations and returns to about 0.70), how the files are coded, and two sample rows per file.

## Why
A Connecticut town sets new values every five years. 32 towns do it as of October 1, 2026 (Hartford, New Haven, West Hartford, Manchester, East Hartford, Groton and others): notices go out around now, and an appeal must be in by February 20, 2027. The owner pays that value for five years. Nobody tells them whether their number is likely to be too high. Known already: a regional council found for 2011 to 2014 that the cheapest quarter of homes was valued 32% too high. Sorting homes by their sale price makes such a gap look larger than it is (a home that happened to sell low lands in the cheap group and looks overvalued), so it is measured another way here.

## Data
- Property files of the state, 2022 to 2026, one row per property: value, value a year earlier, size, age, type, condition, neighborhood code, last sale. Owner, address, map place and parcel numbers are not loaded.
- The state's schedule of revaluation years by town. A town whose next year is 2027 had its last one in 2022 (2023 to 2025 stand in the schedule).

## Who counts
Homes (single family, condominium, two to four families) in a town with a revaluation as of October 1 of year Y, sold from October 1 of Y on, in the file of year Y+1, marked as a qualified sale, price 40,000 dollars or more.

## Outcome
Price brought back to October 1 with the common monthly rise of prices in all these towns together. **Too high** = the town's value is at least 10% above that price. Second outcome: at least 10% above the price after dividing by the town's own middle ratio (too high compared with neighbors, which is what moves the tax bill).

## What the owner knows beforehand (the forecast may use only this)
1. **The jump:** how much the value rose, against the middle rise in town.
2. **The figure against similar homes:** value compared with what the town's other homes of the same type, size, age and neighborhood are valued at.
3. **The level:** value against the town's middle value.
4. Type, age, size, condition, and the price paid if bought in the ten years before.
Because groups are made from the town's value and not from the sale price, the trap named above does not arise.

## Also asked
- Are homes that were sold in the two years before the revaluation valued closer to the truth than the rest ("sales chasing")?
- Which signal is worth more: the jump (what people complain about) or the comparison with similar homes?

## Split
Practice: towns revalued in 2022 and 2023. Exam: towns revalued in 2024 and 2025, opened once, with claims committed first. Model fitted on practice towns only; tested there by leaving whole towns out.

## What could fool us
- Assessors may mark a sale far from their value as "not qualified". Counted again with all sales above 40,000 dollars.
- A sold home may have been renovated before the sale; then the town's value looks too low, not too high.
- Sales after October 1 but before the values were fixed (January 31) may have been used by the assessor. Counted again with sales from February on.
- Homes that sell are not all homes.

## Changed before any price was compared (December 25, 2026, 3:04 PM)
- Sales from April to September of Y+1 are taken from the file of Y+2 (the value stays the same until the next revaluation); otherwise there are only about 2,800 sales a year.
- The column "value a year earlier" is mostly a copy of the new value. The old value is taken from the file of year Y by finding the same property through town, type, size, year built, land and rooms, only when that combination is unique in both files.
- A town counts only if its middle value really moved by more than 8% between the files of Y and Y+1 (the schedule and the files disagree for some towns).
- Two forecasts are compared: one with only what an owner can type in (town, type, value, size, year built, old value) and one with everything in the file.

## Practice (towns revalued in 2022 and 2023, looked at 3:07 to 3:14 PM, December 25, 2026)
50 towns, 8,582 qualified sales within a year after the revaluation. The town's value was at least 10% too high for 12.6% (against the price brought back to October 1) and for 23.6% compared with neighbors.
- The jump, what people complain about, says little: top fifth 17.0% too high, the rest 12.4%.
- What the owner paid, brought to October 1 with the state's house price index, says more: value below 95% of that (bought within 15 years) 3.6%, above 110% 16.6%.
- Homes held more than 12 years 16.9%, 3 to 12 years 11.8%. Built more than 90 years ago 16.9%, newer 11.4%.
- **Which homes are too high compared with neighbors depends on the sorting.** Sorted by sale price the cheapest fifth 36.9%, the dearest 20.1%. Sorted by the town's value 16.9 and 34.5%. Sorted by the middle of both 28.1 and 26.3%.
- Forecast with 12 yes/no clues an owner knows (logistic, whole towns left out): 3.0% better than the average, highest tenth 24%, lowest 5%. Trees with everything in the file: 4.4%.

The two years are alike (`practice.json`; there the model has seen the towns).

## Claims for the exam (towns revalued in 2024 and 2025), written before their prices are compared
The owner's forecast is frozen as fitted on the practice towns. Measured against the exam towns' own average, which makes it harder.
1. At least 10% too high: 9 to 17% of the homes.
2. The owner's forecast has a smaller squared error than the average share: at least 1.5%, with a 95% range above 0.
3. Highest tenth of the forecast at least 19% too high, lowest tenth at most 8%.
4. Bought within 15 years: value below 95% of the price paid brought forward: at most 6% too high; above 110%: at least 13%.
5. Held more than 12 years: at least 2 points more often too high than 3 to 12 years.
6. The jump is a weak clue: the top fifth is at most 1.7 times as often too high as the rest.
7. Compared with neighbors, sorted by the town's value: the dearest fifth at least 1.4 times as often too high as the cheapest.
8. Sorted by the sale price it turns round: the cheapest fifth at least 1.3 times as often as the dearest.
9. Sorted by the middle of both: the ratio of cheapest to dearest lies between 0.75 and 1.35.
10. Built more than 90 years ago: at least 1.2 times as often as newer homes.

## Exam, opened once (3:15 PM, December 25, 2026): ten of ten claims held, with a catch
42 other towns, 5,075 qualified sales. Ranges by drawing whole towns. `exam.json`.

| Claim | Result | |
|---|---|---|
| 1. Too high: 9 to 17% | 12.8% (10.7 to 14.7) | held |
| 2. Owner's forecast at least 1.5% better, range above 0 | 1.6% (0.2 to 3.2) | held, just |
| 3. Highest tenth at least 19%, lowest at most 8% | 20.9 and 4.7% | held |
| 4. Value below 95% of the price paid brought forward: at most 6%; above 110%: at least 13% | 4.1% (n 823) and 20.2% (n 410) | held |
| 5. Held over 12 years: at least 2 points more | 16.4 against 11.0% | held |
| 6. Jump: top fifth at most 1.7 times the rest | 17.6 against 12.7%, 1.39 times | held |
| 7. Sorted by the town's value: dearest at least 1.4 times the cheapest | 29.1 against 16.9%, 1.72 | held |
| 8. Sorted by price: cheapest at least 1.3 times the dearest | 35.6 against 15.8%, 2.25 | held |
| 9. Sorted by the middle of both: ratio 0.75 to 1.35 | 26.9 against 21.6%, 1.25 (0.89 to 1.60) | held |
| 10. Built over 90 years ago: at least 1.2 times | 16.6 against 12.0%, 1.38 | held |

**The catch: 2024 and 2025 differ.** In the 16 towns of 2024 the forecast is 3.0% better, highest tenth 27%. In the 26 towns of 2025 it is 0.7% worse than their average and the highest tenth only 15%; there the cheapest homes are too high 1.9 times as often as the dearest even by the middle sorting, and sorting by the town's value shows no difference (1.01). So neither "cheap homes are overvalued" nor "it is only the sorting" holds everywhere. With all sales instead of only qualified ones the forecast gains nothing (-0.2%).

**What held in all four years is the price paid.** Too high when the value is below 95% / above 110% of the price paid brought forward: 2022 3.7 / 15.1%, 2023 3.5 / 19.1, 2024 6.5 / 23.6, 2025 1.5 / 15.8. With all sales: 6.0 / 23.6 in the exam towns. The page will rest on this clue, not on the full forecast.


## Second count, blind, and a mistake of ours (3:34 to 3:45 PM, December 25, 2026)
A separate agent rebuilt everything from the raw files without our code or results: 101 towns, 15,161 qualified sales, 10.9% at least 10% too high (9.8 to 12.2). By the price paid: below 95% 3.4%, above 110% 13.6%, and 18.4% when the owner's purchase was itself a qualified sale. Our first run said 12.8, 4 and 18%. Two reasons for the gap:
1. **Our mistake: wrong towns.** The town number in the state's files is wrong for ten towns: West Hartford and New Hartford carry Hartford's, Manchester and Colchester Chester's, New Milford Milford's, New Fairfield Fairfield's, North Branford Branford's, Old Lyme and East Lyme (2026) Lyme's. About 83,000 homes a year stood under a neighbor. Now the name decides (`named`), and in the file of 2023, where the name is often missing, the alphabetical order of the blocks. Counts per town now agree across the years to within a few homes. Files and results of the first run: `*_first_run_town_bug.json`.
2. **The straight line for prices.** The claims bring a price back to October 1 with one steady monthly rise. In truth prices stand still until February and are 7 to 11% higher by summer. The line makes winter sales look too highly valued. `bymonth` follows the months; page and public finding use it.

**The claims, run again with the right towns (45 towns, 5,057 sales, straight line as written): all ten still hold.** Too high 13.1%; owner's forecast 1.8% better (0.5 to 3.4); highest and lowest tenth 21.7 and 5.2%; price paid 4.2 and 20.7%; held over 12 years 16.7 against 11.2%; jump 18.1 against 12.9%; by the town's value 1.62; by price 2.31; by the middle 1.31 (0.95 to 1.68, limit 1.35); old homes 17.0 against 12.3%. The catch stays: in the towns of 2025 the forecast gains nothing (-0.05%), and there the cheapest are too high 2.3 times as often even by the middle sorting.

**Best numbers (all four years, month by month, 98 towns, 13,759 sales):** all homes 10.8% (9.6 to 12.0; second count 10.9). Bought in a normal sale within 15 years: value below 95% of the price paid brought forward 2.9% (2.0 to 4.1; second count 3.3), above 110% 17.8% (14.6 to 21.9; second count 18.4). Held over 12 years 14.4 against 9.6% (second count 12.8 and 8.0), older than 90 years 15.0 against 9.8% (15.4 and 9.9).

Also from the second count:
- Purchases from family, banks or estates say little: with them in, "above 110%" is no worse than having no price at all (13.6 against 13.8%).
- The price paid adds real but modest information: predicting today's price from both, the town's value gets a weight of 0.65 and a normal purchase 0.28.
- Town values follow the sales that assessors already knew: 12.1% too high for homes sold in the three months before the valuation day, 19.9% in the three months after.
- Old homes are also more often valued too low. They are harder to value, not simply overvalued.
