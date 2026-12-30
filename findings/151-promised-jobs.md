# Three in ten finished tax-break projects in New York reported the jobs they promised

**Counted December 30, 2026.** Companies that ask a local industrial development agency in New York for a tax break write down how many jobs they expect to create. Every year the agency then reports how many jobs the project has. The state comptroller adds these up each year. We looked at something the yearly totals don't show: the projects whose tax break ended, and whether the last report reached the first promise.

**From 2021 to 2024, 663 projects that had promised at least 10 new jobs came to their last year. 205 of them, or 31 percent, reported at least that many.**

![Finished projects by size of the promise: reached, below the promise, and zero jobs reported](img/ida-jobs-promised.png)

## The numbers

| Jobs promised | Finished projects | Reached | Reported zero jobs |
|---|---|---|---|
| 10 to 49 | 453 | 34% | 35% |
| 50 to 99 | 104 | 21% | 40% |
| 100 or more | 106 | 25% | 40% |
| All | 663 | 31% | 36% |

- The four years before look the same: 31 percent of 818 projects from 2017 to 2020.
- The projects promised 54,844 jobs together and reported a net gain of 18,705.
- **There is an early sign.** Projects that had at least half of the promised jobs two years before the end reached the promise 48 percent of the time. For the others it was 8 percent.

## Why zero may not mean zero

241 of the 663 projects reported zero jobs in the last year. That can mean that the business closed or was sold. It can also mean that nobody filled in the number any more once the tax break was over. For 153 of the 241 the report of the year before still showed jobs. If we use that earlier number for them, 41 percent of all projects reached the promise instead of 31.

So the fair range is three to four in ten. Among projects that did report jobs in the last year, it is about half.

## What this doesn't say

It doesn't say that a company broke a deal. The first number is an estimate, some projects were cut short, and the rules for paying back a tax break differ from agency to agency. The job numbers come from the project owners; the [comptroller's 2026 report](https://www.osc.ny.gov/files/local-government/publications/pdf/ida-performance-report-2026.pdf) says it doesn't verify them. And nobody can tell from this table which jobs would have come without the tax break.

Older audits point the same way. In the 2025 audit of one agency, 8 of 15 projects had missed their job goals.

## How we did it

Six guesses were written down before we looked at the job numbers for 2021 to 2024. Five held. One was wrong: we thought that sudden one-year jumps in single projects would move the statewide total by 3 percent or more. The most they moved it was 0.9 percent.

A separate AI agent counted everything again from the rules, without seeing our numbers, and got the same.

The table is [Industrial Development Agencies' Project Data](https://data.ny.gov/d/9rtk-3fkw). The plan is in [`plans/idajobs.md`](../plans/idajobs.md), the program in [`code/augur/idajobs.py`](../code/augur/idajobs.py). "Reached" means that the reported net change in jobs is at least the original estimate of jobs to be created. No company or agency is named here.
