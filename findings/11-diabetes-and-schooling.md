# Diabetes in pregnancy: the harm depends on schooling and on who pays

**In plain words.** Diabetes that starts in pregnancy can make babies grow too big, which makes birth harder. Doctors warn everybody about it. But in US birth records, how often it happens depends strongly on who the mother is. With a master's degree and private insurance, diabetes hardly changes the odds of a big baby. Without a high school diploma and on Medicaid, it nearly doubles them.

Births of 2021 to 2025, 15.1 million, 1.3 million of them with diabetes in pregnancy. A big baby is one heavier than nine in ten babies of the same week and sex whose mothers had no diabetes.

| Mother | Big baby without diabetes | Big baby with diabetes | Times |
|---|---|---|---|
| Private insurance, master or doctorate | 11.7% | 12.2% | **1.05** |
| Private insurance, bachelor | 12.8% | 14.0% | 1.10 |
| Private insurance, some college | 13.4% | 17.4% | 1.30 |
| Private insurance, high school | 12.2% | 17.3% | 1.42 |
| Private insurance, no diploma | 10.7% | 16.4% | 1.54 |
| Medicaid, master or doctorate | 10.9% | 14.2% | 1.31 |
| Medicaid, bachelor | 11.4% | 15.4% | 1.35 |
| Medicaid, some college | 11.4% | 18.9% | 1.67 |
| Medicaid, high school | 10.4% | 18.3% | 1.76 |
| Medicaid, no diploma | 10.1% | 18.1% | **1.79** |

In each row, mothers with diabetes are compared only with mothers without it who have the same body mass, background, birthplace, age and birth number.

## The test

The pattern came out of a search through all pairs of facts on 2016 to 2020. We wrote three rules, then opened 2021 to 2025 once for this question. All three held.

| | Seen, 2016 to 2020 | Test, 2021 to 2025 |
|---|---|---|
| Medicaid against private insurance, mothers alike in everything else: ratio of the two "times" | 1.16 (1.14 to 1.17) | **1.14** (1.13 to 1.16), above 1 in all five years |
| High school or less against a college degree, alike in everything else and the same payer | not measured this way | **1.19** (1.17 to 1.21), above 1 in all five years |
| From high school upward the harm shrinks at every step, for both payers | | yes |

**The trap in it.** Without comparing alike mothers, the Medicaid gap looks like 1.66 times. Most of that is a different mix of mothers. Only the smaller number is the finding.

## What it could mean, and what we cannot say

- Better control of blood sugar where there is more money, time or care. If so, much of the harm is avoidable, because some groups already avoid it.
- Or: milder diabetes, found by more testing. Or diabetes that began before the pregnancy and was never noticed. The certificate has no blood sugar on it, so these cannot be told apart here.
- Part of the gap comes from the other side: without diabetes, mothers with less schooling have *fewer* big babies.
- Schooling and insurance are markers. They do not make babies grow.

**A study that found no such gap, and why it matters.** [Sridhar and others 2013](https://pmc.ncbi.nlm.nih.gov/articles/PMC5079180/) looked at 7,468 women with diabetes in pregnancy at Kaiser Permanente in Northern California. Schooling made no difference there: odds of a big baby 1.02 for college graduates against high school or less (0.86 to 1.20). All were cared for by one large health system, where 94% of pregnant women were tested for diabetes. In the whole country the gap is plain. That would fit the idea that equal care removes it, but it does not prove it: their group is far smaller, their definition of a big baby also takes race into account, and they adjusted for blood sugar at the test and for treatment, which we cannot.

**This is not new (corrected 2026-12-22).** When this page went up it said we had found no earlier report. A longer search the same day found two. A [Swedish study](https://academic.oup.com/jcem/advance-article/doi/10.1210/clinem/dgag366/8786415) of 938,798 pregnancies, 2015 to 2023, published in September 2026, tested the same question and reports that diabetes raises the risk of a big baby more than two times among mothers with little schooling and about 1.7 times after higher education (we read most of the paper; its detailed table was not open to us). A [2006 study in California](https://doi.org/10.1038/sj.jp.7211512) reports more big babies with less schooling among women with diabetes in pregnancy (known to us only from its abstract). So read this page as the same pattern in 15 million US births, with the split by insurance beside it, and not as a discovery. Not peer reviewed. Population statistics, not advice about a pregnancy.

Code: `code/augur/diabetescare.py`. Numbers: `results/diabetescare_2016_2020.json`, `results/diabetescare_2021_2025.json`. Rules: `plans/patterns.md`, H13.
