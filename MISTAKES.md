# Mistakes we made, and what they looked like

Kept because they are the most reusable part. Each one first looked like a discovery.

1. **A blank answer that gave the ending away (births, 2026-12-22).** Using CDC birth certificates, our model seemed to find 3.4 times as many births before 32 weeks as the usual flag. The certificate asks about smoking in the last three months of pregnancy. If the baby comes before those months, the answer is blank: 48% of births with that blank were before 32 weeks. **Anyone predicting early birth from the public natality files should leave out third-trimester smoking (`CIG_3`, `CIG3_R`), and every blank code, or their model will be reading the answer.** Smoking later on, food aid (WIC), first prenatal visit and diabetes in pregnancy can carry the length of the pregnancy too. The spectacular part fell away with it.
2. **A gap that contained the pregnancy (births, the same day).** After the blank was fixed, a second leak was left. The certificate gives the months since the mother's last birth (`ILLB_R`), counted to *this* birth. A baby ten weeks early makes that gap ten weeks shorter, so short gaps fill up with early births: gaps under a year looked 20.6% early. Counted to the start of this pregnancy, the shortest gaps (under six months) are 12.4%. Specialists know this and use the gap to conception; a model fed with the raw column does not. We found it when reading the inputs once more before release, and threw our second result away too. The third look finds 9% more births before 37 weeks and 30% more before 32 weeks than the usual sign, where the first had claimed 33% and 244% (see `findings/09`).
3. **A cold front at midnight (temperatures).** Our model of daily lows learned that a front can put the day's low at midnight, outside the hours the official forecast covers. The most spectacular "wins" were that. Re-judged on the right hours the gain stayed, the best cases did not.
4. **Rivers that were the sea.** Twelve of 140 river gauges measured tides, and twelve more had a fixed gap between two zero points. The score fell from 15.6 to 12%.
5. **A forecast archive that knew the future.** A back-test of a published forecasting model used archives that had been filled in later. Withdrawn.
6. **Copying slips that looked like fate (family trees).** Children seemed to die on the same calendar day as a parent 22% too often. Being born on a parent's birthday was just as inflated. It was data entry.
7. **A yardstick that leaned.** Three claims were withdrawn in one day because the comparison group was slightly different from the group under test. Since then: a placebo first, then the rate of simple exits, then the simplest rival, and only then a claim.
8. **A placeholder read as a forecast.** The fifth day of one grid operator's demand forecast is a filler. We looked good against it. Taken out.
9. **An easy win that was a lean.** Much of what looks like skill against official numbers is a constant offset. We now always print the score against the official number with its last 28 days' lean removed.

The pattern: the larger and quicker the win, the more likely it is one of these.

## "We found no earlier report", after too short a search (2026-12-22)
The page on diabetes in pregnancy and schooling went up with that sentence. A longer search the same day found a Swedish study of 938,798 pregnancies with the same pattern, three months older than ours. New rule: nothing is added here as a finding until a proper search, with several phrasings and the nearest papers opened, comes back empty.

## A finding that held in one country and died in the next (2026-12-22)
In Brazil, hospitals that round the time of birth to 0 or 5 lose more newborns than their mix of babies explains: +2.3% for every 10 points more rounding (0.9 to 3.7), on three years tested once, and more in the two pandemic years. A free warning sign from forms everybody already fills in, we thought. The same rule on 3.5 million births in Mexico gave -1.5% (-4.9 to 2.1). It also missed one of its own rules in Brazil (hospitals within one town: 2.7%, -0.6 to 6.0). So we do not offer it as a warning sign, and nobody should judge a hospital by it. Rules: H14 and H15 in `plans/patterns.md`; numbers: `results/roundnum_test.json`, `results/roundnum_pandemic.json`, `results/roundmx.json`. A first run had lost all deaths in the first hour (a missing leading zero in the age); it was set aside before it was read, and says the same.

## The answer among the inputs, pointing the wrong way (2026-12-23)
Our first run of the 2024 and 2025 college closures got 0 of the 50 riskiest right, where a simpler recipe got 12. The column with the answers had been added to the table before the inputs were listed, so it became one of them. In the training years every school with a 1 there had survived (it closed later), so the model learned that 1 means safe and pushed exactly the 77 closing schools to the bottom. A leak usually makes a result too good; this one made it absurdly bad, and a milder one could pass for an honest failure. The answers now live outside the table and the code stops if one is among the inputs. Both runs are in `results/` (`college_exam_2024_first_run_bug.json`, `college_exam_2024.json`).

