# A state budget line that ran over runs over again the next year, until a new budget is written

*December 29, 2026. Public budget books only. Counted twice, the second time by a counter who didn't see our numbers.*

Connecticut writes its budget for two years at a time. We compared twelve years of it, line by line, with what was really spent: fiscal 2014 to 2025, about 430 lines of the General Fund.

![How often a budget line that ran over did so again](img/budget-lines.png)

## What we found

- **Inside a two-year budget, 65% of the lines that ran over in the first year ran over again in the second.** The middle one of these lines got no raise at all for the second year.
- **When a new two-year budget came in between, about 31% ran over again.** The middle line got about 8% more.
- Lines that had not run over did so the next year in only 6% of cases. Among lines of $1 million or more it is about 10%.
- **Hardly any line runs over almost every year.** We expected at least ten. There are three, all in the Department of Mental Health and Addiction Services: outside professionals, workers' compensation and general expenses.

So an overrun in year one is a fair warning for year two, and the second-year budget usually doesn't react to it.

## The line for outside doctors

The clearest case is called Professional Services. It pays for contracted doctors and nurses, among others. It ran over in 11 of 12 years.

| Fiscal year | Budget | Spent | Over |
|---|---|---|---|
| 2014 | $11.8 million | $13.0 million | 11% |
| 2015 | $11.8 million | $12.4 million | 5% |
| 2016 | $11.5 million | $12.2 million | 6% |
| 2017 | $10.6 million | $11.5 million | 8% |
| 2018 | $11.2 million | $13.2 million | 18% |
| 2019 | $11.2 million | $13.3 million | 19% |
| 2020 | $12.9 million | $12.9 million | 0% |
| 2021 | $12.9 million | $18.5 million | 43% |
| 2022 | $14.4 million | $20.1 million | 40% |
| 2023 | $14.4 million | $21.0 million | 46% |
| 2024 | $16.4 million | $26.3 million | 60% |
| 2025 | $16.4 million | $23.7 million | 45% |

Together: $155.5 million budgeted, $198.0 million spent.

The legislature's budget office gives the reason: contracted doctors and nurses fill in while the department looks for staff. Part of the money is therefore a swap, because unfilled jobs leave money over in the line for staff pay. Put together, the two lines ran over in only three of the twelve years.

**The current budget has already reacted.** It sets this line at $23.4 million for both 2026 and 2027.

## What we don't say

- **Not that anyone broke a rule or wasted money.** "Over" means more than 2% and more than $250,000 above the budget as first printed. During the year money is legally moved between lines or added by the legislature.
- **Not that the state as a whole overspends.** Total General Fund spending was below these printed budgets in nine of the twelve years and above them in 2019, 2024 and 2025. The printed amounts are before required savings.
- **Not why each line ran over.** Raises, for example, are often budgeted in one central place and then moved to the departments.
- The 31% leans on one step, 2023 to 2024. Without the overruns of 2023 it would be 23%, which makes the gap larger.
- Lines that were renamed are left out, unless only the spelling changed.

## How it went

The rules and four guesses were written first. One held: lines that ran over are far more likely to do it again. Three failed, among them that the prison department runs over in most years. It did in five of twelve. The difference between the first and second year was not one of our guesses. We saw it in the data, and the second count confirmed the numbers. Our own first count also had a mistake in matching long account names, which we fixed before the second count began.

CT Mirror [reported in July 2025](https://ctmirror.org/2025/07/15/ct-budget-cap-underfunding/) that the budget knowingly set too little aside for the health benefits of state workers and retirees. That is about single large items, not about how often lines repeat.

The [rules and results](../plans/budget-lines.md) and the code ([reading and matching](../code/augur/overbudget.py), [tests](../code/augur/overbudget_test.py)). Data: [budget books of the Office of Fiscal Analysis](https://www.cga.ct.gov/ofa/allreportsdocs.asp). If you see a mistake, please open an issue.
