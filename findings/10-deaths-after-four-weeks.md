# Which babies die after their first four weeks?

**In plain words.** About 1 US baby in 540 who is alive at four weeks dies before the first birthday. The usual warning sign is a baby born small (under 2,500 g) or early (before 37 weeks). It finds 40% of these deaths. Using everything on the birth certificate, and flagging exactly as many babies, we find **59%**. Eleven yes or no questions that can be added up by hand find 49%.

| 14.0 million births, 2021 to 2024; 1,544,652 babies flagged by each | Deaths found, of 25,933 | Share | Flagged babies who died |
|---|---|---|---|
| Usual sign: small or early | 10,467 | 40.4% | 1 in 148 |
| Weight and weeks, used smoothly | 10,534 | 40.6% | 1 in 147 |
| All facts, simply added up | 14,717 | 56.8% | 1 in 105 |
| **Ours** | **15,263** | **58.9%** | 1 in 101 |

4,796 more deaths found than the usual sign (4,630 to 4,963), better in each of the four years. Most of the gain comes from using more facts. Letting them combine freely adds only 2 points.

**Sudden, unexpected deaths** (the kind that safe sleep advice is for): the usual sign finds 26% of 11,498, ours 45%.

**Babies of normal weight, born on time.** The usual sign says nothing about them, yet 15,466 of the 25,933 deaths are theirs. The tenth that our model rates highest has 48% of those deaths: 5.9 in 1,000, against 0.14 in 1,000 in the lowest tenth.

## The card

Points were set on births of 2016 to 2020 and then used on births of 2021 to 2024.

| Fact on the birth certificate | Points |
|---|---|
| A birth defect or chromosome disorder is ticked | 9 |
| Under 2,500 g or before 37 weeks | 4 |
| Under 1,500 g or before 32 weeks (on top of the 4) | 5 |
| Mother smoked during pregnancy | 3 |
| Mother under 25 | 1 |
| Third child or later | 1 |
| Pregnant again within 18 months | 1 |
| Not breastfed when leaving hospital | 1 |
| Mother's school: high school or less | 1 |
| Not married | 1 |
| No checkup in the first three months of pregnancy | 1 |

| Points | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 8 | 10 | 12 | 14 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Deaths per 1,000 babies | 0.3 | 0.6 | 0.9 | 1.7 | 2.3 | 3.3 | 4.2 | 6.8 | 10.8 | 20 | 42 |

## Read this before using it

- **These are markers, not causes.** Being unmarried does not harm a baby. The facts stand for money, housing, sleep, smoke and access to care, which the certificate does not record.
- **Nearly every flagged baby lives** (100 of 101), and four deaths in ten are still missed.
- It is meant for planning, such as how many home visits a county should offer. It is not a tool to judge a parent or a baby, and it says nothing about any one child.
- Race and ethnicity were not given to the model. See the next table for how it does in each group.

## Does it work for everybody?

Looked at after the test, births of 2021 to 2024:

| Mother | Deaths per 1,000 | Usual sign finds | Ours finds | Flagged by the usual sign | Flagged by ours | Risk our model states, per 1,000 |
|---|---|---|---|---|---|---|
| Hispanic | 1.4 | 42% | **55%** | 11% | 9% | 1.6 |
| White, not Hispanic | 1.5 | 36% | **56%** | 10% | 9% | 1.5 |
| Black, not Hispanic | 4.0 | 46% | **67%** | 17% | 22% | 3.1 |
| American Indian or Alaska Native | 3.9 | 35% | **62%** | 13% | 25% | 3.1 |
| Asian | 0.9 | 46% | **49%** | 11% | 4% | 0.9 |
| Medicaid | 2.9 | 39% | **63%** | 13% | 19% | 2.6 |
| private insurance | 1.0 | 43% | **50%** | 10% | 5% | 1.1 |

It finds more deaths than the usual sign in every group. But it states too low a risk for babies of Black and of American Indian and Alaska Native mothers (3.1 per 1,000, where about 4 died), so something the certificate does not record probably matters there. It also flags more babies on Medicaid and fewer with private insurance than the usual sign does.

## How we tried to break it

- Rules written first, scored once. Then, afterwards: without every box about the hospital stay, which could be filled in late, it still finds 56.1%; without all social facts 55.2%; on complete records only, 57.2% against 38.9%.
- Deaths in the first four weeks were left out from the start, because an early death changes how the certificate is filled in. See [our mistakes](../MISTAKES.md).
- Births of 2017 were not used for learning: in that file only 12% of the deaths can be matched to an age.

**What was known.** That these facts go with infant death has been known for decades. A [2023 study](https://www.sciencedirect.com/science/article/abs/pii/S0010482523008880) built models for infant death from the same kind of US files (we read only its summary). We have not found this comparison, for deaths after four weeks with the same number flagged, but our search was short. Not peer reviewed.

Code: `code/augur/firstyear.py`. Numbers: `results/firstyear.json`, `results/firstyear_attack.json`, `results/firstyear_fair.json`. Rules: `plans/patterns.md`, H12.
