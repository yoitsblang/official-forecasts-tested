# Aftershocks: do the official chances come true, and can they be beaten?

Written December 24, 2026, 00:51 UTC, while the downloads run. No outcome after December 31, 2024 has been looked at.

**Question.** After a quake of magnitude 4 (contiguous US) or 5 (other US areas) the US Geological Survey publishes the chance of more
quakes within a day, a week, a month and a year. Since January 2025 this runs automatically and every version is archived. How often
does what it says 10% of happen? And can a model trained only on 2000 to 2024 do better?

**Official numbers.** The archived forecast.json files (243 quakes, 241 since January 2025), versions nearest to 20 minutes, 6 hours, 1, 3, 7, 14
and 30 days after the quake. Used as published: "probability" (at least one), the median and the 95% range of the count.
**What happened.** Quakes in the USGS catalog inside the forecast's own circle and time window, the main quake left out.

**What can be checked.** The network does not see every small quake everywhere. Fair thresholds, fixed now: magnitude 3 or more in the
contiguous US on land; 4 or more also off its coast, in Alaska, Hawaii and the Caribbean; 5 or more everywhere. Windows must be over by
December 22, 2026.

**Ours.** Trees with a Poisson loss that start from the textbook law (Reasenberg and Jones, the one the agency uses) and learn from earlier US
sequences what changes it: depth, region, how active the place has been, how earlier quakes nearby behaved, and the count so far. Training:
main quakes 2000 to 2024. Practice: train to 2016, judge 2017 to 2024.

**Rules.** The claims are added below after the practice years and before anything of 2025 or 2026 is scored; one look. Weights: every quake
counts the same. Ranges by redrawing quakes. Placebo and an independent rebuild before anything is published.

**Always say with it:** drop, cover and hold on; a low chance is not safety; nobody can predict single quakes.

## Practice years, and the claims (December 24, 2026, 01:08 UTC, before the one look at 2025 and 2026)

Practice: 2,242 main quakes of 2001 to 2015 to learn from, 963 of 2017 to 2023 to judge. Our copy of the official method agrees with the
official numbers of 2025 and 2026 (226 US quakes, correlation 0.985, middle difference zero), so practising against the copy is fair.
What the practice showed: ours 22% less error than the textbook; a repair of two numbers 12% less (for quakes deeper than 70 km 56 times
fewer aftershocks, and a fifth of the everyday quakes of the place added). Low chances came true far too often, high ones too seldom, deep
quakes had almost no aftershocks (Marianas and Alaska: "5 or more within a week" said 12 to 17%, came 0 to 1%).

Error is log loss, every quake the same weight, over all versions, windows and sizes that can be checked. Only US quakes (the boxes of
oafget.py); quakes abroad are left out, there is nothing to learn from. The counts so far are the ones in the official file, the place's
history ends before the quake, training windows end by December 31, 2024.

* **C1 (main).** Ours has less error than the official chances; the 95% range is above zero.
* **C2.** The two-number repair has less error than the official chances; range above zero.
* **C3.** After quakes deeper than 70 km the official chances are at least twice what came.
* **C4.** Official chances from 0.1 to 3% after shallower quakes came true at least 1.5 times as often as said.
* **C5.** Official chances of 60% or more came true less often than said.
* **C6.** Ours is honest overall: what it said and what came differ by no more than a quarter.
* **C7 (placebo).** With each quake given the place and depth of another one from the same region, the gain falls to less than half.
Also shown, no claim: by waiting time, window, size, region, year; how often the official 95% range of the count holds; ranges by drawing
whole regions and quarters instead of single quakes.

## Result of the one look (December 24, 2026)

224 US quakes, 15,084 checked statements. C1 **failed**: ours 7.3% less error, range -0.3 to 15.1. C2 failed: 4.8%, -1.3 to 9.7. C3 held: after
29 deep quakes 4.5% said, 1.0% came. C4 failed: official chances under 3% were right (0.85% said, 0.88% came). C5 held: 82% said, 71% came.
C6 failed: ours said 6.2%, came 4.8%. C7 held: the placebo was worse than the official numbers. So: no claim that ours beats the agency.

## Second test: deep quakes, worldwide (written 01:11 UTC, before any aftershock outside the US is counted)

