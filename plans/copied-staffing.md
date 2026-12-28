# F410. Do nursing homes send in copied staffing days?
Written December 28, 2026, 10:33 AM Eastern, before any count. Seen so far: column names and four rows.

**Data.** The federal daily staffing file (Payroll Based Journal), every US nursing home, 2017 to March 2026: hours a day of registered nurses, practical nurses and aides, with the number of residents. Homes must report hours actually worked, from records that can be audited. The file feeds the staffing stars.

**Question.** Are there homes whose hours on one stretch of days are the same, to the hundredth of an hour, as on another stretch?

**What counts.**
- A "day" = the hours of registered nurses, practical nurses and aides, plus the administrative nurse columns, trainees and medication aides.
- An "odd" day = at least two of registered nurse, practical nurse and aide hours are above zero and not a multiple of a quarter hour. Homes that work or report in whole shifts repeat honestly, so round days never count.
- **Copied week** = 7 days in a row, all odd, with at least 5 different values among the 7, identical in every nurse column to 7 other days of the same home that start 7, 14, 21, 28 or any other number of days earlier in the same quarter (any lag from 1 to 84, stretches not overlapping). Longer runs are joined into one.
- Second kind: a copied stretch from another quarter of the same home. Third kind: the same 7 days at two different homes (same quarter or not).
- Control: the same count after each home's days are shuffled within the quarter by weekday kept: how often would 7 in a row come out by chance.

**What each answer means.** None or a handful: clean, and that is logged. Many: hours in those weeks cannot be records of what was worked, or the file was filled twice by mistake; the file cannot say which. Never "fraud", never a named private home in public.

**Also counted, if there are copies:** states, years, still in the latest quarter, homes with the same chain owner, whether the number of residents changed while the hours did not, share of the quarter copied, and the staffing stars the homes had. Second count by a separate helper with only these rules before anything goes public. Press and audit reports searched first: the inspector general's June 2026 audit (A-09-24-02005) looked at registered nurses in a sample, not at copies.

**First look (10:36 AM).** Kinds one and two: as good as none (2 runs of 13 and 10 days... see quarters.csv; a planted copy was found 5 of 5). Third kind: 54 pairs of different homes with the same hours on the same dates, in 25 of 37 quarters, 21 of them on every day of the quarter, almost always with different numbers of residents.
**Added before the wider count.** A pair counts when two homes (different federal numbers) have the same 8 nurse columns on the same date on 20 or more odd days of a quarter. "Whole quarter" = the same on every day both have. Then, not a test but a description: (1) whose numbers are they: compare the shared hours with each home's own quarter before and after (hours a day, middle of the four); the home that is closer than 10% while the other is more than 20% off is the owner, else "can't tell"; (2) hours per resident as reported in the copied quarter against the borrower's usual; (3) staffing stars where a dated copy of the provider file is on disk; (4) same owner chain or address (is it one home listed twice?).

**Added at 10:40 AM, after seeing five pairs (2025 Q3 to 2026 Q2) in the worker file.** The government also publishes worker-day rows (system numbers, no names), 2020 Q2 on. In all five pairs the rows are the same day, job and hours under two sets of numbers, and one home's numbers go on from the quarter before (65 to 97% of the hours) while the other's don't (0 to 6%). So the file can say whose workers they are.
**Rule from here on, for every pair with 20 or more same odd days from 2020 Q3 on:** share of a home's hours in the copied quarter worked by numbers that this home also had in the quarter before or after. Owner = 50% or more while the other home has under 20%; else "can't tell". Quarters in which the home is itself in another pair aren't used as neighbours. Expected if it is a wrong file: one clear owner in most whole-quarter pairs. If both homes keep their own numbers, they share staff for real and it is no mistake.
**The newest quarter (2026 Q2, on which the stars of October to December 2026 rest)** was fetched at 10:38 AM: two more pairs.

**Whose workers, older pairs (December 28, 2026).** Owners run over all pairs since 2020Q3. On the public list (80% of days or more) 35 pairs are from late 2020 on: clear in 30, unclear in 5; all five since mid-2025 clear, 25 of 30 before. Clear = at least 50% of the hours by workers known from the quarter before or after at one home and under 20% at the other.