## "Passed by both chambers" is not the same as finished (2026-12-23)
We gave 96.5% to 201 bills as waiting for a signature. Nine of them had passed the House and the Senate in different words. Two were not even the same subject any more: a bill on veterans' access had become a voting law that the Senate never passed. The official status shows both chambers as "passed" either way. Since 2004, 487 of 504 bills agreed word for word at this point became law, and 14 of 42 that were not. **Anyone who counts bills from the public status files should compare the versions, not the two "passed" lines.** [The corrections](live/world2027/CORRECTIONS.md) stand beside the stored numbers.

## A tested model that did not know the obvious (2026-12-23)
Our odds for leaders leaving office passed a test on years they had not seen, so we stored them for every country without reading them one by one. It gave a president who has used up his two terms a 13% chance of leaving in his election year. Passing a test on the average says little about the cases where a public fact settles the matter. Now each list is read against term limits, handover deals and candidate lists before it is stored.

## Calls that contradicted each other, and a fix that failed its test (2026-12-23)
A thousand stored predictions, made by several models, and nobody had asked whether they fit together. We gave 22% to Cuba's Communist Party losing control and 11% to its leader being gone, though the first brings the second with it. We asked one question twice and answered 45% and 60%. In Serbia the government had already lost its election, and we still gave its prime minister 38%. A short program now checks such pairs before anything is stored.

The second half is about the repair. Presidents in the middle of a term looked too likely to fall, and a flat 4% beat our model clearly on the years where we had noticed the problem. On the next five years it lost. What helped was finding the cause: the model counted votes for parliament as votes on the president. **A repair made for a problem you saw in the data must be tested on other data, like everything else.** [What we say now, and why](live/world2027/CORRECTIONS.md).

## "Has given no sign of leaving", six weeks after he had resigned (2026-12-23)
One of our stored calls said that about the head of Nvidia. He had resigned on November 12 and was brought back eleven days later, and an older model of ours had even counted it. Another call said a drug needed a new large trial, four months after the company had reportedly applied without one. A sentence that sounds like knowledge was never checked against the news, because the number beside it looked reasonable. **Before a list is stored, every reason that states a fact about the present now gets looked up, starting with the calls where others disagree with us most.** [The 16 calls this changed](live/world2027/CORRECTIONS.md). A second pass over the other big calls changed twelve more. One of them had already come true ten weeks before we stored it, so a yes there is no success.

## "As printed" was not as printed (2026-12-23)
For the rail-crossing study we rebuilt a government formula and called it "the formula as printed". A second analyst read the same page and found that one equation has a bracket in the wrong place. We had silently repaired it while typing it in. The repaired version is the right one to test, because only it fits the report's own tables and the live tool, but we had not said so. Two of our six claims also failed as written: we had promised 20% more crashes found, it was 16%, and we had promised a clear gain from the repair alone in a place where there is none. **When you copy a formula, write down every place where you had to choose.**

## The right number under the wrong name, and a stop that did not stop (2026-12-23)
We had found that a government tool behaves "as if traffic were divided by 365", and it fitted 158 of its numbers. It was the wrong explanation. We had held the tool against the coefficients of 2020, but it runs on later ones, and with those the pattern is something else: one day of traffic in a formula made for five years. Two different errors had added up to a number we thought we recognized. **A constant that looks familiar is a hint, not a proof. The proof was a sum the formula had to add up to.**

In the next test our plan said: if the copy of the old formula misses its entry check, stop. It missed by 15%, and the script ran on, because we had put the check and the test into one program. We then found the reason, on numbers that had nothing to do with the result, and the outcome did not change. But we had seen it too early. **A check that must stop a test now stops the program.**

## A list that expected half again too much, and a wrong time (2026-12-23)
The first version of our list of deadly roads for 2025 to 2029 expected 9,985 deadly crashes in its first 5,000 squares. The tested list had 6,523 for the same length. The new model had learned from the years 2020 to 2022, when deaths jumped, and took the jump for normal. We saw it because we compared the two numbers before sealing. The order was fine; the level was lowered by 21%.

In the same study the plan for the Pennsylvania test carried the time 21:40, although it was stored at 21:31 and the result came at 21:33. Read as written, the plan would have come after the result. We had guessed the time instead of looking at the clock. **The date that counts is the one of the stored version, not the one in the text.**

## Our copy of the EPA's score was not the EPA's score (2026-12-23)
For the tap-water study we first rebuilt the agency's priority score from its memo and tested our copy. The copy agreed with the agency's real list on only about 65 to 80% of the systems, and it made the agency look worse than it is. We threw that comparison away and used the lists the agency had really published, from the Internet Archive. **To test somebody's list, get the list.** A rebuilt one tests the rebuilder.

The flag column we first read is empty in the files after 2020. The list is in another column. Had we not looked, the agency would have caught zero.

The second program also stopped us from saying too much. Our lead is real, but most of it is systems that break the same kind of rule again. For a new kind of problem neither program has a proven lead.

