# After a first job for the State of Connecticut, does a second one follow? For one company in three.

**In plain words.** A small business gets paid by the State for the first time. Is that the start of something, or was that it? We took every payment the State made from July 2019 to December 2026 and followed 1,734 companies that were paid for the first time between July 2021 and December 2024.

![What became of 1,734 companies after their first job, and how much a state contract helps](img/second-job.png)

**What came out**
- **34% got a new order.** That means the State paid them on a different order than the first one, between 6 and 18 months after the first payment.
- **6% were still being paid for the first job,** and 60% weren't paid at all in that time.
- **A state contract keeps the money coming, but it brings less new work than it seems.** If the first job ran under a state contract number, 68% were paid again. Without one it was 34%. That looks like twice the chance. But a lot of it is the same order going on. Counting new orders only, it's 45% against 32%. And if you compare companies whose first job was about the same size and was paid on one or on several days, it's 45% against 39%.
- **Two payments early are the better sign.** With a second payment day in the first 60 days, 52% got a new order later. With only one, 27%.
- **What you sell matters.** Translating (63%), therapy (49%), and food (46%) are at the top. Larger equipment (13%), consulting (20%), and tools (25%) are at the bottom. Consulting looks good at first, because those jobs are paid over a long time, but a new order is rare.

**What it's good for**
- **A small business:** don't plan your year on one state job. Two out of three times there's no new order within a year and a half. Use the months while the first job runs to look for the next one. Anybody can see the [state's bid and contract boards](https://portal.ct.gov/DAS/CTSource/portal-page) without an account.
- **The State:** six in ten new companies aren't paid again in that year. Some of that is normal, like a one-time purchase. Asking a few of them why would be cheap.

**What we can't say.** Not that a contract or an early second payment *causes* the next order. Companies that do steady work get both. And a company that wasn't paid again may not have wanted to be.

**How we tested it.** We wrote down the rules and five guesses first, practiced on companies that started from July 2021 to December 2023, and then opened January to June 2025 once. Four guesses held: fewer than half are paid again (37%), a contract goes with at least 1.3 times as many (78% against 28%), early second payments with at least 1.5 times as many (72% against 25%), and a simple rule can sort the two groups (79 of 100 pairs right, where a coin gets 50). One failed: the order of what companies sell didn't hold well.

Then a second program, written from our rules alone, counted again and got every number the same. It also found the weak spot: "paid again" often wasn't a second job. So we counted new orders, and that's what you see at the top. That part came after the test, so nobody has tested it on fresh years yet. We sealed [forecasts](../plans/secondjob.md) for the companies of 2025 and 2026.

**What others found.** For federal contracts, a [study by CSIS](https://www.csis.org/analysis/new-entrants-and-small-business-graduation-market-federal-contracts) followed companies that started between 2001 and 2016: around 40% were gone after three years and 50 to 60% after five. We found no count like ours for a state.

**Where it falls short**
- Only companies, not people in business under their own name. And only things the State buys, like repairs, supplies, and professional services (41 kinds). Grants and care payments aren't in it.
- "First" means no payment since July 2019. A company that worked for the State before that looks new.
- About one in six later payments has no order number. We counted those as new, so 34% is more likely too high than too low.
- A company that got a new number in the State's books, or is paid by state credit card, looks as if it left.
- Work for towns and schools isn't in these files.

Data: the State's payment records at [data.ct.gov](https://data.ct.gov/), downloaded December 2026. Code: [secondjob.py](../code/augur/secondjob.py) and [secondjob_orders.py](../code/augur/secondjob_orders.py), rules, guesses and results: [secondjob.md](../plans/secondjob.md).
