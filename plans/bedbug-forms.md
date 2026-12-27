# F360: the bedbug form for new tenants in New York: does it match the city's own record? (plan of December 27, 2026)

**Use:** every owner of a building with three or more homes must report each December how many apartments had bedbugs from November 1 to October 31. The receipt goes to every new tenant or hangs in the hall. A renter reads "0 apartments". How often had the city itself written up bedbugs in that building in the same twelve months? And what tells a renter more about the coming year: the form, or the city's open record of violations, which anybody can look up by address?

**Where it came from:** Gemini's idea C80 (buildings that report "all treated" get bedbugs again). Turned around here. In the city's file the descriptions of the columns "eradicated" and "re-infested" are swapped, so those two columns are not used.

**Searched December 27, 2026:** many guides on how to file; no comparison of the filings with violations found. Studies exist that map filings and complaints by neighbourhood.

**Data:** the owners' filings (`wz6d-d3jb`, open data, self-reported; addresses are used only as building numbers and never shown) and housing violations as saved for F341 (`AUGUR_DATA/repairs/v.parquet`, January 2021 on). Bedbug violation = order number 569; its wording is checked on the city's file before counting.

**Second look:** F341 opened these violations up to September 2026, among them how often a bedbug violation comes back. The filings were never opened here.

**Years (November to October):** practice = the years ending October 2022 and October 2023, with the year after each as the outcome (to October 2024). Exam = the years ending October 2024 and October 2025, outcome to October 2026. Filings made on or after November 1, 2024 are not downloaded until `## Claims for the exam` is committed.

**Rules fixed now**
- A filing counts for the year its period covers. If a building filed more than once for a year, the last filing made by the end of the following March counts; later ones are left out and counted apart.
- *City found bedbugs* = one or more bedbug violations with an inspection date in the year. Apartments are counted once.
- *Test 1, match:* of buildings where the city found bedbugs in the year: share that filed; share of the filings that say 0. Again for buildings with violations in three or more apartments, and by building size.
- *Fair chance for the owner:* the same without violations written in October (the owner may not have known), and without those the city later withdrew or dismissed as wrong, if the status shows it.
- *Test 2, the coming year:* chance that the city finds bedbugs in the next year, for the four groups: form 0 or 1 and more, city's record empty or not. Compared at equal building size (groups 3-5, 6-9, 10-19, 20-49, 50-99, 100 and more) and equal district (community board), because large buildings have more of everything.
- Main claim to test: among buildings whose form says 0, those with a city record in that year are several times as likely to be found with bedbugs again as those without.
- Buildings are the unit of chance.

**Not to be claimed:** that any owner lied. The owner reports what tenants tell him; a tenant may call the city and not the owner. No building or owner is named. Bedbugs that nobody reports are in neither record.

## Seen in practice (years ending October 2022 and October 2023)

- **Correction to the plan:** order number 569 is mice. Bedbugs are 570, and 566 where the text says "vermin as bedbugs"; the violations were fetched fresh by their wording (2,027 rows, November 2021 to October 2024).
- Bedbug complaints of tenants (kind BED BUGS, not duplicates, from F341's file) added as a third record: also open to anybody by address.
- The coming year is counted from February to October, the months a tenant who got the December form would live there; violations in November to January could be the same trouble.
- 132,428 forms made in time (three or more homes), 4.3% name one or more apartments; 0.5% of the buildings have a city violation in the year.
- City found bedbugs and a form was made in time: 645 buildings. **The form says 0 in 42.5%** (46 and 40%). Without October 43%. By size: 100 and more homes 23%, 10 to 19 homes 58%. Of buildings with a tenant's complaint 58%.
- 68% of the buildings with a violation had filed by March, 84% at any time.
- Coming months, forms that say 0: city found bedbugs again in 13.9% (274) with a city violation in the year, 1.0% in buildings of the same size and district without; a tenant complained in 22.6 against 2.5%. With a complaint in the year (1,230): 6.3 against 0.8%.
- With a city violation the form no longer matters: 13.9% (form 0), 13.8% (form 1 and more). Without one it does: 3.0% against 0.9%.
- The forms name ten times as many buildings as the city finds. Two lists that know little of each other: about 5,300 and 4,600 buildings with bedbugs, 7 to 8% of those that file (a lower bound if the lists go together).

## Claims for the exam (written December 27, 2026, before any filing for the years ending October 2024 and 2025 was downloaded)

Both years together unless said otherwise. "Record" = a bedbug violation by the city in the form's year.

1. The form says 0 in 33 to 52% of the buildings with a record.
2. In each of the two years at least 30%, and at least 30% when October is left out.
3. Buildings under 20 homes say 0 at least 1.5 times as often as those with 100 and more.
4. Forms that say 0, coming February to October: the city finds bedbugs in at least 8% of the buildings with a record, and at least 5 times as often as in buildings of the same size and district without.
5. The same for a new complaint by a tenant: at least 14%, and at least 5 times.
6. A complaint in the form's year (violation or not), form 0: a violation in the coming months at least 4 times as often as in like buildings without.
7. With a record, form 0 and form 1 and more differ by less than 7 points in the coming months.
8. Without a record, a form with 1 and more goes with at least twice the violations of a form with 0, same size and district.
9. 60 to 76% of the buildings with a record had filed by the end of March, 75 to 92% ever (the second only for the year ending October 2024).
10. The forms name at least 5 times as many buildings as the city; the two-list estimate is 5 to 11% of the buildings that file.

## Exam opened once, December 27, 2026, 8:45 AM: 10 of 10 claims hold (claim 4 only just: 8.04% against the 8% claimed)

Attacks afterwards (`break.json`): of owners who had signed to the city, before they made the form, that the bedbug violation was dealt with, 43.4% (38.6 to 48.5; 355 buildings) still report 0. Without such a signature 53.9%. More than half of the later finds are in the same apartment. The city wrote far fewer bedbug violations from 2025 on (754, 440, 328 in the years ending October 2024, 2025, 2026), which lowers every chance of being found again.
