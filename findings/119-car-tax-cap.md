# Connecticut pays fire districts back for the car tax cap. Those that tax cars at zero seem to get nothing

**Found December 29, 2026. Two independent counts agree.** Connecticut limits the tax on cars. A town and its fire district together can't charge more than 32.46 mills ($32.46 for each $1,000 of a car's taxable value). Homes and businesses can pay more. What a town or district loses because of the limit, the state pays back every August.

We checked every payment of the last four years, and one pattern has no exception.

![Who was paid](img/car-tax-cap.png)

## What we found

Count the fire and service districts that the limit touches and that taxed cars at some point since 2019, once for each year:

| | Touched by the limit | Got the state's payment |
|---|---|---|
| District charged at least a little tax on cars the year before | 51 | **51** |
| District charged zero on cars the year before | 20 | **0** |

- **A district ends up at zero when its town takes the whole 32.46.** Then nothing is left for the district. So the districts that lose all of their car tax are the ones that get nothing back.
- **Even a tiny rate is enough.** Norwich's city district charges cars about 0.3 mills and gets between $620,000 and $711,000 a year.
- **The same district switches.** Middletown's South Fire District got $130,247 and then $390,533. After a year at zero it got nothing in August 2026. Its tax rate on homes stayed the same the whole time.

The three fire districts of Manchester are left out. They were merged into the town in 2023, and the state's budget took their payment out for that reason.

## How much money it is

By the state's own arithmetic, the 20 empty payments would have been **about $7 million** in four years: about $4.8 million in August 2023, and about $1.7 million in August 2026. The six in 2026 are Middletown South and Westfield, Bloomfield Center and Blue Hills, Simsbury, and Stafford Springs.

**The next one is August 2027, and it's bigger: about $3 million.** That payment goes by this year's tax rates. [Middletown's page](https://www.middletownct.gov/274/Mill-Rates) shows a car rate of 0 for all three of its fire districts this year, because the city itself takes the full 32.46. One of them, the City Fire District, got $1,588,729 last August.

## Why it happens

We can rebuild all 51 payments to within a dollar from the state's public files. The state takes the district's car tax, divides it by the district's car tax rate, and gets the value of its cars. With a rate of zero there's no tax to divide, so the district looks as if it had no cars. That's our reading of the arithmetic. The state hasn't confirmed it to us.

Two towns have described it:

- Simsbury's finance board wrote in [April 2026](https://www.simsbury-ct.gov/AgendaCenter/ViewFile/Minutes/_04212026-1284) that the state said the fire district "has to claim a mill rate in order to receive the reimbursement". So Simsbury now leaves its fire district 0.1 mills. The town gives up about $30,000 once and expects it back the next year.
- Windham's finance director told [lawmakers in 2023](https://www.cga.ct.gov/2023/findata/TMY/2023SB-01234-R000324-Johnson,%20Christian,%20Finance%20Director,%20Town%20of%20Windham,%20Connecticut--TMY.PDF) that the billing company couldn't handle two rates, so its two districts were billed at zero and got no payment. The town put the loss at $1,008,517 and $178,921, and said Norwich had the same problem.

## What the law says

The [law on the payment](https://www.cga.ct.gov/2026/sup/chap_050.htm) (section 4-66l) goes by the district's rate on homes and businesses, and by what the district "would have levied" on cars. We found nothing in it that says a district must have taxed cars. The law on the limit even lets a district set "zero mills" for cars. We're not lawyers, and the wording is hard to read. The state may have a good reason for its rule.

## What this doesn't show

- **It doesn't show that the state broke the law or owes this money.** It shows a pattern, and the question is open.
- **Bloomfield's two districts know about it.** On December 30, 2026 the town's tax office explained to us that the town takes the full 32.46 and that both districts are aware. Whether the state's payment should follow is a question for the state, it said.
- **Drivers don't pay more because of it.** The gap is in the fire district's budget, which home and business owners fill.
- The town's choice is part of it. When a town takes the full limit, it gets more from cars itself. In 2026 two Middletown districts still had 0.76 mills free and set zero.
- By the second count, about 55 to 80 more associations a year (condominiums, lakes, shopping streets) are over the limit too, but never taxed cars. None was paid. The rule may be meant to keep them out.
- The dollar figures are estimates. Tested on payments that were made, half of them are within about 4%.
- **The same arithmetic can also pay too much.** The state's file says late car bills are charged at last year's rate. The formula divides them by this year's. When a district's car rate drops, its cars look worth more than they are. We make that about $1.7 million too much over four years, most of it in 2023. Nobody has checked that with us yet either.

## What would help

- For towns: check before the budget vote whether the fire district has a car rate above zero. A tenth of a mill was Simsbury's answer.
- For the state: use the district's list of cars instead of its car tax. That would fix both sides, too little and too much.

## How we checked

The first look came before the written rules, so a second counter got only the rules, not our numbers. It found the same 51 of 51 and 0 of 20, and the exact formula, which we then confirmed. Sources: Connecticut's open data on [tax rates](https://data.ct.gov/d/emyx-j53e), [tax levies](https://data.ct.gov/d/he33-brru), [car values by town](https://data.ct.gov/d/webp-fgt3) and [state payments](https://data.ct.gov/d/ajdm-rvz7). The [rules](../plans/car-tax-cap.md) and the code (`code/augur/cartaxcap.py`) are here.

We've asked the state's budget office, Middletown and Bloomfield. If you know the reason for the rule, please open an issue and we'll add it.

**Answer, December 29, 2026.** The budget office pointed to the two laws (sections 4-66l and 12-71e): the limit of 32.46 counts town and district together, the grant makes up for the tax lost through it, and it's paid by August 1 after the formula in the law. It doesn't look at single towns or districts for the public. Whether a district needs a car rate above zero, and where that is written, is still open.
