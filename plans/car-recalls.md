# F329: your car has a known problem. Will it be recalled? (registered December 25, 2026, before any complaint was joined to a recall)

Use: a recall repair is free, and owners who paid for the same repair shortly before can claim the money back. So the chance of a recall says when to keep the receipt, wait, or bargain.
Data: NHTSA complaints (2.2 million rows), recalls, investigations, files of December 25, 2026.
Unit: make, model, model year and part (first word group of NHTSA's part name, old and new names joined), at a snapshot day S. Counted when it has 3 or more complaints received in the
24 months before S and the car is at most 20 model years old.
Outcome: a new vehicle recall, received by NHTSA in the 12 months after S, that lists the same make, model, year and part.
Known at S only: complaints by date received (3, 12, 24 months, ever; crash, fire, injuries; other parts of the car; same part in neighbour years; whole make), investigations opened and not
closed by S, recalls received before S (same cell, neighbour years, make), age, part.
Model: boosted trees, chances calibrated on the last training snapshots. Training snapshots January 1 and July 1 from 2008, only those whose 12 months are over by S.
Practice: S = January 1, 2019, 2020, 2021, 2022. Exam, once: January 1, 2023, 2024, 2025 and December 19, 2025 (files end December 18, 2026).
Rivals: most complaints in 12 months; open investigation first, then complaints.
Claims (exam, four snapshots together):
1. Even with 20 or more complaints in a year, fewer than 15 in 100 cells are recalled for that part in the next year.
2. Our top 500 per snapshot hold at least 1.5 times as many recalls as the 500 with most complaints.
3. They also beat "investigation first, then complaints" by at least 15%.
4. Area under the curve at least 0.78.
5. Honest chances: in each band (under 2, 2 to 5, 5 to 10, 10 to 20, over 20%) with 100 or more cells, what came is between 0.75 and 1.33 times what was said.
6. With an open investigation the recall comes at least 3 times as often as in cells without one and as many complaints (matched by thirds of the 12-month count within part).
Then a blind second count of claims 1, 2 and 6 by someone who sees neither code nor numbers, and a sealed list for December 25, 2026.
Limits known now: a recall may cover only some builds of a car; the part names are coarse, so a recall can be for another fault of the same part; both make the chance too high for one owner.

## Changed after practice, before the exam (December 25, 2026)
- Practice year 2019 was mostly the Takata air bags, recalled on a public schedule fixed years before. Recalls whose text names Takata are left out, as outcome and as history.
- Chances ran too high after that wave ended: they are now set on the last three years of training snapshots, not two.
- Many of these recalls do not name Takata: every recall whose text speaks of an inflator that may explode or rupture, or of humidity, is left out the same way.
