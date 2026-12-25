# When two cars crash, do the government's stars say who lives? (written 2026-12-25 before any outcome was opened)

The question: since model year 2011 NHTSA gives every new car an Overall Vehicle Score of one to five stars (frontal, side, rollover). Buyers use it. The agency says frontal stars should
only be compared between cars within 250 pounds of each other. How much do the stars tell about who survives a real crash between two cars, and how much does plain weight?
Known before: stars of 1995-2010 meant little once weight was counted (Car Ratings Take a Back Seat to Vehicle Type, 2021); weight helps up to about 4,000 pounds (IIHS 2025). In two searches I
found no test of the ratings since 2011 against deaths.

Data: FARS 2011-2024 (every fatal crash on US public roads), the agency's own file of ratings with curb weight (Safercar_data.csv).
Crashes: two vehicles, both cars, SUVs, vans or pickups under 10,000 pounds, both of model year 2011 or newer, both with a driver, both matched to a rating by make, model and year, and
exactly one of the two drivers died. Comparing the two drivers of the SAME crash removes speed, road, weather and rescue time.
Matching rule: names cleaned to letters and digits; exact name first, then the longest rating name that starts with the crash-file name or the other way round; several versions of one model are averaged.
Years: practice 2011-2019, exam 2020-2024, one look.

Claims, judged on the exam years (ranges: 2,000 draws of whole crashes):
- S1 Of pairs whose overall stars differ (by half a star or more after averaging), the share in which the driver of the better-rated car lived. And of the same pairs, the share in which the driver of the heavier car
  lived. Claim: weight is right more often than stars, range of the difference without zero.
- S2 Conditional logistic model with star difference and weight difference (log of the ratio): how many pounds is one star worth for a car of 3,500 pounds? Claim: less than 500 pounds.
- S3 Pairs within 250 pounds, as the agency asks: does the better-rated car's driver live more often than half the time? Range against 50%.
- S4 The frontal driver star where both cars were hit in front (11, 12, 1 o'clock); the side driver star for cars hit on the driver's side (8, 9, 10 o'clock) against cars hit elsewhere in front.
- S5 The same model with driver age, sex, belt and model year of both: do stars and weight keep their size?
- S6 A car-only model (weight, stars and their parts, crash-dummy numbers, rollover number, model year, body type, wheelbase) fitted on the practice years: share right and log loss on the exam years against the
  stars alone and the weight alone.
Placebo: stars swapped at random between the two cars; must give 50%.
Limits known before: only crashes in which somebody died; drivers choose cars; a heavy car protects its driver and endangers the other one, so a result here is not advice to buy the heaviest car.

## Practice 2011-2019 (1,655 pairs with exactly one dead driver), nothing changed for the exam
Better-rated car's driver lived in 43.2% of 937 pairs (40.0 to 46.4), heavier car's driver in 79.4%. Heavier by more than 2,000 pounds: 96.1% of 387. One star is worth 132 pounds (3 to 254) once weight is counted.
Within 250 pounds the better-rated car's driver lived in 54.2% of 120 (45.8 to 62.5). Placebo 48.5%.
Fixed for S6: logistic model on the differences of weight (log), all stars, rollover number, crash-dummy numbers, model year, body type and wheelbase; missing difference = 0; ridge strength by five-fold cross-validation on the practice years.

## Exam 2020-2024, one look (5,346 pairs with exactly one dead driver)
S1 HOLDS: the better-rated car's driver lived in 43.0% of 2,982 pairs (41.2 to 44.7), the heavier car's driver in 77.7% (76.2 to 79.2). Where the two disagree (1,894), the heavier car's driver lived in 77.4%.
S2 HOLDS: one star is worth 228 pounds on a 3,500-pound car (153 to 306), below the 500 claimed.
S3: within 250 pounds, as the agency asks, the better-rated car's driver lived in 57.7% of 336 (52.4 to 62.8): the stars do carry something when used by the small print.
S4: frontal driver star in head-on hits +0.107 (-0.019 to 0.232), not shown. Side driver star when struck on the driver's side +0.473 (0.043 to 0.904), just shown.
S5: with age, sex, belt, model year and body type: a star +0.147 (0.001 to 0.294), about half; weight unchanged (4.99). Belt 1.86, ten years of age -0.55.
S6: all car facts together 76.3% right against 75.6% for weight alone; log loss better by 0.010 (0.006 to 0.015). Real, small. Stars alone 52.9%.
Placebo 50.9%.

## Attempts to break it, listed before any is run (same exam years)
K1 only exact name matches; K2 only cars whose versions all carry the same stars; K3 no pickups on either side; K4 both drivers belted and 25 to 64; K5 head-on only; K6 every year alone; K7 whole-star differences only, and two stars or more;
K8 2011-2015 models against 2016 and newer; K9 where the 43% comes from: the same share with stars adjusted for weight (are low-star vehicles simply the heavy ones, and is it the rollover part?);
K10 weight from the crash file's own VIN decode where given, instead of the rating file. The main claim (S1, S2) stands if weight beats stars and a star stays under 500 pounds in all of K1 to K8.

## Attempts to break it: the claim stands, the headline does not
Weight beats the stars in every one of K1 to K8 (72.1 to 80.7% against 38.1 to 53.0%; only among the 63 pairs two stars apart are stars better, 81% against 75%). One star is worth 73 to 323 pounds; the range of 2024 alone reaches 501.
But the "43%" is mostly pickups: they are heavy and get four stars, partly for the rollover part (gap in rollover stars against gap in weight: -0.46). Without pickups the better-rated car's driver lived in 53.0% of 1,814 pairs; with exact names only 48.9%.
So the honest line is: across weight classes the stars are about a coin flip; weight is right three times in four. Not: "better stars, more death".
Side stars carry more (0.317 a star, 0.188 to 0.445) than frontal ones (0.135) and rollover (0.093, not shown). K10 could not be done: the VIN decode has a weight in 2 pairs only.

## Blind rebuild (a separate agent, raw files and written definitions only, 2026-12-25)
Same pairs (5,346 and 1,655), same shares (43.0 and 77.7%), same 228 pounds. What it added, and we accept:
- Better-rated cars are newer (2.1 years on average within 250 pounds). With model year in the model a star is worth about 109 pounds, not 228, and in the practice years it cannot be told from zero.
- Pairs share models. Drawing models instead of pairs: 96 to 372 pounds; the within-250-pounds share 49.8 to 66.6%, which touches 50%. So S3 is NOT shown beyond doubt.
- The rating file has wrong or missing weights (some 2022-24 Silverado and Sierra at 3,414 pounds, Altima 2015-18 and Model 3 at 0) and the crash file's "Silverado" mixes 1500 with 2500. All repaired: 5,484 pairs, 44.4% and 77.5%, 196 pounds (119 to 262).
- The better-rated car was the heavier one in only 36.5% of pairs; its driver lived in 78.4% then, in 22.7% otherwise.
Looked at afterwards, not planned: belts. One driver belted, the other not (1,755 pairs): the belted one lived in 76.5%; sitting in the lighter car (699) still 51.6%. Belt use is reported by survivors too, so this is an upper bound.
Earlier work read: Jehle 2021 (stars before 2011), IIHS 2025 (weight, no stars), Figler 2014 (side stars before 2011, injuries), Fu and Lee 2022 (stars 2011-2020, severe injury in Maryland, weight not among the controls),
Philips 2021 (abstract). Two could not be opened: an Iowa State report on ratings and crash severity, and Robertson's 2022 preprint.
