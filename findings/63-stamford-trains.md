# "97% on time" hides the same few trains, day after day

**In plain words.** Metro-North publishes one on-time number for each line. For the New Haven Line in 2026 it was between 96 and 98% in every month. But you do not ride a line, you ride the 7:54. We took the railroad's own list of late trains, put it beside its timetables, and counted train by train for every train that stops at Stamford, Connecticut.

- **It is the hour first.** Weekday trains to New York that pass Stamford between 7 and 9 AM had a bad day 8.8% of the time in 2026: six minutes late or more at the last stop, cancelled, or ended on the way. Between 5 and 7 AM it was 2.3%.
- **Then look at single trains.** The 7:54 had a bad day on 49 of 224 weekdays, the 7:44 on 35, the 8:00 on 31. The 7:05 had 4 in 176.
- **Most of that is the hour, some of it is the train.** A forecast from the hour alone is nearly as good. Five trains to New York stand out from the trains around them: the 7:54, the 7:44, the 8:00, and in the afternoon the 4:28 and the 5:32.
- **It is the same trains every year.** Of the 20 worst weekday trains of 2025, 15 were again among the 20 worst of 2026.
- **So it can be told ahead.** With nothing but older days, we gave every train a chance for every day of 2026. The tenth of trains we called the worst was bad 8.0% of the time, the better half 1.2%, all trains together 2.5%.
- **Bad days come together.** Almost half of all bad trains (47%) fell on one tenth of the days. No record of a single train sees those coming.

![Every weekday train at Stamford](img/stamford-trains.png)

**Is the railroad's number wrong?** Hardly. Adding up its own list gives its published share almost exactly, though [substitute buses are counted as trains in it](64-railroad-buses.md), which lifts it by a few tenths of a point in late 2026. The main thing is that it answers a question few riders have. The railroad does publish the morning peak apart (88% in January and February 2026, 98% in October), which is closer to what a commuter meets. It does not publish the single train, though its own open list holds it.

**What to do with it.** If you must be on time, take a train that passes Stamford before 7:10, or look up your own train before you pick it. When a train is on the bad side it is mostly by 7 to 10 minutes, so one train earlier is usually enough.

**How sure is it?** Eight claims were written down after practicing on 2025 and before 2026 was opened by train or hour. **All eight came true.** Against the line's own number the chances score 3.7% better (range 2.2 to 5.2). Before the exam we changed one rule, which days count, because our number of trains did not fit the railroad's from April 2026 on. The reason turned out to be buses that the railroad counts as trains. With the first rule and the buses counted, 264 days, the result is the same: 3.7% (2.0 to 5.1). The chances for every train in January 2027 are sealed (sha256 `c7af59776e4b32532396b123b57503f9267413e6de9a825f54c8281cfb8cf745`).

**Second count.** A separate Claude that saw only the rules, not our code or numbers, built it again from the raw files: 8.7 and 8.9% bad for the hours 7 and 8, the same ten worst trains with the same counts, 3.3% better than the line's number (2.4 to 4.2). Its cautions: a train's own record adds only about 0.6% to what the hour already says, and nothing for delays of ten minutes or more. Half of the 7:54's late days were six or seven minutes, just over the railroad's line. The high share of 2026 comes from January to March and November; from April to October mornings were about as in 2025. And the worst ten trains of the first half of the year fell from 16 to 8% in the second.

**What this does not show.** Late means at the last stop, usually Grand Central. How late a train was at Stamford is not in the list, nor how full it was. Winter 2026 was hard: January, February and November had three times as many bad mornings as the summer. A train that is moved to another time starts a new record.

**Known before.** On-time numbers by line and by peak are published every month, and riders have long known "their" bad train. We did not find a published count train by train that was tested on a later year.

Data: [Metro-North late trains](https://data.ny.gov/d/crxu-7hda), [on-time share by month](https://data.ny.gov/d/83hw-i6xw), timetables (GTFS) of the MTA as kept by the Internet Archive. Code: `code/augur/mnrtrains.py`. Plan: `plans/stamford-trains.md`.
