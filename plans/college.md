# Which American colleges will close: checking the Federal Reserve's model, then trying to beat it
Written 2026-12-23 before any model was run. Only counts of colleges and closures had been looked at (match of the two lists, closures per year).

**The study.** Kelchen, Ritter and Webber, "Predicting College Closures and Financial Distress" (Federal Reserve Board FEDS 2025-003; Philadelphia Fed WP 24-20; NBER 33216; Education Next 2025).
Headline: of the 100 college-years its XGBoost model called riskiest, 84 closed within three years (2006 to 2020; AUC 0.886); federal metrics 47, simple regression 61.
**The worry.** Its test holds back a random 25% of *college-years*. A college that shut in 2016 has rows for 2014, 2015 and 2016 with the same answer, so most tested rows have a twin in training,
and training also contains later years than the ones tested. Nobody can do that in real life. We found no published note of this (searched 2026-12-23).

## Rows and outcome (both parts)
- One row per private main campus (first six digits of the federal school number) per year t, 2002 to 2021, if IPEDS lists it as a federal-aid school in year t-2 and it had not closed before 1 January of t.
- Outcome: a closing date in t, t+1 or t+2 on the government's closed-school list (main campuses, archived copy of 2025-04-01, closures to October 2023). Owner = IPEDS system name, or a shared name used by three or more colleges, else the college itself.

## Part A: the study's test, rebuilt, then made fair
- Features: the study's list as far as public files give it (enrollment, faculty, revenue, expenses, assets, debt, endowment, margins and their changes and flags; financial-responsibility score; cash monitoring level 2; sector, level, year), lags 2 to 5 years. Not included: county economy, College Scorecard extras.
- Model: XGBoost with its default settings (the paper says off-the-shelf and gives no settings). Second setting for sensitivity: 400 small trees, depth 4, rate 0.05.
- 20 random draws of the 25% test rows. On the same test rows, 2006 to 2020, five ways of training:
  A1 the study's way (the other 75% of rows); A2 no college on both sides; A3 no owner on both sides; A4 real life: for each year t only rows whose three years were over before t (years up to t-3); A5 the study's way but with as few training rows as A4 had for that year (separates "less data" from "peeking").
- Reported: closed among the 100 riskiest, among the 500 riskiest, AUC, share closed in the top tenth, average precision.
- The rebuild counts as faithful if A1 gives 74 to 94 of 100 and AUC 0.85 to 0.92. The claim "the headline does not carry over to real use" holds if A4 is at least 15 of 100 below A1 with a 95% interval (owners resampled) that excludes 0.

