# F374: does New York State's open-data site hold files that were loaded twice? (audit, plan written December 27, 2026, before the scan)

Same rules as F372 (`research/ctportal/PLAN.md`) for data.ny.gov:
1. Every file of type "dataset". Rows per load time first, then the full content of every file with 20 to 60,000 rows, and for larger ones the site's own grouping where it answers.
2. A record repeats only if every public column is the same, map columns left out.
3. A file is marked only if a whole block repeats (a year, a day, a place, a load), not for scattered repeats that can be right.
4. Each marked block is checked against another source of the same office, or against the neighboring years, before it is called an error. Laws, notes and the file's own description are read first.
5. Blind second count before anything is made public. No names of private people. An error in a file is not a wrong payment.
Files of the railroad and subway office (MTA) are on the same site and count too.

## Log (December 27, 2026)
**Subway turnstile files, 2014 to 2022** (nine files, all days counted on the site itself): 
- In twice, every record exactly two times: 18 whole weeks. 2015: December 19-25. 2016: February 27 to March 4. 2018: December 22-28. 2019: September 14-20, October 12-18. 2020: 13 weeks between February 22 and October 9. Besides, January 1-9, 2015 nearly complete (1,086 of 252,057 records only once).
- Missing whole weeks: 21. 2015: from October 24, November 7, November 21. 2016: June 4 and 11, July 2, December 10. 2017: February 4, March 18, June 3, June 24, September 2, December 2. 2018: March 10, September 1, November 3. 2019: February 23, June 15, August 3. 2020: August 8, September 26.
- 2014 (from February 1), 2021 and 2022: complete, nothing double.
- To say with it: the counters are running totals, so a doubled record doesn't double the riders if one sorts by time; row counts and averages of rows do suffer. A missing week can't be repaired from this file; the total over the gap can be read from the counter, the days can't.
- The office's own old weekly files (web.mta.info) refuse automated reading: not read.

**Ten smaller files with whole blocks more than once** (numbers in `audit.json`): CUNY enrollment by college and in total (fall 2019 three times), auto insurance complaints (2024 twice), fraud checks in welfare and food stamps (January to March 2026 five times, April to June 2026 and three more quarters two times, July to September 2017 three times), closed welfare cases (July and August 2017 twice, October 2020 to March 2021 three times), youth in custody (2016 twice), airport passengers (1997 to 2022 three times, 2023 twice), Long Island Rail Road elevators (January 2021 to June 2022 twice), Power Authority rates (two dates twice), oil and gas wells (1993 twice).
- **Second count (a separate Claude that saw only the file names and the question): holds, with corrections.** We had dropped only exact copies; a copy with one changed field is still a copy. Early 2026 is 12,063 new cases, not 12,310; gas in 1993 and youth 2016 changed a little too. It also found that insurance complaints for 2015 and 2016 are the same (158 of 158 companies).
- Not counted as errors: six other quarters of the fraud file with two different versions (2015 Q3, 2016 Q4, 2017 Q4, 2020 Q1 and Q2, 2024 Q4); files that name no person and repeat for that reason (driver licenses); single repeats in the address list of companies.

**Thruway toll files** (found after the second count): 11 whole days twice in three files (May 30 and 31, 2018; March 21 and September 22, 2020 in the hourly file; September 13 to 19, 2020 in the 15-minute file). Where both 2020 files cover a day, they agree to the vehicle once each record is counted once (8 of 8 days). The hourly file for 2020 has no records for 57 days up to December 13.

**Read in full:** more than 960 of 1,039 files. Not read: files under 20 rows, and a few of 17 million rows and more where the site gives up.
