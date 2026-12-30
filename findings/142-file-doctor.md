# 1,870 public tables, read for typing mistakes

*December 29, 2026*

Governments publish thousands of tables. Some contain slips: a year pasted twice, a row that slid down, a number with a digit too many. People find them by luck. We built a search that reads every table on a website, and we also measured **how many mistakes it misses**.

![How many hidden mistakes the search finds, by kind](img/file-doctor.png)

## What we found

| Website | Tables | Mistakes that both readers confirmed |
|---|---|---|
| Connecticut | 543 | 20 |
| New York State | 786 | 13 |
| CDC, the federal health agency | 541 | 4 |

That is 37 in 1,870 tables. Public tables are cleaner than one might fear. But some of the 37 are large. In one table a whole year was a copy of the year after it, and many states held another state's number. In another, a dozen lines stood one place too low.

**The typical causes are small.** Two lists were sorted by slightly different alphabets ("St." and "Saint"). A subtotal was pasted into the middle of a column and pushed everything below it down. Last month's block was copied and not replaced.

We have written to the offices that keep the tables. We name no table here until they have had time to look. One Connecticut case was already public: [the grants to towns that start with "East"](140-town-grants.md).

## How we know what we miss

Before the real search we hid mistakes in real tables and counted how many were found.

- A total that no longer fits its parts is found nearly always.
- A period pasted twice, a missing period and two exchanged digits are found 8 or 9 times out of 10.
- A number ten times too large is found about half the time. Real life has jumps too.
- Rows that slid or were exchanged are found only 2 or 3 times out of 10.

The rates were nearly the same on all three websites, with the same program and no change. From them we estimate that about 10 more mistakes of these kinds are still hidden in Connecticut's tables (4 to 17). That is a lower guess, because real mistakes are messier than the ones we planted.

## A second idea: whose number is this?

The worst case above raised only a small alarm. So we wrote a different test. It doesn't ask whether a number looks odd. It asks whether exactly this number stands **under somebody else's name in another period**.

On blocks of rows that slid to the neighbor it finds about twice as many as the first search in the two states' tables (59 and 69 of 100 instead of 30), and about the same at the CDC. It also found a month that was a complete copy of the month after it. The first search had raised no alarm there.

It has a price. In 9 of 12 tables with an alarm nothing was wrong.

## What went wrong

- We wrote down thirteen guesses before the three searches and the second test. Nine held and four failed. We expected to find 60 of 100 tenfold mistakes and found 57. We expected at least 80 of 100 slid blocks and got 39 to 69.
- Most alarms are false: about half in Connecticut, more elsewhere. The pandemic, a flood or a new rule can look like a typing mistake. A person has to read each one.
- The first reader passed over some New York cases too quickly. A second reader, a separate AI agent that saw only the rules and the alarms, found six more that it was sure of. They are not in the 37.
- The second reader also saw five mistakes that had raised no alarm at all.

**Limits.** Only tables with 20 to 60,000 rows were read, and only for seven or eight kinds of mistake. A typing mistake is not misconduct, and none of these cases suggests it.

The plans are in [`plans/file-doctor.md`](../plans/file-doctor.md) and [`plans/neighbor-test.md`](../plans/neighbor-test.md), the programs in `code/augur/filedoctor.py` and `code/augur/neighbor.py`.
