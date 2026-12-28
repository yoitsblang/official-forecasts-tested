# California is holding $48.7 million in unclaimed property in the names of governments

**Written December 28, 2026.** When a check is never cashed or a refund never picked up, the company hands the money to the state after a few years. California's Controller keeps it until the owner asks, and [publishes the whole list](https://www.sco.ca.gov/upd_download_property_records.html): 98.8 million rows. We looked for owners that are governments themselves.

![California holds $48.7 million in the names of governments](img/unclaimed-government.png)

## What we found

- **14,671 properties of $500 or more, worth $48.7 million, carry the name of a public body.** That's only what two separate counts agree on, so the real number is higher.
- **$35.2 million of it has one owner and no claim pending.**
- **About $17 million is in federal names**, mostly the Treasury, the IRS and Homeland Security.
- **$30.5 million is in the names of state agencies, counties, cities, schools, courts and universities**, nearly all of them Californian. $21.8 million of that has one owner and no claim pending.
- Single examples with no claim pending: a refund of $401,170 for the California Department of Justice, $145,342 for the Napa County Tax Collector, $126,990 for the Department of Health Care Services, and $112,554 for the federal Bureau of Land Management.
- Another 71,000 or so properties under $500 add about $7 million. Those were counted once.

## Why it's odd

California doesn't need a claim to give this money back to its own agencies. Since 2020 the law says that property held in the name of a state or local agency "may be transferred by the Controller directly", without a claim ([section 1540(f), page 32](https://www.sco.ca.gov/Files-UPD/guide_upd_updlaw.pdf)). In 2019, when the law was signed, a [local paper](https://signalscv.com/2019/09/newsom-signs-smith-and-wilks-unclaimed-property-bill-into-law) put the government share at about 293,000 properties worth $31.3 million.

We can't say how much has been paid out since. Every year new property comes in. The Controller has a page for agencies about these payments, but it refuses automated reading, so we don't know which kinds it leaves out.

For the federal government and other states the shortcut doesn't apply. They have to ask.

## Connecticut

Connecticut's public bodies have 57 records there, worth about $125,000, when the finds of both counts are put together. **$79,000 of it is five checks made out to the "Commissioner of Revenue Services"**, the title of Connecticut's tax chief, from the failed First Republic Bank. New Canaan's schools have $10,000, Waterbury $10,512, Stamford $53. We've sent the list to the state Treasurer's office.

**Answer, December 28:** the Treasurer's office will have the check it saw in its own name looked into, and passes the rest on to the state agencies. For the towns, it will try to find the right contacts, because each town has to file its own claim. We then sent all 57 records: 23 of them are made out to the Treasurer, $3,601 together. The office sent the list on to every agency on it except UConn, which isn't one of theirs. We wrote to UConn directly.

## What this doesn't show

- **It isn't waste or fraud, and it isn't all free money.** More than half of the part with no claim pending is cashier's checks, money orders and similar. Somebody bought them to pay the agency, and may have paid another way when they weren't cashed. Without those, $17.2 million is left: bills, refunds, insurance payments and vendor checks.
- **We go by names.** Nobody checked single properties with the agencies. A name can be cut off or belong to somebody else.
- The file has no dates, so we can't say how long the money has been there.
- A few owners are cities outside California, such as Dallas.

## How we checked

The rules were written before the file was opened. Our guess for all governments together was $20 to $100 million.

**Second count.** A separate AI helper wrote its own name rules for the properties of $500 or more, without seeing ours. It found 19,947 properties worth $66.8 million. We had 15,098 worth $49.9 million. The helper's list held 97% of ours. The rest of its list is names our rules missed, such as Medi-Cal, the State Bar and airports. Of 150 of its hits read by hand, 3 were wrong. This page uses only what both lists share.

[The totals](../results/unclaimedgov_summary.json), the [rules](../plans/unclaimed-government.md) and the [code](../code/augur/unclaimedgov.py) are here. We don't publish the list itself, because the raw file is full of private people's names. An agency can look itself up at the Controller's site. CBS News did a similar search for [charities](https://www.cbsnews.com/news/california-unclaimed-property-state-owes-charities-money). We found nobody who had done it for governments. If you see a mistake, please open an issue.
