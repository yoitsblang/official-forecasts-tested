# F364. The septic system passed when you bought the house. How long does that hold, and does the month matter?

Written December 27, 2026, before any outcome was counted; only the numbers of inspections per year and the column lists were seen. (Starting point: Gemini's C78, second list. Changed: the later permits for a new system are the judge, not only the inspector.)

**The rule.** In Delaware a home with its own septic system must have it inspected when it is sold ("Class H"). The buyer reads "satisfactory" and moves in. The inspector sees one day. The soil under the pipes is wet in spring and dry in late summer.

**Questions.**
1. Of systems that passed, how many get a permit for a replacement within 1, 2 and 3 years? By age, by what the inspector wrote, by kind of system.
2. Do inspections in February to April find more trouble in the drain field than in July to September, for the same kind of system?
3. If so: do systems that passed in the dry months need replacing sooner than those that passed in the wet months?

**Data.** data.delaware.gov: Class H inspections `cnha-4fxm`, septic permits `mv7j-tx3u`, joined by tax parcel. Names and street addresses are not downloaded.
- Practice: inspections 2012 to 2018, permits to the end of 2021.
- Exam: inspections 2019 to 2023 with permits to December 2026 (question 1 and 3), inspections 2019 to 2026 (question 2). Not downloaded until the claims are committed.

**What kills it.**
- A replacement within a few weeks is the sale itself (found bad, put right): counted apart; the clock for "passed" starts 90 days after the inspection.
- Homes of the same age and area that were not inspected: how often do they get a replacement? Without that number "x in 100" says nothing about the inspection.
- Other seasons for the tank and the box (concrete does not know the month): must show nothing.
- Inspectors differ: compare within the same inspector (kept as a number, never named).
- Houses sold in spring may differ from those sold in autumn: compare within age, county and kind.
- Groundwater measured by the state instead of the month.

**One-line rival.** Age of the system alone.

**What it can never show.** A failing system that nobody reports, and costs. Delaware is flat with high groundwater; elsewhere the numbers differ.

**Stop rule.** If fewer than 100 replacements follow passed inspections in practice, only question 2 goes on.

## Practice (inspections 2012 to 2018, 11,647; permits to the end of 2021)
- 55% of the inspections end "unsatisfactory", 25% because of (or also in) the drain field, the dear part.
- Drain field bad by the age of the last permit on record: under 10 years 8%, 10 to 20 years 12%, 20 to 30 years 23%, no permit on record (older than about 1985, or never asked for) 44%.
- Passed: 1.1% get a permit for a new system from day 90 to three years; "satisfactory with concerns" 3.2%. Homes never inspected: 0.6 to 0.9% in three years.
- Bad drain field: 51% have a replacement permit within three years, four in five of them within 180 days. 35% have no permit of any kind (same parcel number or within 40 meters); an upper limit, because parcel numbers change.
- Month: January to April 3.9 points more bad drain fields than July to November (0.9 to 6.4); tanks 0.1. Real, but small. Question 3 is dropped: only 37 replacements after a clean pass.
- Bad field, nothing replaced, inspected again later: 65% not unsatisfactory the second time (89).
- Inspectors with 100 and more inspections find a bad drain field in 11 to 34%.

## Claims for the exam (inspections January 2019 to 2026; replacements for those until November 30, 2023; written December 27, 2026, before the download)
Function `study("exam")`, unchanged.
1. Overall "unsatisfactory": 48 to 63%.
2. Drain field unsatisfactory: 21 to 33%.
3. By age the bad drain fields rise in this order: under 10, 10 to 20, 20 to 30 years, none on record; under 10 at most 13%, none on record at least 35%.
4. The table from practice is closer than the one average, whole range above zero.
5. Passed "satisfactory": at most 2.0% replaced from day 90 to three years.
6. "With concerns": at least twice the share of "satisfactory".
7. Bad drain field: 44 to 60% replaced within three years.
8. Of these at least 70% within 180 days.
9. Bad drain field: 25 to 42% without a permit of any kind within three years.
10. January to April has more bad drain fields than July to November, between 1 and 8 points.
11. Tanks: the same difference is between -2.5 and +2.5 points.
12. Bad field, not replaced, inspected again: more than half are not unsatisfactory the second time.

## Exam, opened once (December 27, 2026)
10 of 12. Failed: 5 (2.15%, said at most 2.0) and 6 (2.25% against 2.15%). Added afterwards, not a claim: cesspools and pits, which must be replaced within one year (rule read after the exam).
