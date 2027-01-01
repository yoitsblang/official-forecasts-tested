# How fast schools spend a building loan, and who should spend most next

**In plain words.** When voters approve a school bond, the district borrows the money and then has to build. How long does that take? California districts report every year how much of each loan is spent. We put nine years of those reports together, for schools and community colleges.

![Share spent by years since the sale, and the forecast for the twelve districts with the most expected spending](img/bond-spending.png)

**What came out**
- **After one year less than a quarter of the money is spent, after two years half, after three years three quarters, after five years nearly all of it.** So when a bond is sold, most of the work is still two to three years of building away.
- **A year ahead it can be forecast, roughly.** From what was left on June 30, 2024, we forecast what would be spent by June 30, 2025. In total $7.6 billion, and it came to $8.3 billion, so we were 9% low. For a single district our usual miss was $8.2 million. The better of two simple rules misses by $10.9 million.
- **The next year is sealed.** Of the $22.5 billion that was left on June 30, 2025, we expect $8.8 billion to be spent by June 30, 2026 (between $7.4 and $9.7 billion). The numbers for [all 435 districts](../live/bondspend/2026.json) are written down. The reports are due January 31, and we'll score it in March 2027.

**What it's good for**
- **Builders, suppliers, architects:** the list shows which districts are sitting on building money and are likely to spend it, long before single jobs are put out to bid.
- **Parents and voters:** if your district has spent less than half after three years, it's slower than usual. That can have good reasons, such as permits or a lawsuit. It's a fair question for the bond oversight committee.
- **Districts:** a yardstick for your own plan. Under federal tax rules, districts generally have to expect to spend 85% within three years. At three years, 74% of these loans had got there.

**How we tested it.** The rules and our guesses were written down before any spending was added up. We practiced on reports up to 2024 and opened 2025 once. Ranges that should hold 80% of the time held 79.6%. A second program, written from the rules alone, got the same curve, the same totals and the same misses for the simple rules.

**Where it falls short**
- We guessed that 35 of our top 50 would be in the true top 50. It was 33, and the plain rule by age got 34.
- For the total alone, the plain rule is as good as our model. The model only helps with single districts.
- Ranges for a single district are wide. For some the low end is nothing at all.
- It only covers money that was already borrowed by June 2025. New loans come on top.
- It's built on what districts report, and [some of those reports don't fit the books](213-bond-money-left.md). Only about 6 in 10 reports due to the state come in, counting all kinds of borrowers. If the missing ones are slower, the real curve is slower too.

We looked for a spending curve made from these reports and didn't find one. There may be one.

Data: [DebtWatch](https://debtwatch.treasurer.ca.gov/) of the California State Treasurer, downloaded January 1, 2027. Code: [bondspend.py](../code/augur/bondspend.py), rules, guesses and all results: [bondspend.md](../plans/bondspend.md).
