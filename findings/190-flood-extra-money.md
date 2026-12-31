# Flood insurance has $30,000 to raise a badly damaged house. One in seven got it

**In plain words.** If a flood does damage worth half your house or more, the town can make you raise it, move it or tear it down before you live there again. The federal flood policy has extra money for exactly that: up to $30,000, called Increased Cost of Compliance. Owners pay for it inside their premium. We counted how often it was paid.

**From 2010 to 2020, 46,110 claims were for older homes in a flood zone, damaged by half their value or more, with room left on the policy. In 6,630 cases the extra money was paid. That's 14%.** Even with damage of 75% or more it was only 20%.

![Share that got the money, by state](img/flood-icc.png)

| State, 2010 to 2020 | Badly damaged homes | Got the extra money |
|---|---|---|
| New Jersey | 10,585 | 32% |
| Connecticut | 625 | 19% |
| North Carolina | 1,693 | 18% |
| New York | 7,386 | 10% |
| Florida | 2,827 | 6% |
| Louisiana | 6,790 | 5% |
| Texas | 9,189 | 4% |

The same policy, the same rule, and an owner in New Jersey was eight times as likely to get the money as one in Texas. New Jersey alone has half of all the payments.

**Why so few?** The file doesn't say. The money is only paid when the town has declared the house "substantially damaged" and asks for the work. So a town that doesn't make that call, or doesn't tell people about the money, leaves it on the table. Some owners sold, took a buyout, or gave up, and some don't know. Raising a house can also cost far more than $30,000.

**What it's good for**
- **If a flood damages your home,** ask the town in writing for a substantial damage decision, and ask your insurer about "ICC". It's a separate claim. [FEMA says](https://www.fema.gov/fact-sheet/understanding-increased-cost-compliance-icc) not to begin repairs before you've filed it.
- **For a state or town:** the gap between New Jersey and Texas shows that it can be done.

**What this doesn't say**
- Nobody was "denied" $30,000 here. The file has no applications and no refusals.
- We used the insurer's damage and value. The town uses the market value, which can differ.
- Later floods are left out: work takes years, and of 20,911 homes since 2021 only 2% have been paid so far. That number will grow.
- Without New Jersey the share is 9%.
- We left out homes whose claim was so large that less than $30,000 fits under the policy's limit of $250,000.

**What didn't work.** We guessed that damage would pile up just under 50%, where an owner escapes the duty to raise the house. It doesn't. 47 to 50% and 50 to 53% look just as a smooth curve says.

Earlier work: [the Wharton Risk Center](https://impact.wharton.upenn.edu/wp-content/uploads/2023/07/The-NFIPs-Increased-Cost-of-Compliance-Program.pdf), found for 1997 to 2014 that at most 7.5% of all paid claims in any year had this money, and named the reasons above. We ask it only of the homes damaged enough, and state by state.

Data: [FEMA, NFIP Redacted Claims, version 3](https://www.fema.gov/about/openfema/data-sets), read December 31, 2026. A second program, written from the rules alone, counted 6,641 of 46,321 (14.3%). Code: [floodicc.py](../code/augur/floodicc.py), plan: [floodline.md](../plans/floodline.md), numbers: [floodline_count.json](../results/floodline_count.json).