## Part B: ours against theirs, both in real life
- Both are trained only on the past (as A4) and scored on every row of the test years. Ours adds, all dated before 1 January of t: federal loans and Pell grants paid to the school each quarter up to July to September of t-1; the cash monitoring list of September t-1; closures of its own branches and of the owner's other colleges up to September t-1; the owner's aid volume.
- Choices (features, settings, whether to train on each single year of the window so newer closures count sooner) are made on test years 2009 to 2012 only. Then one look at 2013 to 2021.
- Primary number: average precision over 2013 to 2021. Also: closed among the 27 riskiest each January (the same share of colleges as the study's 100), share of closures found by checking the riskiest tenth, predicted against actual number of closures, Brier score against the past rate of the sector.
- Rivals: the study's recipe trained on the past; the government's own flags (failing score or cash monitoring 2); one number (change in aid over the last year).
- Pass: ours beats the study's recipe AND the one-number rule in average precision, 95% interval by resampling owners above 0.
- Known limits: the quarterly aid files were re-run by the government 2.5 to 3 years later. In eight quarters compared with archived first versions the median change was 0.0%, for schools that later closed as for others (one quarter, July to September 2016: 22% of schools closing 1 to 3 years later moved by more than 2%). Extra check: add 5% random noise to every aid number and score again.

## Part C: live
- If B passes: seal odds for every private college open now (closing in 2027 to 2029) in `ledger/world2027/`, names kept private. Nothing public will name a college.

## Added before the Part B look (2026-12-23, after tuning on 2009-2012 only)
- Chosen for ours: features lagged 2 and 3 years plus the fresh ones; one line per college and year of the window, so a closure last year already counts; LightGBM, 700 very small trees (6 leaves), 5 seeds. Tuning years: average precision 0.104, study's recipe 0.069 (default) and 0.077 (small trees), one number 0.051.
- To be fair to the study's recipe, both of its settings are run and ours must beat the better one.
- Accreditors' dated actions (DAPIP) were downloaded and NOT used: actions of colleges that closed before about 2017 are missing from the file (2012 rows: 7% of colleges that closed have any action, 87% of the others), so a missing record would give the answer away.
- Part A was partly seen before this was written (first repeats: about 74 of 100 the study's way, about 32 in real life); it uses only the study's recipe.

## Second exam, written after Part B passed and before any score on these closures (2026-12-23)
- The government list used so far ends in October 2023, as did the study's. Forecast as of 1 January 2024, trained only on closures up to October 2023, every method exactly as in Part B (nothing re-tuned). Scored on closures dated January 2024 to December 2025 in the college directory (IPEDS), which catches about 80% of what the government list has and is almost never wrong (checked on 2018 to 2023); the same misses hit every method.
- Primary: average precision, ours minus the better study setting. Also closed among the 27 and the 50 riskiest, and what share of four-year nonprofit closures were in the riskiest tenth. About 80 closures are expected, so the interval will be wide; passing means ours is ahead and at least level in the 50 riskiest.

## Correction to the second exam, written before the rerun (2026-12-23)
- The first run was scored and ours failed: average precision 0.024, 0 of the 50 riskiest closed (study's small trees 0.128 and 12; ours without the fresh numbers 0.131 and 9).
- Cause: the exam code put the answer column (closed 2024-2025) into the table before the inputs were listed, so it became an input of ours only. In training every college with a 1 there had survived, so the model learned "1 = safe" and pushed exactly the 77 closers down. The look at 2013-2021 had no such column (checked: 35 fresh inputs, none an answer).
- Fix: answers are kept outside the table, and the code stops if an answer column is among the inputs. Features, settings, seeds, rows and scoring are unchanged. The other methods' scores must come out the same as in the first run.
- Because the exam had been scored once, the rerun is reported as a rerun after a bug fix, with the first result beside it.

## The version for today, written before it was run (2026-12-23)
- On 1 January 2027 the newest public yearly facts are enrollment 2024 and finances 2023, older than the two-year lag that the study and our look used. So the "today" version uses enrollment, staff and admissions facts 3 and 4 years back, finances 4 and 5 years back, no responsibility score, and the same fresh aid, cash-monitoring and owner inputs. Closures of single branches are left out, since the list with them ends in October 2023. Settings unchanged.
- It is checked on 2013-2021 (government closures) and on the 2024 exam as a cost check only: nothing is chosen from it. The study's recipe with the same older facts is run beside it.
- Then sealed for every private college open now: chance of closing in 2027, 2028 or 2029. Trained on windows that ended by October 2023. Owner closures after that come from the college directory and the accreditors' records. Names stay private.

## Strict version, written before it was run (2026-12-23, after the blind rebuild)
- The blind rebuild agreed on both claims and raised two leaks. (1) Finances two years back are often filed after a college that shuts early in the year is gone: missing for 25% of colleges closing January to June, 1% of survivors (checked in our table). This helped every method in the look at 2013-2021. The "today" version does not use them. (2) The government closed list is completed late, so counts of the owner's recent closures, and the newest year of outcomes, were not fully knowable.
- Strict = the "today" version without the owner-closure counts and without the newest year of outcomes in training; study's recipe with the same facts and the same cut. Settings, seeds and years (2013-2021) unchanged. Nothing is chosen from it. This is the version to quote in public, whatever it gives.
- Reported with it: without closings in January to June; colleges still paid aid last quarter; four-year nonprofits; one per owner.

## Correction about the study's test (2026-12-23, after reading the paper again)
- This plan says the study holds back "a random 25%" of college-years. The paper says 75 and 25 percent and does not say how they were drawn. Its counts fit a random draw (27% of closures in the evaluation part, 25% expected by chance, 40% if split by time; three-year to one-year closures 3.1 to 3.2, random 3.0, by time 2.5), and our copy with a random draw comes close to its AUC (0.871 against 0.886). So: what a random draw does is measured here; that the study drew at random is likely, not known.
