# F705. Voters said yes to a school building loan. When does the money come, and how much never does?
Written 12:42 PM, January 01, 2027. Seen: that the state has a list of 7,149 votes since 1986 (date, district, amount, result) and that many loans carry the year of the vote in their name. No vote has been joined to a loan.
**Why.** Dozens of districts got a yes in November 2026. Builders, suppliers and parents want to know when work starts. And some of what voters allow is never borrowed, which nobody seems to follow up.
**Data.** DebtWatch: votes (general obligation bonds of K-12 and community college districts, passed) and loans (general obligation, sold). A loan belongs to a vote if the district is the same and its name carries the year of the vote ("2016 Election", "Election of 2016"). Two votes of one district in one year are taken together. Money counted: principal minus the part for refinancing.
**Counted.** Share of votes with a first loan within 6 months, 1, 2, 3 years; share of the allowed money borrowed after 1, 2, 3, 5, 10 years; votes with nothing borrowed after five years. Votes of 2002 to 2016 are practice, November 2018 to 2022 the exam (opened once).
**Forecast.** For a vote: chance of a first loan within one year and expected share borrowed after two years, from practice (size of the amount, size against the district's earlier borrowing, kind of district, vote share, month of the vote). Chained with finding 214 (how fast borrowed money is spent) it gives the year the building money is really spent.
**Claims for the exam, with our chance**
A. Half or more of the votes have a first loan within 12 months: 75%.
B. After two years between 30 and 50% of the allowed money is borrowed: 55%.
C. Five years after the vote (votes of 2018 and 2020) at least 25% of the allowed money is still not borrowed: 50%.
D. Forecast of the share borrowed after two years misses by less than the plain average of practice, by at least 5%: 55%.
E. At least 5% of the votes have no loan at all after five years: 40%.
**Sealed:** totals for the June 2026 votes and, once the state adds them, November 2026.
**What it can't show.** A loan without the year in its name looks like no loan. So every "nothing borrowed" case is looked at by hand (other names, other years) before it counts.

## After practice, before the exam (12:46 PM)
1,064 votes 2002 to 2016, $138.6 billion. First loan within 6 months 58%, 12 months 87%, 2 years 94%. Money borrowed after 1, 2, 3, 5, 10 years: 22, 30, 40, 60, 80%. Forecast rule (amount, kind, yes share, November) beats the plain average by 23% within practice (2002 to 2010 on 2011 to 2016).
Cleaned: votes the state lists as passed but below their own threshold, and one measure listed once as passed and once as failed, are left out. State measures are out. Three districts that changed their name are joined by hand.
Chances now: A 97%, B (30 to 50%) 45%, C (25% or more not borrowed after five years) 85%, D 90%, E (5% or more with no loan after five years) 30%.

## Exam, votes of November 2018 to 2022, opened once (12:48 PM)
246 votes, $46.6 billion (247 and $53.6 billion with Los Angeles Unified). First loan within 6 months 49%, 12 months 79%, 2 years 89%. Money borrowed after 1, 2, 3, 5 years: 17, 23, 32, 62%.
A held (79%). B failed (23%, we said 30 to 50). C held (38% not borrowed after five years). D held (miss 0.201 against 0.264, 24% less). E failed (1% without a loan after five years). The chance of a first loan within a year can't be told apart by the rule (no better than the average).
**Changed after the exam:** Los Angeles Unified is left out everywhere, because it names its loans by letters that mix several votes; "Elec of 2018", "2024 Measure RU Election" and "Mt" are read too. The outcomes of A to E are the same before and after.
**Second test, not planned:** votes of 2024 (216, $40.3 billion), two years are just over: miss 0.180 against 0.234; money forecast 26.4%, real 25.7%. First loan within a year 78%.
Chain with finding 214, all votes: after 1, 2, 3, 4, 5, 7, 10 years borrowed 22, 29, 40, 51, 62, 71, 83%, spent 2, 9, 18, 28, 38, 57, 74%.
By size (votes 2002 to 2021), borrowed after two and five years: up to $10 million 69 and 84%; 100 to 300 million 33 and 69%; over 300 million 23 and 52%.
Sealed: 14 votes of June 2026, $1.06 billion, $0.41 billion expected after two years, sha256 20a90f39da9c7785c0783ab798d10beca7f2ac9d60b6e849cb3d6a772b0fa9f0. November 2026 follows when the state adds it.
Side find for the state's list: 17 votes marked passed below their own threshold, 8 marked failed above it, one measure (June 2016) listed once as passed and once as failed, 12 exact doubles. Votes without any loan under their name aren't named in public, because some are such slips.


## Blind second count G365 (12:57 PM): holds
From the rules alone: 1,057 / 248 / 216 votes. First loan within 12 months 87 / 79 / 79%; borrowed after two years 31.7 / 23.3 / 26.5% (ours 30 / 23 / 25.7), after five 62.4 / 61.6%. Forecast for 2024 26.3% against 26.5%; miss 0.174 against 0.227 (ours 0.180 against 0.234). Differences come from matching names and splitting loans that name several votes.
