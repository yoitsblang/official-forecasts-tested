# About $15 billion of Virginia's drug spending in the federal Medicaid file isn't real

**Written December 28, 2026.** Every state tells the federal government each quarter what its Medicaid program paid for every drug. The [file is public](https://data.medicaid.gov/dataset/d890d3a9-6b00-43fd-8b31-fcba4c8e2909), and researchers, reporters and Congress's own advisers use it. In that file Virginia is the third biggest drug spender in the country from 2019 to 2023, behind California and New York and ahead of Texas, which has more than three times as many people.

That can't be right, and the state has said so. What was missing is how big the error is, and which years still have it. We worked that out from the file itself.

![Virginia's drug payments in the federal file, and what is left after a repair](img/virginia-drug-file.png)

## What we found

- **About $15.0 billion between 2019 and 2024 can't be drug prices.** That's half of everything Virginia's insurers show for those years. We counted payments at least five times the normal price, and only the part above normal. "Normal" is the middle price of the same product in the same quarter in all states.
- **Most of it is far beyond five times.** Nine tenths of the money sits in rows more than fifty times the normal price. A prescription of salt water for a drip shows up at $1,020, normally $14. Fentanyl shows up at $2,755, normally about $3.
- **After the repair Virginia looks ordinary.** As filed, its insurers paid $261 a prescription in 2023. Without the impossible part it's $118. All other states, treated the same way, come to $128.
- **The newer quarters look fixed, the older ones don't.** From the summer of 2024 on the numbers are normal. 2019 to the middle of 2024 still holds the bad numbers in the file we downloaded today. We found no announcement about it.

## The state's own books say the same

In December 2025 a [state study of pharmacy managers](https://rga.lis.virginia.gov/Published/2025/HD8/PDF) printed what the insurers really paid pharmacies. Put next to the federal file:

| Year to June 30 | State's own claims | Federal file | Federal file, repaired |
|---|---|---|---|
| 2023 | $2.54 billion | $6.83 billion | $3.02 billion |
| 2024 | $2.65 billion | $5.38 billion | $2.70 billion |
| 2025 | $2.84 billion | $2.50 billion | $2.44 billion |

The two don't count exactly the same things. The federal file also has drugs given in clinics, and it hides very small entries. But the state's books come to $117 a claim for the first of these years, and our repaired figure for 2023 is $118.

## What was known before

- In August 2025 a pharmacy consulting firm used the official file, as anybody would, and reported that Virginia's Medicaid had [overspent by $10.86 billion](https://ncpa.org/newsroom/qam/2025/08/28/bombshell-virginia-medicaid-overspend) on drugs from 2017 to 2023. The national pharmacists' association called it a bombshell.
- Virginia answered that it had overreported since 2019, because of an ["incorrectly coded data extraction"](https://www.wtvr.com/news/local-news/virginia-medicaid-spending-report-sept-30-2025).
- An outside audit [agreed in January 2026](https://www.wtvr.com/news/local-news/virginia-flawed-medicaid-data-drug-rebates-march-27-2026). According to the TV station that got hold of it, the main reason was that the state had sent in whole hospital bills, not just the drug part. The station also wrote that the audit didn't say what the real numbers were.
- MACPAC, which advises Congress on Medicaid, warns in a [footnote](https://www.macpac.gov/wp-content/uploads/2024/12/EXHIBIT-28.-Medicaid-Gross-Spending-and-Rebates-for-Drugs-by-Delivery-System-FY-2023.pdf) that Virginia's payments may have "data anomalies". It gives no size.

So the error isn't our discovery. We didn't find anyone who had measured it.

## Why it still matters

- **The overspending mostly disappears.** So does the claim that Virginia gets almost nothing back from drug makers. As filed, refunds were 21% of spending in fiscal 2023. After the repair they're about 45%. That's still below the national 51%, but it's next to Ohio (43%), Mississippi (44%) and California (46%).
- **The bad numbers are still being copied.** [KFF](https://www.kff.org/medicaid/state-indicator/gross-medicaid-prescription-drug-spending/), one of the most used sources for health data, lists Virginia at $4.4 billion for fiscal 2024 with no warning. By our count about $1.8 billion of that isn't real.
- **It bends the national picture.** In 2023 Virginia's error alone was about 3% of all Medicaid drug spending in the file.
- **Virginia isn't the only one.** The same kind of goods at the same kind of price show up in the insurer rows of other states, on a smaller scale. North Carolina has $360 million of it in 2025, New York $304 million, California $233 million, Iowa $155 million.
- **A smaller oddity from Mississippi:** three entries for birth control rings are too high by almost exactly one or two million dollars each. 72 prescriptions are down for $2,004,564. Normally that many come to about $7,400. That looks like a filler number that was counted as money.
- **And one from Pennsylvania:** gas drops for babies went from about $9 a prescription to over $1,000 in the spring of 2025, $2.9 million by June 2026. Hospitals also use these drops during stomach exams, so whole hospital bills may have slipped in here too. That's a guess.

## What we don't say

- This is about a file, not about $15 billion that left the state's account. Virginia says the error touched neither payments nor refunds. We can't check that from outside.
- Our repair is an estimate. Counting only payments at least ten times normal gives $14.8 billion, fifty times gives $13.6 billion.
- We don't say pharmacy managers in Virginia work well or badly.
- For the other states we only see the pattern. We haven't asked them yet.

## How we checked

We came across this by accident, while looking for odd prices in all states. That search was planned beforehand, Virginia wasn't. A second counter, who got only the rules, started over from 43.6 million rows and landed on the same total to the cent. The second counter also found the state's own books, and we read them ourselves afterwards.

[The numbers by year and quarter](../results/stickerprice_virginia.json), the [rules](../plans/sticker-prices-by-state.md) and the [code](../code/augur/vadrugs.py) are here. If you see a mistake, please open an issue.
