# Your health insurer says no. An outside doctor looks again. Who wins?

**In plain words.** After an insurer's final refusal, patients in the US can usually ask for an [independent outside review](https://www.healthcare.gov/appeal-insurance-company-decision/external-review/). It costs nothing or at most $25, and the insurer must accept the result. California publishes [every such decision](https://data.chhs.ca.gov/dataset/independent-medical-review-imr-determinations-trend) of the plans its health department oversees, with a short text on what was refused. We read what was asked for in 42,700 of them.

- **Patients win two out of three.** 67.7% of 8,229 decisions from 2023 to early 2026. In 2002 it was 35%.
- **What was refused decides most of it.** Gel shots for the knee: 97%. Weight and diabetes shots such as Wegovy and Zepbound: 86%. Residential treatment: 82%. A skilled nursing stay: 20%. A power wheelchair: 18%. A lipoprotein blood test: 11%.
- **Insurers keep refusing what they keep losing.** Four kinds of treatment had been won by patients at least 85% of the time in 2019 to 2022. In the next three years they came up 1,776 times more, and patients won 89%.
- **One case in five is now about a weight or diabetes shot.** 1,689 of 8,229.
- **When Wegovy or Zepbound lost, it was often because it had worked.** In 40 lost cases read one by one, 16 patients were now below the weight limit. Eight had no current diet and exercise program on record.
- **Women and men win equally often** for the same treatment.

![Share of outside reviews won by the patient, by treatment: gel shots for the knee 97%, Dupixent 90, migraine medicine 88, weight and diabetes shots 86, residential treatment 82, down to skilled nursing 20, power wheelchair 18 and lipoprotein test 11, with the shares of 2018 to 2022 as black lines](img/denied-care.png)

**What to do with it.** Do not take the first no as the last word. [Appeal to the insurer](https://www.healthcare.gov/appeal-insurance-company-decision/internal-appeals/) within 180 days, with a letter from your doctor that answers the insurer's written reason. If it still says no, ask for the outside review within 4 months. If waiting could seriously harm you, an urgent review takes at most 72 hours.

## The test

The [plan](../plans/denied-care.md) was written before we looked at who wins. We practiced on decisions up to 2022, wrote nine claims, and then scored 2023 to 2026. The forecast uses only what a patient knows beforehand. Words that give away the verdict were cut from the text.

**Correction, December 26, 2026: this was not a fresh exam.** The first version of this page said that the decisions of 2023 to 2026 were opened once. That was wrong. We had opened the same decisions a day earlier for [finding 35](35-worth-fighting.md), which already gave the overall share, 97% for the gel shots, 87% for weight loss drugs, 69% for glucose monitors and 23% for nursing home stays. We did not notice before the claims were written. So claims 4 to 8 below repeat or overlap with numbers we already had, and should not count as predictions. Claims 1 to 3 are about a new forecast. It was built and fixed on decisions up to 2022 only, but its test cases were not untouched either. A clean test needs decisions made after June 2026.

On the same decisions the new forecast has 2.8% less error than the one of finding 35 (2.0 to 3.6; less in each of the four years).

| Claim | Result | |
|---|---|---|
| Our forecast has at least 8% less error than a table of treatment and reason, in each year | 9.8% less (8.5 to 11.0), all four years | held |
| The words of the request add at least 0.5% | 2.3% | held |
| Where we say 80% or more, at least 80% win; under 25%, less than 35% win | 89% and 19% | held |
| Patients win 50 to 68% in 2023, 2024 and 2025 | 64%, 65%, **72%** | **failed** |
| Still won 80% or more: knee gel shots, hepatitis C medicine, face surgery in gender care, glucose monitors | 97%; 2 of 2; 2 of 4; **66%** | **failed** |
| Still won 35% or less: power wheelchair, skilled nursing, physical therapy, opioids, lipoprotein test | 18, 20, 34, 20, 11% | held |
| Weight and diabetes shots win less than before (92%), but 60% or more | 86% | held |
| Kinds of treatment that won 85% or more win 75% or more again | 89% | held |
| Same treatment: women and men within 3 points | 0.5 points | held |

**Second count.** Another AI, which did not see our code or results, counted the raw file with its own rules. It found the same 8,229 decisions and 67.7%, and shares within 3 points for most treatments. The small groups move with the rules: skilled nursing 14% instead of 20%, opioids 31% instead of 20%. In 22 decisions the outcome in the table contradicts the text; that changes nothing here.

## What this does not say

- Not that two of three refusals are wrong. Few people appeal, and those who go all the way have better cases. Plans also give in before the review; those cases are not in the file.
- It is one state. Other states use other reviewers.
- The review asks whether care is medically needed. If a plan leaves out a treatment altogether, for example weight-loss medicine, that is a different question.
- The file does not name the insurers.
- That such reviews often go against the insurer is known, for example from a [2012 report](https://www.chcf.org/wp-content/uploads/2017/12/PDF-IndependentMedicalReviewHistory.pdf) on the first ten years. New here, as far as we found, are the shares by what was asked for, their repeat in later years, and a tested chance for each case.

This is not medical or legal advice.

## Details

Source: file of June 2026. Code: [`denied.py`](../code/augur/denied.py), tables: [`denied_exam.json`](../results/denied_exam.json), [`denied_versus.json`](../results/denied_versus.json).
