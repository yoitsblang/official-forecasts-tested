# F359: no heat in New York: does the weather on inspection day decide the complaint? (plan of December 27, 2026)

**Use:** a tenant without heat calls the city. An inspector comes about two days later. By day (6 AM to 10 PM, October to May) the landlord must heat only while it is under 55°F outside. If it is warmer when the inspector comes, there is nothing to write down, however cold the flat was. If that is so, a tenant can look at the forecast and choose the day to complain, or complain again.

**Known already (searched December 27, 2026):** the 55-degree rule; that few heat complaints end in a violation; that in October 2025 more than half of the decided complaints were closed because it was warmer than 55. Not found: a count of the outcome against the temperature at the visit, or advice on when to complain.

**Data:** the city's open complaint file as saved for F341 (`AUGUR_DATA/repairs/c.parquet`, no names; buildings only as numbers) and hourly temperatures in Central Park (Iowa Environmental Mesonet, station NYC). City inspectors may use another thermometer.

**This is a second look at records that F341 already opened** (2024 to September 2026). F341 did not use the outside temperature. Seen before this plan: counts of closing reasons for October 2021 to May 2024 by kind and by hour of closing, and the time from complaint to closing. Not seen: anything by temperature.

**Years:** practice = complaints of the heat seasons October 2021 to May 2024. Exam = seasons October 2024 to May 2025 and October 2025 to May 2026, not counted by temperature until `## Claims for the exam` stands below and is committed.

**Rules fixed now**
- Complaints: HEAT/HOT WATER, kind NO HEAT, not a duplicate, received October 1 to May 31, closed after they were received and within 14 days, also by May 31.
- *Visit*: closing reasons violation, no violation, heat not required. The closing time stands for the time of the visit; it may be entered later. Temperature: the reading nearest to the closing time, at most 90 minutes away.
- *Test 1, the line:* share of visits by day (6 AM to 10 PM) that end in a violation, and in "heat not required", by outside temperature degree by degree. Jump at 55: straight lines fitted on each side within 10 degrees. Readings of exactly 55 are left out.
- *Comparison:* NO HOT WATER, owed all year at any temperature. The same count must show no jump.
- *Second comparison:* visits between 10 PM and 6 AM, when no outside limit holds. Few cases; shown whatever comes.
- *Test 2, the choice:* of ALL such complaints (also no access and "said fixed"), the share that ends in a violation by the mean daytime temperature 24 to 72 hours after the complaint, holding equal the temperature at the complaint, month and season; and again within the same building.
- Days are the unit of chance: whole weeks are resampled.
- "Said fixed" may itself change with the weather. It is shown beside the rest.

**Not to be claimed:** that waiting helps somebody who is freezing. Nobody without heat in the cold should wait. A violation is also not the same as heat coming back; whether heat comes back sooner is not in the file. The question is only what a complaint filed ahead of a warm spell is worth, and whether to file again when cold returns.

## Seen in practice (seasons 2021-22, 2022-23, 2023-24; 244,756 heat complaints, 46,671 hot-water complaints)

- Of visits by day, a violation ends 39% under 25°F, 34% at 35 to 39, 26% at 50, 18 to 19% at 54 to 56, 14 to 19% from 58 up. "Heat not required" is under 1% below 40, 33% at 54, 38% at 55, 47% at 56, about 60% from 57 up. The change is spread over 50 to 57 degrees, not one clean step: the city's thermometer is not ours and the closing time is not exactly the visit.
- Hot-water visits: 45 to 60% end in a violation at every temperature. (A third of them in warm weather are closed with the words "Heat was not required", though hot water is owed all year; but the violation share does not fall, so this looks like the wrong sentence and not like a missed test. Nothing is claimed about it.)
- **Added in practice: the forecast.** A tenant knows only the forecast. From the archived US forecast for Central Park (GFS MOS, station KNYC, newest run at least 5 hours old): mean daytime temperature 24 to 66 hours after the complaint, off by 1.8 degrees on average. Of all complaints a violation ends 7.6% (under 35), 7.3% (35 to 44), 5.2% (45 to 54), 3.0% (55 to 64), 2.9% (65 up).
- The temperature when complaining hardly matters: complaints filed at 35 to 44 degrees end in a violation 7.7% if 35 to 44 is forecast and 2.9% if 55 to 64 is; complaints filed at 55 to 64 degrees 5.7% and 3.3%.
- After a visit closed as "heat not required", the building's next complaint within 30 days ends in a violation 13.3% with a cold forecast (1,159) and 3.7% with a warm one (1,151).

## Claims for the exam (written December 27, 2026, before any count by temperature in the seasons 2024-25 and 2025-26)

Cold forecast = under 45, warm forecast = 55 or more. Ranges are over whole weeks. Claims 1 to 6 and 8 for both seasons together, 7 for each.

1. With a cold forecast the violation share of all heat complaints is at least 1.7 times that with a warm forecast, and the lower end of the range is above 1.3.
2. Held equal the temperature when complaining (steps of 5 degrees) and the month, a warm forecast lowers the violation share by at least 1.0 point, with the whole range below zero.
3. Complaints filed at 35 to 44 degrees: at least 1.6 times as many violations with 35 to 44 forecast as with 55 to 64 forecast.
4. Hot-water complaints do not show it: cold over warm forecast is under 1.15.
5. Of visits by day, "heat not required" is under 3% when it is under 45 outside and at least 40% from 57 up.
6. Of visits by day, the violation share is at least 1.5 times as high under 45 as from 57 up; for hot-water visits this ratio lies between .75 and 1.2.
7. The violation share is higher with a cold than with a warm forecast in each of the two seasons and in each of the four big boroughs (both seasons together).
8. After "heat not required", the building's next complaint within 30 days ends in a violation at least 1.7 times as often with a cold as with a warm forecast.
9. The jump of "heat not required" at 55 degrees is at least 10 points, range above zero.

## Exam opened once, December 27, 2026, 8:22 AM: 9 of 9 claims hold

The first run stopped half way with a program error (220 complaints without a temperature reading at the hour of filing). Those are left out; nothing else was changed, and the run was repeated. Tables: `exam.json`.
**For the attacks, written before they are run:** this winter (October 1 to December 2026, when the city says it looks at every complaint singly) is counted with the same program as a forward look; expected: cold over warm forecast at least 1.5.
