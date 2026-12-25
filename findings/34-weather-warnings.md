# The flood warning runs until 11:15. Is it over by then?

**In plain words.** Every warning from the US National Weather Service names a time when it ends. We checked all of them from January 2022 to December 20, 2026, 410,279 notices, against what happened in each county.

- **Flood warnings often outlast their time.** 46 times in 100, a county was still under its flood warning after the time first named, or under a new one within half an hour. For river floods it was 38 times, for flash floods 33.
- **A storm warning is often followed by the next.** When a severe thunderstorm warning ran out, the county was under a new one within 30 minutes 34 times in 100. For tornado warnings it was 22 times.
- **Winter storm warnings are the other way round.** Only 12% run on, and more than half (56%) are lifted early.
- **A winter storm watch nearly always means something.** In 82% of its counties the warning came, in 17% only an advisory, in 1% nothing.
- **A tornado watch brings a tornado warning to one county in five** (21%). Another 35% get a thunderstorm warning, 44% neither.

![Share of counties still under a warning, or under the next one within 30 minutes, after the time first named. Flood warning 46%, river flood 38, severe thunderstorm 34, flash flood 33, tornado 22, dense fog 21, coastal flood 20, winter weather advisory 18, wind 16, heat 16, winter storm 12, high wind 9, freeze 3](img/warning-ends.png)

**What to do with it.** The time on a flood or storm warning is not an all-clear. Check that the warning is gone before you drive or leave shelter. And when a winter storm watch goes up, get ready then: the warning comes four times out of five.

**What this does not say.** We counted what the Weather Service issued, not how bad the weather was. A longer warning is not a mistake: the forecasters extend it because the danger goes on. Follow the warning, not this page.

## Every kind

| Notice | Counties and zones | First length, middle | Still or again under one | Lowest and highest year | Lifted early | If extended, longer by (middle) |
|---|---|---|---|---|---|---|
| Flood warning (not a river) | 19,779 | 5.9 hours | 46% | 44 and 48 | 16% | 7 hours |
| River flood warning | 18,440 | 52 hours | 38% | 37 and 40 | 60% | 15 hours |
| Severe thunderstorm warning | 314,359 | 50 minutes | 34% | 32 and 35 | 19% | (new notice) |
| Flash flood warning | 53,049 | 3.1 hours | 33% | 29 and 35 | 21% | 2 hours |
| Tornado warning | 31,557 | 35 minutes | 22% | 19 and 26 | 25% | (new notice) |
| Dense fog advisory | 126,533 | 7.5 hours | 21% | 20 and 23 | 22% | 2 hours |
| Coastal flood advisory | 14,299 | 19 hours | 20% | 15 and 25 | 24% | 14 hours |
| Winter weather advisory | 93,498 | 30 hours | 18% | 16 and 19 | 40% | 6 hours |
| Wind advisory | 122,518 | 28 hours | 16% | 13 and 18 | 26% | 5 hours |
| Heat advisory | 123,847 | 30 hours | 16% | 12 and 18 | 14% | 24 hours |
| Winter storm warning | 28,182 | 47 hours | 12% | 9 and 14 | 56% | 7.9 hours |
| High wind warning | 24,572 | 30 hours | 9% | 6 and 12 | 41% | 4.2 hours |
| Freeze warning | 41,576 | 28 hours | 3% | 2 and 3 | 12% | 1 hour |

"Still or again" means: more than 15 minutes past the first stated end, by an extension or by a new notice of the same or a stronger kind that starts no later than 30 minutes after that end. Tornado and thunderstorm warnings cannot be extended; a new one is issued. River flood warnings "until further notice" are left out.

| Watch | Counties and zones | The warning came | Only a lesser notice | Neither |
|---|---|---|---|---|
| Freeze watch | 23,223 | 94% | 3% | 2% |
| Fire weather watch | 36,447 | 94% | (none exists) | 6% |
| High wind watch | 16,777 | 85% | 10% | 5% |
| Winter storm watch | 28,836 | 82% | 17% | 1% |
| Coastal flood watch | 1,782 | 80% | 17% | 3% |
| Severe thunderstorm watch | 106,250 | 51% | (none exists) | 49% |
| Tornado watch | 52,185 | 21% | 35% | 44% |

For a tornado watch the lesser notice is a severe thunderstorm warning. Flood watches are issued for other areas than flood warnings, so we could not match them.

## A trend that was not one

At first it looked as if flood warnings were getting less reliable. Counting only extensions, 91% of flash flood warnings were over in time in 2016 and 82% in 2026. For other flood warnings it fell from 79 to 65%.

But nothing changed for the people under them. Forecasters now extend a warning where they used to issue a new one. Count both, and the share of counties still under a flood warning was between 43 and 50% in every year since 2016, with no direction.

## The test

The rules were [written down](../plans/weather-warnings.md) first. We practiced on 450,401 notices of 2016 to 2021, wrote ten claims, then opened 2022 to 2026 once. These claims count whole notices, not counties, and extensions only.

| Claim | Result | |
|---|---|---|
| Winter storm warnings are over by the first stated end in 78 to 88% | 83.2% | held |
| Flash flood warnings in 82 to 90% | 83.9% | held |
| Flood warnings in 67 to 79%, river flood warnings in 62 to 72% | 65.9 and 69.0% | **failed** for the first |
| Wind advisories in 79 to 88%, dense fog advisories in 73 to 82% | 83.2 and 77.2% | held |
| Extended winter storm warnings run 4 to 8 hours longer, flood warnings 6 to 12 | 7.9 and 7.0 | held |
| A winter storm watch becomes a warning in 70 to 82% of its areas; nothing follows in at most 4% | 81.9 and 1.4% | held, barely |
| Tornado watch 16 to 25%, thunderstorm watch 45 to 56% | 20.9 and 51.4% | held |
| Freeze watch at least 90% | 94.2% | held |
| Winter storm warnings, each year 2022 to 2025 within 6 points of the average | 81.5 to 85.3% | held |
| A forecast from office, length, hour and season beats the past share by at least 2.5% | 4.8% (4.3 to 5.2) | held |

The table by county at the top was made after the exam. It answers the question better, but it was not claimed before.

**A second count**, made from the raw files without seeing our code or numbers, found the same 410,279 notices and the same share for every kind of warning in the claims. For the watches it was the same for three and within 0.3 points for the other two. The middle extension of a winter storm warning came out at 7.75 hours instead of 7.9. It also read 12 random notices by hand; all 12 were judged correctly.

It pointed out what the simple count misses:
- **Counties added later.** A third of the winter storm warnings gain counties after they are first issued. Counting those too, 79.6% are over in time instead of 83.2%. The table by county at the top includes them.
- **No all-clear on file.** For about a quarter of flash flood warnings that ended "in time" there is no closing message. They simply ran out.
- **An upgrade looks like an end.** When a winter storm warning becomes a blizzard warning, the first one is over. This is about 1% of them. In our table by county they count as still going on.
- **A hole in the archive.** Nothing is on file for 16.7 hours around December 31, 2025.

## Details

The notices come from the archive of Iowa State University's [Iowa Environmental Mesonet](https://mesonet.agron.iastate.edu/pickup/wwa/), read on December 25, 2026. Code: [`warnend.py`](../code/augur/warnend.py), tables: [`warnend_exam.json`](../results/warnend_exam.json) and [`warnend_tables.json`](../results/warnend_tables.json).
