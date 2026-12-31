# F689. "We grew": how often is that only true because last year's number was changed?
Written December 31, 2026, 12:31, before any count. Seen before: the same files for F688 (slips by powers of ten), where 127,860 of 4.7 million figures of half the companies had been changed later. Direction not seen.
**Data.** Annual reports (form 10-K) of 818 American companies in the SEC's tagged data, as saved December 18, 2026. Not a random sample: large and small companies on lists of ours, mostly still alive.
**Items.** Sales (the tagged item for total revenue that the company uses in both years), operating profit, net profit.
**Count.** For each annual report: this year's number (N), last year's number as shown beside it (L2), last year's number as first shown in last year's own annual report (L1), same item. Years of 350 to 380 days.
- Changed: L2 differs from L1 by more than 0.5%. Left out: changes by a power of ten (typing slips), changed sign of the whole number (typing slips).
- "Turned to growth": N above L2 but not above L1. "Turned to decline": the opposite.
1. Share of reports with a changed last year, and how many went down or up.
2. Turned to growth against turned to decline, for each item. By year, by size.
3. Of all reports whose number is lower than last year's first number: the share that shows growth.
4. Near the line: |N/L1 - 1| under 3%, against the rest.
5. Why: is there a business sold or closed (item for discontinued operations in the report)? Then both years leave it out, and the comparison is fair, but only for what's left.
6. What came next: growth in the year after, against other reports that showed the same growth.
**Guesses.** A (65%) sales: turned to growth at least 1.5 times as often as turned to decline. B (50%) net profit: at least 1.2 times. C (60%) at least 12% of reports change last year's sales. D (55%) of the reports with lower sales than last year's first number, at least 4% show growth. E (50%) near the line the lopsidedness is stronger. F (45%) after "turned to growth" the next year's growth is lower than for reports with the same shown growth.
**What would make it empty.** Different items under one name, mergers counted twice, years with a changed calendar.
**Not a charge.** Rules require changing last year's numbers when a business is sold or a rule changes. No company named.
**Earlier work (looked up before the count).** Quantivex Research, October 2026: about 7% of yearly net profits are changed later, 56% of the changes go down; growth isn't looked at. "Recast" (GitHub, 2026): 26 reversals of direction among flagged cases, which way isn't said. "Reclassified to Conform" (arXiv 2609.38754): a method to rebuild histories.

## Results (12:34, first count, before the blind count)
8,802 yearly comparisons of sales, 785 companies.
- 2,143 times sales came in no higher than last year's first number. In 168 of them (7.8%; 6.5 to 9.2%) the report shows growth, because last year's number beside it is now lower. The other way round: 8 of 6,659 (0.1%).
- Both halves of the companies (8.7 and 7.0%), before 2018 11.4%, since 5.5%. Fell by more than 1% and shown as up by more than 1%: 135 of 1,892; the opposite 7 of 6,355.
- 153 of the 168 reports also carry a result from sold or closed businesses. The rules want both years without them.
- The middle case: shown +4%, against last year's first number -10%.
- The year after was like that of companies with the same shown growth (5.5 and 5.6%; down 25 and 23%). So it's no warning sign.
- Operating profit: 77 to growth, 26 to decline. Net profit: 13 and 9.
**Guesses.** A right (21 times). B right by the number (1.4 times), but 13 against 9 proves nothing. C wrong (6.3%, not 12%). D right (7.8%). E right for sales near the line? 38 of 168 and 0 of 8 were within 3%: too few to say, not settled. F wrong.
**Earlier work, second look.** On sold businesses and earnings management: Barua, Lin and Sbaraglia 2010; Ji, Potepa and Rozenbaum 2020; Inoue 2021. About costs and profits; we found no count for sales.

## Blind count G353 (12:40)
Same 168 and 8; 8,820 reports, 785 companies, 7.81% and 0.12%; 153 with a sold business. Random ten read by hand: all real. Of the 15 without a sold business one is a label that changed its meaning, one more probably; one of the 8 too. Some come from the new sales rules of 2018 and from mergers.
