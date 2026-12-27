# F344: Is there such a thing as a cursed restaurant location? (registered December 26, 2026)

Why: everybody knows a corner where one restaurant after another closes. Some say it is the place, others say it is chance or a bad owner. Whoever is about to sign a lease can look up who was there before. A web search found many anecdotes and no count.
Data: City of Chicago, business licenses since 2002 (`r5kz-chrr`, 1.2 million rows): account, site, address, kind of license, first issue and renewals, dates. Searched in `research/FINDINGS.md`, all plans and `augur/`: never used here.
Seen before writing: the list of columns, the number of rows, first and last date. No closing.

## Unit
One new food place: the first license "Retail Food Establishment" of an account at an address. It lives until its last license ends (or is cancelled). "Gone within three years" = no valid license three years after the start. Address = house number and street, without suite. Addresses with several food places at the same time (malls, food halls, airports) are counted apart.

## Questions
- **A.** How many new places are gone after one, two, three and five years?
- **B.** By what happened at the address before: no food place before; the last one lived long (five years or more); the last one was gone within three years; two or three such in a row. How much more often does the next one go?
- **C.** Is it the place or the area? The same inside a community area and against the nearest other addresses with an opening in the same years. Is it the kind of business?
- **D.** Does a curse wear off: an address with two short lives that then holds one long. And does a long vacancy before the start matter?
- **E.** Forecast at the opening: how well can one tell who will be gone, with and without the history of the address?
- **F.** The same for shops that are not food (other license kinds), as a second test of the same idea.

## Split
Practice: openings 2006 to 2013. **Exam, once: openings 2014 to 2016 and 2021 to 2023** (three years are over by December 2026). Openings 2017 to 2020 lived through the pandemic and are shown apart. For the history of an address only what was known on the opening day counts.

## What could fool us
- A sale to a new owner gives a new account: same place, same name. Such cases are flagged by name and counted apart; they look like a closing and an opening.
- A closing is not always a failure. Owners retire or move.
- Few openings per address: chance alone makes streaks. The test is the next one, never the ones that define the streak.
- The records begin in 2002, so early addresses have a short past.
- Licenses run for two years. The end can be up to two years after the door closed. This is the same for all, but it hides quick closings.
- Business names and addresses are public records, but no single place is named in the finding.

## If it holds
A public finding, perhaps a page "Is this location cursed?" for Chicago, and a script for a short video. Claims after practice and before the exam. Then a blind second count.

## Fixed after practice (openings 2006 to 2013), before the exam
- Life of a place = first start to last valid day, runs joined over gaps of up to a year. A license that is still valid when the next place opens counts the earlier one as ended on that day.
- "Shared" address = two or more other food licenses alive on the opening day, or two earlier ones that overlapped for more than 800 days. Left out of the main set, as are sales under the same name and predecessors that began before the records.
- "Around" = the 12 nearest openings at other addresses within a year and a half, same outcome.
- Kind: by licenses opened together (alcohol on the premises: eat; tobacco, package goods: store), then by words in the name.
- Forecast: boosted trees; for 2014 to 2016 learned on openings of 2005 to 2011, for 2021 to 2023 on 2010 to 2017.

## Claims (exam: openings 2014 to 2016, and 2021 to 2023; each must hold in both). In brackets: practice
1. Gone within three years: 30 to 50% of the new food places (43).
2. After a short-lived place the next one is gone 1.3 times as often or more than after one that lived five years or more, and the low end of the range is above 1.1 (1.72; 1.59 to 1.87).
3. After two or more short lives in a row: 1.4 times or more (1.91).
4. The order holds: five years or more < one short < two or more short.
5. It is not only the area: after short lives 1.08 times or more as many are gone as in the 12 nearest openings (1.28), after a long life 0.95 times or fewer (.83).
6. Places to eat alone: short over long 1.25 or more (1.73).
7. With a real vacancy of half a year to two years between them: still 1.08 times the nearest or more (1.34).
8. An owner who already had another place: gone 0.85 times as often as a first-timer or less (.63).
9. Shops without food: short over long 1.03 to 1.40, less than for food (1.17).
10. The past of the address improves the forecast: order better by .008 or more, and a smaller error (.015).
