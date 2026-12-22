# Early births and due dates, from what is known by month three

Data: CDC birth certificates, one baby, complete records. Learned on 2016 to 2021, scored on 2022 to 2025. **This is the third look. The first two were thrown out** because the certificate gave the ending away in two different places (see [MISTAKES](../MISTAKES.md), numbers 1 and 2). The scored years had been seen in those looks, so treat the numbers as careful, not as untouched.

**Early birth.** The usual warning sign is an earlier early birth. It marks 4.07% of mothers. We mark the same number of mothers (475,055) with a model that also knows age, height, weight before pregnancy, earlier births and how long ago, long-standing illness, smoking and fertility treatment:

| Early births found | Before 37 weeks | Before 32 weeks |
|---|---|---|
| Usual sign | 126,095 | 17,325 |
| Risk facts simply added up | 134,406 (+7%) | 21,643 (+25%) |
| **Ours** | **137,695 (+9%)** | **22,565 (+30%)** |
| Right when it warns: usual, ours | 26.5%, 29.0% | 3.6%, 4.8% |

Better in each of the four years, for both. Most of the gain comes from using more facts at all; adding them up in a simple way gets the larger part of it.

For **first babies** the usual sign says nothing, because there was no earlier birth. The tenth of first-time mothers with the highest odds had a birth before 37 weeks 17.7% of the time, against 8.8% on average, and before 32 weeks 3.5% against 1.4%.

**Say with it:** six in seven births before 37 weeks and five in six before 32 weeks are still missed at this number of warnings. Early birth is mostly not visible in month three from facts like these. Others have built such models from the same files, with weak results too.

**Due dates.** A due date is set at 40 weeks. Half of these babies had come by about 39 and a half. Taking 39.5 weeks for everybody has an average miss of 1.13 weeks against 1.40. Knowing the mother's facts brings it only to 1.11. The due date is a fixed mark, not meant as a forecast, and planned births at 39 weeks pull the average down, so this says little against it.

Population statistics, not medical advice. Code: `code/augur/births_pred.py`.
