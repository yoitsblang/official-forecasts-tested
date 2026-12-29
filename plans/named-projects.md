# F462. Money Congress gave to a named project: how much was never signed for in time? (rules written 06:39 AM, December 29, 2026, before any list of projects or grants was opened)

Since 2022 Congress has named local projects in the yearly budget: this town, this building, this amount. The housing department (HUD) has to give each of them that money (Community Project Funding, program 14.251). But a grant agreement has to be signed first, and the money can only be committed for a few years. HUD's own slides say the 2022 money had to be committed by September 30, 2025. If the later laws work the same way, it is September 30, 2026 for the 2023 money and September 30, 2027 for the 2024 money. So for the 2024 projects a town can still do something.

**Data:** the project tables in the Congressional Record for the laws of 2022, 2023, 2024 (and 2026, which is new, shown apart). USAspending: every grant of program 14.251 with its amount, date and payments.

**Rules**
1. A project counts as signed if USAspending has a grant of program 14.251 from that year's money in the same state with the same amount (within $1) and a recipient that fits. If names differ, amount and state decide and the pair is looked at by hand. Two projects with the same amount in one state need two grants.
2. Not signed = no such grant, also not under another amount for the same recipient (a grant may be smaller or changed by a later law).
3. The dates are read from the laws themselves before anything is said about a deadline.
4. Data lag: USAspending is some weeks behind. For the 2024 projects "not found by the end of December 2026" is all we say.
5. Later laws can move a project to another recipient or stretch the time. That is searched for before anything is called lost.
6. Connecticut is read line by line, with each town's own papers. The other states are counted.
7. Placebo: match the same projects against another state's grants. If many "match" there, matching by amount is worth little.

**Guesses**
1. 2022 projects: 2 to 6% never signed. 2023: 5 to 12%. 2024: 15 to 35% still not signed.
2. In dollars the unsigned 2022 and 2023 projects are $100 million to $400 million together.
3. Connecticut has 3 to 15 unsigned projects from 2024.
4. Of the grants signed from 2022 money, more than a third have had nothing paid out.
5. Small places (under $1 million) are left unsigned more often than large ones.

**Limits written before:** a project can be dropped on purpose, paid another way or merged. We say "no grant found", never "lost" until the law's date has passed and a second source agrees. Private charities that got money are not named in public.

## Results (filled in after the count, December 29, 2026)

**The idea this study started with was wrong.** We thought projects without a signed grant had missed a deadline and lost the money. The Government Accountability Office writes (GAO-25-107274) that HUD counts the money as committed from the day the law passes, and HUD's account file for September 30, 2026 shows $0.04 of the 2022 money and $3 of the 2023 money uncommitted. So rule 3 and rule 5 did their work: nothing is called lost.

What the count shows instead: 5,037 projects, $7,787,729,184. Paid $2,546,449,233.73 (32.7%). 2,586 projects had nothing paid ($3,570,089,896); 912 of them have no public grant record ($1,134,365,876): 79, 210 and 623 for 2022, 2023 and 2024. All 4,125 grants found a project. Payments on the grants equal the payments in HUD's own account to the cent for 2022 and 2023; for 2024 they differ by exactly the $1,020,000 by which the project list is below the law.

Placebo: against the next state's grants 981 of 5,037 projects would find the same amount, against 4,125 in their own state. Round amounts are common, so the match rests on state, amount and name together, and on no grant being left over.

Guesses: 1 failed for 2022 (7.8% without a grant) and 2023 (13.0%), held for 2024 (25.9%). 2 held ($392 million), but the money isn't lost. 3 held (6; 10 over all three years). 4 failed (270 of 935, 29%). 5 held (21% of projects up to $1 million have no record, 14% above).

The rows of the account file belong to these projects because the amount in them equals the law's totals and the payments agree to the cent.

**Second count.** A fresh helper with only the files and the rules got the same figures for every year, for Connecticut and for the seven lowest states. It checked the pairs against the order of the award numbers: about 30 names of 2024 are swapped between projects of equal amount in the same state, and one 2022 grant stands under Washington though it belongs to Wisconsin. No total changes. Its advice, followed on the page: give the share for 2022 and 2023 alone (38.7%), and never write that a project without a public record was not awarded.
