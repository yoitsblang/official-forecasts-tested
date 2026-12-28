# Connecticut paid small businesses to keep and add jobs. For 355 awards from before 2019 the check is still "pending"

**Found December 27, 2026.** Connecticut's Small Business Express program gave small companies grants and loans. In return they promised a number of jobs and had to [keep them for 24 months in a row](https://portal.ct.gov/-/media/decd/business-development/05_funding_opportunities/exp-procedures-and-guidelines-2012-updated-11-26-2019.pdf). Then the state checks. If the jobs aren't there, the interest rate goes up or money has to be paid back. The state's [own list of awards](https://data.ct.gov/d/xnw3-nytd) says how each check ended.

![Small business awards by year of contract: check finished or still pending](img/open-job-checks.png)

## What the list shows

The list runs to June 30, 2025. By then:

- **355 awards signed before 2019 are still marked "pending".** That's $62.5 million. The newest of these contracts was six and a half years old.
- **168 of them were signed before 2017**, for $29.2 million.
- **Of the awards signed in 2016, 2017 and 2018, more than half are pending:** 286 of 526.
- **354 of the 355 show no result at all:** no jobs counted, no penalty, no loan forgiven. One has a count and a penalty and still says pending.

The state's auditors saw the problem in a small sample. In a [2024 report](https://wp.cga.ct.gov/apa/wp-content/cgacustom/reports/FullReports/Economic%20and%20Community%20Development,%20Department%20of%20FULL_20240402_FY2020,2021,2022.pdf) they looked at 19 projects and found no check in 11. They also wrote that finished checks in this program came to 211 in fiscal 2020 to 2022. [Three years earlier](https://wp.cga.ct.gov/apa/wp-content/cgacustom/reports/Economic%20and%20Community%20Development,%20Department%20of_20210331_FY2017,2018,2019.pdf) it was 756. The department agreed that some checks aren't done on time. What we add is the size of the pile.

## Why it matters

When the state does check, about one in three misses. That part isn't new, the department [prints it every year](https://portal.ct.gov/-/media/decd/research-publications/annual-report/fy-2025-annual-report-final.pdf) (table 32: 442 of 1,435 in 2025). The same table says companies reached 112% of the promised jobs. That's the sum: extra jobs at one company make up for missing jobs at another. In the public list, over all programs, the sum comes to 105%. Count each award only up to its own promise and it's 92%.

## What this does not show

- **Not that these companies broke a promise.** The list doesn't say either way. For 42 of them it has a later headcount from a survey, and 28 of those are at or above the promise.
- **Not that the state forgot.** The list doesn't say why a check is pending or when it was due. A contract may have been changed, or a finished check may not have been typed in. We found no rule that moved the deadlines for everyone, but we can't rule it out.
- **Not that money is lost.** Two thirds of the $62.5 million is loans, which get paid back.
- **Not that these are all new jobs.** Over all programs, three quarters of the promised jobs already existed and only had to stay.
- We asked the department. Its answer will be added here.
- We name no company.

## Added December 28, 2026

**Most of what was open in 2023 is still open.** The web archive has a [copy of the first 1,000 lines](https://web.archive.org/web/20230610145113/https://data.ct.gov/resource/xnw3-nytd.csv) of the list from June 10, 2023. We found 989 of them again. In 2023, 278 of those said pending. Today 214 still do, 44 have become "met", 19 "not met", and one company was dissolved. Those lines are the first 1,000, not a random sample.

**The job period is over for all of them.** The department's [instructions from 2018](https://portal.ct.gov/-/media/decd/ofr/job-evaluation-instructions-jef-instructions.pdf?rev=1dab5f23944b4d14bdcd15216a3d7118&hash=7698CE329F4888CE5B70C69D2F44391D) give a company at most 36 months from the contract date to add the jobs and keep them. Counting the later contracts too, 406 Small Business Express awards are pending, $73.4 million. The newest is from June 2021. That's the company's time, not a deadline for the state, and a contract that was changed later could run longer. The state did finish nearly all of the early ones: of the awards from fiscal 2012 to 2015, 45 of 1,224 are open.

A second Claude counted this part too, from the raw files and the rules, and got the same numbers. Code: [`decdjobs.py`](../code/augur/decdjobs.py), numbers: [`decdjobs_summary.json`](../results/decdjobs_summary.json).

**Second count of the first part.** A separate Claude got the raw list and the rules, not our code or results. It got the same numbers, and the careful wording above is its doing.

Code: [`ctjobs.py`](../code/augur/ctjobs.py). Plan with all changes: [plan](../plans/open-job-checks.md). Numbers: [`ctjobs_audit.json`](../results/ctjobs_audit.json).
