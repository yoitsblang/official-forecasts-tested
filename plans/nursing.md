# Which nursing homes will hurt someone in the next year? The government's stars against nine years of daily payroll
Written 2026-12-23, 03:01 Eastern, while the files were downloading. Seen before writing: file names and sizes, column names, and how many citations there are per year. No staffing number had been linked to any citation.
An older try (F189, 2026-12-21) lost to the star rating: it used only the homes' own citation history and today's stars. This one uses the daily hours.

## Data (all public, all about homes, none about people)
- Daily nurse hours and residents of every home, 2017 to March 2026 (Payroll Based Journal, data.cms.gov), about 14,500 homes a day.
- Health citations with date and severity: the November 2026 file plus every older copy the Internet Archive has (2021 to 2026), joined. Harm = level G or worse ("actual harm" or "immediate jeopardy").
- Star ratings as families saw them on the day: older copies of the government's provider file (Internet Archive).

## Part A. The holidays (counting only, no test)
- For every home and every Christmas 2017 to 2025: hours per resident on 25 December against the same weekday in the other weeks of November and December (Thanksgiving week and the last ten days of December left out). Same for Thanksgiving, New Year's Day, Easter, Mother's Day, 4 July, Labor Day, Super Bowl Sunday and the rest of the calendar. Homes with no registered nurse at all that day. Which day of the year has the fewest nurses per resident.

## Part B. Does Christmas give a home away?
- Question: among homes in the same state with the same usual staffing, is a home that lost more staff on Christmas more often cited for harm in the 12 months after that number became public?
- Christmas Day ratio (hours per resident on 25 December over the same weekday's usual) for 2021 to 2024, known in May of the next year; outcome June to May. Model: logistic, with state, size, usual total hours, usual nurse hours, weekend ratio, year; the Christmas ratio added.
- Placebo: the same with 20 ordinary days of the same quarter (same weekday, no holiday week). **Pass: the effect of Christmas has a 95% range (homes resampled) clear of zero in the expected direction AND is larger than on at least 19 of the 20 placebo days.** If ordinary days do as well, Christmas is nothing special and that is what we say.

## Part C. The forecast against the stars
- As of 1 August of a year: chance that a home is cited for harm (G or worse) in the next 12 months. Second outcome: immediate jeopardy (J, K, L).
- What may be used: payroll quarters that ended at least 120 days before; citations at least 75 days old; nothing later. Learns only from earlier dates whose 12 months were over.
- Choices are made on 1 August 2023 only (12 months to July 2024). **Then one look at 1 August 2025 (12 months to 31 July 2026).** All homes with payroll in the last known quarter and a star rating that month.
- Rivals, all as published in July 2025: overall stars; the government's own finer number under the stars (total weighted health survey score); all its published ratings and scores together in a simple formula fitted on the earlier dates; "cited for harm in the last three years"; the abuse icon and the special focus list.
- **Primary number: of two homes in the same state, one later cited for harm and one not, how often is the right one ranked riskier (same-state AUC).** That is the choice a family makes, and the stars are curved within states. Also: share of the harm found in the riskiest tenth, average precision, whether the chances can be read as they stand, immediate jeopardy alone.
- **Pass: ours beats every official number, including the fitted formula, on the primary number, 95% range above zero (counties resampled).** Ours without the daily payroll is reported beside it, to see what the payroll is worth; ours with the stars added too.
- What would make a win hollow, to be checked after: states where inspectors cite more; homes inspected more often; homes that closed; harm found only through complaints; a placebo with the payroll swapped between homes of the same state.

## Part D. Live
- If C passes: chances for every home for 2027 sealed in `ledger/world2027/` beside today's stars. Single homes are never named in public.

## Limits known now
- A citation is what an inspector found and proved, not every harm. States differ a lot. Hours are what homes report from payroll; they do not say who was at the bedside.
- Not advice about a home. A family should visit, and read the inspection reports.

## Choices after the practice round on 1 August 2023 (written before the exam)
- Practice, same-state ranking: ours 0.685, the government's formula of everything 0.6445, its weighted score 0.646, overall stars 0.634, ours without payroll 0.680, payroll alone 0.630.
- Main forecast for the exam: half simple formula, half small trees (8 leaves, 400 trees), without any star inside. The rival formula gets the same treatment on the government's numbers. Main rival = that formula.
- The copies of the government file for 2023 and early 2024 are from February 2023 (the archive has no later one until 2025); on the exam date it is the July 2025 copy, one month old.
