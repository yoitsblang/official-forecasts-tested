# EPA's file says 318 Connecticut water systems still owe a list of their lead pipes. The same file shows a hand-in date for 315 of them

**Found December 28, 2026.** Every water system that serves homes, schools or workplaces all year had to list what its service pipes are made of by October 16, 2024. That's how lead pipes get found. In [EPA's drinking water file](https://echo.epa.gov/tools/data-downloads/sdwa-download-summary) a third of Connecticut's systems still have an open violation for it. That's the highest share of any state. We wanted to know who they are, and found something else.

![Open violations and hand-in dates in Connecticut](img/lead-inventories.png)

## What we found

- Connecticut has 950 such systems. **318 have an open violation for the list, and 315 of those have a hand-in date in another table of the same file.** The state has since confirmed what that date means (see below).
- Half of the lists had come in by February 26, 2025. The file is from the end of September 2026, so most of these cases have been open for well over a year after the list arrived.
- 8 of the 315 dates are on or before the deadline.
- 86 of the systems are schools or day cares. All 86 have a date. In EPA's file they carry an open violation marked "health based".
- There is a second, purely clerical violation for not reporting the list. It's open for 307 systems, and 304 of them have a date.
- California has the same pattern: 491 of 721 open cases have a date. In the rest of the country it's 120 of about 1,200.

## Why they may still be open

The state [wrote to all systems in September 2024](https://portal.ct.gov/dph/-/media/departments-and-agencies/dph/dph/drinking_water/pdf/ehdw_cl_2024-28_final_lcrr_initial_inventory_requirements_20240930.pdf) that the lists go to the state, and that EPA is responsible for enforcing these violations. So one office gets the list and another one owns the case.

The closed cases fit that. 18 Connecticut systems got a federal order, handed in their list between September 2025 and April 2026, and their cases were closed by EPA. Most systems that came in earlier, without an order, are still open. We didn't find one that the state closed because the list had come in. That's what the file shows. We don't know how the two offices split the work.

**Answer from the state (December 28, 2026).** The lead and copper office at Connecticut's health department wrote back the same day. For now EPA sends out these violations and EPA closes them. The state only passes on the dates when a list came in and when it was complete. So the open cases are EPA's to close. The office asked for our dates to check whether we read them correctly. We sent them the same day, which led to the second answer.

**Second answer (December 29, 2026).** The office checked our dates against its own records and wrote:

- The date is the day the state received the list. So our reading was right.
- This violation isn't only for incomplete lists. A complete list that came in after October 16, 2024 gets it too. So most of these cases are about being late.
- In a few cases a system was on time and still got the violation, because the state's review was entered only after the check for violations had run. The office has marked those for EPA to delete, because they aren't valid.

We don't know how many were marked. We'll look at EPA's next file to see whether they are gone.

## What this doesn't show

- **It doesn't show that most of the violations were wrong.** 307 of the 315 came in after October 16, 2024. Late is a violation, as the state confirmed. Only a few that were on time are being taken back.
- **It doesn't show that the lists were complete or accepted.** A case can stay open because a list has gaps. The state does send letters about that. Only 3 of the notes in the file mention one, but most cases have no note at all.
- **The hand-in date was our reading, and the state has confirmed it for Connecticut.** For other states it's still a reading.
- It says nothing about lead in anyone's water.
- 23 states have no open case. Some of them may simply not report any, so a ranking of states isn't fair.

## Why it matters

People look up their school or their water company in this data. "Open, health based, two years" sounds like nobody ever looked for the lead pipes. For most of these places the list seems to be there. And the few that really never sent one are hard to see among 318.

## What would help

The state is already taking back the ones that were on time. For the others, a note that says "list received, late" would tell people much more than an open case does.

## How we checked

The rules were written down after a first look, so this is a count and not a test of a forecast. Only active systems count, once each.

**Second count.** A separate AI helper got the rules and the files, without our numbers, and tried to break the result. It came to the same 950, 318 and 315. It found the state's letter, the second violation and most of the limits above.

The [totals](../results/ctinventory_audit.json) and the [rules](../plans/lead-pipe-lists.md) are here. We don't name systems. If you know why these are still open, please open an issue and we'll add it.
