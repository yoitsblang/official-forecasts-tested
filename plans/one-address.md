# F398: new companies by town, and one office that changes the ranking

Written December 28, 2026, 1:05 PM. The first count was made the same morning (F398), so this isn't a blind test. It's a description that needs a second count by someone who doesn't know the first one.

## Question
Connecticut's public business register has a town for every company. Does one address change which town looks like the best place to start a company?

## Source
data.ct.gov, file n7gp-d28j ("Connecticut Business Registry, Business Master"), one row per company, read December 28, 2026.

## Rules
- New in a year: `date_registration` in that year, all kinds of companies and all statuses, domestic and foreign.
- Town: `billingcity` in capital letters, exact spelling, `billingstate` CT. Misspelled towns stay out and are counted apart.
- An address: house number and street from `billingstreet`, without suite or unit, with Street, Road and Avenue shortened.
- One door: all rows whose street starts with the same house number and street name in the same town.

## Claims to check
1. Glastonbury has the most new companies of any Connecticut town in 2026.
2. Most of them (over 80%) have one street address.
3. Without that address Stamford leads and Glastonbury isn't in the first 20.
4. No other address in the register has even a tenth as many new companies in 2026.

## What it can't show
- The register holds today's address. A company that moved in or out since is counted where it is now, so the yearly growth at the address is only a rough picture.
- A mailbox address is legal and common. Nothing here says that any company there does something wrong.
- An address on paper isn't where the work is done, for other towns either.

## In public
The address and the firm that runs the office are not named. No company is named.

## Second count, December 28, 2026, 1:04 PM
Made by a separate AI helper from the rules alone, without the first numbers.
- New companies in 2026 through December 27: 64,424 in the register, 53,861 with a Connecticut address.
- Glastonbury 3,181, Stamford 2,658, Bridgeport 2,495, Hartford 2,014, New Haven 1,775.
- One door has 2,710 of Glastonbury's. That's 85.2% of the town and 4.2% of the state. Without it Glastonbury has 471 (25th) and Stamford leads.
- In 2025 the same door had 1,774 (79% of the town). Glastonbury was third, and Bridgeport led with or without it.

Claims 1, 2 and 3 hold. **Claim 4 is wrong.** The next doors are in Fairfield (375, 14% of the big one), Hartford (291, 11%) and West Hartford (189). The first count had missed them because their address is typed in many ways.

## Part 2: does it change the regional picture? (written before the careful count, after a rough one)
The state's data partner CTData publishes starts, stops and net new companies per planning region from the same register (post of August 6, 2025). It reports that the Capitol region (Hartford and around) passed the Western region (Stamford, Danbury and around) between 2010 and 2024: 27% against 22% of net new companies in 2024.

Rules:
- Region of a town: the state's town file (5c5g-mddb).
- Starts: first formation or registration filing. Stops: dissolution, cancellation, withdrawal, forfeiture or revocation filing in the filing history (ah3s-bes7), one per company and year. Net is starts minus stops.
- First check: the same method has to come within 5% of CTData's published 2024 net numbers for the two regions. If it doesn't, only starts are used and the text says so.
- Mailbox doors: every address with 100 or more new companies in any one year from 2018 to 2026, in all regions, not only the Capitol one. All spellings of the house number and street count.
- Compare Capitol and Western per year, with all companies, without the one big door, and without all such doors.

Claims:
5. Without the one big door the Capitol region still leads in 2024.
6. The one big door is more than half of the Capitol region's lead over the Western region in 2024.
7. With all such doors out in both regions the lead in 2024 shrinks by at least half.

## Result of part 2, December 28, 2026
First check passed: 10,334 against the published 10,447 and 8,572 against 8,536. Claims 5, 6 and 7 hold: the lead of 2024 is 1,762 as counted, 709 without the one address, 468 without the four addresses with 100 or more. A second count from the raw files by another AI helper got 1,770, 713 and 472.

It also showed where the result is weak. With companies closed by the state counted as stops, the lead is 122 and turns to −317 without the address, so claim 5 fails under that method. Without reinstatements claim 6 fails (48.5%). The published numbers fit the method that has reinstatements in and state closings out.
