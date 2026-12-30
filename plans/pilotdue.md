# F567 Do New York's tax-break projects pay their towns and schools what they promised?

Written 05:02 AM, December 30, 2026. Seen before: the column notes, the number of rows, and one row (a law school with zeros everywhere). **Not** seen: any amount due or paid.

**Why.** A company that gets a property tax break through an industrial development agency (IDA) usually signs a deal to pay part of the tax anyway, called a PILOT. The money belongs to the
county, the town and the school district. Every agency reports each year what each project should have paid under its deal and what it did pay. The state comptroller's yearly report
(2026 edition, read before) adds up the tax breaks and the payments, but doesn't compare due and paid. Single audits did (Glens Falls 2015, Niagara County 2023), one agency at a time.

**Data.** data.ny.gov 9rtk-3fkw, 34,348 project-years, eight fiscal years, last changed December 1, 2025. Four debt schedules (f7ju-wpvk, vfju-zm9q, dtk8-znku, utc6-v4cn).

**Rule reader.** The notes of these tables say how some columns are worked out. Each such rule is taken word for word and worked out again:
total due = county + local + school due; total paid = county + local + school paid; net exemptions = total exemptions less total paid; total exemptions = property, mortgage and sales tax
exemptions added up; debt at the end = start + new - retired; debt at the start = last year's end.

**Counts.** Practice: fiscal years that end 2017 to 2020. Everything odd is read by hand there and the rules fixed. Exam: fiscal years that end 2021 to 2024, opened once.
A project-year is **short** when the total paid is more than $1,000 and more than 5% under the total due. Short sum = due less paid over short rows. Counted per year, agency and kind of receiver.
What could make a row look short without a dollar missing is looked for: paid in the next year (more paid than due then), a typing mistake (a digit too many, due equals another column), a payment
booked under another receiver, a project that ended, an appeal or a new deal.

**Guesses, our record beside each.** (exam years)
A. Every one of the four calculated columns agrees in at least 98% of the rows. (share: 57)
B. Paid is at least 95% of due, all agencies and years together. (share: 57)
C. Fewer than 10% of the project-years with a payment due are short. (share: 57)
D. The ten largest short rows make up at least half of the short sum. (size "at least": 31)
E. Of the projects short in one year, fewer than half are short the next year too. (share: 57)
F. Debt at the start equals last year's end in at least 90% of the pairs. (share: 57)

**Limits.** The agencies report these numbers themselves, and the table isn't audited. Short means "reported paid is under reported due", never "owes" or "didn't pay". No company or project
is named outside. An agency can be asked about its own rows.

## Practice (2017 to 2020), read before the exam was opened (05:02 AM, December 30, 2026)
17,331 project-years. The four calculated columns agree in every row, the debt formula too, and the debt chain in 99.5 to 100% of the pairs: the system works them out itself, so
they can't be wrong and say nothing about the typed numbers. Paid 99.4 to 99.9% of due. 166 short rows, $2.4 to 4.4 million a year. By hand: in most a whole receiver shows zero, often only the school;
some repeat for years (a deal in dispute, a closed plant); 8 of 146 were overpaid by the same amount a year later; one row carries another project's paid sum. Rules stay as they are.
Added before the exam: for each short row, which receivers show zero, and whether the paid sum stands in another row of the same agency and year.

## Result, first part (05:03 AM, December 30, 2026)
Exam 2021 to 2024: 17,017 project-years, 12,277 with a payment due, $3.52 billion due, $3.50 billion paid.
- **A held:** all four calculated columns agree in every row. **B held:** 99.5% paid. **C held:** 119 short rows, 1.0%. **D held:** ten rows make up 78% of the short sum ($20.9 million).
- **E held:** 16 of 70 short projects were short the next year too. **F held:** 99.5% or more.
- Three short rows are typing mistakes beyond doubt, seen against the same project's other years (one digit too many, one number cut): $4.9 million of the $20.9 million. The largest single row is $8.6 million.
- 97.6% of the rows show exactly the same sum as due and paid, and 52 of 101 agencies never show a difference. Some may write the bill's sum into both columns. Then the table would not show a missed payment.

## Second part, planned after the first and before any count of it: the digit test
A project is reported eight years in a row, so a slipped digit shows against its own years. For each money column and the job counts: take a value whose neighbors before and after agree with each other within 30%, and that lies
at least 3 times above or below both. It is a **digit slip** when taking out, adding or doubling exactly one digit, or moving the decimal point, brings it to within 10% of the neighbors' middle. The same search on values
shuffled between projects of similar size shows how often chance does that.
G. At least 20 digit slips in 2018 to 2023. (count "at least": 45)
H. In money, they change the sum of all exemptions by less than 1% in every year. (share: 57)

## Result, second part (05:13 AM, December 30, 2026): the digit test failed
- 430 odd values in 2018 to 2023, 135 of them "digit slips" by the rule above. **G's number is met (at least 20) but it means nothing, so it counts as a miss:** shuffled values pass the rule just as often (34% against 31%).
- **My first shuffle was not the one planned** (it mixed projects of all sizes). A fairer one, designed after seeing the first, keeps each value's size and changes its digits: 96 real against 98.7 by chance within 10%, 27 against 23.4 within 1%, 14 against 14.3 within 0.5%. No tolerance separates slips from luck. The reason: a six-digit number has about 60 one-digit neighbors, so one of them is nearly always close.
- **H held:** these values move the yearly sum of exemptions by 0.3% at most.
- The 430 odd values stay what they are, jumps for one year. Why they jump is not known, and no list of them goes anywhere.

**A sharper test, thought of after this failure (exploratory, no guess made before):** due and paid in the same row, exact to the dollar. Of 1,131 cells where the two differ, 8 turn into each other by exactly one digit; with the same sizes and random digits 0.5 do (never more than 4 in 200 tries). These are the only cells worth a question; the Authorities Budget Office was asked about them on December 30.
**Lesson:** "one digit away from about the right size" is no evidence. "One digit away from the exact other number" is.

## Blind count G300 (05:21 AM, December 30, 2026)
Own code, only the rules known: 17,017 rows, $3,515.4M due, $3,496.2M made, 99.46%. 122 short rows (it was told a cutoff of 2% by mistake; the plan's 5% gives 119), $20.9M, ten largest 78%, 16 of 67 short again. The 8 exact one-digit cells are found again (0.1 to 1.0 by chance).
Exactly equal: 97.0% by its reading, 97.6% within a dollar or so by mine. Duplicates ($0.53M), projects under two agencies, blanks and odd fiscal years barely move the share. There is no version field, so corrected rows can't be tested; eight agencies are missing in 2024.
**Better wording, taken over:** "agencies reported payments equal to 99.5% of what they reported as due", never "companies paid 99.5%".
