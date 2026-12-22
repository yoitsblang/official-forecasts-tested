# Mistakes we made, and what they looked like

Kept because they are the most reusable part. Each one first looked like a discovery.

1. **A blank answer that gave the ending away (births, 2026-12-22).** Using CDC birth certificates, our model seemed to find 3.4 times as many births before 32 weeks as the usual flag. The certificate asks about smoking in the last three months of pregnancy. If the baby comes before those months, the answer is blank: 48% of births with that blank were before 32 weeks. **Anyone predicting early birth from the public natality files should leave out third-trimester smoking (`CIG_3`, `CIG3_R`), and every blank code, or their model will be reading the answer.** Smoking later on, food aid (WIC), first prenatal visit and diabetes in pregnancy can carry the length of the pregnancy too. The spectacular part fell away with it.
2. **A gap that contained the pregnancy (births, the same day).** After the blank was fixed, a second leak was left. The certificate gives the months since the mother's last birth (`ILLB_R`), counted to *this* birth. A baby ten weeks early makes that gap ten weeks shorter, so short gaps fill up with early births: gaps under a year looked 20.6% early. Counted to the start of this pregnancy, the shortest gaps (under six months) are 12.4%. Specialists know this and use the gap to conception; a model fed with the raw column does not. We found it when reading the inputs once more before release, and threw our second result away too. The third look finds 9% more births before 37 weeks and 30% more before 32 weeks than the usual sign, where the first had claimed 33% and 244% (see `findings/09`).
3. **A cold front at midnight (temperatures).** Our model of daily lows learned that a front can put the day's low at midnight, outside the hours the official forecast covers. The most spectacular "wins" were that. Re-judged on the right hours the gain stayed, the best cases did not.
4. **Rivers that were the sea.** Twelve of 140 river gauges measured tides, and twelve more had a fixed gap between two zero points. The score fell from 15.6 to 12%.
5. **A forecast archive that knew the future.** A back-test of a published forecasting model used archives that had been filled in later. Withdrawn.
6. **Copying slips that looked like fate (family trees).** Children seemed to die on the same calendar day as a parent 22% too often. Being born on a parent's birthday was just as inflated. It was data entry.
7. **A yardstick that leaned.** Three claims were withdrawn in one day because the comparison group was slightly different from the group under test. Since then: a placebo first, then the rate of simple exits, then the simplest rival, and only then a claim.
8. **A placeholder read as a forecast.** The fifth day of one grid operator's demand forecast is a filler. We looked good against it. Taken out.
9. **An easy win that was a lean.** Much of what looks like skill against official numbers is a constant offset. We now always print the score against the official number with its last 28 days' lean removed.

The pattern: the larger and quicker the win, the more likely it is one of these.

## "We found no earlier report", after too short a search (2026-12-22)
The page on diabetes in pregnancy and schooling went up with that sentence. A longer search the same day found a Swedish study of 938,798 pregnancies with the same pattern, three months older than ours. New rule: nothing is added here as a finding until a proper search, with several phrasings and the nearest papers opened, comes back empty.
