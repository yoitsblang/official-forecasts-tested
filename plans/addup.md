# F579. Why doesn't it add up? How often do the bookkeeper's old tricks point at the right line?

Written 07:31 AM, December 30, 2026, before any list was tested.

**Question.** A list of amounts and its total disagree. Old rules say: a gap that divides by 9 means two exchanged digits; half the gap may stand on the wrong side; the gap itself may be a line left out. How often is that right, and can a program say how sure it is?

**Lists.** Real ones from F515: 26 state agencies' monthly payments (public checkbook) and a wholesaler's invoices (Online Retail, UCI Machine Learning Repository, CC BY 4.0). A list is one agency and month, or one invoice, with 10 to 300 lines. Split by a hash into practice and exam.

**Planted slips, one per list, equally often**
1. a line left out of the total, 2. a line counted twice, 3. a line taken off instead of added, 4. two neighboring digits exchanged in a line, 5. one digit wrong in a line, 6. a decimal point one or two places off in a line, 7. the last two to five lines left out (a sum that ends too early), 8. a slip in the total itself (two digits exchanged or one wrong).
Also 9: a random gap that no single slip explains.

**The search.** For each kind it lists all lines that would explain the gap to the cent. Then the new part, a chance test: the same search runs on 400 made-up gaps of about the same size. If those find an explanation of that kind nearly as often, the explanation is worth little. The kinds are ranked by how rarely chance gives as many or fewer lines. "Sure" means chance explains fewer than 1 in 50 made-up gaps in that way and only one line fits.

**Measured on the exam half, once.** How often the first answer names the right line and kind, how often it's among the first three, how often "sure" is right, and how often a random gap gets a "sure" answer. And for the old rule: of all gaps that divide by 9, how many are exchanged digits.

**Guesses, with the chance from our own record**
A. The first answer is right for at least 60% of the planted slips. (share: 57)
B. "Sure" answers are right at least 90% of the time. (share: 57)
C. A line left out is found more often than exchanged digits. (direction: 67)
D. Of gaps that divide by 9, fewer than half come from exchanged digits. (share: 57)
E. In lists of more than 100 lines the first answer is right less than half as often as in lists of 10 to 30 lines. (size: 31)

**Limits.** One slip per list, planted, equally often. Real books have several slips at once, and nobody knows how common each kind is. An answer is a place to look first, not proof.

## Settings fixed on the practice half (07:32 AM, December 30, 2026)
One change made while practising: the kinds are ranked by the chance of each explanation (how many ways a slip of that kind could have happened in this list, "something else" counted as one more kind) instead of by the made-up gaps. Both rank nearly the same (81 against 80 of 100 right), but the first gives a chance for each line that can be checked. "Sure" now means a chance of at least 90%. A line with the same amount as the planted one counts as right, because the gap can't tell them apart. Practice: first answer right 81 and 82 of 100, "sure" right 100 and 99 of 100. Code: page_addup/addup.js and research/addup/test.mjs, unchanged for the exam.

## Results (exam half opened once; written 07:39 AM, December 30, 2026)
Two sources, 1,000 lists for each of nine kinds and each source. Numbers: public payments / invoices.
| | Ours | Blind second count (own program) |
|---|---|---|
| First answer right, eight kinds | 80 / 83 | 80 / 82 |
| "Sure" (90% and more) right, random gaps included | 100 / 99 | 100 / 99 |
| "Gap divides by 9": share that is exchanged digits | 51 / 43 | 52 / 42 |
| "Gap / 9 is one digit and zeros" | 93 / 93 | 94 / 93 |
| "Gap equals a line": left out or twice | 93 / 89 | 92 / 89 |
| "Half the gap equals a line": wrong sign | 85 / 72 | 83 / 74 |
By kind, first answer right: left out 98 / 93, twice 99 / 100, wrong sign 97 / 91, exchanged digits 47 / 74, one wrong digit 5 / 12, decimal point 98 / 98, sum ends early 100 / 100, slip in the total 96 / 98.
The table of the old rules was added after the exam half was opened, from the same planted lists; the second count made it from its own.
**Guesses.** A held (80, 83). B held (100, 99). C held. D held over both sources together (47%), not for the payments alone (51%). E failed: 74 and 70 of 100 in long lists against 85 and 86 in short ones.
**Weakest point, found by the second counter:** one slip per list. With two slips the program still says "sure" in 3 and 6 of 100 lists and is then never fully right; in 88 of 284 such cases it names one of the two. If such lists were as common as single slips, 99% would fall to 90 to 94%.
