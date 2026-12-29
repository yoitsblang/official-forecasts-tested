# Half of the local projects Congress put in HUD's budget haven't had a dollar yet

*December 29, 2026. Counted by two separate programs with the same result. HUD's Hartford office was asked about the Connecticut projects the same day.*

Since 2022 Congress has named local projects one by one in the yearly budget: this town, this building, this amount. The housing department (HUD) then has to pay them. We took all 5,037 projects from the budgets of 2022, 2023 and 2024, worth $7.8 billion, and looked up what each one has received.

**By September 30, 2026, 2,586 of them (51%) had not been paid a single dollar. They were promised $3.57 billion.** Of all the money, 33% had been paid out.

![Projects by year: paid, not paid, no grant on record, and the share of the money paid](img/named-projects.png)

| Budget | Projects | Promised | Paid out | Not a dollar yet | Of those, no public grant record |
|---|---|---|---|---|---|
| 2022 | 1,014 | $1.52 billion | 52% | 349 | 79 |
| 2023 | 1,616 | $2.98 billion | 37% | 669 | 210 |
| 2024 | 2,407 | $3.29 billion | 20% | 1,568 | 623 |

The 2022 budget was signed in March of that year. More than four years later, a third of its projects were still at zero. The 2024 projects push the total up: for 2022 and 2023 alone it is 39%.

## 912 projects have no grant on the public record

For 912 projects, worth $1.13 billion, USAspending shows no grant at all. We first thought those had missed their deadline and the money was gone. **That was wrong.** HUD told the Government Accountability Office that it counts this money as [committed from the day the budget becomes law](https://files.gao.gov/reports/GAO-25-107274/index.html), and its account files agree: of the 2022 money, 4 cents were left uncommitted, and of the 2023 money, 3 dollars.

So the money should still be there. But it hasn't moved. We compared the payments on the grants we found with what HUD's own accounts say it has paid for these projects. For 2022 and 2023 the two sums are the same to the cent ($795,794,148.74 and $1,106,021,636.67). Nothing was paid outside the grants on record.

If your town or housing authority is one of the 912, it is worth asking HUD what is still missing. HUD keeps a mailbox for each region in its [contact list](https://www.hud.gov/sites/default/files/CPD/documents/Community-Project-Funding-Portfolio-Assignments.pdf).

## Connecticut

Connecticut has 139 projects worth $155.9 million. 75 of them, worth $84.6 million, had nothing paid. Of the money from 2022 and 2023, 29% had been paid. Among the 34 states with at least 20 such projects, only New Jersey, Hawaii, Georgia and Kentucky were lower.

Some public ones that were still at zero:

| Place | Projects at zero | Promised |
|---|---|---|
| East Hartford | 7 (post office building, river trail, street lights and more) | $9,900,000 |
| Hartford | 4 (Colt Park, Riverfront Park, Charter Oak Landing, a drainage system) | $4,526,279 |
| Stamford | 2 (East Side library branch, Lathon Wider Community Center) | $4,500,000 |
| Manchester | 2 (river park, downtown) | $3,850,000 |
| Cornwall | 1 (wastewater plant) | $3,000,000 |
| Seymour | 1 (economic development) | $3,000,000 |

Ten Connecticut projects have no public grant record. Four belong to public bodies: Meriden's senior center ($1,000,000), the Wallingford Housing Authority's 2 Wharton Brook Drive ($500,000), New Britain's school demolition ($350,000) and the Torrington Housing Authority's fire suppression system ($45,000).

**Torrington answered on December 29, 2026: it turned the money down.** The time between the award and the money was "way too long". The repair couldn't wait, so the authority did it on its own, and work already done can't be paid from the grant. So "no public grant record" can also mean that a place gave up waiting.

## What we don't say

- Not that the money is lost or wasted. For the 2022 projects, HUD can pay until 2030.
- Not that nothing has been built. HUD pays bills afterwards, so a town may have spent its own money first.
- Not whose fault it is. HUD needs a signed agreement and an environmental review before it pays for building, and the town has to deliver both. We don't know where each project is stuck.
- "No public grant record" doesn't prove that nothing was signed. It means USAspending shows no grant and HUD has paid nothing.
- The 2024 projects are young, and building takes years. The 2022 ones say more.
- Counted in money instead of projects, the part at zero is 46%, not 51%.

## How we did it

The projects come from the [Government Accountability Office's lists](https://files.gao.gov/reports/GAO-25-107274/index.html), which add up to the amounts in the law to the dollar for 2022 and 2023. (For 2024 the list is $1,020,000 below the law, and that is exactly the gap we find in the payments too.) The grants come from USAspending, program 14.251. We matched them by year, state and exact amount, and by name where several had the same amount. All 4,125 grants found a project. Where two projects in a state had the same amount, a few names may be swapped, which doesn't change any total. One 2022 grant sits under the wrong state (Washington instead of Wisconsin).

We [wrote down the rules first](../plans/named-projects.md). Our guesses about how many projects would be without a grant were too low for 2022 and 2023, and our idea about the deadline was wrong. We searched for a report or news story with these numbers and found none, but there may be one.

Run it yourself: `python -m augur.namedmoney CT`.
