# F421. The PFAS limit is 4, and a result under 4 counts as zero. Whose water passes only because of that?

Written December 28, 2026, 2:50 PM. Known when this was written: EPA's own summary table (12.2% of large systems over for PFOS, 11.0% for PFOA, 15.5% for any PFAS), and the results of one system, Stamford (Aquarion): 4.2, under 4, under 4, 4.3 for PFOA at the treatment plant. Nothing had been counted for other systems.

**The rule.** The limit for PFOA and PFOS is 4.0 ng/L as a yearly average at each place where water enters the pipes. For that average, a result under 4.0 counts as zero (40 CFR 141.903(f)(1)(iv)). So 4.2, 3.9, 3.9, 4.3 averages 4.1 in the water and 2.1 on paper.

**Data.** EPA's test round UCMR 5, 2023 to 2026, all states, file of July 2026. Its laboratories report nothing under 4.0 for these two.

**Terms**, for each sampling place with a full set (four quarters for surface water, two half-years for ground water), PFOA and PFOS apart:
- *Over on paper*: average with zeros is 4.05 or more (EPA's own cut).
- *Clearly under*: the average would be under 4.05 even if every hidden result were 3.99.
- *Can't tell*: the rest. With zeros it passes, with the hidden results near 4 it wouldn't.
A system counts as "can't tell" if no place of it is over on paper and at least one is "can't tell".

**Questions, with our guess before looking**
1. Do we get EPA's table back (523, 307, 45 for PFOS and 472, 273, 34 for PFOA or the other way round)? If we're off by more than 3%, stop and find out why.
2. How many systems, and how many people served, are in "can't tell"? Guess: 200 to 600 systems.
3. Among them, how many would really average 4.0 or more if the lab could see lower? A model (lognormal between and within places, fitted on places with two or more visible results plus the hidden ones) gives a chance for each. Guess: 25% to 50%.
4. Test of the model with data it hasn't seen: a state whose own tests report down to about 2. Before opening the state's results the model's chances are written to a file with a hash. It passes if the share really at or over 4.0 is inside the model's 90% range and the Brier score beats one fixed share for all.
5. Connecticut and Stamford: who is in "can't tell"?

**Limits set in advance.** "Can't tell" isn't "over the limit", isn't a health claim, and breaks no rule: the zero is what the law says. EPA itself says UCMR 5 doesn't show compliance. If question 4 can't be done with public data, the model's share isn't published, only the count of "can't tell". A second reader who sees only these rules repeats questions 1, 2 and 5.

**Result of questions 1 and 2, and the test rules (December 28, 2026, 2:53 PM, before any state value was looked at).** EPA's table comes back within 1%. 475 systems serving 22.2 million people are in "can't tell", 7 of them in Connecticut, Stamford included. The model is fixed in `model.json`, SHA-256 b3ba2a970627be2af53ab2d0b65ae23c4a93ae4d1b3c79744a7e4395224aef6f.

Test state: California, the water board's PFAS file of ground water wells (only the file's size is known so far). Rules:
- Only wells of public water systems, PFOA and PFOS apart, only results with a value or with a reporting limit of 2.0 ng/L or lower. Several results on one day: their mean.
- For each well, from its first result on: four results in four different quarters in a row, then the next four, without overlap.
- Results under 4.0 are hidden from the model. Kept are the sets that are "can't tell" by the rule above.
- The truth is the plain average of the four real results. An unseen result counts as half its reporting limit; if zero or the full limit would change the answer, the set is left out and counted.
- Pass: the number truly at or over 4.0 lies in the model's 90% range (drawn from its own chances), and the Brier score is better than one fixed chance for all, the model's own mean.
- At least 100 sets, or no claim. California's wells aren't the same kind of place as EPA's entry points, and wells with a finding get tested more often, so a miss may be the wells or the model.

**Change 1 (December 28, 2026, after the second count).** The second reader got EPA's table exactly (472, 307, 523, 352), we were slightly off. Cause: we grouped by the facility's name plus its sample point, and some systems use one name for several wells. The raw rows were counted again with the facility number, and the numbers match EPA under every way of treating repeated samples. Corrected: 1,127 systems over on paper, 476 can't be told (22.2 million people), Connecticut 28 and 5. The 475 and 7 above are the old, wrong numbers. The sealed model was not refitted.

**Result of the test.** California: 632 sets, 306 really at 4.0 or more. The model expected 287, range 275 to 299: **outside its range, so it failed the test.** Its Brier score (0.136) beat one fixed chance (0.251). As fixed above, no share from the model is published for the 476. The second reader found 633 sets and the same 306.
