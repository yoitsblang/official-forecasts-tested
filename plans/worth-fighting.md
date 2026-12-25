# F324: They said no, or sent a ticket or a tax bill. Is it worth fighting?

Written December 25, 2026, 2:34 PM. Seen so far: names of the data sets and of their columns. No outcome.

## Question
Most people pay or give up. Of those who fight, how many win, how much do they get, and can the chance be told beforehand from what is known on the day (kind of case, amount, place)? For whom is it worth an hour?

## Data (all public, no key)
- **A. Insurance said no.** California's Independent Medical Review: every decision by outside doctors on a health plan's refusal since 2001 (data.chhs.ca.gov): year, diagnosis, treatment, kind of refusal, age group, sex, upheld or overturned. The text of the finding names the outcome and is not used for the forecast.
- **B. New York City parking and camera tickets** (nc67-uf89): kind, date, fine, status. Only tickets with a hearing decision count.
- **C. New York City tickets to homes and businesses** (OATH hearings, jz4z-kudi): agency, charge, amount, hearing result, penalty.
- **D. Property tax appeals in Cook County (Chicago):** first at the assessor (y282-6ig3), then at the Board of Review (7pny-nedm): year, class, township, value before and after, with or without an attorney.
Names, plates and addresses are in B, C and D: they are never asked for. B, C and D are counted on the city's server by group; no single row is loaded except D's values without names.

## Definitions
- **Win:** A: decision overturned. B: not guilty, or guilty with a lower fine (counted apart). C: dismissed at a hearing the person attended or answered. D: total assessed value lowered.
- **Saved:** B and C: fine less what was imposed; D: percent off the assessed value, middle of the winners.

