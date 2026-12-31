# 976 times, a factory reported exactly the same toxic release as the year before and said its production had changed

**In plain words.** Every July, factories must tell EPA how many pounds of each listed chemical they let into the air, water or ground in the past year: the Toxics Release Inventory. Neighbors, reporters and scientists use it. We checked how often the number is exactly the one from the year before.

**From 2020 to 2025 we compared 132,790 pairs of reports, same factory, same chemical, one year apart. In 2,446, 1.8%, the total is the same to the last digit.** We only looked at numbers with at least three digits that matter, such as 1,370 or 48,212, not at round ones.

**Chance can't explain it.** If it were chance, a number one step higher or lower would come up as often. Together those two came up 846 times, so chance gives about 420. It's almost six times that.

**In 976 of the 2,446, the same report says that production went up or down by more than a tenth.** In 437 it's more than a quarter. And a number was repeated about as often when production had changed by more than a tenth (1.6%) as when it had changed less (1.7%). Only where the factory wrote exactly "no change" was it more often, 3.8%.

**59 numbers didn't move in seven years.** The same factory gave the same number for the same chemical from 2019 to 2025.

**What it's good for**
- **For EPA:** it says it [looks for this](https://www.epa.gov/toxics-release-inventory-tri-program/tri-data-quality). These are the ones still in the file. The 976 are the place to begin.
- **For neighbors and reporters:** look up a factory in [TRI](https://www.epa.gov/toxics-release-inventory-tri-program) and compare two years. If the number never moves, ask how it was worked out.
- **For scientists:** leave repeated numbers out when you study whether pollution is falling.

**What this doesn't say**
- A repeated number isn't proof of a wrong one. Some releases, such as vapor from a storage tank, hardly depend on production. About a third of the repeats include such leaks and vapors. Without them, and without waste sites and wholesalers, 623 of the 976 remain. The law lets factories estimate, and doesn't ask them to measure.
- 98 of 100 numbers did change.
- Most of the repeated numbers are small. At 10,000 pounds or more there are 266.
- The production figure is itself only the factory's own estimate.
- We can't see why a number was repeated.
- No factory is named.

**What didn't work.** We had guessed that 5 to 15% would be copies. It's under 2%.

**Our first count was too high.** For small releases a factory may [tick a range](https://19january2021snapshot.epa.gov/toxics-release-inventory-tri-program/section-8-resources-third-party-load-users_.html), such as 11 to 499 pounds, and EPA's file then shows the middle. The same box ticked twice looks like a copy. A second program, written from the rules alone, found that. We took out every report with such a number, and 4,128 became 2,446.

Data: [EPA, TRI basic data files](https://www.epa.gov/toxics-release-inventory-tri-program/tri-basic-data-files-calendar-years-1987-present), 2019 to 2025, read December 31, 2026. We found no earlier count of this. There may be one. Both programs now get the same 2,446 and 976. Code: [tricopy.py](../code/augur/tricopy.py), plan: [tricopy.md](../plans/tricopy.md), numbers: [tricopy_count.json](../results/tricopy_count.json).