29 quakes are few. The same question on quakes outside the US boxes, 2010 to 2026, magnitude 6 or more (USGS catalog, 4.5 and up), which no
step above has used. The official method as published for subduction zones (a -2.47, b 1, p 0.88, c 0.018, spread 0.63; its circle is
10^(0.69 M - 3.22) km, at least 10 km), first forecast 20 minutes after the quake, quakes of magnitude 5 or more in the next 30 days.
Aftershocks of a bigger quake are left out as before.

* **W1.** Quakes at 70 km or deeper: the official chance is at least 3 times what came, low end of the 95% range above 2.
* **W2.** Shallower quakes: the official chance is between 0.6 and 1.67 times what came (so the method itself is fine).
* **W3.** The repair fitted on US quakes only (deep: 10^-1.75 of the aftershocks) has less error than the official values, range above zero.
* **W4.** With a circle three times as wide (at least 50 km, for poorly located quakes) the official chance is still at least twice what came.

## Results of the second test, the blind rebuild, and a hole in the archive (December 24, 2026)

Second test: all four held (deep: 51% said, 14% came, 3.7 times, range 3.0 to 4.7; shallower 1.4 times; repair 42% less error, 26 to 56; wide circle
2.2 times). The blind rebuild found 3.7 (3.0 to 4.7) and 1.4, and for the issued US forecasts of deep quakes 8.0 said and 0 came.

Then a check why our practice lead had shrunk: of 292 US quakes since January 2025 that were big enough, 206 have an archived forecast. Of 83
without one, 16 were followed within 30 days by an equal or bigger quake nearby; of 193 with one, 1 was. The public catalog marks many of the missing
forecasts as DELETED. A normal search does not show them; a search with includedeleted does: 353 quakes instead of 243, and the old versions
can still be read. So the first look above was at a record from which cases had been taken out **because of what came afterwards**.

## Third test: the complete record (written 01:18 UTC, after the counts just named, before any forecast text of the deleted ones was read)

All quakes with an official forecast since January 2025, deleted or not, inside the US boxes; left out: events that are no earthquake or whose
final magnitude is under 3.5 (false alarms). First version of each, windows of 7 and 30 days, official circle.

The number people want after a quake: **will an equal or a bigger one follow?** The files give chances for 3, 4, 5, 6, 7; the chance for the
main quake's own size is read between them (straight line in log rate).

* **F1.** In the archive as it stands, an equal or bigger quake within 7 days came less than a third as often as the official chances said.
* **F2.** In the complete record it came between half and twice as often as said.
* **F3.** Of the forecasts followed by an equal or bigger quake within 30 days, at least three in four are deleted.
* **F4.** Shallow quakes, complete record, 6 hours on, next 30 days, smallest size the network sees: came between 0.8 and 1.25 of what was said.
* **F5.** Deep quakes, complete record: still at least twice as many said as came.
The agency moves a forecast to the bigger quake on purpose, so that the public sees one forecast and not two. This is no hiding. The question is
only what anyone finds who scores the archive as it stands.

## Third test: result, and one repeat of the first test (01:21 UTC)

F1 to F5 all held. Archive: equal or bigger quake within 7 days 9.2 said, 3 came. Complete: 13.2 said, 15 came. 12 of the 15 forecasts followed by
one within 30 days are deleted. Shallow, 6 hours on: 60 said, 65 came. Deep, first version: 9.5 said, 0 came.

The first test (C1 to C7) had used the archive with the holes. It is repeated once on the complete record with the same model, the same settings and
the same training data; nothing is tuned. It is a second look and will be named so. Only C1 and C2 count: range above zero or not.

## Repeat on the complete record, blind checks, seals (01:28 UTC)

Repeat of the first test (second look): 322 quakes, 18,857 statements. C1 15.1% (9.3 to 20.5), C2 8.5% (4.8 to 11.6). Not counted as a win: it is a
second look. Model frozen as text and claims for 2027 sealed (aftershocks_2027.json, note on expired forecasts beside it).
Blind check of the third test, from the raw files: week 9.1 said, 3 came (normal search); 13.1 said, 15 came (complete). First quake of each burst only,
month: 9.9 and 2; 13.8 and 10. Reasons for the 112 deletions: 53 quakes turned out too small, 36 an equal or bigger quake later, 16 themselves
aftershocks, 7 other. The agency's settings also remove forecasts about 350 days after the last version.
Deep quakes are counted by the depth of the first report (34 quakes, 9.9 said, 1 came). By the final depth: 35, 9.5, 0. One quake moved from 72 to 59 km.
