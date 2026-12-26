# F340: the ride costs too much right now. Does waiting help? (registered December 26, 2026)

Why: when Uber or Lyft shows a high price, people either pay or wait and look again. The apps say "prices are higher than usual" but never how long that lasts. The city of New York publishes every app ride with its request minute, pickup zone, miles, minutes and fare.
Data: New York City Taxi and Limousine Commission, trip records of high-volume services (Uber HV0003, Lyft HV0005) and yellow taxis, monthly files. Searched in `research/FINDINGS.md`, all plans and `augur/`: never used here.
Seen before writing: only that the September 2026 files exist and their size (510 MB and 67 MB). Read elsewhere: papers on surge pricing in New York and Chicago; no table of "wait N minutes, save X" is known to me for recent years.

## Unit and measure
**Price level** of a ride: its base fare (before tolls, taxes, fees and tip) divided by the usual base fare of the same company for that length, duration, pickup borough and dropoff borough (fitted on the practice months; the level is 1.00 on an ordinary ride). Shared rides, rides under 0.5 or over 30 miles and wheelchair requests left out.
**Zone price**: the median level of the rides requested in one pickup zone in 5 minutes, at least 5 rides.
A **high price**: zone price 1.25 or more. Shown too: 1.5 and more.

## Questions
- **A.** After a high price, what is it 5, 10, 15, 20, 30, 45, 60 minutes later? Median change, and the chance that it is at least 10% (20%) lower.
- **B.** Does it depend on hour, weekday, zone, rain (not needed), and on whether the price was still rising?
- **C.** Walk instead: is the price in a neighbouring zone lower at the same moment? How often by 10% or more?
- **D.** Uber against Lyft at the same moment in the same zone for the same kind of trip: how often does the other one cost at least 10% less? Does the cheaper one stay the same?
- **E.** Yellow taxi for the same trip in the same hour: from which price level is it cheaper?
- **F.** A forecast of the price 15 and 30 minutes later against two rulers: "stays as now" and "back to what is usual for this zone and hour of the week".

## Split
Practice: four months of 2025 (January, April, July, October). **Exam, once: January, April, July and September 2026.** Files are large (about 500 MB each, 20 million rides), so one month at a time.

## What could fool us
- We see prices that were paid, not prices that were shown. People who found it too high are missing, so a high zone price is seen from below. Those who waited and booked later are in it.
- A high level can be chance: 5 rides with odd routes. After a value picked because it is high, the next one is lower by itself. Test: split each 5 minutes at random in two halves, choose by one half, measure by the other. **This decides whether the result counts.**
- Upfront prices follow the expected, not the real duration. In a jam the real duration is longer and the level looks low.
- The ride type (Comfort, XL, Black) is not in the file. A median of 5 or more rides holds against a few of them.

## If it holds
A page "Wait or pay?" and a public finding. Claims after practice and before the exam. Then a blind second count.

## Fixed after practice (January, April, July, October 2025), before the exam
- "Usual" is the median price level of the zone in that hour of the week in the practice months. Each month is also divided by its own ordinary price per company, so a price rise from year to year is not taken for a surge. "High" is at least 1.25 times usual in one random half of the rides (5 or more); everything is measured with the other half.
- Because the picking half is lucky by chance, a pick of 1.25 to 1.5 is on average 1.14 in the other half. The changes are measured inside the other half.
- Walk = a zone whose middle is within one mile. Taxi = metered rides (paid by card or cash, no app fares), before tip and tolls, same two zones, same three hours, workday or weekend.
- Uber against Lyft: the ordinary prices are brought to the same trip (2 to 2.5 miles, 15 to 18 minutes).

## Claims (exam: January, April, July, September 2026). In brackets: practice
1. Uber at 1.25 to 1.5: 15 minutes later the price is 2 to 6% lower, 60 minutes later 4 to 11%, in each month (3.6, 7.0).
2. After 15 minutes it is at least 10% lower in no more than 42% of the cases, and at least 10% higher in 15% or more, in each month (35, 23).
3. Uber at 1.5 to 2, all months: 12 to 25% lower after 60 minutes, 18% or more after 120 (17.9, 24.6).
4. Uber at 2 and more, all months: 20% or more lower after 60 minutes, 35% or more after 120 (29.3, 42.5).
5. The best zone within a mile: 3 to 12% cheaper in the middle, and at least 10% cheaper in 35% of the cases or more, in each month (7.7, 45).
6. When Uber is at 1.25 to 1.5, Lyft costs at least 10% less in 70% of the cases or more; when Uber is ordinary in 35 to 62%, in each month (81, 47).
7. When Lyft is at 1.25 to 1.5, Uber costs at least 10% less in 30% or less, all months (13.5).
8. Inside Manhattan at ordinary prices Uber costs 25 to 55% more than the taxi in the middle and more in 85% of the rides, Lyft 8 to 30% more, in each month (39, 91, 18).
9. With Uber at 1.25 to 1.5 at least 70% more, and more in 95% of the rides, in each month (95, 98).
10. From JFK and LaGuardia at ordinary prices Uber costs 5 to 25% more than the taxi, in each month (13.5).
11. The forecast for high prices: 15 minutes ahead at least 25% less error than "as now" and 15% less than "usual again"; 30 minutes ahead 30 and 12%; intervals above zero (40.7, 35.7; 45.4, 28.1).
