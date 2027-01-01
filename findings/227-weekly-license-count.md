# Connecticut counts 869,449 active licenses. About 17,800 of them are more than a year past their last day

**In plain words.** Every week Connecticut publishes [how many licenses are active](https://data.ct.gov/d/i74x-g8x3), from nurses to beekeepers. The count for January 1, 2027 is 869,449. We compared it with the [license register](https://data.ct.gov/d/ngch-56tr) it's made from. **50,253 of those licenses are past their last valid day, and 17,804 of them by more than a year.** For most jobs that changes very little. For a few it changes the whole picture.

![Share of the licenses counted as active whose last valid day has passed](img/weekly-count.png)

| License | Counted as active | Past their last valid day | Share |
|---|---|---|---|
| Casino class I employees | 8,206 | 6,997 | 85% |
| Honeybee registrations | 3,853 | 3,150 | 82% |
| Apprenticeship sponsors | 5,939 | 3,752 | 63% |
| Homemaker and companion agencies | 1,294 | 251 | 19% |
| Real estate brokers | 7,674 | 1,339 | 17% |
| Professional engineers | 14,601 | 1,173 | 8% |
| Registered nurses | 72,303 | 4,000 | 6% |

## Why it happens

Each entry in the register has a field called "active", and the weekly count adds up exactly those: the two agree for all 563 kinds of license. But the field stays on for 18,399 entries that the same register calls lapsed or retired. 1,907 honeybee registrations ended more than five years ago and still count.

## Being past the day isn't always wrong

- **Renewals take time.** About 19,800 of the 50,253 are marked "in renewal". Somebody who sent the form in on time may be allowed to go on working while the office handles it. That's most of the 4,000 nurses.
- **Some kinds may never get a new date.** Apprenticeship sponsors are marked "approved" and many of their dates are from years ago. It may simply not matter for them.
- **The state may mean something else by "active",** for example a file that's still open. The page doesn't say.

So we wouldn't say that 50,253 is the error. The clear cases are the 18,399 that the register itself calls lapsed or retired.

## If you use these numbers

Don't take the "active" field. Take every license whose last valid day (`expirationdate`) is today or later, and count the ones in renewal apart. We fell for it ourselves on January 1: two of our own pages were too high and are corrected ([nurse practitioners](224-nurse-practitioners-from-far.md), [trade contractors](226-trade-contractors.md)).

## What could be wrong

- **No date.** 124,831 of the counted licenses have no last day in the register. We can't say anything about those.
- 4,649 of the casino entries share one last day, October 31, 2023. That looks like one big change on the office's side; it doesn't mean that so many people left that day.
- We looked at one day. The weekly table goes back to November 5, 2026.
- The register is a copy from that morning. A renewal that arrived on the holiday isn't in it.
- We don't know how the office defines "active". We'll ask, and put the answer here.

We wrote four guesses down first, and all four held. Counted January 1, 2027, by a computer program with the help of AI, twice, the second time without seeing the first. The second count caught that our first table had taken licenses without a date for valid ones. [Plan, guesses and results](../plans/weeklycount.md).
