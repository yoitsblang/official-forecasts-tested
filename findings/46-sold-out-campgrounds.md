# The campground is sold out. When does a site open up again?

**In plain words.** The best known public campgrounds in the US are gone minutes after booking opens. Most people give up then. We read 16.4 million bookings on Recreation.gov, October 2021 to September 2025, including the cancelled ones, and counted what happened on the nights that were already full a month ahead.

- **Full campgrounds do not stay full.** A quarter to a third of all sites on such nights were cancelled or changed and booked again later.
- **At campgrounds with 20 sites or more, at least one site came back in the last two weeks on 94% of the full nights**, on 84% in the last week. At small ones (10 to 19 sites) it is about 68% in two weeks.
- **At famous places it is not one site but dozens.** At Upper Pines in Yosemite 52 of 233 sites came back in the last two weeks before a full night, at Watchman in Zion 36 of 178.
- **The best day depends on when online booking closes.** Where you can book until the day itself, most sites come back two or three days before. From the day before arrival, cancelling costs the first night, so people cancel just ahead of that. But about four in ten campgrounds stop two or more days ahead, often four, mostly in national forests. There the last open day is the best one, and later nothing comes back online.
- **Weekends are not clearly worse.** Friday and Saturday nights came back about as often as other nights. There is no magic hour either.

![Share of returned sites by day before the night. Campgrounds with booking until the day itself: most two days before. Campgrounds that close four days before: most on the fourth day before](img/sold-out-campgrounds.png)

**What to do with it.** Look up the campground's booking cutoff. Start looking two weeks before the night, and look several times a day in the last three days before the cutoff. Take a single night if it comes and add the next one later. Free alerts do the looking for you.

## The test

The [plan](../plans/sold-out-campgrounds.md) was written before any result was seen. We practiced on the fiscal years 2022 and 2023, wrote twelve claims, and opened 2024 and 2025 once: 30,729 full nights with 1.5 million sites. A night is full if at least 95% of the campground's sites had been booked 30 days before, at campgrounds with 20 sites or more.

| Claim, in both years | 2024 | 2025 | |
|---|---|---|---|
| 26 to 36% of the sites are booked again later | 31.9% | 33.6% | held |
| At least one site comes back in the last 14 days on 90% of the nights or more, in the last 7 on 80 to 91% | 94 and 85% | 94 and 84% | held |
| In the last 3 days on 42 to 58% | 47% | 46% | held |
| At least 80% of the cancelled nights are booked again | 88% | 89% | held |
| At least 45% of the returns come in the last 14 days | 49% | 47% | held |
| Booking until the day itself: last 3 days 77 to 90%, best day 2 or 3 days before | 84%, 2 days | 83%, 2 days | held |
| Booking closes 4 days before: best day the 4th or 5th, last 3 days at most 8% | 4th, 1.9% | 4th, 0.3% | held |
| Where booking closes 3 days before or earlier, twice as many sites stay empty after a cancellation as where it never closes | 3.7 times | **1.9 times** | **failed** |
| Saturday within 3 points of Monday to Thursday | 0.8 | 0.2 | held |
| Campgrounds keep their place: rank correlation at least 0.70 (share back) and 0.85 (chance in 3 days) | 0.77, 0.93 | 0.79, 0.96 | held |
| Our forecast for the last 3 days: at least 40% better than one chance for all, 2% better than the campground's own record | 50.5% (45.9 to 54.6) | 8.2% (5.8 to 10.7) | held, years together |
| Chances and results differ by 8 points at most | 4 points | | held, years together |

**Eleven of twelve held.** The years hardly differ, so last year's record of a campground is a good guide for the next.

**Second count.** Another AI, which did not see our code, rules or results, worked from the same files with its own definitions. It also counted small campgrounds (from 10 sites) and only returns in the last 30 days.
- **The size of the campground explains the difference in the headline.** It gets 86 to 87% for the last two weeks and 42 to 44% for the last three days. At campgrounds with 30 sites or more it gets 98%. Our own count gives about 85% when the small ones are included. With all sites 100% booked instead of 95% it gets 80%.
- **It gets fewer returns in all:** 24 to 26% of the sites against our 32 to 34%. Part of that is the small campgrounds (27% in our count), part its stricter rules. So "a quarter to a third" is the safe wording.
- **It found the likely reason for the peak.** Whoever cancels on the day before arrival or later loses the first night. So many cancel two days before arrival. The peak moves with the arrival day of the cancelled stay, not with the night itself.
- **It agrees on** the online cutoff (nothing in the last three days where booking closes four days before), the lasting order of the campgrounds (0.91 to 0.93), about one in ten cancelled sites that stays empty on full nights, and no clear difference for weekends.
- **The campground's own record does nearly all the work.** Its forecast model was only slightly better than that record, and in 2024 the gain could be zero.

## What this does not say

- The files show when a site was booked again, not when it was cancelled. It may have been free for a week or for a minute. At famous parks many people and programs are watching.
- Cancelled bookings are recognized by the amount paid: $10, or $18 with the booking fee, means cancelled in time. 84 to 89% of the sites that came back had such a booking before. The others were changed, refunded, late, or could not be read. If only the clear cases count, the 94% become 93%.
- Nights with a closure of the park are left out.
- Group sites, hike-in and boat-in sites, and state parks are not in the count.
- Known before: alert services say that most cancellations come in the last one or two weeks. In our count it is about half. We found no public count from the full files, by campground and booking cutoff.

## Details

Source: [Recreation.gov, historical reservation data](https://ridb.recreation.gov/download), US government, public domain. With "full" 14, 60 or 120 days before, the share for the last two weeks stays at 92 to 94%. For stays of two nights or more it is 87 and 88%. Code: [`camp.py`](../code/augur/camp.py). Tables: [`camp_practice.json`](../results/camp_practice.json), [`camp_exam.json`](../results/camp_exam.json).
