# 76 of 169 Connecticut towns filed no state claim for unpaid business property tax in five years

*December 29, 2026. Counted by two separate programs. Stamford and the largest of the 76 towns were asked about it the same day.*

When a Connecticut business doesn't pay the town's tax on its equipment and stock, the town can file a public claim with the Secretary of the State. It is a strong one. Under [state law](https://www.cga.ct.gov/current/pub/chap_205.htm) (sections 12-195a to 12-195g) it goes ahead of the claims already on file, a bank's included, unless another law says otherwise. It lasts fifteen years. The town has to file within two years of the assessment.

Some towns file these by the hundred each year. **From 2021 to 2025, 76 of the 169 towns filed none.** Together they bill about a quarter of the state's tax on business equipment.

![Claims filed from 2021 to 2025 in the 24 towns that bill the most tax on business equipment](img/town-tax-claims.png)

## What the records show

The twelve towns that bill the most:

| Town | Tax billed on business equipment, five years | Claims filed 2021 to 2025 |
|---|---|---|
| Hartford | $309 million | 1,729 |
| Bridgeport | $249 million | about 4,670 |
| **Stamford** | **$188 million** | **6** |
| Waterbury | $149 million | 2,510 |
| New Haven | $142 million | about 3,870 |
| Norwalk | $125 million | 1,075 |
| Waterford | $123 million | 527 |
| **Stratford** | **$94 million** | **none** |
| **Windsor** | **$92 million** | **none** |
| **Middletown** | **$82 million** | **none** |
| Bristol | $76 million | 1,322 |
| Danbury | $75 million | 2,589 |

North Haven ($55 million) and Hamden ($53 million) filed none either.

- **Stamford** bills the third most in the state. It filed three claims in 2021, one in 2022 and two in 2023. The last was on August 2, 2023.
- **Ten towns filed more than half** of the roughly 45,400 claims.
- **Some have started again.** Seven of the 76 filed in 2026: Windham 190, Cromwell 172, Simsbury 102, Ashford 57, Warren 18, Mansfield 7 and Hebron 2. That leaves 69 with none in six years.
- **Many used to file.** Forty of the 76 have older claims in the file. Shelton has 804 from before 2021, Windsor 216. Thirty-two towns don't appear at all.

## Does the claim work?

**Two tax offices say no.** Both answered on December 29, and both have chosen not to file.

- Wallingford: "We have not found this tool to be effective." It has never seen an unpaid tax collected because of such a claim.
- Shelton, which filed 804 before 2021, says the same after more than thirty years of experience. It holds back health permits, takes money from bank accounts by court order, sends a constable or a marshal in person, and uses a collection agency. It finds that those work better.

So for these two the zero is a choice, and the title of this page shouldn't be read as a mistake by a town.

The state's file can't settle that, but it says something. A town has to file a discharge once the tax is paid in full. Of the 62,976 claims filed from 2011 to 2020, **33,142, or 53%, have a later filing**, in the middle case about eleven months after the first. The file doesn't name the kind, but a discharge is the likely one. It differs a lot by town: 90% in Newington, 85% in Shelton, 24% in Bridgeport, 11% in Norwalk. So in many towns about half or more of these bills seem to get settled after the claim. Whether the claim was the reason, we can't see.

## What we don't say

- Not that a town lost money. The dollars are the tax billed, not the tax unpaid. A town may collect nearly all of it, and a few large companies that always pay can make up most of the bill.
- Not that these towns do nothing. They can send a marshal, go to court, or file against real estate. None of that is in this file.
- Not that a town broke a rule. The law gives a town this place in line once it files. We found nothing in it that says a town has to.
- Not that a claim would have brought in the money. A business that closes often leaves little behind.
- Not that it stays this way. Hartford filed none in 2020 and 2021, then 1,143 in 2025.

So a zero is a question for the town, not an answer. For a town that hasn't used this tool in years, it may be worth a look while the two years for the newest bills are still running.

## How we did it

The claims come from the state's open [file of liens](https://data.ct.gov/d/xfev-8smz), as of December 29, 2026. The tax comes from the state's [list of town levies](https://data.ct.gov/d/he33-brru), fiscal years 2022 to 2026. Norwalk books part of its tax under its districts, so we added those. Fire and other districts are counted apart. In Middletown one fire district does file, while the city doesn't.

The state's file drops a claim a year after it ends. These last fifteen years, so everything filed since 2011 should still be there. More than half of the claims from 2012 have a later filing, which is often the release, and they are still in the file too. That's why we read a zero as "never filed".

We [wrote down three guesses](../plans/town-tax-claims.md) first. At least 25 towns with none: it was 76. The busiest tenth of towns filing at least ten times as often per tax dollar as the middle town: true. At least 100 claims with a wrong end date: wrong, there were about ten.

Our first count said 70 towns, because it gave some towns a claim that a person or company with a similar name had filed. The second program caught it. No business is named here.

Run it yourself: `python -m augur.townliens get`, then `count`.
