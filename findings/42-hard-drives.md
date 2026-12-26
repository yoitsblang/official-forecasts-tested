# Will a hard drive die? Watch whether the errors grow

**In plain words.** Every hard drive counts its own errors, and free programs show the counts. We followed about 300,000 drives in the data centers of Backblaze and counted how many failed.

- **Growing matters more than high.** A drive with a few errors that are still increasing died within a year in 24% of cases. A drive with more than a hundred errors that had stopped increasing: 12%.
- **All zeros is good news, not a promise.** 0.8% of these drives failed within a year. But one in five failed drives had shown no error the day before.
- **Warnings are often early.** More than half of the failed drives had shown an error at least 90 days before.
- **One number can be ignored.** Number 199, which counts cable errors, says nearly nothing about the drive.

![Hard drives that failed within a year. All four numbers zero: 0.8%. Errors, but no new ones: 5.9% with up to 8, 7.2% with 9 to 100, 12% with over 100. Errors that grew: 24, 32 and 43%](img/hard-drives.png)

**What to do with it.** Look at numbers 5, 187, 197 and 198 (in some programs 05, BB, C5 and C6), write them down, and look again some weeks later. If one has grown, copy your files that day and replace the drive. And keep a second copy even with all zeros.

## Within a year

Drives on the first day of a quarter, 2024 to the third quarter of 2025, each followed for a full year. A drive can count up to seven times. "Grew" means in the three months before.

| Number on day one | No new errors | Errors grew | Only one look, growth not known |
|---|---|---|---|
| All four zero | 0.8% | | |
| Only number 5: 1 to 8 | 2.5% | 12% | 4.2% |
| Only number 5: 9 to 100 | 3.5% | 13% | 6.4% |
| Only number 5: over 100 | 5.0% | 18% | 11% |
| 187, 197 or 198: 1 to 8 | 5.9% | 24% | 12% |
| 187, 197 or 198: 9 to 100 | 7.2% | 32% | 20% |
| 187, 197 or 198: over 100 | 12% | 43% | 34% |

The order is the same for all four makers: errors that grew went with 19 to 35% a year, errors without growth with 4 to 11%, all zeros with 0.4 to 1.0%.

## The test

The [plan](../plans/hard-drives.md) was written before any file was opened. We practiced on 2022 and 2023, wrote twelve claims, and opened 2024 to September 2026 once: 3,405,536 drive-quarters with 11,724 failures. Each quarter was forecast from the quarters before it. The yearly shares in this table are worked out from single quarters, as in the claims, so they differ from the real years above.

| Claim | Result | |
|---|---|---|
| 1.0 to 2.0% of all drives fail in a year | 1.4% | held |
| All zeros under 1%; any error 12 to 28%; at least 15 times as many | 0.5%; 14%; 28 times | held |
| Errors without growth 4 to 10%; number 187 grown at least 45% | **3.2%**; 50% | **failed** |
| Our forecast: at least 6% less error than the simple table "any error or none", also in 9 of 11 quarters | 13.2% (12.8 to 13.5); 11 of 11 | held |
| The model's own failure rate alone helps by 6% at most, "any error or none" by at least 12% | 3.2%; 17.4% | held |
| The 1% of drives with the highest chance hold 33 to 52% of the failures | 45% | held |
| 15 to 32% of failed drives were clean the day before, 42 to 60% three months before | 21%; 44% | held |
| After a first error 7 to 14% fail within 30 days, 13 to 24% within 90 | **6.1%; 11.0%** | **failed** |
| A first error in 187 is at least 1.6 times as bad as one in 5 | 3.7 times | held |
| Cable errors (199): at most 1.4 times the rate of the others | 1.1 times | held |
| A model's failure rate lasts: rank correlation at least 0.6 in 9 of 11 quarters | 11 of 11 | held |
| What we say and what comes differ by a factor of 1.4 at most in every band | **1.46 in one band** | **failed** |

**Nine of twelve held.** The three failures point the same way: drives with errors died less often than in our practice years, so our numbers were too high for them. The second count below shows how much.

**Second count.** Another AI, which did not see our code, rules or results, worked from the same files. It counted 3,405,498 drive-quarters (ours 3,405,536) and nearly the same shares: 14.1% a year with any error, 3.2% when nothing grew, 29% when something grew. Of the failed drives 21.6% were clean the day before and 43.2% ninety days before; after a first error 5.8% fail within 30 days and 11.1% within 90. Its own forecast is better than ours: 16.1% less error than the simple table (ours 13.2%). What it added:
- **The same error has become less deadly.** With the mix of models held equal, drives with errors failed only 0.66 times as often in 2024 to 2026 as in 2022 and 2023, clean ones 0.83 times. That is why three of our claims failed. A likely reason is that the company now replaces such drives later, but the files cannot prove it.
- **People decide part of it.** Fewer drives "fail" on Sundays. But there is no jump at round numbers of errors, and the counts climb over weeks before the end, which looks like real decay.
- **Some drives stop reporting before they are marked as failed.** Whoever counts only the readings of the last day takes too many failures for sudden ones (32% instead of 21%).
- **Age says little by itself.** Older drives fail more often mostly because they are other models.

## What this does not say

- These drives run day and night in cool rooms and are never dropped. At home the risk can be higher. The order should be much the same, but we have not tested that.
- "Failed" means that the company took the drive out for a fault. It also watches these same numbers, so part of the link may be its own rule. A drive that was taken out might have run on for a while.
- It holds for drives with spinning disks. Solid-state drives count other things.
- Not every maker reports 187. A missing number counts as zero here.
- Known before from [Backblaze's own reports](https://www.backblaze.com/cloud-storage/resources/hard-drive-test-data): that these numbers matter, that most failed drives showed one of them, and the failure rates by model. Our part is the split by growth and size, the real chances for a year, and the test on years that were not used before.

## Details

Source: [Backblaze Drive Stats](https://www.backblaze.com/cloud-storage/resources/hard-drive-test-data), daily readings, hard drives of 1 TB and more. Code: [`drives.py`](../code/augur/drives.py). Tables: [`drives_exam.json`](../results/drives_exam.json), [`drives_year.json`](../results/drives_year.json). The table of real years was made after the test, because yearly numbers worked out from one quarter are wrong for drives with errors. Not connected with Backblaze.
