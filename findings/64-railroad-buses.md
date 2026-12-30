# Metro-North's public numbers: planned buses are in the on-time share by design, and clock times that were 4 or 5 hours off

**Update, December 29, 2026: the clock times are fixed.** We wrote to the MTA's open data team on December 27. Two days later they told us the times had been shifted and are now right. We downloaded the list again: of 8,205 entries that can be matched with a timetable, 8,185 now agree within ten minutes. Thank you to the MTA's data team.

**Update, December 30, 2026: the buses are there on purpose.** The MTA checked with the owner of the on-time data. Planned bus substitutions are part of the railroad's scheduled service, they are included in the on-time share, and it has always been done this way. So the published 95.6% for the Harlem Line in November 2026 is right by that definition, and we were wrong to call it a mistake. The MTA will add a note to the data's overview. What stays useful below: how far the share for trains alone differs.

**In plain words.** While counting late trains at Stamford we tried to add up the railroad's published on-time share from its own list of late trains and its timetables. Two things came out.

**1. Buses in the train number, since at least April 2026.** When a branch is closed for works, buses run instead. The timetable marks them: numbers such as EB1902, headed "Waterbury (Bus)". The railroad's count of "trains scheduled" and "trains that actually ran" includes them. Its list of late trains does not: by its own note it holds only buses used "during unplanned circumstances". So a planned bus never shows up as late, and it lifts the share. Of 9,061 planned buses from January 2025 to December 20, 2026, none is in the list under its own number.

| Month | Line | "Trains" in the official count | buses in the timetable | Published on time | Our sum, buses in | Our sum, trains only |
|---|---|---|---|---|---|---|
| April 2026 | New Haven | 8,526 | 512 | 98.3% | 98.3% | 98.2% |
| May 2026 | New Haven | 8,571 | 660 | 98.3% | 98.3% | 98.1% |
| June 2026 | New Haven | 8,390 | 204 | 95.9% | 95.9% | 95.8% |
| September 2026 | New Haven | 8,829 | 1,182 | 97.8% | 97.8% | 97.5% |
| October 2026 | Harlem | 6,577 | 424 | 97.8% | 97.8% | 97.6% |
| October 2026 | New Haven | 9,134 | 1,228 | 98.4% | 98.4% | 98.1% |
| November 2026 | Harlem | 6,117 | 929 | 95.6% | 95.6% | 94.8% |
| November 2026 | New Haven | 8,573 | 1,138 | 96.9% | 96.9% | 96.4% |

With the buses left in, our sum typically meets the published share to 0.02 points. Without them it misses by 0.22. The rush-hour shares are not touched: the buses run off-peak, or are counted there.

**How big is it?** Small in points, larger seen from the other side: on the New Haven Line in November 2026 the published number says 3.1% of trains were not on time; among real trains it was 3.6%. On the Harlem Line 4.4% becomes 5.2%. It will last as long as the works do: [the state plans buses on the Waterbury branch until the end of May 2027](https://portal.ct.gov/dot/ctdot-press-releases/2026/substitute-busing-wbl-july-2026-through-may-2027).

**2. Wrong clock times (corrected by the MTA on December 29, 2026).** Until then, in the public list of late trains every departure and arrival time was 4 hours too early in summer and 5 hours in winter. The train that leaves Danbury at 6:48 AM is listed at 1:48 AM. It looks as if the shift from Greenwich time was taken off twice. We compared 7,536 entries from 2022 to 2026 with the timetables: 7,511 are off by just that, none is right. Day, train number, branch and minutes late are not touched. Anyone who sorts that list by hour gets wrong hours.

**What would fix it.** Leave planned buses out of the base, or show them apart. Take the times of the list as they are in the timetable. One sentence in the notes to the data would already help (the MTA has said it will add one).

**Second count.** A separate Claude built it again with its own code. The rule "late by six minutes or more, cancelled or ended early, against all scheduled" gives the published share within rounding in 99% of 111 months and lines with almost no buses. Where there are many buses, it fits only when all of them stay in: the best estimate of the part left out is -3% (range -11 to +5). The effect sits entirely in the off-peak share, as it should if buses are the reason. It also found that one train often becomes two buses, an early and a late one, and both count: on a weekday the Waterbury branch went from 22 trains and 2 buses to 46 buses.

**What this does not show.** It does not say that the buses were late: nobody published how they ran. Nothing here says that anybody meant to polish the number. **It was not always so:** in April 2025, with 340 buses, the numbers fit better without them, so we first thought the practice had changed between April 2025 and April 2026. The MTA says it hasn't; we can't explain that one month. We could check only months for which an old timetable was kept. For Harlem in October 2026 the timetable we have misses part of the buses, so the effect there is at least what the table shows.

Data: [on-time share](https://data.ny.gov/d/83hw-i6xw), [trains scheduled and run](https://data.ny.gov/d/jt9p-47ua), [late trains](https://data.ny.gov/d/crxu-7hda), timetables (GTFS) of the MTA as kept by the Internet Archive. Code: `code/augur/mnrbus.py`. Notes: `plans/railroad-buses.md`.
