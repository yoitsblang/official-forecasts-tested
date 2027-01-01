# Two days before the ban: who has signed up as a data broker in Connecticut?

![Data brokers registered in Connecticut and California](img/data-brokers.png)

**In plain words.** Data brokers collect facts about people, such as names, addresses and phone locations, and sell them to other companies. From January 1, 2027 nobody may sell personal data about people in Connecticut without being registered with the state, unless an exemption applies. Registration costs $2,500 a year. On December 30, 2026, two days before that rule starts, the state's license table showed 60 approved companies and 31 still waiting for an answer. California, which has had such a list for years, shows 625.

## Update, January 1, 2027: the list doubled in two days

![Data brokers on January 1, 2027](img/data-brokers-jan1.png)

The rule has started. At 2:04 PM on January 1 the state's table showed **128 approved companies, up from 60**, and 43 open applications from 39 companies, up from 31. 67 of the 128 approvals are dated December 31 or January 1.

- About nine in ten are still on California's list too. The other way around it's now about one in four (about 155 of 625), up from one in seven.
- One company, still waiting, gives an address in Connecticut. Two days earlier there was none.
- These matches come from the program and one reading by hand. No second reader has checked the new count. The comparison with California's answers below still covers only the 84 companies of December 30.

Everything below describes December 30, 2026.

## What the list shows

- **60 approved, 31 waiting.** The first approval is dated December 16, 2026. Most of the 60 count from January 1.
- **None of the 91 gives an address in Connecticut.** Most come from California, New York, Texas and Massachusetts.
- **About nine in ten of them are on California's list too** (84 of the 91, a few of them a matter of judgment).
- **The other way around it's about one in seven.** 84 of California's 625 companies are on Connecticut's list or waiting for it.

That gap doesn't mean that the rest are breaking the law. A company may not sell data about people here, may be covered by an exemption, may have registered under another name, or may have stopped. The rule hasn't even started.

## What these companies told California

Each company has to answer questions for California's list. Among the 84 that are on both lists:

| In California's 2025 answers | Of the 84 | Of all 625 |
|---|---|---|
| Collects precise location | 20 | 116 |
| Collects numbers of government papers, such as a driver's license | 8 | 45 |
| Collects gender identity | 17 | 71 |
| Collects data about minors | 1 | 18 |
| Shared or sold data to the federal government in the past year | 8 | 56 |
| Shared or sold data to law enforcement, apart from court orders and subpoenas | 4 | 30 |

These are answers for California. They don't say what a company does with data about people in Connecticut, where selling precise location data isn't allowed.

## What you can do

1. **See who is on the list.** Connecticut's list is in the state's license lookup, under the license type "Data Broker". The same table is [open to everybody](https://data.ct.gov/d/ngch-56tr).
2. **Ask a company to delete your data.** You don't have to wait for the new rule. Connecticut's privacy law already gives people the right to ask, and since July 1, 2026 it covers companies that sell personal data whatever their size, with exceptions. They have 45 days to answer and can take 45 more if they tell you. [California's list](https://cppa.ca.gov/data_broker_registry/) gives a web page for such requests for nearly every company on it. In 2024 the typical company there needed about 6 days.
3. **From October 1, 2028** registered data brokers have to act on requests made on one shared page. The state has to build that page by July 1, 2028. California already has one, but only for people who live there.

## What we expect next

We sealed four forecasts before the rule starts: about 150 active companies on Connecticut's list on January 31, 2027 (80% range: 100 to 225), about 215 on June 30, 2027 (140 to 340), at least 100 by the end of January (88% sure), and fewer than half of California's 625 by the end of June (88% sure). We'll count again and report how they did.

**How it was done.** We read Connecticut's license table on December 30, 2026 and compared names and trade names with California's current file, which covers companies that worked as data brokers in 2025. Names that nearly matched were read by hand. A second reader who saw only the rules counted the same files again and also got 84, with a range of 82 to 86. Our two guesses made before opening California's file held: fewer than a quarter of its companies on Connecticut's list, and at least half of Connecticut's names on California's.

**What this does not show.** We name no company, and a missing name proves nothing. Being on the list isn't a seal of approval: the state says a registration doesn't mean that it has reviewed or approved a company's practices. The numbers change every day. This is general information, not legal advice.

**Where to look it up.** Public Act 26-64, sections 1 to 10, as changed by Public Act 26-100, sections 39 to 43. Connecticut General Statutes, sections 42-515 to 42-526. The state's [page about data broker registration](https://portal.ct.gov/dcp/license-services-division/all-license-applications/general-information-on-data-broker-registration). The plan and the program are in this repository: [plan](../plans/databrokers.md), [code](../code/augur/databrokers.py).
