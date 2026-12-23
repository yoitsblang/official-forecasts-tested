# The government replaced its rail-crossing danger formula. The old one was right, the new one is far off

**In plain words.** The Federal Railroad Administration has a public tool, [GXAPS](https://safetydata.fra.dot.gov/gxaps-app/), that says how many crashes a year to expect at each public rail crossing in the United States. In 2020 it replaced the formula behind it, which dated from the 1980s. We compared both with what happened in the year that followed each forecast, 2020 to 2025.

- **The old formula is almost exactly right.** At crossings without a crash in five years it expected 6,935 crashes. There were 6,837. It is too low only at the few crossings with two crashes or more.
- **The new one, as the public tool runs it, is not.** For the same crossings and years it expected 1,312.
- **Where there had been exactly one crash,** the old formula expected 1,960, the new one 3,651. There were 1,979.
- **Two slips in the arithmetic of the new formula explain it.** Repaired, it is slightly better than the old one.
- **There is a repair that works today:** the tool still has the old formula, behind a switch named "Historical formula".

![Crashes expected and real in the next year. Crossings without a crash in five years: formula of the 1980s 6,935, replacement 1,312, happened 6,837. Crossings with exactly one: 1,960, 3,651 and 1,979](img/rail-old-new.png)

## Check it yourself in one minute

Open the tool, pick Delaware, Ohio, Texas and California, and turn on "Historical formula". On 23 December 2026 the top of the page showed 20,197 crossings.

| Crashes a year at these crossings | |
|---|---|
| Expected by the new formula (0.013359 each) | **270** |
| Expected by the old formula, behind the switch | 377 |
| Happened, average of 2021 to 2025, same page | **426** |

## Old against new, 2020 to 2025

1.00 means right. Each January 1 we used only the crossing records in force that day and the crashes before it, then counted the next year. 10,162 crashes at about 101,000 crossings a year.

| Crashes in the five years before | Old formula | New formula | New, both slips repaired | Share of all crashes |
|---|---|---|---|---|
| None | **1.01** (0.97 to 1.06) | **0.19** (0.18 to 0.20) | 0.97 | 67% |
| One | **0.99** (0.93 to 1.05) | **1.84** (1.72 to 1.99) | 1.05 | 19% |
| Two | 0.85 (0.77 to 0.93) | 1.56 (1.41 to 1.75) | 0.96 | 7% |
| Three or more | 0.60 (0.53 to 0.68) | 1.08 (0.95 to 1.24) | 0.70 | 7% |
| All | 0.97 | 0.66 | 0.97 | |

The old formula is scaled with constants that the agency renews now and then. The table uses those in the tool today. They already give the numbers in the agency's report of October 2020, so they do not come from the years tested. With still older ones, of 2013, the first two rows read 0.88 and 0.85. On a score for the whole forecast (Poisson deviance, lower is better) the old one gets 73,093, or 73,262 with the constants of 2013, the new one 84,916, the repaired one 72,005.

**Once more on 2026.** From January to September, a year we had not yet used to compare the two:

| January to September 2026 | Old formula | New formula | Happened |
|---|---|---|---|
| Crossings without a crash in five years | 831 | 157 | **813** |
| Crossings with exactly one | 245 | 455 | **270** |

With the constants of 2013 the old one says 721 and 211.

**What the change brought for the order of the crossings: little.** The new formula finds 1,309 of the crashes at the riskiest 1%, the old one 1,355, which could be luck. Deaths go both ways: at the riskiest 1% the old one finds 246 and the new one 192, at the riskiest 10% it is 779 against 807. The new one is nearer at crossings with three crashes or more, and it orders the quiet crossings a little better.

## How a worse formula passed its test

The [report of 2020](https://rosap.ntl.bts.gov/view/dot/53342/dot_53342_DS1.pdf) says the new formula "outperformed" the old one. Its main evidence: at the 6,409 crossings that had crashes in 2014 to 2018, the new formula accounts for 62.0% of those crashes and the old one for 30.2%.

But the crashes of 2014 to 2018 are also something both formulas are *given*. The check asks which formula repeats its own input best. A rule that only copies the past count would score 100%. Here is the same check on the same crossings, first the agency's way, then against the five years that followed:

| Crossings with crashes in 2014 to 2018 | Share of the crashes of the **same** years | Share of the crashes of the **next** five years |
|---|---|---|
| Just repeat the past count | 100%, "perfect" | 338% |
| New formula, as in the report | 62% | **211%** |
| New formula with the first slip repaired | 32% | 109% |
| Old formula | 30% | **101%** |

The first slip makes the new formula lean harder on the past count, so it raised the score.

## The two slips

**1. Chance is counted as danger.** A crossing's own record should count for more when crossings really differ, and for less when the differences are luck. The standard rule (Hauer's empirical Bayes, which the report cites) compares how much the true danger varies with the average. The report puts in how much the crash *counts* vary (equations 7 and 8), and counts vary by pure luck too. So a crossing's own five years always get at least half of the say. One crash in five years always gives more than 0.1 a year, whatever the traffic.

**2. One day of traffic in a formula made for five years.** The report multiplies cars and trains by 1,500 days, five years of 300 (its equation 1). The reference manual of the agency's own cost-benefit software, [GradeDec](https://gradedec.fra.dot.gov/docs/helpref/model.pdf), describes the same formula with "daily" traffic. We tested the unit on the crashes the formula was fitted on, which it must roughly add up to:

| Traffic put in | Adds up to |
|---|---|
| Five years of 300 days | **103%** |
| One year of 365 days | 80% |
| One day | **31%** |

The public tool runs the one-day version. The formula as the software manual prints it, with one day of traffic and the manual's own factor of 1.35 for the time of day, gives **260 of 264** of the tool's published numbers to within half a percent: Delaware, Maryland and Ohio in December 2026, Massachusetts in a [printout of August 2025](https://trainsinthevalley.org/wp-content/uploads/2025/08/2025_08_15-FRA-Crossing-Report-2020-2024-GXAPS_20250815054607.pdf). How it came about only the FRA can say. The tool's own notice says a calculation error in this formula was corrected on 30 August 2024.

## Where the numbers are used

The manual of GradeDec prints the first slip as well (equations 5 and 6). That software puts a dollar value on gates, bridges and closures. A [memo for Muscatine, Iowa](https://muscatineiowa.gov/DocumentCenter/View/27466/SAFETY_BENEFIT_GradeDec_Analysis_Memo) prints 0.003315 crashes a year for a crossing without a crash. The manual's formula gives 0.003304, the repaired one four to five times as much. There it changed nothing: the bridge cost far more than it would bring either way. Two numbers in a [Kansas application](https://www.kansasstatetreasurer.com/assets/files/Application_2025-070-GPDA.pdf) we could only match within 5 to 30%, depending on the traffic assumed, so how the software runs is not proven.

**What we could not show:** that repairing the slips by itself picks better projects. We tested it with a published cost sum, and the claim failed. Crossings where only the repaired formula calls gates worth their money returned about what they cost, not clearly more. We do not know of any single decision that went wrong because of the tool.

## Ours against both

Ours starts from the repaired formula and learns, from earlier years only, where it errs. It also sees older crashes, crashes at nearby crossings, the railroad's record, and changes to the warning device.

| 2020 to 2025 | Old | New | Ours |
|---|---|---|---|
| Expected / happened, no crash before | 1.01 | 0.19 | 0.96 |
| Expected / happened, one crash before | 0.99 | 1.84 | 1.00 |
| Crashes found at the riskiest 1% | 1,355 | 1,309 | **1,522** |
| Crashes found at the riskiest 5% | 3,111 | 3,067 | **3,662** |
| Deaths found at the riskiest 1% | 246 | 192 | 246 |
| Deaths found at the riskiest 10% | 779 | 807 | **909** |
| Score of the whole forecast | 73,093 | 84,916 | **68,331** |

Two lists, made each January before the year began:

| 2020 to 2025 together | New formula expected | Ours expected | Happened |
|---|---|---|---|
| The 1,000 quiet crossings ours called worst | 68 | 645 | **639** |
| The 1,000 one-crash crossings ours called safest | 618 | 103 | **90** |

A case each way. The crossing of 59th Avenue in Glendale, Arizona (025418A) had no crash from 2021 to 2025. The new formula gave it one in 56 years, ours one in three and a half; it had a crash in 2026. Sample Road in Pompano Beach, Florida (628168G) was the quiet crossing ours feared most, at one in two and a half years. Nothing happened there through September. Computers beating older crossing formulas is not new ([one example](https://www.mdpi.com/2624-8921/7/4/163)).

## How it was tested, and what failed

- The first slip was found by reading the report and written down before any result. Claims were fixed in writing before each test. The years 2020 to 2025 were used for several questions, so they are no longer fresh.
- Old against new: four claims on 2020 to 2025 and one on 2026, all five held. **One flaw:** our copy of the old formula first missed its entry check by 15%, and the script ran on anyway. We had seen the result before we found the reason, newer scaling constants, on the tool's own numbers. The claims hold with both sets.
- Of six earlier claims **two failed**: ours was to find 20% more at the riskiest 1%, it was 16%, and the repair alone was to improve the riskiest 5% clearly, which it does not.
- Of four claims about money **two failed** (above).
- A second analyst (another AI, not told any result) rebuilt both formulas from the raw files and got the same: 1.01 and 0.99 for the old one, 0.19 and 1.84 for the new one, the old one ahead in each of the six years. It also found the factor of 1.35 on Delaware, which we then confirmed on the other three states. It talked us out of two things we were going to say about money.
- The formulas cannot be used where the traffic count is missing. That leaves out a fifth of the crossings and 7% of the crashes.

**Corrected on 23 December 2026.** The first version of this page called the second slip "a factor of 365". That was the wrong label. We had compared the tool with the coefficients of 2020, but it uses later ones, and with those the pattern is one day of traffic instead of five years. That version now fits all but a few numbers exactly, where the first one was up to 4% off.

## Locked for 2027

[Stored on 23 December 2026](../live/crossings/crossings_2027.json): 1,000 quiet crossings where ours expects 120 crashes in 2027 and our copy of the tool 11, and 1,000 one-crash crossings where ours expects 18 and the tool 103. In 2026 so far ours was too high on the quiet list: 90 expected by the end of September, 67 happened (the tool: 8.5).

## What was there before

Others have found that the new formula fits crash counts less well than models of their own ([one study](https://www.sciencedirect.com/science/article/abs/pii/S0022437521001171)). We searched for an earlier note on either slip, or for a test of old against new on later years, and found none. That does not mean there is none. No outside expert has checked this.

The FRA says itself that the tool [does not rank crossings](https://data.transportation.gov/stories/s/ci7m-hmhv) and should not be used that way.

**Every crossing can kill.** A crossing with a low number is not safe. Stop, look, and wait for the second train.

Plan, in the order it was written: [plans/crossings.md](../plans/crossings.md). Code: `crossingsget.py`, `crossings.py`, `crossings_chart.py`. Results: `results/crossings_*.json`; the live numbers we read: `results/crossings_gxaps_*.txt`. Data: US Department of Transportation, [crossing inventory with its history](https://data.transportation.gov/d/8uv2-y4is) and [crash reports](https://data.transportation.gov/d/7wn6-i5b9).
