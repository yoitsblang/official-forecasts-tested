# You complain about your bank to the government. Does money come back?

**In plain words.** Anyone in the US can send a free complaint about a bank, card, payment app or loan to the Consumer Financial Protection Bureau (CFPB). The company has to answer, and it reports how it closed the case. We counted how often it said it paid. Complaints about credit reports and debt collection, by far the most common ones, are left out: they almost never end with money.

- **About one in ten.** 10.7% of 208,741 complaints from January to August 2026 were closed with money. Credit cards 18%, bank accounts 13%, payment apps and transfers 9%, mortgages 2%, student loans 0.3%.
- **The company matters more than the problem.** With the same mix of problems, Bank of America paid in 39% of bank account complaints, Chase in 12%, Capital One in 3%. Block, the company behind Cash App, reported paying in 2 of 2,652.
- **It repeats.** The order of the companies in 2026 was nearly the same as in 2025 (rank correlation 0.93 for bank accounts, 0.90 for cards).
- **Fees and wrong charges are the best cases.** Card fees or interest: 29%. A purchase on the statement that is wrong: 25%. Being refused a card: 2%.
- **Calling does not help, and age does not matter.** Complaints by older people end with money more often (13% against 10%), but only because they use other companies. For the same company and problem the difference is under half a point. Phone and web are equal too.

![Share of bank account complaints closed with money, by company, 2026, same mix of problems. Bank of America 39%, Citibank 26, Citizens 25, TD Bank 23, Huntington 23, PayPal 20, down to Capital One 3 and Block under 1. The 2025 shares are close to these](img/moneyback.png)

**What to do with it.** Ask the company first, in writing. Then [file online](https://www.consumerfinance.gov/complaint/), name the exact amount and attach proof. Companies generally answer in 15 days, at the latest in 60.

## The test

The [plan](../plans/money-back.md) was written before we looked at who pays. We practiced on 309,948 complaints of 2025, wrote nine claims, and opened 2026 once.

| Claim | Result | |
|---|---|---|
| Knowing the company gives at least 8% less error than knowing the problem | 9.3% less | held |
| Our forecast has at least 10% less error than the rate of the problem, and beats the rate of the company | 15% and 7% less | held |
| Chances up to 30% are right within 4 points | within 1 point | held |
| Bank accounts, same mix: the best payer pays 10 times as often as Capital One | 13 times | held |
| The order of companies repeats, correlation 0.7 or more | 0.93 and 0.90 | held |
| Bank of America 25% or more, Capital One under 4%, Block under 1% | 38.7%, 2.8%, 0.1% | held |
| Card fees 25% or more, getting a card under 4% | 29.0%, 2.1% | held |
| Same company and problem: phone against web, older people against others, under 2 points | 0.7 and 0.4 | held |
| When a company is flooded with complaints, its past rate promises too much | said 4.1%, came 4.8% | **failed** |

The last claim came from one case in 2025: Navy Federal Credit Union got 7,764 complaints about bank accounts in January alone and paid in 2% of them. It did not repeat.

**Second count.** Another AI (Gemini) got the raw file and the written definitions, not our code or results. It found the same 208,741 complaints, 10.73%, the same shares by company, and the same null results for age and phone. It added that complaints sent by mail were paid 2 points less often. It did not repeat the forecast.

## What this does not say

- Not that the complaint is the reason for the payment. Some companies may have paid anyway.
- The company reports the outcome itself. The amount is not in the file, and some may pay without saying so.
- People choose to complain. Companies whose customers complain about small, clear errors look better; we could only make the listed problems equal.
- That companies differ is known from [earlier research](https://arxiv.org/pdf/2606.22664). New here, as far as we found, are the like-for-like order, its repeat a year later, and a tested chance for each company and problem.

## Details

Source: CFPB complaint database, file of December 26, 2026. Code: [`moneyback.py`](../code/augur/moneyback.py), tables: [`moneyback_exam.json`](../results/moneyback_exam.json).