## Split
Practice: decisions up to 2022 (B and C by the ticket's date, D by tax year). Exam: 2023 and later, opened once with claims written before.

## Forecast
Chance of a win from what is known on the day. A: tree model against the past three years' share by kind of refusal. B and C: past share by kind of ticket, does it hold in later years (rank correlation and squared error against one share for all)? D: by class, township and with or without an attorney.

## What could fool us
- **Who fights is not everybody.** People with a good case fight more. The share says how those who fought did, not how everyone would.
- A: cases the plan gave up before the doctors decided are not in the list, so the true chance is better.
- B: the data set is called "open" tickets; if dismissed ones drop out over time, wins are undercounted. Check: the share by age of the ticket.
- D: an attorney takes the cases that pay. Compare within class, township and value before saying that one helps.
- Rules differ by state. Connecticut has its own review of insurance refusals and its own boards for property tax; these numbers are a guide, not a promise.

## If it holds
A second page next to "Will it be on time?": "Is it worth fighting?" (chance, usual gain, deadline, first step), a public finding, and phone lines when a deadline is near. No legal advice: it says so.

## Practice, sources A and D (2:41 PM, December 25, 2026; decisions up to 2022 only)
Changes to the plan: the board marks people without an attorney as "Individual/Pro Se". The assessor's list starts in 2021, so its practice is 2021 and 2022. Tax year 2026 is not finished and stays out.
- **A.** 34,512 reviews 2001 to 2022, 14,074 since 2017: overturned 54% (47, 48, 52, 62, 61, 60 by year). Medical necessity 57%, experimental 45, urgent care 42. By treatment from 14% (physical therapy) to 92 and 95% (knee injections with hyaluronic acid, mammography); hepatitis drugs 86, residential mental health 79. Forecast, learned from earlier years, trees on kind, diagnosis, treatment, age group and sex, newer years counting more (0.6 a year), moved by the miss of the year before: 12.2% better than the last three years' share by kind of refusal; said and was agree within 9 points in every band.
- **D, houses (class 2-xx without condominiums).** Board of Review 2017 to 2022: without an attorney 57% won (336,806 appeals), with one 45% (911,528); in the same class, township and year 57 against 44%. Winners' value cut by 9.6 and 9.5%. (First written as 39%: 2022 and 2023 write the class as 20300 instead of 203, so condominiums of 2022 had slipped in. Found and mended before the exam; the claims below were not changed.) Assessor 2021 and 2022: without 25%, with 23%; same mix 25 against 21; cut 12 and 15%.

## Claims, sources A and D (written 2:41 PM, before the exam files were opened)
Insurance refusals, decisions of 2023 to 2026 (2026 as far as listed):
1. Overturned: 55 to 72%.
2. Medical necessity is overturned more often than experimental, by at least 5 points.
3. The forecast beats the last three years' share by kind of refusal by at least 7% in squared error, 95% range above zero.
4. In the tenth of cases with the highest chances at least 80% are overturned, in the lowest tenth at most 38%.
5. The order of treatments lasts: treatments with at least 60 cases in 2017 to 2022 and at least 40 since, rank correlation of the shares at least 0.6.
Houses in Cook County, tax years 2023 to 2025:
6. At the Board of Review, people without an attorney win 42 to 62%.
7. In the same class, township and year they win more often than those with an attorney, by at least 5 points.
8. Winners' assessed value falls by 7 to 12% (without an attorney, all winners together).
9. At the assessor, people without an attorney win 18 to 34%, and in the same class, township and year at least as often as those with one, less 2 points.

## Exam of A and D, opened once at 2:42 PM: all nine claims held (`exam_ad.json`)
1. Refusals overturned 67.7% of 8,237 (64, 66, 72, 70 by year). 2. Medical necessity 71.0, experimental 50.3. 3. Forecast 14.1% better (12.5 to 15.9). 4. Highest tenth 91.8%, lowest 29.6. 5. Rank correlation 0.75 over 37 treatments. 6. Board, alone: 58.5% of 205,377. 7. Same class, township and year: 58.5 against 43.5. 8. Cut 8.2%. 9. Assessor, alone 20.5%; same mix 20.5 against 17.1.
Not claimed, seen in the exam: drugs for weight control 87% of 1,474 (2023 to 2026: 90, 81, 92, 95); without them the share still rises from 61 to 68%. Expedited reviews take 5 days (middle), standard ones 21.

## Practice, source C (2:46 PM; tickets of 2017 to 2022)
"Won" = dismissed at the hearing office, "lost" = in violation or sustained; settled or paid without a hearing counts as neither, default = nobody came. 1,202,453 decided hearings, 36.5% won (42 to 33 by year); 893,041 defaults. Sanitation tickets about 60% won, buildings 27, food service 5, fire department 5. For a sanitation ticket lost at a hearing 114 dollars are imposed, for a default 228. Shares by agency and code learned from two years make the next year's squared error 23 to 27% smaller than one share for all; rank correlation about 0.9.

## Claims, source C (written 2:46 PM, before tickets of 2023 and later were asked for)
Tickets issued 2023 to 2025 with a decision:
10. Sanitation tickets are dismissed in 50 to 68% of the decided hearings.
11. Fire department tickets in at most 10%, buildings department tickets in 18 to 35%.
12. All tickets together in 28 to 42%.
13. More sanitation tickets end in a default than in a decided hearing, and a default costs at least 1.5 times as much as a lost hearing.
14. The shares by agency and code of 2021 and 2022 make the squared error at least 15% smaller than one share for all, and the rank correlation is at least 0.75.

## Exam of C, opened once at 2:47 PM: four of five claims held (`exam_c.json`)
595,901 decided hearings, 923,838 defaults.
10. **Failed, narrowly.** Sanitation tickets dismissed 49.4% (claimed at least 50).
11. Fire department 3.1%, buildings 21.1%. Held.
12. All tickets 32.5% (31, 32, 35 by year). Held.
13. Sanitation: 513,415 defaults against 161,073 decided hearings; a default costs 247 dollars on average, a lost hearing 93. Held.
14. Shares by agency and code: squared error 27.1% smaller, rank correlation 0.91. Held.

## Tried to break: "alone wins more often" (D)
Within six bands of assessed value (class, township, year and band alike): 58.6 against 43.3%. In every band and in all 37 townships people without an attorney won more often. What cannot be ruled out: attorneys file for whole lists of clients, also where little can be won.

## State at 2:50 PM
Private page "Is it worth fighting?" (`page_fight/`, built by `make.py`). Blind second count running. Source B (parking): the city's server is slow, one outcome at a time in the background; no claims yet.

## Parking left out (December 25, 2026, 2:58 PM)
The city's server gave no answer to the counts of parking hearings, even asked for one outcome at a time with 400 seconds of patience. No number was seen, no claim was made. Source B is left out of the study and the page.
