# The PFAS limit is 4, and any result under 4 counts as zero. For 476 water systems, EPA's data can't show which side they're on

**Found December 28, 2026.** The federal limit for PFOA and PFOS, two "forever chemicals", is 4.0 parts per trillion in tap water, as a yearly average. The rule has a detail few people know: when the average is worked out, [a result under 4.0 counts as zero](https://www.ecfr.gov/current/title-40/chapter-I/subchapter-D/part-141/subpart-Z/section-141.903).

So a plant with four tests of 4.2, 3.9, 3.9 and 4.3 averages 4.1 in the water and 2.1 on paper. We looked for everyone who could be in that spot, in [EPA's test results](https://www.epa.gov/dwucmr/occurrence-data-unregulated-contaminant-monitoring-rule) from 2023 to 2026. Those results never give a number under 4.

![Real averages of California wells that pass on paper](img/pfas-hidden.png)

## What we found

| Water systems with a full set of tests | 10,128 |
|---|---|
| Nothing found at 4 or more | 8,444 |
| Over the limit on paper | 1,127 |
| **Can't tell: under it with zeros, maybe over it with the real numbers** | **476** |
| Something found, but under the limit either way | 81 |

- **The 476 systems serve about 22 million people.** Usually it's one well or plant of a system, not all its water.
- **It depends how close the hidden numbers are to 4.** If they were all 3, 198 of the 476 would be over. If they were all 2, 88 would. If they were all 1, 32 would.
- **In California, where many wells are tested down to 2, about half were really over.** We took 632 sets of four quarterly tests that pass on paper and could have failed. In 306 of them (48%) the real average was 4 or more. With one visible result out of four it was 10%, with two 51%, with three 90%.
- The places in EPA's file mostly have fewer visible results than California's wells. For those with four tests, California's rates would give about a third.

## Connecticut

Of 63 Connecticut systems with a full set, 28 are over on paper and five can't be told: Stamford, Noroton in Darien, New Canaan, Simsbury and Cromwell.

**Stamford looks fine.** EPA's file has 4.2, "under 4", "under 4" and 4.3 for PFOA at its plant in 2025. But the lab behind [Stamford's 2025 water report](https://www.aquarionwater.com/water-quality/water-quality-reports/ct-water-quality-reports) could see down to 2, and that report gives an average under 2. So the hidden numbers were most likely small. That's the point: the number that settles it exists, but not in EPA's file.

## The real numbers will reach the state

By April 26, 2027, every water system must hand its first round of results to the state, [with the values under 4 as measured](https://www.ecfr.gov/current/title-40/chapter-I/subchapter-D/part-141/subpart-Z/section-141.902). The rule says zero must not be used there. So if your water shows "not detected", you can ask your water company or the state for the lab's own number.

## What this doesn't say

- Nothing here shows a broken rule. The zeros are the rule, and the limit isn't enforced until 2029.
- EPA says these tests don't show who meets the limit. Later tests will.
- EPA chose 4 because it's the lowest level it says labs everywhere can measure reliably. Numbers between 2 and 4 are less exact.
- The California wells aren't a random sample. They're raw wells, tested often because something was found, and some water is treated before it reaches a tap.
- This isn't health advice.

## A forecast that missed

Before we opened California's file, we built a model from EPA's data alone and [fixed it](../plans/pfas-hidden.md). It expected 287 of the 632 sets to be at 4 or more, with a range of 275 to 299. The answer was 306. It did sort the wells well: its error score was 0.136, against 0.251 for one fixed chance for all. But it missed its own range, so we don't use it to guess how many of the 476 are really over.

## How we checked

A second count, made without seeing ours, matched [EPA's own table](https://www.epa.gov/dwucmr/data-summary-fifth-unregulated-contaminant-monitoring-rule) exactly. Ours was slightly off, because we had grouped wells by name and some systems give several wells the same name. With EPA's facility numbers both counts agree, and the numbers above are the corrected ones. The second count of California found 633 sets instead of 632, and the same 306.

The [totals](../results/pfasblind_audit.json) and the [California test](../results/pfasblind_california.json) are here. We found no earlier count of these systems. If you know one, please open an issue.
