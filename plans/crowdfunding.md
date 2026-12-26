# F334: "The campaign is at 20% after a week. Will it make it?" (registered December 26, 2026, before any file was opened)

Why: people who ask the public for money on Kickstarter, and people who pledge, have to guess early whether a campaign will reach its goal. If it does not, nobody pays and nothing is made. Useful to a creator: what goal and what length, and when to give up or push.
Data: monthly crawls of public Kickstarter pages by Web Robots (webrobots.io, free download), April 2019 to December 14, 2026. Source searched in `research/FINDINGS.md`, all plans and `augur/`: never used before, so 2024 to 2026 is a fresh exam.
Seen before writing: the list of files and their sizes. No column, no outcome.
Privacy: the files name the people behind the campaigns. Name, profile, web address and picture of the creator are dropped when a file is read and never stored. No single campaign is shown in public as an example of failing.

## Questions
- **A. While it runs.** A campaign that was live on the day of a crawl: share of the goal pledged, share of its time gone, number of backers, goal in dollars, category, country, staff pick. Did it reach the goal? The outcome comes from later crawls only.
- **B. Before it starts.** From goal, length, category, country, month: the chance to reach the goal. By how much does the chance fall with a goal twice as high, inside the same category?
- **C. How much.** The final amount against the amount on the crawl day.

## Split
Practice: crawls up to December 2022 (outcomes seen up to the crawl of March 2023, only for campaigns that were live by December 2022). Exam, once: campaigns live in crawls of July 2023 to October 2026. The half year between keeps the two apart.

## Rulers
A: (a) reached if pledged share is at least the share of time gone, turned into a chance by practice; (b) a table of pledged share by time gone; (c) ours. B: (a) one share for all, (b) share by category; (c) ours. Log loss, whole campaigns resampled, each campaign once per question (its first live crawl).

## What could fool us
- **Missing outcomes.** A crawl may find winners again more easily than failures. Count how many live campaigns are never found finished, by pledged share. If more than 10% are missing, give the range with all missing ones failed and all reached.
- Canceled and suspended campaigns count as not reached.
- B must not be taken from finished campaigns in a crawl: failures may be hidden there. Use only campaigns first seen live, and say that campaigns canceled within days are missed (a campaign that lives longer is seen more often: weigh by 1 over the chance to be live on a crawl day).
- A goal is chosen by the creator: a low goal goes with other things. Compare inside the same category and also the same creator's own campaigns if a number without a name allows it.
- Money in other currencies: the file's own dollar rate.

## If it holds
Page "Will this campaign make it?", a public finding, and, only if the exam passes, sealed calls on live campaigns of the December crawl (public finding in January).
Claims are added after practice and before the exam. Then a blind second count.

## After practice (campaigns first seen live June 2019 to April 2021), December 26, 2026, before the exam
Two changes to the plan, both forced by the check for missing outcomes, both made before any exam outcome was seen:
- **Failures are hidden.** 28% of the live campaigns are never found finished, half of those with little money. Winners are: of 1,811 campaigns that started below 100% and were later seen live above it, 0.7% were never found; of all live ones above 100%, 1 to 2%. So "never found again" counts as not reached. From June 2021 to March 2024 the crawls are too small for that, so practice ends in April 2021 and the exam starts in April 2024.
- **Exam: campaigns first seen live April 2024 to June 2026**, outcomes up to September 2026. The only number looked at there: winners never found again are 4% in 2024 and 6 to 10% since. So the plain count is somewhat too low; a second way (found winners divided by the share of winners found, by quarter) is reported next to it.
Question C is dropped: the final amount of the missing ones is unknown.
Practice: 61,060 campaigns, 52% reached (a campaign counts by 1 over its time on the page). Ours 16.0% less error than the table of share by time (below 100%: 15.6), 47% less than "on schedule or not"; before the start 24% less than the share by category; said and came agree within 6 points in every band.

Claims for the exam (each year forecast from practice and from what had ended before that year):
1. 48 to 68% of all campaigns reach the goal.
2. While running, below 100%: ours at least 8% less error than the table, and less in each of the three years.
3. In every band with 300 cases or more, said and came differ by 8 points or less.
4. Before the start: ours at least 12% less error than the share by category.
5. At half time (40 to 60% gone): with less than 5% pledged under 3% make it; with 10 to 15% 4 to 20%; with 30 to 40% 38 to 62%; with 50 to 75% at least 78%.
6. A quarter or more of the time gone and under 10% pledged: under 6% make it.
7. The hidden failures: among campaigns first seen with 10 to 20% pledged, the finished ones that can be found show a share of winners at least 1.3 times the true one.
8. A goal twice as high goes with lower odds inside the same subcategory (log odds -.38 to -.16 per doubling).
9. Campaigns of 45 to 61 days reach the goal at least 12 points less often than those of 29 to 31 days.
10. Creators with a win before reach it at least 25 points more often than those without.
11. Against campaigns alike (subcategory, goal, length, creator's wins): started within 3 days of the first draft at least 6 points worse, after 30 to 120 days at least 3 points better.
12. US campaigns started from 6 to 11 AM New York time do at least 3 points better than those alike, from 3 PM to 11 PM at least 3 points worse.
None of 8 to 12 shows a cause.

## Exam, opened once December 26, 2026, 12:38 PM: twelve of twelve held (`exam.json`)
1: 60.6%. 2: 17.6% (16.6 to 18.6), by year 16.1, 18.6, 17.8. 3: 4.7 points at most. 4: 31.4%. 5: 0.8 and 1.6, 10.3, 49.0, 83.5%. 6: 1.5%. 7: 34.2 against 22.9%. 8: -.306. 9: 58.1 against 28.5%. 10: 48.0 against 85.5% and more. 11: -17.9 and -10.9; +4.6 and +7.4. 12: +4.3 and +6.6; -5.1, -7.1, -10.3.
## After the exam, not planned: do 8, 9, 11, 12 hold inside the same creator? (`tips.json`)
Goal yes (+6.6 per halving; after a win +2.9). Length, hour, weekday, preparation: no, in both periods. Without tabletop games (where 18% of the winners vanish) all the same.
Blind second count: same rule for the vanished, 65,518 campaigns, 57.5% (ours 57.5 unweighted), forecast 16.0% better than the table, preparation and hour vanish inside the creator. Its criticism is in public finding 41.
Forward test: `ledger/kick_20261214.json`, 1,813 campaigns; score after March 2027 (`python -m augur.kick get 2027 2027`, then `score`).
