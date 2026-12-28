# F379: when a hired fundraiser asks for a charity, how much reaches the charity, and is the promised minimum kept? (audit, plan written December 27, 2026, about 7 PM, after seeing the columns and three sample rows, before any sum)

**File.** "Charitable Solicitation Campaigns", Connecticut Department of Consumer Protection, on data.ct.gov (q7t6-9q4w), 7,450 rows. Paid solicitors must register each campaign and report the gross, the expenses and what the charity kept. The contract's minimum share is there too.

## Rules
1. One row is one report. Rows that are the same in every column count once. If one report number appears more than once, the last row counts.
2. A report counts if the gross is above zero. Reports with no gross are counted apart.
3. Check the state's arithmetic first: gross minus expenses against the amount kept (within $1 or 1%), and the share in percent against both. Rows that don't add up are counted apart and tested both ways.
4. **Share that reached the charity** = sum of amounts kept / sum of gross. Also: the middle report, the part of reports where the charity got less than half, less than a quarter, and nothing or less than nothing. By year in which the report ends (or the campaign, if the report has no end), by way of asking (phone, mail, door to door ...), by size.
5. **Promise.** Minimum share: values up to 1 are shares, values above 1 are percent. A promise is broken in a report if the actual share is more than 1 point below the minimum. Counted: reports, and the dollars missing. A minimum of zero or blank is no promise and is counted apart.
   A campaign can have several reports, and a promise can refer to the whole campaign. So the same per registration number, all reports together. **That one is the headline.**
6. Same measure for the ten fundraisers with the most money, without names.

## Limits known beforehand
- A low share is legal. The Supreme Court struck down laws that set a minimum (Riley, 1988). A first letter to new donors often costs more than it brings.
- The sums may be for the whole country, not for Connecticut alone.
- What charities report is not audited here. The minimum in the file may be a guess of the clerk or a different base (for example a fixed fee).
- No names of charities or firms in public. No charge of fraud.

Then a blind second count (G202) before anything is public.

## After the first count (December 27, 2026)
- The law ([CGS 21a-190f](https://www.cga.ct.gov/current/pub/chap_419d.htm)): every contract must state the minimum the charity will receive as a share of the gross, **not counting what the charity itself pays as expenses** (d). A report on the money is due within 90 days after the campaign ends (j).
- 1,194 campaigns show a minimum of 100%, and the charity got less in 1,180 of them. These look like fixed-fee contracts: the charity gets all the gifts and pays the firm afterwards. So "broken" is the wrong word there. The entry itself is what misleads: it tells a donor "100%". Shown apart. The word "fell short of the minimum" is used only for minimums under 90%.
- Added question 7: closed or ended campaigns with no money figures at all, by registration number, ended before September 1, 2026.

## After the blind second count (G202, December 27, 2026)
- **Mistake in the first count.** The minimum column is in percent points. "1" is 1%, not 100%. Proof: for minimums between 1 and 99, 1,123 of 2,328 reports have a real share within half a point of the number read as percent, none read as a share. The line above about "1,194 campaigns with a minimum of 100%" is wrong and withdrawn. Only 23 campaigns have a real minimum of 99 to 100%.
- After the fix both counts agree: 907 of 4,070 campaigns (second count 908 of 4,071, with the one row that does not add up) are more than one point below a minimum between 0 and 90%, and 818 of those lost money. One campaign is $56.7 million of the $147.6 million missing.
- Also taken from it: national campaigns report national numbers (form CPC-59), costs include what the charity paid others, 456 blank and 308 zero are two different things. Repeated reports change no share by more than 0.6 points.
