# F475: Connecticut's underground fuel tanks: old tanks and warnings closed without proof

Written before any count. Seen before: column names, the most common values of each column (among them the label "Closed-Compliance Statement not submitted"), three example rows of one file.

## Questions
A. When the state writes up a gas station or another tank owner, how is the case closed? How often without the owner's statement that the problem was fixed? How long do open cases stay open?
B. State rules set a life expectancy for tanks. How many tanks "Currently In Use" are 30, 35 and 40 years old or older, and how many of those have a single wall?
C. Leaks reported long ago: how many cases are still not cleaned up after 10, 20 and 30 years?

## Data
data.ct.gov: tanks utni-rddb, compliance details jis9-5rj9, enforcement summary sfgx-68fy, releases yc6z-jrb5 (updated weekly; the file of December 22, 2026).

## Rules
1. A: one row per enforcement number (the summary repeats a case for every person or firm tied to it). By type of action and year of start. "Without proof" = the state's own label "Compliance Statement not submitted".
2. Did the same place get another write-up within three years more often after a case closed without proof than after one closed with it? (Same facility number; cases closed 2015 to 2023.)
3. B: one row per tank (facility and tank number); only "Currently In Use"; age from the notified installation date; placeholder dates (January 1, 1950 and the like) shown apart. Heating oil for use on site shown apart (other rules).
4. C: one row per case number; stage as the state words it; "not finished" = any stage without "Complete".
5. The state's rule on life expectancy and on compliance statements is read before anything is said.
6. No owner, station or address in public. Towns only as totals.

## Guesses before counting
- At least 20% of field notices since 2015 closed without the statement.
- A place closed without proof is written up again at least 1.25 times as often as one closed with proof.
- At least 10% of motor fuel tanks in use are 30 years old or older.
- At least 500 leak cases from before 2006 are not finished.

## Would make it worthless
A label that means something else (for example a statement not needed). A date that is a leftover. Both are checked against the state's descriptions first.

## Results (December 29, 2026)
Only question B is reported. A and C were looked at but not finished, so nothing is said about them.

**The first count of B used the limits from before May 7, 2025** and gave "about one in five by 2029". The second counter, who saw only rules and not the result, found that the rule had changed on that day and that the sentence mixed two limits for fiberglass. The count was done again with new code under the rule in force. Both counts now agree:

| Motor fuel tanks listed as in use, December 29, 2026 | Tanks | Places |
|---|---|---|
| All | 3,834 | 1,719 |
| Steel past 30 years (5 of them bare or asphalt-coated) | 110 | 47 |
| Steel turning 30 in 2027, 2028, 2029 | 28, 47, 56 | 76 in all |
| All past the limit or reaching it by the end of 2029, unclear fiberglass at 40 years | 500 (13.0%) | |
| The same, unclear fiberglass at 30 years | 683 (17.8%) | |

- Eight tanks have no usable date and are left out of the limits, but not of the 3,834.
- "Beyond life" write-ups: 18 of the 47 places, 49 of the 110 tanks.
- The guess "at least 10% are 30 years old or older" holds (732 tanks, 19%). Age 30 isn't the limit for all of them.
