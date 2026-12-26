# F341: "Fixed", says the landlord. Is it? (registered December 26, 2026)

Why: a tenant without heat, with a leak or with mold calls the city. The city closes the complaint with a reason: an inspector wrote a violation, found none, could not get in, or somebody on the phone said that it was repaired. Nobody tells tenants how often the same trouble comes back after each reason, or how long a landlord really takes.
Data: New York City open data, Housing Preservation and Development: complaints and problems (`ygpa-z7cr`, 16.6 million rows) and violations (`wvxf-dwi5`, 11.6 million rows). Searched in `research/FINDINGS.md`, all plans and `augur/`: never used here.
Seen before writing: counts per year, the list of closing reasons and of statuses with their totals, the trouble categories. No repeat, no duration, nothing by building.

## Questions
- **A.** A complaint is closed. Chance that the same flat (or, for a building-wide trouble, the same building) reports the same trouble again within 14, 30, 90 and 365 days, counted from the closing day. By closing reason and trouble.
- **B.** "An occupant said it was corrected": is it better than "could not get in"? Compared within the same trouble, month and building size.
- **C.** Violations that the owner certified as corrected: chance that the same kind of violation (same order number, same flat) is written again within a year, against violations that were not certified in time.
- **D.** What does the building's past say? Order of buildings and of owners by repeats, one period against the next.
- **E.** A forecast at the closing day: will it come back within 30 days? Rulers: the average of the trouble and reason; the building's own past.
- **F.** Days until the city closes a complaint, by trouble and season.

## Split
Practice: complaints closed January 2022 to December 2023. **Exam, once: closed January 2024 to September 2026**, by year, with full follow-up only.

## What could fool us
- Several calls about one event: calls made before the closing day do not count as a repeat, and duplicates are marked.
- Heat breaks more in winter: compare within the month. The outside temperature is not used.
- Those who say "corrected" and those who do not open the door are other people. No statement about cause.
- People stop calling when they give up or move. Silence is not a repair. So a repeat is a lower bound.
- The number of flats in a building decides how many can call. For building-wide troubles compare within size classes (flats seen in the complaints).
- The current status is a snapshot: earlier statuses of a violation are gone.

## If it holds
A page "Will the repair hold?" and a public finding. Claims after practice and before the exam. Then a blind second count. No addresses and no owner names in the public text.

## Fixed after practice (closed January 2022 to December 2023; heat from October 2022), before the exam
- Heat and hot water: a repeat is any new report of heat or hot water trouble in the same building after the closing hour, whoever makes it. "Year before" = reports in the building in the 365 days before, the last two weeks left out.
- Certified violations: classes B and C, the same order number again in the same flat within 365 days from the owner's certificate; for violations without a certificate from the due date. An open violation keeps the city from writing a new one, so the two groups cannot be compared strictly.
- Building-wide closings only for claims 1 to 4 and 10.

## Claims (exam: closed 2024, 2025, January to September 2026; "each" = each of these years). In brackets: practice
1. Closed because a tenant said that heat was back: reported again within 14 days in 47 to 62%, within 30 days in 59 to 74%, in each (55, 67).
2. The share with a report in the week after such a closing is not lower than in the week before the report, in each (43.5 against 39.1).
3. After 30 days: 18 to 34% for buildings with no report in the year before, 85% or more with more than 30 reports, in each (26, 92).
4. December to February, at the same history, "said fixed" and "no access" lie within 6 points of each other, and with no history a violation is followed by a repeat at least 10 points more often than "said fixed", all years together (3 at most, 21).
5. Certified violations in flats: the same one again within a year in 15 to 26%, without certificate 19 to 31%, in 2024 and 2025 (20, 25).
6. Certified mice and roach violations again within a year in 24 to 40%, mold in 12 to 24%, both years together (32, 31; 18).
7. Other troubles in flats closed with "no violation": reported again within a year in 22 to 33% in 2024 and in 2025; closed as "said fixed" 20% or less (27, 14).
8. The forecast learned on 2022 and 2023: at least 20% less error than reason and month, at least 7% less than the building's year before, order .78 or more, in each (26, 10, .81).
9. The forecast is honest within 6 points in every tenth with 1,000 closings or more, all years together.
10. A tenth of the buildings makes 38 to 54% of these closings, in each (46).
11. Middle time until closing: heat 1.5 to 3 days, every other trouble group 5 to 21 days, all years together (2.1; 8 to 14).
