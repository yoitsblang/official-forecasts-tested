# The government's rail-crossing danger numbers are off, and two slips explain it

**In plain words.** The Federal Railroad Administration has a public tool, [GXAPS](https://safetydata.fra.dot.gov/gxaps-app/), that says how many crashes a year to expect at each public rail crossing in the United States. States and railroads use it when they pick crossings for gates and lights. We checked it against what happened.

- **It is far too calm about quiet crossings.** Where nothing had happened for five years, it expects a fifth of the crashes that then come. Two thirds of all crashes happen at those crossings.
- **It is too alarmed by a single crash.** Where there had been exactly one, it expects almost twice what then comes.
- **Two slips in the arithmetic reproduce its numbers.** One mixes up chance and danger. The other looks like a mix-up of days and years.
- **A better forecast is possible.** Ours is close to right for every kind of crossing and finds 16% more of next year's crashes when both name the riskiest 1%.

![Left: the tool expects a fifth of the crashes at quiet crossings and nearly double at crossings with one crash, ours is close to right. Right: two lists of 1,000 crossings](img/rail-crossings.png)

## Check it yourself in one minute

Open the tool and pick Delaware, Ohio, Texas and California. On 23 December 2026 the top of the page showed 20,197 crossings and an average of 0.013359 expected crashes a year each. That is **270 a year**. The same page shows the crashes that happened there: 394, 419, 432, 459 and 427, on average **426 a year**. The formula of the 1980s, behind a switch on that page, expects 377.

## Expected against happened, 2020 to 2025

1.00 means right. Each January 1 we used only the crossing records in force that day and the crashes before it, then counted the next year. 10,162 crashes.

| Crashes in the five years before | The tool | Weight repaired | Ours | Share of all crashes |
|---|---|---|---|---|
| None | **0.19** (0.18 to 0.20) | 0.97 | 0.96 (0.93 to 0.98) | 67% |
| One | **1.84** (1.71 to 1.99) | 1.05 | 1.00 (0.95 to 1.05) | 19% |
| Two | 1.56 (1.40 to 1.74) | 0.96 | 1.06 (0.97 to 1.16) | 7% |
| Three or more | 1.08 (0.95 to 1.24) | 0.70 | 1.05 (0.98 to 1.15) | 7% |

"The tool" is our copy of it, run on each year's records. The live tool only shows today.

**Two lists, made each January before the year began:**

| 2020 to 2025 together | Tool expected | Ours expected | Happened |
|---|---|---|---|
| The 1,000 quiet crossings ours called worst | 68 | 645 | **639** |
| The 1,000 one-crash crossings ours called safest | 618 | 103 | **90** |

A case each way. The crossing of 59th Avenue in Glendale, Arizona (025418A) had no crash from 2021 to 2025. The tool's formula gave it one in 56 years, ours one in three and a half; it had a crash in 2026. Sample Road in Pompano Beach, Florida (628168G) was the quiet crossing ours feared most, at one in two and a half years. Nothing happened there through September.

## The two slips

**1. Chance is counted as danger.** A crossing's own record should count for more when crossings really differ, and for less when the differences are luck. The standard rule (Hauer's empirical Bayes, which the [FRA report](https://rosap.ntl.bts.gov/view/dot/53342/dot_53342_DS1.pdf) cites) compares how much the true danger varies with the average. The report puts in how much the crash *counts* vary (its equations 7 and 8), and counts vary by pure luck too. The effect: a crossing's own five years always get at least half of the say, even when they hold one crash or none.

Left free, the term that should be 0 and is 1 with this slip comes out at 0.99 (0.987 to 0.994) from the tool's own numbers.

**2. A factor of 365.** With the first slip alone the numbers still do not fit. They do if the measure of traffic, cars times trains, is divided by 365. We noticed it on Maryland, wrote it down, and then opened Delaware:

| 58 live numbers in Delaware, our copy is off by | Typical | Worst |
|---|---|---|
| Both slips | 1.7% | 4.0% |
| Only the first | 176% | 197% |
| Only the second | 88% | 100% |

It behaves like a mix-up of days and years. **We cannot see the tool's code, so why it is so only the FRA can say.** The tool's own notice says a calculation error was corrected on 30 August 2024.

## What this does not mean

- **The order of the crossings is much less wrong than the numbers.** Repairing the first slip alone hardly changes which crossings come out on top: 1,371 crashes found at the riskiest 1% against 1,309, which could be luck.
- The FRA says itself that the tool [does not rank crossings](https://data.transportation.gov/stories/s/ci7m-hmhv) and should not be used that way. The numbers matter where they are used as numbers: to compare a crossing with a fixed limit, or to put a value on a new gate.
- We do not know of any single decision that went wrong because of it.
- Whether the FRA's other tools share the slips we have not checked.
- The simple repair is not perfect. It is too low at crossings with three crashes or more.

## Ours against the tool

Ours starts from the repaired formula and learns, from earlier years only, where it errs. It also sees older crashes, crashes at nearby crossings, the railroad's record, and changes to the warning device.

| Riskiest crossings, 2020 to 2025 | Tool | Ours | More found |
|---|---|---|---|
| Crashes at the top 1% | 1,309 | 1,522 | 16% (9 to 23) |
| Crashes at the top 5% | 3,067 | 3,662 | 19% (15 to 24) |
| Deaths at the top 10% | 807 | 909 | 13% (7 to 19) |
| Five years ahead from January 2021, top 1% | 1,070 | 1,246 | 16% (7 to 26) |

January to September 2026: 203 against 179 crashes at the top 1%. Deaths equal, 118 each. Computers beating older crossing formulas is not new ([one example](https://www.mdpi.com/2624-8921/7/4/163)).

## How it was tested, and what failed

- The slip was found by reading the report and written down before any result. Six claims were fixed after looking at 2012 to 2018, then tested once on 2020 to 2025.
- **Two of the six failed as written.** We had claimed 20% more crashes at the top 1%, it was 16%. And we had claimed that the repair alone clearly improves the top 5%, which it does not.
- A second analyst (another AI, not told the answer, though it had seen a note that some mistake exists) rebuilt everything from the raw files and got the same: 0.19, 1.83, 1.56 and 1.08. It ruled out two other explanations: repairs made after a crash, and reading luck backwards. It also found that equation 8 is printed with a bracket in the wrong place. We use it with the bracket repaired, which fits the report's own tables; read literally it is worse.
- The formula cannot be used where the traffic count is missing. That leaves out a fifth of the crossings and 7% of the crashes.

## Locked for 2027

[Stored on 23 December 2026](../live/crossings/crossings_2027.json): 1,000 quiet crossings where ours expects 120 crashes in 2027 and our copy of the tool 11, and 1,000 one-crash crossings where ours expects 18 and the tool 103. In 2026 so far ours was too high on the quiet list: 90 expected by the end of September, 67 happened (the tool: 8.5).

## What was there before

We searched for an earlier note on either slip and found none. That does not mean there is none. No outside expert has checked this.

**Every crossing can kill.** A crossing that is not on a list is not safe. Stop, look, and wait for the second train.

Plan, in the order it was written: [plans/crossings.md](../plans/crossings.md). Code: `crossingsget.py`, `crossings.py`, `crossings_chart.py`. Results: `results/crossings_*.json`; the live numbers we read: `results/crossings_gxaps_*.txt`. Data: US Department of Transportation, [crossing inventory with its history](https://data.transportation.gov/d/8uv2-y4is) and [crash reports](https://data.transportation.gov/d/7wn6-i5b9).
