# No heat in your New York apartment: look at the forecast before and after you complain

**In plain words.** A tenant without heat calls the city, and an inspector comes about two days later. By day a landlord in New York must heat only while it is under 55 degrees outside. So if it has turned warm when the inspector comes, there is often nothing to write down, however cold the apartment was. We measured how much that costs: 214,259 complaints about missing heat from the last two winters, each set against the weather forecast on the day the tenant complained.

- **With cold days ahead, 8.5% of complaints end in a violation. With warm days ahead, 3.6%.** (Cold: under 45 degrees by day in the forecast for the next days. Warm: 55 or more.)
- **What counts is the weather when the inspector comes, not when you call.** Complaints made at 35 to 44 degrees end in a violation in 8.3% of cases if it stays that cold, and in 3.7% if 55 to 64 is forecast.
- **When an inspector came by day** and it was under 40 outside, 37% of visits ended in a violation. From 57 degrees up it was 18%, and seven in ten were closed with the sentence "Heat was not required at the time of the inspection."
- **Hot water is different.** It is owed all year. In the same month and at the same temperature outside, a complaint about heat alone falls from 7.6 to 3.9% when warm days are ahead. If the hot water is out too, it only goes from 14.3 to 12.7%. Complaints about hot water alone do not change (13%).

![Share of complaints that end in a violation, by forecast](img/heat-complaints.png)

**What to do with it.**

1. If it is cold in your apartment, complain now. Never wait in the cold for a better day.
2. If the hot water is out too, say so. That part counts in any weather.
3. If your complaint was closed as "heat was not required", complain again when the forecast for the next two days is cold. After such a closing, the next complaint from the same building ended in a violation in 12.5% of cases with cold days ahead and in 3.4% with warm ones.
4. Be reachable. In about 28% of cases the inspector could not get in, more often than a violation was written.

**Is it only the season?** No. Complaints from the same building in the same month show the same gap. In March, April and November, the months with both kinds of days, it appears each time. The weather in the days before the complaint, or a week after it, makes no difference that matters.

**This winter** (October 1 to December 19, 2026) the city handles complaints in a new way. The gap is still there: 9.2% with cold and 4.6% with warm days ahead.

**How we counted.** Complaints of the kind "no heat", without the ones the city marks as duplicates, closed within two weeks. The forecast is the one of the US weather service for Central Park that was at least five hours old at that moment, for the time 24 to 66 hours ahead, 6 AM to 10 PM; it was off by about two degrees. Nine claims were written down before any complaint of these two winters was set against the weather. **All nine came true.** We had used the same complaint records before, for another question that had nothing to do with the weather.

**What this does not show.** A violation is not the same as heat: many landlords repair without one, and about half of all complaints are closed because a tenant said the heat was back. In warm weather the apartment is also less cold, so fewer violations are partly simply right. The city's inspectors use their own thermometer, and the time a visit is closed may be a little later than the visit; that is why the change in the picture begins some degrees below 55. We do not say that inspectors do anything wrong.

**Second count.** A different AI system (Gemini) counted the question again from the raw files, with its own plan and program and without seeing our numbers: 8.5 against 3.5%. It then tried to break the result. The sharpest test gave each complaint the forecast of the same date in the *other* winter: with month and temperature held equal, that false forecast shows nothing, the real one shows the full gap. It also found that about one visit in seven is entered as closed a day or more after the visit, which explains the blur around 55 degrees. The numbers for complaints that include hot water were corrected after its remark: month and temperature must be held equal there too.

**Known before.** The 55-degree rule is [on the city's page](https://www.nyc.gov/site/hpd/services-and-information/heat-and-hot-water-information.page). That few heat complaints end in a violation was shown by [City Limits](https://citylimits.org/how-nyc-closed-tens-of-thousands-of-no-heat-complaints-without-conducting-an-inspection/) and the [city comptroller](https://comptroller.nyc.gov/reports/turn-up-the-heat-2025-update/). We did not find a count of the outcome against the weather, or the use of the forecast.

Data: [Housing Maintenance Code Complaints and Problems](https://data.cityofnewyork.us/d/ygpa-z7cr), Iowa Environmental Mesonet (temperatures and archived forecasts). Code: `code/augur/heatday.py`, `code/augur/heatday_break.py`. Plan: `plans/heat-complaints.md`.
