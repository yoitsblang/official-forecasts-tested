# Newborns' scores reset when the hospital shift changes

![Perfect scores jump at 7 am and 7 pm and fade in between; low scores drop at 7 am; breathing machine use follows a smooth curve](img/shift-change.png)

**In plain words.** Every baby gets a score from 0 to 10 five minutes after birth (the Apgar score). In US hospitals a perfect 10 becomes **31% more common within an hour of 7 in the morning** and **15% more common within an hour of 7 in the evening**. Those are the usual hours when a new team comes on. Then perfect scores fade for the rest of the shift, and jump again. Scores under 7, the warning zone, fall by 15% at 7 in the morning.

The babies change far less at 7:00: long use of a breathing machine falls by 4%, and at 7 in the evening it does not move clearly. So what jumps looks to be mostly **the person giving the score**. Perfect tens are rare in US hospitals, about 1 birth in 70, so this is a story about how scores are given, not about danger.

**How it was found.** We were testing whether things go worse just after a shift change. They do not. The table by hour showed a step in scores instead. We wrote rules down three times, and tested each once on births not yet looked at for it.

| Hour after against hour before | Where it was seen | The test |
|---|---|---|
| **Perfect 10, at 7:00** | 2016 to 2025: +31.3% | **2014 and 2015: +23.8%** (18.0 to 30.0) |
| **Perfect 10, at 19:00** | +15.2% | **+13.7%** (8.4 to 19.3) |
| Largest rise at any of the other 22 hours | +6.0% | +5.5% |
| Score of 8, at 7:00 | -12.1% | -9.3% (-11.5 to -7.1) |
| Score of 8, at 19:00 | -5.8% | -4.8% (-6.9 to -2.6) |
| Tens late in the day shift against early | -20.4% | -17.6% (-19.8 to -15.3) |
| Tens late in the night shift against early | -10.4% | -7.9% (-10.6 to -5.0) |
| **Under 7, at 7:00** | 2016 to 2020: -15.6% | **2021 to 2025: -15.1%** (-18.7 to -11.3) |
| Under 7, at 19:00 | +2.5% (none) | -2.0% (none) |

The first test used 3.6 million births, the second 7 million. Hospital births through the birth canal, one baby, not induced. The files for 2014 and 2015 were downloaded only after the rule was written down.

**What we tried in order to break it** (after the tests, 2014 to 2025, 29 million births, induced ones included). For tens, 7:00 and 19:00 are the two largest jumps of the 24 hours for doctors, for midwives, on weekdays, on weekends, for mothers of 20 to 34 having a full-term second or later child, for mothers born in the US and elsewhere, and for births not recorded on a five-minute mark.

**The placebo: births where no shift changes.** At planned home births and in birth centers the midwife stays. We predicted no jump there, then looked:

| Perfect 10, hour after against hour before | At 7:00 | At 19:00 |
|---|---|---|
| Hospital, midwife (4.27 million births) | **+26.3%** (19.7 to 33.3) | **+18.4%** (12.8 to 24.3) |
| Home or birth center (659,000 births) | -4.5% (-6.6 to -2.3) | +3.8% (1.3 to 6.2) |

One caution: tens are given to 35% of babies there and to 1.6% in hospital by midwives, so the two are scored in very different ways. That difference is known ([Grünebaum and others 2015](https://dx.doi.org/10.1515/jpm-2014-0003)).

**Another country: Brazil says no.** We wrote the rule down, then downloaded every birth in Brazil in 2022 and 2023 (1,490,643 hospital births of the same kind, in 4,630 hospitals). Tens moved by -0.8% at 7:00 (-2.2 to 0.8) and +1.6% at 19:00 (0.0 to 3.2); neither is among the two largest moves of the day. All three of our rules failed. Comparing each hospital only with itself gives the same answer (-0.7 and +0.8 points on a share of 46%). Tens are given to nearly half of all babies there and to fewer than 2 in 100 in the US, so the score is used in another way; and we did not check when Brazilian hospitals change shift. So this is a finding about US hospitals, not about newborn scoring everywhere.

**Mexico does not confirm it either.** Tens are under 2% there, so we could only ask about "nine or ten". One year (2021) hinted at moves at 8:00 and 20:00 in the social security hospitals; we wrote that down as the rule and tested it once on 1.2 million births of 2022 to 2025. It failed: -0.56 points after 8:00 (-1.12 to 0.03) and +0.22 after 20:00 (-0.43 to 0.86).

**For low scores:** births rise 4% around 7:00 while the *number* of low scores falls 14%, so it is not dilution. Adding caesareans after labour leaves -13%, so hard births did not just move there.

**Harder outcomes at 7:00**, 15.2 million births: any help with breathing -8.0% (-9.8 to -6.0), intensive care -4.5% (-5.9 to -3.1), breathing machine for over six hours -4.1% (-7.6 to -0.6), seizures no change that can be seen (3,189 cases). Some of these are decisions by the team too.

**Deaths cannot settle it.** We asked the linked death records (births of 2016 to 2024, 66,286 deaths) whether babies with the same score die more often just after 7:00. The low scores that vanish are mild ones, so they promise only 1.6% fewer deaths, too little to test: actual change -2.1% (-6.0 to 2.3).

**What does not fit.** Among induced births alone (8.9 million) the jumps are there (+46.9% and +9.6%, and eights fall at both), but tens also rise at 10:00, by 13%, and do not fade over the day. Two of our three rules fail there. Inductions start on a timetable, so the mix of births changes with the hour; that is our guess, not a result.

**What we do not know.** Whether the fading is tiredness, habit or a changing mix of births. During the day the use of breathing machines goes *down* while perfect scores get rarer, so it is not simply that babies do worse. The certificate does not say who gave the score or when that hospital changes shift, so the true jump in one hospital may be sharper.

**Why it may matter.** The Apgar score is used to compare hospitals, treatments and night against day. A difference of 10 or 15% between two groups can come from the clock alone. Studies that use it should compare births at the same point of the shift, or use outcomes that do not depend on judgement.

**What was known.** A [study of 32,861 births](https://link.springer.com/article/10.1007/s00404-020-05773-2) reports no effect of shift changes on the five-minute score (we could read only a summary; a change of 15% in something as rare as a low score would be hard to see in that many births). [Everett and others 2024](https://pmc.ncbi.nlm.nih.gov/articles/PMC11415285/) show that tens fell from 40.2% of US term babies in 1978 to 2.0% in 2021, and think the habit of scoring changed; they do not mention the time of day. Scores differ between observers, countries and by the baby's skin colour ([an analysis of US births](https://www.degruyterbrill.com/document/doi/10.1515/jpm-2022-0550/html)). The nearest US work is [Liu and others 2025](https://doi.org/10.1038/s41372-025-02542-4), 12.4 million term births: scores of 3 or less rise steadily through the day from 7:00 and night births have more complications (we could read only its summary; it reports no jump at the shift change there). A [working paper on Brazil](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7848001) reports a small step in one-minute scores at 08:00 and gives a similar warning. We found no report of the reset at both shift changes, or of the fading in between, after a longer search on 22 December 2026. If you know one, please open an issue.

Population statistics, not advice about a birth. Code: `code/augur/birthclock.py` (`step`, `scores`, `attack`, `placebo`) and `code/augur/brbirths.py` (Brazil). Numbers: `results/brazil_*.json`, `results/birthdeaths.json`, `results/scores_*.json`, `results/step_*.json`.
