# F338: the campground is sold out. When does a site open up again? (registered December 26, 2026)

Why: the best known public campgrounds in the US are gone minutes after booking opens. People then give up, or pay a service that watches for cancellations. When is it worth looking again, and where?
Data: Recreation.gov, yearly files of all reservations (ridb.recreation.gov/download), one row per booking that was kept, with campsite number, arrival, departure and the minute of the order. Searched in `research/FINDINGS.md`, all plans and `augur/`: never used here. Public domain (US government).
Seen before writing: the header and the first two rows of 2019. Read elsewhere: alert services say most cancellations come in the last one or two weeks, one says a peak at 48 hours; no count from the full files was found in one web search.

## The idea
The files show only bookings that were kept, not the cancelled ones. But if a night was gone in the first hour, every site booked for it later must have come free: a cancellation, a shortened stay, or a block that the park released later.

- **Campground night**: one campground, one night, sites for overnight stays that can be booked one by one; capacity = different sites booked in that campground in the 30 days around. At least 20 sites.
- **Opening**: the hour in which most bookings with arrival on that day were made, at least 14 days before arrival.
- **Gone at once**: by the end of the opening hour at least half of the capacity is booked, and in the 47 hours after it less than 5% of the capacity. If sites had been left at such a place, they would have gone in these two days. The later bookings do not enter this rule.
- **Reopened**: a site for that night booked more than 48 hours after the opening.
- **Release by the park**: at least 5 sites or 10% of the capacity booked in one hour, at the same number of days before arrival as on at least three other dates. Counted apart.

## Questions
- **A.** What share of the nights at places that were gone at once was booked later after all? On how many of these nights could at least one site be had in the last 60, 14, 7, 2 days?
- **B.** When: days before arrival, hour of the day, day of the week. Is there a peak that belongs to the rules for refunds?
- **C.** Weekend against weekday, holidays, one night against two.
- **D.** Which campgrounds? Do they keep their place from year to year?
- **E.** Can the chance "at least one site opens in the last 14 days" be forecast per campground night from the years before?

## Split
Practice: arrivals of 2019, 2022 and 2023. **Exam, once: arrivals of 2024 and 2025.**
Rulers for E: (a) one share for all; (b) the campground's own share of the year before; (c) ours. Log loss, whole campgrounds resampled.

## What could fool us
- A site that opened and that nobody took is not in the files, and neither is one that was booked and cancelled again. So the count is a lower bound for openings.
- The order date may be renewed when a booking is changed.
- A site can come free and be gone within minutes. "Was booked" does not mean that a normal person had a chance; alert services and programs are fast. We can look at how the order times spread over the day.
- The rule "gone at once" can also catch places where many sites cannot be booked online.
- Time zone of the order times: to be read from the opening peaks.

## If it holds
A page "Sold out? When to look again", a public finding. Claims are written after practice and before the exam. Then a blind second count.

