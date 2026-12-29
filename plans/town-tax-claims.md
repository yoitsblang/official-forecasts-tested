# F465. Which Connecticut towns use their strongest claim for unpaid business taxes?
Rules written 08:45 AM, December 29, 2026, before any town's number was seen. Seen: 146,731 municipal claims in the state file in all, filed from 2006 to December 28, 2026.

**Law.** If a company doesn't pay the town's tax on its equipment and stock, the town can file a claim at the Secretary of the State (General Statutes 12-195a to 12-195g). Since July 1, 1999 that claim goes ahead of every earlier claim, banks included (12-195b). It has to be filed within two years of the assessment and lasts fifteen years (12-195d). When the tax is paid, the town has to file a discharge (12-195g).

**Data.** The state's file of liens (data.ct.gov xfev-8smz, kind MUNICIPAL, first filings); the towns' lists of taxable property (business equipment, "personal property") and tax rates; the register of businesses.

**Counted**
1. For each of the 169 towns: claims filed in each year 2021 to 2025. A claim belongs to the town named as the creditor (also its city, tax collector or tax district). Fire and other districts are shown apart.
2. Towns with no claim at all in the five years, and with fewer than one a year.
3. Claims per million dollars of yearly tax on business equipment, so that large and small towns can be compared.
4. Claims with an end that isn't fifteen years after the filing.
5. Town claims filed under the ordinary kind (five years, no priority) in place of the tax kind.

**Guesses.** At least 25 of 169 towns filed none in five years (65%). The most active tenth of towns files at least ten times as often per tax dollar as the middle town (60%). At least 100 claims have a wrong end (50%).

**What it can't show.** That a town loses money: it can use marshals, court or a claim on real estate, or may have nobody who owes. Claims that ended or were discharged more than a year ago are gone from the state's file, so older years are too low. A town with few claims is a question, not a mistake. No business is named.

## Results (December 29, 2026; second program by a helper that saw only the rules)
Both counts: 121,215 first filings; 76 of 169 towns with none from 2021 to 2025, 69 with none through 2026, 32 never in the file. The first count said 70: it gave a town a claim when the filer was a person or firm with the town's name in its own name (Thompson, Union, Warren) or only an address there (Avon, Chester, Orange, Shelton), and left out Pomfret's joint town and fire district. The second count was right and the program was changed. Bridgeport 4,672 and 4,671, New Haven 3,871 and 3,873; other towns differ by at most two.

Tax on business equipment, fiscal 2022 to 2026: the 76 towns bill $1,093.2 million of $4,327.3 million, 25.3%, with Norwalk's districts added to Norwalk (its own line is zero for 2022 and 2023 and blank for 2024).

Guess 1 (at least 25 towns with none): held, 76. Guess 2 (most active tenth at least ten times the middle town per tax dollar): held, 28.6 against 0.33 per million dollars. Guess 3 (at least 100 wrong ends): failed, 7 in one count and 10 in the other.

The rule above said discharged claims are gone after a year. The data say otherwise: 47 to 60% of the claims of 2011 to 2020 have a later filing and are still there. So a zero reads as never filed, back to about December 28, 2010. The file doesn't say what a later filing was.

What weakens it: billed is not unpaid; other ways to collect are not in this file; 40 of the 76 filed before 2021 and 7 began or resumed in 2026; filing comes in bursts (Hartford none in 2020 and 2021, 1,143 in 2025); towns with none are smaller, middle levy $6.5 million against $16.6 million.
