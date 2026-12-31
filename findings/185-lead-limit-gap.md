# Lead in tap water: results just over the limit are missing

**In plain words.** Towns test the tap water of some homes for lead. If more than one home in ten has over 15 parts per billion, the town has to act: treat the water, tell people and, in time, replace lead pipes. Exactly 15 still passes. We counted all results that larger water systems have reported since 1992. Normally there are a few less at each higher number. **But right above the limit they drop off a cliff: 1,092 results lie between 14 and 15, and only 452 between 15 and 16.**

![Lead results around the limit](img/lead-limit.png)

From 15 to 18, about three in ten of the results we would expect aren't there. That's roughly 430 to 550 since 1992.

**It isn't just people rounding to 15.** Leave out the results at 15 and compare 13 and 14 with 16 and 17. There are 32 results above for every 100 below. Around no other number from 7 to 24 is the drop as steep, except 16, which sits on the same cliff.

| Which results | Over the line (15 to 17) for every 100 under it (12 to 14) | Range |
|---|---|---|
| All, 1992 to 2026 | 32 | 30 to 35 |
| Only the first two years, 1992 and 1993 | 34 | 29 to 41 |
| 1997 to 2001 | 26 | 21 to 32 |
| 2012 to 2016 | 32 | 25 to 40 |
| 2022 to 2026 | 44 | 31 to 60 |
| One result for each water system | 30 | 22 to 41 |
| Only results given with decimals | 36 | 31 to 40 |

**The very first tests already had it.** So treatment after a bad result can't be the main reason. In the newest years the cliff looks smaller, but there are too few results to be sure.

**This doesn't show cheating.** The rules leave room. A town chooses which homes are in its test, within limits, and may take extra samples, which all have to be counted. Getting ready before the first test is allowed too. Results over the limit may also never have reached the EPA: government auditors found in 2006 that [data were missing for nearly a third](https://www.govinfo.gov/content/pkg/GAOREPORTS-GAO-06-148/html/GAOREPORTS-GAO-06-148.htm) of the larger systems at the time. The records don't say which it was, and we name no town.

**Others looked at this before us.** Four economists [tested the results of 2011 to 2020](https://pmc.ncbi.nlm.nih.gov/articles/PMC12530110/) for too many reports at exactly 5 and exactly 15 (AER: Insights, 2025). They found a lot at 5 before the Flint crisis became known, only a little at 15, and nothing clear afterwards. We ask another question: how many are missing *above* 15? For that we still see the cliff after Flint. We didn't find this gap, or the look back to 1992, published anywhere.

**What it's good for**
- If your town reports 13, 14 or 15, that's not a clear pass. Ask how many homes were tested and which ones.
- An inspector with little time could look first at systems that keep landing just under the line.
- **A test is coming.** From November 1, 2027 the limit is 10. If the line itself makes the cliff, one should appear there. Today there's none at 10. We wrote down our forecast on December 31, 2026: 40% that it shows up in 2028 and 2029, 60% that it doesn't, because the way of testing changes too.

**What this doesn't say**
- That results were pushed from above to below. We see that some are missing above. Whether there are too many below depends on the curve you draw.
- Anything about small systems. Until lately states only had to pass on their results when they were over the limit, so they can't be compared.
- Our first count, planned in advance for systems of all sizes, was weaker than we had guessed: of four guesses that could be tested, two held and two missed narrowly. The split by size came after that. It gave the same answer in both halves of the data.

Data: [EPA drinking water files](https://echo.epa.gov/tools/data-downloads/sdwa-download-summary), lead and copper samples, third quarter 2026, community systems with more than 3,300 people, one result per system and test period: 120,790 results of 10,028 systems. The rules: [40 CFR 141.80](https://www.law.cornell.edu/cfr/text/40/141.80) and [141.86](https://www.law.cornell.edu/cfr/text/40/141.86); the 2019 text of 142.15 for what states had to report. A second program, written separately, found the same cliff. Code: [leadline_final.py](../code/augur/leadline_final.py) and [leadline.py](../code/augur/leadline.py), plan, first test and forecast: [leadline.md](../plans/leadline.md), numbers: [leadline_final.json](../results/leadline_final.json), [leadline_counts.csv](../results/leadline_counts.csv).
