# Where the next deadly crash comes (plan, written 2026-12-23 before any look at 2020-2024)

**Question.** Cities and states pick dangerous streets from their last three to five years of crashes. Arizona's report for the US Department of Transportation (SPR 558, 2005) and most guides advise three to six years, because older crashes "no longer" describe the road. Is that right for deadly crashes, and can the next ones be placed better?

**Data.** FARS, every US crash with a death, 2001 to 2024, with the map point (97% placed). Squares of half a kilometre.

**Explored (answers up to 2019 only).** History 2001 to 2014, deadly crashes 2015 to 2019, 5,000 squares: last five years counted 3,139 caught; all years counted 4,487; best five-year heat map 4,079; all-year heat map 4,738; ours (boosted trees on the same file: counts by age, neighbours, same named road, road class) 5,228. No default map points: only 3 points used five times or more.

**Test, one look.** History up to 2019, deadly crashes of 2020 to 2024 (`python -m augur.deadroads exam`). Model trained on answers up to 2019 and frozen before. The rival is the five-year heat map at the best of three widths (0.25, 0.5, 1 km), chosen on the test itself, in its favour.

**Claims**
1. 5,000 squares: ours catches at least 15% more than the rival.
2. 20,000 squares: at least 10% more.
3. The simple change alone (same heat map, all years instead of five; best width) catches at least 8% more at 5,000 squares.
4. Each county its own list (5,000 squares in all, counties with ten or more deadly crashes in five years): ours at least 10% more, ahead in at least 40 states.
5. Memory: squares with one deadly crash 11 to 19 years ago have at least 0.7 times the later rate of squares with one in the last five years.
6. Falling without a cause: squares with three or more deadly crashes in five years have at least 60% fewer in the next five.

**Then:** real places, a blind rebuild by a second program, and a sealed list for 2025 to 2029.
**Limits known beforehand.** Deaths only (city networks also use serious injuries); squares, not streets; busy roads are deadlier because more people use them, so this says where deaths happen, not how risky one trip is.

## Result of the one look (02:28 UTC)
All six held: 7,029 against 5,437 (+29%), 18,558 against 15,279 (+21%), simple change +15%, county lists +33% and ahead in 44 of 51, memory 0.82, fall 65%. In the first run a count was multiplied by five in the county cut-off and in the last table; corrected to what claims 4 and 6 say and rerun (+32% before, +33% after). Main table not touched.

## A recipe without a model (chosen on 2015-2019, second look at 2020-2024)
Score = heat map of all years at 0.25 km x (deadly crashes within 4 km + 1)^0.3 x (deadly crashes on the same named road in the county)^0.3. Older years, 5,000 squares: 5,084 against 4,079. 2020-2024: 6,595 against 5,437 (+21%); 20,000 squares 17,815 against 15,279 (+17%).

## Second test, written 02:31 UTC before opening the files (this line first said 21:40, a slip; 21:31 is when it was stored): serious injuries, Pennsylvania
City networks count serious injuries too, so five years hold more crashes and the old ones may add little. Data: PennDOT, every reported crash 2006 to 2025; a crash counts if someone died or was seriously hurt. History up to 2020, answers 2021 to 2025, half-kilometre squares, the recipe above unchanged, rival the five-year heat map at its best width (picked on the test).
- P1. The same heat map with all 15 years catches at least 3% more than with five, 1,000 squares.
- P2. The recipe catches at least 8% more than the rival, 1,000 squares.
- P3. Philadelphia by itself, 200 squares: the recipe is ahead.
Known trouble: the meaning of "serious injury" changed in 2016 (many more are counted since).

## Pennsylvania, result (02:33 UTC)
64,799 crashes with a death or serious injury to 2020, 25,630 after. P1 held: all 15 years 3,411 against 3,225 with five (+6%, 1,000 squares). **P2 failed:** the recipe 3,331, +3% and not +8% (300 squares: 6% behind; 3,000: +5%). P3 held: Philadelphia, 200 squares, 1,036 against 982. Deadly crashes only: 651 against 604 (+8%), recipe 676 (+12%). So where a place knows every serious injury, the old years add little.

## Blind rebuild (second program, own grid, own model, 02:36 UTC)
Agrees: its model 6,892 against 5,608 for the best five-year heat map (+23%), 18,393 against 15,563 (+18%); all years 0.25 km wide 6,491; one old crash 0.099 against 0.120; three or more: 3.35 before, 1.15 after. No default points, no leak; with shuffled answers the lead shrinks to 2 to 5%. **It corrects the story:** the same model fed 14 years instead of five gains 13% (7 to 19) at 5,000 squares, 8% at 20,000, and at 1,000 squares nothing certain. About half of the lead is memory, the rest is method. Plain five-year counts are a weak rival because of ties; never quote the lead over them alone.

## Does it remember places? (2014 as the test year, answers to 2019)
Trained on other counties only: 5,157 caught against 5,254. No.

## Sealing
The first dry run expected 9,985 crashes in the first 5,000 squares against 6,523 in the test. Reason: the training years include the 2020-2022 surge. Level multiplied by 0.79 (see the code); the order is the same.
