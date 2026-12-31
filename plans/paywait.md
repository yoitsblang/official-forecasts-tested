# F687. How long does a local government take to pay a bill, and what makes it slower?
Written 2026-12-31 11:59. Seen before: single rows of the four files while checking something else in them, among them a few bills in Fulton County paid three to six months after their date. Not seen: any average or count of waiting days.
Data: Baton Rouge LA (2017-2026), Fulton County GA (2022-2026), West Hollywood CA (2015-2026), Framingham MA (2013-2019). All publish the vendor's own invoice date and the payment date.
Rules
1. A bill = same vendor, invoice number, invoice date and check, added up. Left out: voided or cancelled, sums of 0 or less, banks and cards, catch-all vendor names, wires, bills with no number, and waits below 0 or above 730 days (counted apart).
2. Wait = days from invoice date to payment date. This is NOT the time the office had the bill: vendors may send it late. So say "from the date on the bill".
3. For each place and year: the middle wait, share over 30, 60 and 90 days.
4. What goes with a long wait: size of the bill (under $500, to $5,000, to $50,000, above), vendor's first bill ever in the file (from the second year on) against its later ones, day of the month on the bill, month, department.
5. Test: a table built on the years before the last full one, by department and vendor history, has to beat "the place's middle wait" on the last year (average miss in days, and picking the bills that wait over 60 days). 
6. Same vendor compared with itself: first bill against its fifth and later ones.
Guesses: A (75%) the middle wait is under 30 days in at least three of the four. B (65%) a vendor's first bill waits longer than its later ones in all four, by 5 days or more. C (60%) small bills wait longer than large ones. D (70%) the vendor's own past wait predicts better than the department. E (60%) more than 1 bill in 10 waits over 60 days in at least two places. F (55%) December bills wait longest.
What would make it empty: invoice dates typed as the entry date, or dates that are the service month.
Use: a small business can see what to expect. Earlier work to look for: prompt payment laws, city audits, federal prompt payment scores.

## First count (12:00)
Middle wait from the date on the bill: Baton Rouge 15 days, Framingham 23, West Hollywood 25, Fulton 29. Over 60 days: 9%, 11%, 17%, 28%. Fulton went from 45 (2023) to 17 (2025, 2026). A right. B wrong (first bills: longer only in Fulton and West Hollywood). C wrong (no steady order by size). D half right (vendor beats department in two of four, little gain). E right (three places). F wrong: December isn't worst.
What nobody guessed: share waiting over 30 days by month on the bill. Budget year starts January 1 in Baton Rouge and Fulton: January is worst in both (31%, 63%). It starts July 1 in Framingham and West Hollywood: July 57% (June 17%) and 49% (June 39%, February 50%).

## Test on new places, written 12:01 before opening any of them for this
Claim: bills dated in the FIRST month of the place's budget year wait over 30 days more often than bills dated in the last month, and that month is among the three worst of the twelve. Any place with the vendor's invoice date, a payment date, one payment number and at least 3 full years with 3,000 bills a year. The budget year is looked up, not read from the data. Bills with a wait of 0 on more than half the lines don't count (the date is the entry date).
Guess G (75%): at least three quarters of the new places have first month worse than last month. Guess H (55%): in at least half the first month is the single worst.

## Result on new places (12:12)
Download of seven, plus Carson City. Three meet the rule (vendor's date, 3 full years, 3,000 bills): Moreno Valley CA (July 51%, June 37% over 30 days; July is the worst month; 12 of 14 years), Montgomery County MD (18% and 13%; July is sixth worst, December worst; 11 of 13 years), Carson City NV (0.9% and 0.8%: they pay nearly all within 30 days, so nothing to see; 4 of 6 years).
Out: Albany OR, Stutsman ND, Macoupin IL (the invoice date is mostly the payment date), Alaska (one year), Los Angeles (two full years, and it goes the other way: June 64%, July 40%).
Guess G right (3 of 3), H wrong (1 of 3).
Los Angeles 2012-2014 also has the date the receipt was entered: of bills paid after more than 60 days, three quarters had waited longer BEFORE that date than after it.

## Earlier work (12:14)
Paraguay, open contract data (Pane, Salazar, Paciello): 66 days for bills of the first quarter, 34 after October. So the pattern is known abroad. For US cities and counties by month: three searches, nothing found. Advice pages for vendors say the END of the year is the slow time.
Same vendors, same year, first month minus last month, share over 30 days: Framingham +25 points, Baton Rouge +13, Fulton +11, Montgomery +8, Moreno Valley +8, West Hollywood +7, Carson City -1, Los Angeles -19 (one full year). Blind count G352 started 12:15.

## Second count and the last check (12:20)
Blind count G352 agrees in all eight places (Moreno Valley: 655 vendors instead of 647, +7.5 instead of +7.6 points). It added: against the month just before, the first budget month was slower in 45 of 47 cases in the six places (checked: 7/7, 3/3, 5/5, 7/7, 11/13, 12/12). No single cause: slow start only in Baton Rouge, Fulton and West Hollywood, quick finish only in Montgomery, both in Framingham and Moreno Valley. The gap stays without first and last days of the month, long waits, utilities, and the largest vendor or department.
In our own first text "Los Angeles: two full years, June 64%, July 40%". By the rule for full years it is one year, 58% and 40%.
