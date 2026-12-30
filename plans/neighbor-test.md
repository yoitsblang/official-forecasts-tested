# F522. The neighbor test: whose number is this?

Plan written 07:28 PM, December 29, 2026, before the test was run on any table. It follows the file doctor (F514).

**Why.** In a federal table of yearly payments to states the numbers of one year turned out to be next year's numbers, one place too low from Georgia down. The file doctor raised only a small alarm there (three rows), because it asks "does this number look odd?". This test asks another question: **is this exact number standing under somebody else's name in another period?** An exact match of many digits needs no idea of what is normal.

**Rule.** For every table of units by time and every pair of periods: count the units whose number in one period is, digit for digit, the number of ANOTHER unit in the other period.
- Only telling numbers count: at least 4 digits that are not zeros at the end, and found only once in each of the two periods.
- Two units that also share their number inside one period are the same thing under two names and don't count.
- An alarm needs at least 4 such units.
- Periods compared: all pairs up to 40 periods, else 1, 2, 3 and 12 apart.

**Tables.** The tables already downloaded for F514: Connecticut, New York, the health agency CDC. The practice half (same split as F514) may be used to repair the rule. The exam half is opened once after a commit.

**How good is it?** In every table a block of 4 to 12 units is overwritten with the previous period's numbers of the unit one place above, 20 times. Share found, beside the file doctor's own searches on the same planted slips.

**What could fool it.** Rolling or lagged tables, rankings, tables whose unit name holds the date, units that swap names. Every alarm is read by hand.

**Guesses, with the chance from our own record**
K. In the exam half at least 1 real slip that F514 didn't find. (first, count, at least: 42)
L. Planted blocks: found in at least 80 of 100. (first, share: 55)
M. Fewer than 3 false alarms per 100 tables in the exam half. (first, share: 55)
That table is where the idea came from and counts for none of them.

## Repair after the first practice run (health agency, practice half only)
1,465 alarms in 23 of 105 tables, all of them chance: in a table with thousands of units, four-digit numbers meet by accident, and then the two units are any distance apart. A pasted block moves many units by the same step. The rule now also asks that at least 4 units are off by the same step of 1 to 12 places, in the table's own order or in alphabetical order. Nothing in the exam half had been looked at except the payment table.

## Practice half after the repair
Alarms: health agency 12 in 1 of 105 tables, Connecticut 0 in 115, New York 21 in 2 of 101. Planted blocks found (mean over tables): 42%, 52%, 66%; the file doctor's own searches on the same blocks: 40%, 34%, 38%. Rule unchanged from here. The exam half is opened next, once.

## Exam half, opened once (written 08:02 PM, December 29, 2026)
Alarms: health agency 13 in 2 of 137 tables, Connecticut 52 in 2 of 90, New York 43 in 8 of 121. Every table was read by hand.

- **Real.** The payment table (where the idea came from, counts for nothing). Connecticut town grants, the "East" towns (already found by F514, counts for nothing). **New York, a monthly table by county: one month is the same as the month after it in all 64 rows and both columns.** [Name left out here until the office has answered.] Between any other two neighbouring months since 2024 at most 8 of 64 dollar amounts agree. The file doctor raised no alarm for it. A second reader who went through the file doctor's New York alarms noticed the same thing by eye, independently.
- **False.** Weekly vaccination tables (interval widths move by a week), an age group spelled two ways, and seven New York tables: households and recipients of aid by district and month (three tables, thousands of small numbers that meet by chance), jobless rates by area (rounded numbers), lobbying retainers (round sums), subway indicators, power rates whose customer groups got new names.

| Guess | Said | Result |
|---|---|---|
| K. at least 1 real slip F514 didn't find | 42 | **held** (1, the benefit months) |
| L. planted blocks found in 80 of 100 | 55 | **failed**: 39, 59 and 69 of 100 (mean over tables). The file doctor's own searches: 36, 30 and 30 |
| M. fewer than 3 false alarms per 100 tables | 55 | **failed**: 90 false alarms in 9 of 348 tables. Counted by table it is 2.6 per 100, but that isn't what was written |

**What it is good for.** On blocks that slid to the neighbour's row it finds about twice as many as the older search in the two states' tables, and no more in the health agency's. It needs a person to read what it says: in 9 of the 12 tables with an alarm nothing was wrong.