## Rules that were already printed, and a desk that had cleared something else (2026-12-24)
For the federal rules we wanted chances as of today, half a year after the calendar came out. The first try gave a near certain chance to rules that had been printed in April and May. The calendar still listed them, and our filter for that only worked on the day a calendar appears. We saw it because we read the top of the list and looked rules up by name. 337 rules were taken out and the check on 24 past calendars was run again.

Reading names found a second one, after the first list had been stored: "cleared by the White House" could mean that an earlier proposal had been cleared, not the final rule we were asked about. That was so for about half of the 38 final rules marked as cleared. On past calendars it hardly changes the average error (0.1621 against 0.1615), for a single rule it can be as much as 55 points. The stored list was not touched. A second one stands beside it and 2027 will judge both.

An average can be fine while single answers are wrong. **Before a list goes out, read names from its top and check them by hand.**

The plan of the same study says 18 calendars. There were 19: 18 could be followed for a year, the newest for less than six months.

For the power plants we listed our worst misses by name and found a big gas plant in Ohio that we had been sure of and that "never started". It runs. When it opened, its one entry had been replaced by four with other numbers. 87 units had gone on like that. Joined up, the result did not change, but the test had already been run, so both versions are in the results. **Look at your worst misses by name before you believe them: some are mistakes in the data, not in the forecast.**

## A lead of 22% that shrank to 7%, and the hole behind it (2026-12-24)

Our aftershock model had 22% less error than our copy of the official method on the practice years. On the forecasts really issued in 2025 and 2026 it was 7%, with a range that touches zero, so the main claim failed. We first wrote that the agency simply picks calmer quakes. Then we counted the quakes for which the archive has no forecast: 16 of 83 had been followed by an equal or bigger one, against 1 of 193 with a forecast. The archive drops a forecast when a bigger quake follows, and a normal search does not say so. We had scored a record from which cases were removed because of what came later. On the complete record the lead is 15%, but that was a second look, so it stays a failed claim until 2027 decides. Lesson: before scoring an archive, ask what has been deleted from it, and why.

We then blamed every deletion on a bigger quake. The independent check found that about half were quakes that had turned out too small. [Finding 24](findings/24-aftershock-forecasts.md)

## "Better stars, more deaths": a headline we almost wrote (2026-12-25)

In deadly crashes between two cars the driver of the better-rated car lived in only 43%. It held on years we had not seen, so it looked like a finding. It was mostly pickups: heavy, and rated four stars partly because they roll over more easily. Without them it is 53%. Then the independent check showed that better-rated cars are also newer, and that this alone explains about half of what a star seemed to be worth. Lesson: a result can pass a clean test and still have the wrong explanation. Take out the most unusual group and look again before writing the headline. [Finding 25](findings/25-star-ratings.md)

## The list that forgets its failures, and three more slips (2026-12-25)

We wanted to learn from the list of federal grant forecasts how often they fail. Today's list said: hardly ever, 2 to 3%. Old copies of the same list said about 20%, because agencies delete forecasts that come to nothing. Our plan had named this danger, so it was caught before the exam. Then came the slips. Our rule for recognizing a renamed grant missed a common kind at the National Institutes of Health and called it a failure. Our draft counted requests for information as failed grants, and counted the same old entries again in every copy, which made a passed date look much worse than it is (71% instead of 40% not opened within a year for dates passed lately). The independent check found the last two. Lesson: compare an official list with an old copy of itself before you learn from it, and ask of every group whether its members are the thing you mean to count. [Finding 27](findings/27-grant-forecasts.md)

## 560 million dollars for a small fire (2026-12-25)

For wildfire costs we claimed that small first projections burst and big ones hold. It came out that way in practice and in the test. Then the independent check read the biggest projections one by one: seven of 100 million dollars or more had zeros too many, one of them 560 million for a fire that cost 0.6 million. They made the big fires look cheap. Without them the big ones overrun too, and half of that claim fails. We had looked at the largest overruns for typing errors, but not at the largest projections. **Look for slips on both sides of a fraction.** The same check showed that our "middle projection is exactly right" came largely from projections made when the bill was nearly known. [Finding 30](findings/30-wildfire-containment-dates.md)

## Better on average, worse at the peak (2026-12-25)

Our river forecasts beat the official ones by 12% over three years, and we had said that they are worse on fast rises. We had not looked at the one moment most people care about: the crest. An independent audit did, and our own recount with a different rule agrees: at peaks of two feet or more the official forecast is 5.8% closer, at four feet or more 8.5%. Most river days are quiet, and that is where our gain lives. An average over all days can hide a loss on the days that matter. New rule: every forecast is also scored on the days people would look it up for.
