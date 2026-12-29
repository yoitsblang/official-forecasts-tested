# Companies that pay their insurance broker a lot keep paying a lot. A new broker alone changes nothing

*December 29, 2026. Public filings only. Counted twice, the second time by a counter who didn't see our numbers.*

When a company buys health, dental, life or disability insurance for its staff, the broker is usually paid out of the premium. Larger plans have to report that pay every year (Form 5500, Schedule A). We compared about 244,000 contracts a year with others of the same kind and size.

![What happened to the broker's share after a change](img/broker-pay.png)

## What we found

- **High pay stays.** Of the contracts in the top tenth in 2023, 84% were still in the top quarter in 2024. For all other contracts it is 18%.
- **Changing only the broker did nothing.** The new broker took the same share of the premium, within about 1%.
- **Changing the broker and the insurer together went with less.** The broker's share was 13 to 15% lower on the middle contract, in both years we could test. About half of these companies saw a drop of more than 10%, one in five a rise that large.

| Broker pay in the top tenth a year before the change | Changes 2022 to 2023 | Changes 2023 to 2024 |
|---|---|---|
| Kept both | 0% (7,216) | 0% (7,221) |
| Changed only the insurer | 2% lower (648) | 4% lower (605) |
| Changed only the broker | 1% lower (426) | 0% (458) |
| **Changed both** | **15% lower (158)** | **13% lower (174)** |

The share is broker pay divided by premium. Numbers in brackets are contracts.

What a company can take from it: a new broker on the same insurance is not a price cut. Ask for the broker's pay in dollars, and put the whole contract out to bid. For group health plans federal law already [makes brokers tell the employer in writing](https://www.law.cornell.edu/uscode/text/29/1108) what they get, from $1,000 on.

## What we don't say

- **Not that a high-paid broker is a bad deal.** Some do extra work for it, and the form doesn't show that.
- **Not that changing both causes the drop.** These companies chose to change. Others with the same plans might have paid less anyway.
- **Not that the premium fell.** This is about the broker's share.
- Small insured plans, mostly those under 100 people, usually don't file and aren't here.
- Many "changes" of broker are the same broker under a new name after a sale. That can hide a real effect of a new broker.

## How we got it wrong first

Our first test said that changing both cuts the broker's share by 31%. The second counter ran the same test backwards in time and found almost the same drop, which can't be a result of the change. The reason: if you pick companies in the year their pay is highest, part of it is chance, and it falls back by itself. The numbers above use companies that were already high a year before the change is measured. That test was chosen after we knew about the problem.

The rules and five guesses were written first. Three held. Two failed: that a new broker alone brings at least 15% less, and our guess at the usual rates.

Others have used these filings too, for example on [how broker commissions and premiums move together](https://yangwanghealthecon.github.io/assets/publications/2022_Commissions%20to%20Health%20Insurance%20Brokers.pdf) and on [the growth of broker pay](https://www.insurancebusinessmag.com/us/news/benefits/benefits-broker-pay-grew-8x-faster-than-the-market-federal-data-shows-593376.aspx).

The [rules and results](../plans/broker-pay.md) and the code ([counts](../code/augur/brokerpay.py), [later test](../code/augur/brokerpay_test.py)). Data: U.S. Department of Labor, Form 5500 files. No company or broker is named here. If you see a mistake, please open an issue.
