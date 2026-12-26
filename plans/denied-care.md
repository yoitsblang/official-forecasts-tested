# F333: "My health insurer said no. Will an outside doctor overrule it?" (registered December 26, 2026, before any outcome was tabulated)

Why: most people never appeal. If the chance of winning can be told from what was refused, people know when it is worth a letter.
Data: every Independent Medical Review decision of the California Department of Managed Health Care, 2001 to 2026 (42,749 rows, data.chhs.ca.gov, file of June 2026). Won = "Overturned Decision of Health Plan".
Seen before writing: columns, counts per year, category names, three opening sentences. No win rate.
Practice: report years to 2022. Exam, once: 2023 to 2026 (8,237 rows), each year forecast from earlier years only.
What may be used: only what the patient knows before the review: diagnosis and treatment group, kind of refusal, age band, sex, urgent or standard, and what was asked for (the first sentence of the text up to its first full stop, cut before any word of judgment). Never the days to review or the reasoning.
Leak check: a model that sees only the cut sentence must not carry words of the verdict; list its 40 strongest words and read them.
Rulers: (a) last year's overall share; (b) a table of treatment group x kind of refusal, last 5 years, shrunk; (c) ours. Log loss, whole-year blocks and rows resampled.
Limits known now: these are people who appealed, in one state, after the plan's own appeal. Plans may give in before the review, those cases are missing. The insurer's name is not in the file. A win share is not the chance for people who did not appeal.
Claims are added after practice and before the exam. Then a blind second count and attempts to break it.

## After practice (report years to 2022), before the exam
Model frozen: logistic, groups plus words of the request, half-life two years, C = .15 (`augur/denied.py`, `exam`). Verdict words that had slipped into the request ("documentation supports", "does not support") were cut in practice; the 140 strongest remaining words were read: names of treatments.
Practice, 2019 to 2022: 10.6% closer than the table, words add 1.7%, our odds run up to 8 points low because the win share was rising. Win share 25% in 2001, 60% in 2020 to 2022.
Claims for 2023 to 2026:
1. Ours is at least 8% closer (log loss) than the table, and closer in each of the four years.
2. The words of the request add at least 0.5% over the groups alone, range without zero.
3. Where we say 80% or more, at least 80% win; where we say under 25%, under 35% win.
4. The overall share won is between 50 and 68% in 2023, 2024 and 2025 each.
5. Still nearly always won, 80% or more: knee gel shots, hepatitis C drugs, face surgery for gender care, continuous glucose monitors.
6. Still mostly lost, 35% or less: power wheelchair or scooter, skilled nursing, physical therapy, opioid pain drugs, lipoprotein test.
7. Weight and diabetes shots win less than before (92% to 2022) but still 60% or more.
8. Treatment groups that won 85% or more in 2019 to 2022 (25 cases or more) win 75% or more again: plans keep refusing what they keep losing.
9. Inside the same treatment, women and men differ by 3 points or less.