## Change after looking at the form of the files (fiscal year 2023, one campsite and general counts), December 26, 2026, before any practice result
Cancelled bookings are in the files after all. 12% of the bookings share site and arrival day with another one, and the amount paid tells what happened: $10 = cancelled in time (the fee), $10 plus the first night = cancelled on the day before or later, $20 plus the first night = no-show, $0 = refunded in full, mostly because the park closed. (Fees from the rules of Recreation.gov.) So openings can be counted directly:
- **Full**: at least 95% of the campground's sites for that night had been booked by someone at least 30 days before. Fast full: from 20 to 95% within 7 days.
- **Came back**: a site and night that had been booked before is booked a second time by a later order. The time of the later order is the latest moment at which it was open; the time of the cancellation is not in the files.
- **Cancelled and never booked again**: a site and night whose last booking was cancelled. It stayed free online or was given to people at the gate.
- "Gone at once" and "Reopened" from above are replaced by these. The questions stay; B adds: what share of cancelled nights is booked again, and how many stay free?
- The files run by fiscal year (October to September). Practice: 2022 and 2023 (2019 only for a look back, its orders begin in October 2018). **Exam, once: fiscal 2024 and 2025**, arrivals October 2023 to September 2025.
- Not counted: group sites, hike-in and boat-in, sites for staff, stays over 30 nights, nights of closures (at least 30% of the campground's bookings of that night refunded to $0, where the campground is not free).

## After practice (fiscal 2022 and 2023), December 26, 2026, before anything of 2024 and 2025 was counted (seen of them: number of bookings and first and last date)
Correction while reading the amounts: outside the parks $8 for the booking stay in many amounts, so $10 and $18 both mean cancelled. With that, 84% of the sites that came back had been cancelled before (8% look kept: changed or shortened bookings, 8% late, no-show, refund, unclear).
17,913 and 15,189 full campground nights at 959 and 885 campgrounds (at least 20 sites, 95% booked 30 days before).
- 31% of the site nights were booked again later, both years. At least one site came back in the last 14 days on 95 and 94% of the nights, in the last 7 days 86%, in the last 3 days 49 and 50%.
- 87% of the cancelled site nights were booked again.
- Days before the night: rises towards the end, half of all within the last 14 days, top at 3 days. The top comes from the **online cutoff**: many campgrounds stop taking online bookings some days before (0 days at 40% of campgrounds, 4 days at 27%, mostly Forest Service). For a cutoff of 4 days the best day is 4 days before, for 0 days 2 days before.
- Friday and Saturday nights came back as often as others.
- Campgrounds keep their place: .79 (share back) and .95 (chance in the last 3 days).
- Forecast "at least one site comes back in the last 3 days" for 2023 from 2022: log loss .336 against .356 for the campground's own record and .693 for one share for all.

Claims for fiscal 2024 and 2025 (each must hold in both years unless said):
1. 26 to 36% of the site nights at full campgrounds are booked again later.
2. On at least 90% of the full nights at least one site comes back in the last 14 days, on 80 to 91% in the last 7.
3. In the last 3 days: 42 to 58%.
4. At least 80% of the cancelled site nights are booked again.
5. At least 45% of all sites that come back do so in the last 14 days.
6. Campgrounds with online booking up to the day itself: at least one site in the last 3 days on 77 to 90% of the full nights, and the most sites come back 2 or 3 days before.
7. Campgrounds that stop 4 days before (known from the year before): the best day is the 4th or 5th day before; in the last 3 days at most 8% of the nights.
8. At campgrounds that stop 3 days or more before, at least twice as large a share of sites stays cancelled and unbooked as at those with no cutoff.
9. Saturday nights: the share of sites that comes back in the last 14 days differs by at most 3 points from the mean of Monday to Thursday.
10. Campgrounds keep their place from year to year: rank correlation at least .70 (share back) and .85 (chance in the last 3 days), both pairs of years.
11. Forecast, both years together: at least 40% less log loss than one share for all, and at least 2% less than the campground's own record.
12. In every fifth of our chances said and came differ by 8 points at most (both years together).

## Result of the exam (opened once, December 26, 2026): 11 of 12 claims hold
Full nights: 15,096 at 940 campgrounds (fiscal 2024) and 15,633 at 856 (2025), 1.5 million site nights.
1. Holds: 31.9 and 33.6% of the site nights booked again.
2. Holds: last 14 days 94.4 and 93.8%, last 7 days 84.9 and 83.5%.
3. Holds: last 3 days 47.4 and 45.7%.
4. Holds: 87.9 and 88.5% of the cancelled site nights booked again.
5. Holds: 48.8 and 46.9% of all returns in the last 14 days.
6. Holds: 84.2 and 83.2%, most sites 2 days before.
7. Holds: best day the 4th, in the last 3 days 1.9 and 0.3%.
8. **Failed** in 2025: share left empty after a cancellation 7.4 against 2.0% (2024), 5.7 against 3.0% (2025), 1.9 times and not twice.
9. Holds: Saturday 0.8 and 0.2 points from Monday to Thursday.
10. Holds: .77 and .79 (share), .93 and .96 (chance).
11. Holds: 50.5% better than one share for all (45.9 to 54.6), 8.2% better than the campground's own record (5.8 to 10.7).
12. Holds: largest difference 4 points.

Tries to break it: full 14, 60 or 120 days before: 94, 94, 92 to 93% in the last 14 days; only returns whose earlier booking was clearly cancelled, late, a no-show or refunded: 93.5 and 92.7%; for two nights or more in a row 87 and 88%; closures counted too 93 and 92%. Small campgrounds (10 to 19 sites): 70 and 67%, last 3 days 14 and 13%.

Blind second count (another AI, own rules, campgrounds from 10 sites): last 14 days 86 to 87%, 7 days 75 to 77%, 3 days 42 to 44%; from 30 sites 98% in 14 days; returns at any time 24 to 26% of the sites (ours 32 to 34, small campgrounds 27). The peak follows the arrival day of the cancelled stay: two days before, the last day without losing the first night. Order of campgrounds .91 to .93. Its model beat the campground's own record only slightly (.332 against .348), in 2024 perhaps not at all.
