# F343: Same job, same place: how much does the company decide, and does it last? (registered December 26, 2026)

Why: everyone who looks for a job asks what it pays. Averages by job and city are easy to find. What is missing: how far companies are apart for the same job in the same place, whether the well paying company of last year pays well this year too, and whether a company that pays one job well pays its other jobs well.
Data: US Department of Labor, LCA disclosure files (offers for H-1B and similar visas): company, job title, occupation code, place, wage level, wage offered, legal floor (prevailing wage). October 2021 to September 2026. Searched in `research/FINDINGS.md`, all plans and `augur/`: never used here.
Seen before writing: the list of files and their sizes. No wage.

## Unit
One certified full-time application, wage per year (lower end of the offer), cases counted once each. Cell = occupation code, county and state of the work place, wage level (I to IV), fiscal year. Company = employer number (FEIN) or cleaned name.

## Questions
- **A.** Spread: in a cell with several companies, how far is a top-quarter company above a bottom-quarter one? One random half of a company's cases picks, the other half measures.
- **B.** Does it last? Premium of the company this year (log wage against the cell, without itself) against last year's.
- **C.** Does it carry over? Premium for one occupation against the same company's premium for its other occupations.
- **D.** Forecast of an offer: by cell alone, by cell and company history, by title. Error, and share within 10%.
- **E.** The floor: how often is the offer exactly the legal minimum, by kind of company, and is that a lasting habit?

## Split
Practice: fiscal 2022 to 2024. **Exam, once: fiscal 2025 and 2026.** Rules fixed on practice.

## What could fool us
- Wage level is set by the employer's lawyer: test also without it.
- Base pay only. Bonus and shares are missing, and they are large at big tech firms.
- One application can cover many workers, and one company files hundreds alike: give results per company and per case.
- The mean of a cell contains the company itself: always leave it out.
- Picking the best is partly luck: always measure in another half or another year.
- These are offers to foreign workers. The law asks for the same pay as for others in the same job, but we cannot check that.

## If it holds
A page "What does this job pay here?" and a public finding. No names of private people are in the files used; contact names and addresses are dropped when loading. Claims after practice and before the exam. Then a blind second count.

## Fixed after practice (fiscal 2023 from 2022, 2024 from 2023), before the exam
- Company = cleaned name (the older files have no employer number). A company counts once in the comparison of a cell; "premium" = its mean log wage against the mean of the other companies (three or more), cells weighted by the root of the offers.
- "Without level" = occupation, county and year only. That is what a job seeker can know; it mixes in how senior a company hires. "With level" takes the seniority out, but the level also sets the legal floor.
- New since practice: the $100,000 fee of September 2025 for new visas may change who files in fiscal 2026. The claims are kept for both years all the same.
- Occupation codes changed in fiscal 2022 to 2023, so forecasts for 2023 cover fewer offers.

## Claims (exam: fiscal 2025 and 2026, each must hold). In brackets: 2023, 2024
1. Same job, place and level: a top-quarter company offers 18 to 29% more than a bottom-quarter one, measured on the other half (24, 24).
2. Without the level 38 to 60% more (46, 50).
3. Order of companies this year against last year: with level .62 to .80 (.70, .70), without .75 to .89 (.82, .83).
4. Without level: last year's top quarter is 15 to 25% above the others this year, and 89% or more of them are above; of the lowest quarter 9% or fewer are above (19, 20%; 94, 93; 4, 4).
5. The same among people new to the company: order .70 or more (.80, .79).
6. By exact job title and county: order .62 or more, last year's top quarter still 8% or more above (.70, .71; 11, 12%).
7. It carries over to other kinds of work: order .42 or more, and 77% or more of the companies that pay their other kinds best are above here too (.54, .55; 84, 85).
8. Guessing an offer without the level: company and title take 18% or more off the mean error of "job and place", and 38% or more are within 10% (24, 29%; 45, 46).
9. Exactly the legal floor (within half a percent): 30 to 48% of the offers; companies that depend on visas at least 20 points more often than others (39, 39; 31, 30 points).
10. It is a habit: of the companies with half or more at the floor last year, 65% or more of the offers are there again; of those under a tenth, 13% or fewer (75, 78; 8, 8).
11. Two years later, without level: order .70 to .86 (.79).
