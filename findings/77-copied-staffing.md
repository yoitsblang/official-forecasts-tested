# Some nursing homes are rated on another home's staff. An Indiana home went from one star to three that way

**Found December 28, 2026.** Every US nursing home must send the government the hours its nurses and aides worked, day by day. Medicare turns them into [staffing stars](https://www.medicare.gov/care-compare/) for families. In the [public file](https://data.cms.gov/quality-of-care/payroll-based-journal-daily-nurse-staffing) we looked for two different homes with the same hours on the same days.

![Daily hours of two pairs of homes](img/copied-staffing.png)

## What we found

- **47 pairs of homes have the same nurse and aide hours, to the hundredth of an hour, on at least 80% of the days of a quarter.** At 28 pairs it's every single day. We looked at 38 quarters, from 2017 to June 2026, and found some in 23 of them.
- They aren't one home listed twice. All have different addresses, and 32 of the 47 pairs are more than ten residents apart.
- It's rare: about 14,500 homes report each quarter, and we found at most a few pairs at a time. Three are from 2026.

## Whose staff is it?

The government also publishes the hours of each worker, under a number instead of a name. We used that for the five latest pairs.

- **Nearly every line is there twice.** In Nebraska both homes have 3,958 lines for 253 workers, and 3,917 lines have the same day, job and hours.
- **One home's workers are its own, the other's come from nowhere.** At the real home, people who also worked there the quarter before or after did 65% to 97% of the hours. At the other home it's 0% to 6%. That's so in all five pairs.

- **The other home's real staff vanish for one quarter, then come back.** At the three homes where we can already see the quarter after, 70% to 81% of the nurse hours before the copy were worked by people who are there again after it.

So it looks like one home's file was sent in for another home too.

## What it did to the stars

| Home that got the wrong hours | Quarter | Hours per resident: before, copied, after | Staffing stars: before, copied, after |
|---|---|---|---|
| Nebraska | January to March 2026 | 4.21, **3.13**, 4.47 | 3, **1**, 3 |
| Indiana | April to June 2026 | 3.19, **5.01** | 1, **3** |
| California | April to June 2026 | 4.07, **5.57** | 2, **3** |
| Utah | July to September 2025 | 3.39, **2.83**, 3.38 | 4, **1**, 2 |
| Washington | October to December 2025 | 5.55, **7.48**, 5.43 | 4, **4**, 3 |

**The Indiana and California homes had these stars in Medicare's file of November 2026.** The Indiana home's overall rating went from one star to three as well. Stars also depend on other things, such as how many workers leave, so not every change has to come from this.

## Why it matters

Families choose homes by these stars. The Nebraska home looked worse than it was for three months, the Indiana home looks better. Medicare also [counts these hours](https://www.cms.gov/files/document/snf-vbp-fy2027-factsheet.pdf) when it sets bonus payments.

It would be easy to catch: compare each new file with all the others before the stars are worked out. Medicare's [guide to the stars](https://www.cms.gov/medicare/provider-enrollment-and-certification/certificationandcomplianc/downloads/usersguide.pdf) lists its checks, for zero hours or far too many. It has none for this.

## What this does not show

- **Not that anyone did it on purpose.** The mix-up made some homes look worse. Many pairs belong to one company, and some have similar names. It looks like the wrong file being uploaded.
- **Which home is wrong is worked out, not proven.** Homes sometimes give all their staff new numbers. For the Indiana and California homes there's no later quarter yet, so there it's less sure.
- Not that the hours of the real home are right. We only know they are its own.
- 47 is a minimum. Homes that report in whole or quarter hours aren't counted, because their days can match by chance.
- For older pairs it's less complete. Worker files start in 2020, so the 12 pairs from 2017 to 2019 can't be checked. Of the 30 pairs from late 2020 to 2024, 25 show the same picture. At one home, people who also worked there the quarter before or after did at least half of the hours. At the other it's less than a fifth. In 5 pairs it isn't clear.
- A home can't fix it afterwards. The [manual](https://www.cms.gov/files/document/pbj-policy-manual-v2-8-august-2026.pdf) says nothing is accepted after the deadline, "There are no exceptions."

We found no earlier report of this. The government's inspectors [wrote in June 2026](https://oig.hhs.gov/documents/audit/11717/A-09-24-02005.pdf) that the checks on this file don't work well enough, from a sample of nurses. If you know of an earlier report, please open an issue.

## How we checked

We first looked for the same home sending the same week twice and found next to nothing. We planted five copies to make sure the program would see them, and it saw all five. The pairs of homes came out of the same search. A day only counts as evidence when the hours are odd numbers like 43.27, not whole shifts.

**Second count.** A separate AI helper got only the rules, not our results, and counted the four quarters from July 2025 to June 2026 again. It found the same five pairs, with the same number of matching lines. In four of them every nurse line of one home is there at the other, in the fifth 3,177 of 3,178. It also came up with the test for staff who vanish and come back. Across five quarters and about 20 billion possible matches it found no single matching day that wasn't part of a longer run. It found one more pair in Georgia that our rule leaves out: 87 of 90 days the same, but mostly round hours.

We don't name the homes here. The federal office that collects these files got the names of the five newest pairs on December 28, 2026. An answer will be added here. The [list](../results/pbjcopy_pairs_public.csv) has the state, quarter, residents and hours of the 47 pairs.

Code: [`pbjcopy.py`](../code/augur/pbjcopy.py), [`pbjstaff.py`](../code/augur/pbjstaff.py), [`pbjcopyout.py`](../code/augur/pbjcopyout.py). Rules and results: [plan](../plans/copied-staffing.md). Numbers: [`pbjcopy_audit.json`](../results/pbjcopy_audit.json).
