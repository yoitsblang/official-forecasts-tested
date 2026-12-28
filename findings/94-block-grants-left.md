# Twenty cities have pandemic grant money left and haven't been paid a cent of it in two years. Newark's $3.1 million runs out on January 26

**Written December 28, 2026.** In 2020 Congress gave cities, counties and states $5 billion in extra [community development block grants](https://www.hud.gov/program_offices/comm_planning/cdbg) because of COVID, for things like rent help, shelters and clinics. The money has to be spent within six years. Whatever is left [goes back to the Treasury](https://www.hud.gov/sites/default/files/hudclips/documents/CPD-26-10.pdf). Most of the grants run out between May 2026 and early 2027, so we looked at how much is left, using the government's [public payment data](https://www.usaspending.gov/). It goes up to September 30, 2026.

![Grant money that is still open, with nothing paid out in two years](img/block-grants-asleep.png)

## What we found

- **20 cities and towns still have at least a tenth of their grant left, and time to use it, but weren't paid anything between October 2024 and September 2026.** Together that's $9.9 million. Ten of these grants end before April 2027. The next ones are Rockford, Illinois (January 6), McKeesport, Pennsylvania (January 8), and Newark and Princeton, New Jersey (January 26).
- Hesperia and Panama City, and Sebastian in Florida, never drew any of it.
- For 44 more, with $15.4 million left, the end date has already passed.
- In the whole country **$361 million of $4.99 billion wasn't paid out yet**, about 7%.
- Most places are fine: 593 of the 1,226 grants, almost half, have less than a dollar left.

### Illinois and Mississippi

They hold a quarter of everything that's left.

![Pandemic block grants with the most money left](img/block-grants-left.png)

**Illinois** was paid $12.0 million of $70.8 million, nearly all of it in the last year. To use up the rest by August 23, 2027, it would have to spend about six times as fast. The state planned part of it for [homeless shelters in cities](https://omb.illinois.gov/public/gata/csfa/Program.aspx?csfa=3351), [shelters in rural areas](https://omb.illinois.gov/public/gata/csfa/Program.aspx?csfa=3432) and [new heating and cooling in low-income homes](https://omb.illinois.gov/public/gata/csfa/Program.aspx?csfa=3433). Its catalogue lists 11 such grants worth $20.3 million. All of them started in July 2025 or later, and three only in January 2026.

**Mississippi** was paid $5.9 million of $38.8 million. It first wanted to use the money for rent help. That program was already paid for from another pot, so [nothing was spent](https://mississippi.org/wp-content/uploads/Program-Year-2019-Annual-Action-Plan-DRAFT-Substantial-Amendment-Two-ENGLISH-12-30-24.pdf). In January 2025 it moved [all of it to mental health care for children and young people](https://mississippi.org/news/mississippi-administering-nearly-39-million-in-covid-19-community-development-block-grant-funding-to-address-childrens-mental-health-needs/). Since then it has announced about $33 million in projects: [$16 million](https://governorreeves.ms.gov/governor-reeves-announces-partnership-with-canopy-childrens-solutions-to-deploy-first-of-its-kind-youth-mental-wellness-platform/) in August 2025, [$13.5 million](https://tippahnews.com/government/mississippi-to-spend-13-5-million-on-youth-mental-health-services/) in April 2026 and [$3.4 million](https://governorreeves.ms.gov/gov-reeves-announces-investment-in-mental-health-services-for-mississippi-youth/) in August 2026. So most of it has a purpose. It just has to be spent by September 30, 2027.

### Connecticut

Connecticut's 23 grants had $2.8 million of $60.4 million left, less than average. The state's own housing grant has $1.3 million of that. Danbury has $436,304 until September 1, 2027. Middletown had $127,298 left when its grant ended in May 2026, and its last payment came in the government year that ended in September 2023. **Stamford's $1,779,847 is fully paid out**, and so is the money of Norwalk, Greenwich and four other places.

## What this doesn't show

- **Not paid out isn't the same as not spent.** A city often pays first and asks for the money later, so a quiet grant may have bills waiting. Danbury is an example: its audits show $770,677 spent by June 2024, but nothing was paid to it before October 2025.
- The money may already be promised to a project.
- The data ends on September 30, 2026. A payment since then doesn't show. In the last year about $37 million a month went out, so less is left today.
- After a grant ends there are still 120 days to send in the last bills. HUD can also move an end date, and some of the dates here may be out of date.
- We found no sign that anybody took this money.

## How we checked

The questions and guesses were written before we added anything up, though we had already seen the eight biggest city grants and Stamford's. We guessed 4 to 10% would be left, and that Connecticut would have less than $5 million. Both were right.

A second counter, who got only the rules, started over from the public data. **It found a mistake in our first count:** the usual search leaves out grants with a new type of record, and that hid Texas ($141.6 million, nearly all paid) and Elkhart, Indiana. It also found that money a city returns is subtracted but never added back, which made "left" too small by $4.2 million. Both are fixed here, and the two counts now agree to the cent. The payouts also match the Treasury's own account to the cent, and four reports that San Diego, San Francisco, Wisconsin and California published themselves.

**A forecast to hold us to.** When the books show September 30, 2027, we expect about $140 million of the $4.99 billion to have never been paid out, somewhere between $80 and $210 million. We give it a 75% chance that $15 million or more of that is Illinois's. The second counter found seven large grants that have ended and still had 50 to 80% left a year before. Four of them kept more than a fifth of the whole grant.

We're writing to the cities in the picture and to Illinois and Mississippi. Answers will be added here. December 28: the city auditor of Alliance, Ohio has passed the note to the planning department and the people who run the grant, so they can check the balance before the September 2027 end date.

[The totals](../results/cvgrants_summary.json), [every grant](../results/cvgrants_grants.csv), [the 64 without a payment in two years](../results/cvgrants_asleep.csv), the [rules](../plans/block-grants-left.md) and the [code](../code/augur/cvgrants.py) are here. If you see a mistake, please open an issue.
