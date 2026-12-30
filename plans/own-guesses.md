# F512. How often are our own first guesses right, and which kind should nobody trust?

Plan written 05:05 PM, December 29, 2026, before any guess was counted.

**Why.** Every study here starts with written guesses, fixed before the data is opened. That makes a record few people have: hundreds of dated expectations about public records, each with an outcome. If the misses have a pattern (always too high, always wrong about size), the next guess can be corrected before it is made.

**Data.** All `research/*/PLAN.md` that hold a list of guesses, claims or expectations written before the count, and the result written later in the same file (or in `research/FINDINGS.md` under the same number). One row per guess.

**Coding, by a reader who doesn't see the guesses below.** For each guess:
- kind: *exists* (something is there at all), *count* (at least/at most N), *share* (a percentage), *direction* (A is more than B, no size), *size* (A is at least x times or x% more than B), *model* (a forecast method beats another or reaches a score), *cause* (why something is so)
- bound: "at least", "at most", range, or none; the number guessed; the number found
- chance stated, if one was
- outcome: right, wrong, half (parts differ), not tested
- the date of the plan
Only what is written counts. If the result doesn't mention a guess and the numbers don't settle it, it is "not tested".

**Questions and my expectations.**
A. Of the tested guesses, 50 to 62% came true.
B. Where a size was guessed and missed, at least 70% of the misses were too bold (the truth was nearer to "nothing special").
C. Plain directions hold at least 20 points more often than sizes.
D. Guesses about our own models beating a simple habit hold least often of all kinds with 20 or more cases, under 45%.
E. Where a chance was stated, the average chance is at least 8 points above the share that came true.

**The use.** Rule learned on the older half of the guesses (by date): share right per kind, and for numbers the spread of found/guessed. Tested once on the newer half: does the rule's chance beat one flat rate (Brier score)? Held if at least 3% better. From then on every new plan carries the rule's chance beside each guess, and after 100 new ones it is scored again. If the rule isn't better, only the flat rate is used and that is said.

**Limits.** I wrote both the guesses and the results, so the coding is done twice by readers who aren't me; agreement is reported. Studies dropped before a result are counted as "not tested", and their number is given. Plans differ in how clearly they were written.

## Result (December 29, 2026)

1,165 guesses in 177 of 206 plans; 940 have an outcome. Two readers coded them; on 193 guesses read by both, 161 could be matched by label, and there the outcome was the same every time (the kind in 79 of 100).

- **All together 74% came true, but two very different things are mixed.** Claims fixed after a practice run: 604, 83% right. First guesses, written before any data was seen: 336, 57% right.
- **First guesses by kind:** something exists 73%, our method beats a habit 67%, a direction 60%, a count or a share 55%, "at least so many times bigger" 37%. The boldest form, "at least x times", came true 4 times in 18.
- **The misses lean one way.** Of 133 missed first guesses with a known side, 107 were too bold: the truth was duller.
- **Expectations:** A held for first guesses (57%), not for all. B held (of 49 missed sizes 42 too bold). C held for first guesses (60 against 37), not after practice. D wrong: model guesses did well. E missed by a hair: said 71, came 63 (34 cases, 7.9 points, 8 were needed).
- **The planned rule failed its test.** Share right per kind, learned until December 26 and tried on December 27 to 29, was 3% worse than one flat rate. What helps is only whether there was a practice run: 14% better (range 9 to 20). That was found while looking, not planned, so it counts as a hint until the next 100 guesses.
- **Rule for new plans:** `augur/ownguess.py` gives the chance. For a number never looked at, the truth came in between a fifth and four times the guess (8 of 10 cases); to be right 3 times in 4, write two thirds of what you believe.

**Limits.** Guesses and results have the same author; the readers judged what was written, not the raw data. Eight days of work. 49 rows have no readable guess text and are left out of the rule test.

## The next 135 guesses (1:39 AM, December 30, 2026)
All guesses with an outcome from the plans F514 to F547. Each carried its chance from this record before its data was opened.

| Chance written | Guesses | Held |
|---|---|---|
| 25 | 9 | 4 (44%) |
| 42 | 22 | 11 (50%) |
| 55 | 40 | 24 (60%) |
| 57 | 27 | 21 (78%) |
| 60 | 26 | 22 (85%) |
| 65 | 7 | 3 (43%) |
| 82 (after practice) | 4 | 4 |

Said 53.6% on average, held 65.9%. The gap is 4 to 20 points when whole studies are drawn again. The order is right (low chances held less often), but chance by kind beat one flat 57% by only 1.6% (squared error 0.2288 against 0.2326). So the record made us honest but a little too modest. The table in `augur/ownguess.py` now mixes the old and the new cases. The hint about practice runs can't be judged: only four new guesses were of that sort.
