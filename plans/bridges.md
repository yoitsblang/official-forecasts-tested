# Which bridges will be closed? The government's condition label against a forecast

Written 2026-12-23 22:16 UTC, before any closing after 2019 was looked at bridge by bridge. (Known beforehand: the totals of closed bridges in the files of 2024 and 2025, 3,527 and 3,587, from checking the copy against the official data.)

**Question.** Of about 620,000 US highway bridges, about 1,000 a year go from open to closed in the federal record. The public label is Good, Fair or Poor. Does a forecast from the same record say better which ones close?

**Fairness.** The label describes condition; it was not made to forecast closings. So the main official rival is stronger than the label: the lowest of the condition ratings (0 to 9), and among equals the bridges with a weight limit first. A second rival is a plain table of past closings by rating, weight limit and inspection interval.

**Data.** BridgeSpan 1.1.0 (yearly copy of the National Bridge Inventory, CC BY 4.0). Checked: closed bridges equal the official counts in 2024 and 2025, traffic equal for 99.98% of matched bridges. Closed = item 41 code K. A bridge that leaves the record counts as not closed.

**Forecast.** Boosted trees on the file of year t and the five before it (ratings, load rating, weight limit, inspection interval, age, size, material, traffic, detour, owner, past closings of the county, owner and state, distance to the nearest recent closing). Settings chosen on closings of 2014 to 2019 after training to 2013. Then trained once on answers up to 2019 and frozen.
On those older years: first 5,000 bridges a year .304 of the closings against .188 (rating and limit); as many as are labelled poor .755 against .656; not labelled poor .215 against .078; five years, riskiest 1,000: said .42, closed .33.

## Claims (files of 2020 to 2025, opened once; ranges by redrawing states)
- C1. First 5,000 bridges a year: ours holds at least 1.4 times the closings of the official order, range of the difference above zero.
- C2. As long a list as the poor label: at least 5 points more closings than the label.
- C3. Bridges not labelled poor, first 5,000 a year: at least twice the closings of the official order.
- C4. Number expected within 15% of the number closed.
- C5. File of 2026 (new record format): ours ahead in the first 5,000, range above zero.
- C6. Five years ahead from 2019 and 2020: of our riskiest 1,000 at least 28% close, and more than 1.5 times the official order's.

**What would make it wrong or unfair:** closings for planned replacement are counted like closings for danger; closings are recorded once a year, short ones are missed; states record differently. A bridge on a list is not unsafe because of it, and one off the list is not certified safe.

## Result, opened once 2026-12-23 22:22 UTC (exam.json): five of six claims held
C1 held: .313 against .200 (1.56 times, difference .061 to .177). C2 held: .714 against .593 (.077 to .168). C3 held: .208 against .073. C4 held: 5,579 expected, 5,848 closed. **C5 failed:** file of 2026 .253 against .244 (-.068 to .074). C6 held: 33.3% of the riskiest 1,000 closed within five years, official order 10.7%.
After the fact on C5: 39 of the 1,039 closings are in Puerto Rico and 43 in Kansas, 41 of them bridges the official order had near the top, mostly rated 0 and open before; the new format seems to have made them "closed". It stays a failure.

## Added after the test (22:52 UTC)
- **Records lag.** Pittsburgh's Charles Anderson Bridge closed on 1 February 2023 and is open in the file of 2023. So part of the closings "after" a file had happened before it came out. Same test with a record one year older, where every closing comes after the record used (`older`, older.json): first 5,000 .286 against .195 (difference .049 to .136), as long as the poor label .683 against .558, not labelled poor .203 against .075; 2026 .261 against .215 (-.020 to .098). The lead does not come from the lag.
- **Old federal sufficiency score**, rebuilt from the coding guide of 1988 (worked example 37.4 comes out as 37.4), for the bridges of the official files of 2024 and 2025 whose numbers match: first 5,000 .193, rating order .243, ours .286 (ours minus score .030 to .156).
- **File of 2026**: inspection details are missing for 15% of bridges and some dates are impossible; filled with the same bridge's entry of 2025 before the lists for 2027 and 2028 are made.
- Lists: mean of two fits, all years and the last eight (on 2020 to 2026: .311 against .307 and .302 for one fit; chosen after seeing that).

- **2026 status:** blank for 11,350 bridges, nearly all in Michigan, so the count of new closings there in 2026 is 1. Filled from 2025 for the new lists (found by the second check).

## Second check, 2026-12-23 22:56 UTC
A separate agent, own code, own model (54 inputs, learned on files 2005 to 2018), not told our results. Tables equal the official files. List as long as the poor label, 2020 to 2025: .719 against .593 (difference .096 to .165), 2026 .688 against .595; ahead in all seven years; first 5,000 .318 against .204; not labelled poor .215 against .067; plain logistic .634, stronger logistic .668; closings shuffled within rating, limit and year: .601. Each state its own list as long as its own poor list: .676. State totals are off by up to about 75%: do not use them. Short list 2026: .273 against .243, not certain.

## Sealed 2026-12-23 23:07 UTC
`ledger/world2027/bridges_2027.json`, sha256 af577b04c0ca (field "made" is the start of the run, 18:03). 620,485 open bridges. Closed in the file of 2027: 944 expected, 302 of them in the first 5,000. Open in 2027 and closed in the file of 2028: 977 expected, 297 in the first 5,000. To be scored on: closings among our first 1,000, first 5,000, and the official first 5,000; expected number within 15%. Ours should be ahead of the official order at 5,000 in both.

## After sealing, 23:21 UTC
Both chances together, tested on records 2019 to 2024 with answers to 2019 (two_years.json): first 1,000 a year 1,092 closings within two files, official order 384; first 5,000 3,200 against 2,153, of 11,441. **Weakness of the sealed numbers:** right up to about 12%, too high above: ranks 1 to 100 said 47%, happened 29%. The order is what counts; the sealed file is not changed. (A first version of this check ranked bridges wrongly because those closed in the first year had no second chance in the stored table; found because the top 100 closed less often than the next 400.)
