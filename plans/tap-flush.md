# F356: does running the tap get the lead out, or in? (plan of December 27, 2026)

**Use:** the usual advice is to run the tap one or two minutes before drinking. In a home fed by a lead pipe in the street the first glass is house water and the later one has stood in the lead pipe. Who should not trust the short flush, and can it be known before a test?

**Data:** New York City's free home test kits, open data `k5us-nav4`, about 54,000 kits since 2014, two bottles (first draw; after 1 to 2 minutes), in retest kits a third (after 5 minutes), lead and copper, ZIP code and borough; no names or addresses. Idea: Gemini's candidate C22 (`gemini/g177_discoveries.md`), which looked at one row and at counts only. Nobody here has opened the values.
**Known:** in single cities' lead-pipe homes flushed water can hold more than the first draw (Del Toral, Triantafyllidou, Edwards 2013, Chicago, about 30 homes; a New Orleans study: worse after 30 seconds, better only after about 6 minutes). Not found: how many of a city's homes, and whether the place tells it.

**Years:** practice = collected before January 1, 2023. Exam = January 1, 2023 on, not downloaded until `## Claims for the exam` stands below and is committed. (Counts of kits per year were seen.)

**Rules fixed now**
- "Worse": second bottle at least 1 ppb above the first. "Better": at least 1 ppb below. ppb = mg/L x 1000. Kits without both lead values are left out; a kit number counted once.
- "Falsely calmed": first bottle under 5 ppb, second 5 ppb or more. Also at 10 and 15 ppb.
- Swapped bottles: copper comes from the house's own pipes and nearly always falls with flushing. "Worse" is counted again only among kits in which copper fell by a fifth or more (from at least 0.02 mg/L).
- Place: the ZIP code's share of "worse" in practice, pulled toward the city's share (weight 50 kits), names the worst fifth of ZIP codes; checked inside practice first (2014 to 2019 names, 2020 to 2022 judges).
- Third bottle: only among kits that have it; these are retests, so not the city's average.
- Kits are asked for by people who worry: shares are of kits, not of all homes.
- Ranges: ZIP codes resampled.

## Practice (30,226 kits, 2014 to 2022)
- Worse after the short flush 6.5% (5.7 to 7.4), better 24.8%, the rest the same (mostly zero twice). Among kits whose copper fell as it should: 6.0%.
- Of the kits with 10 ppb or more after the flush, 64% had shown less than 10 in the first bottle; at 15 ppb 75%.
- First bottle zero: 0.3% have 5 ppb or more after the flush, 0.1% 10 or more. First bottle 3 to under 5 ppb (within every limit): 14.3% have 10 or more.
- ZIP codes named from 2014 to 2019, judged 2020 to 2022: worst fifth 12.9% worse, best fifth 2.7%, all 7.1%. Odd against even years over 96 ZIP codes: rank correlation .79.
- Retest kits with 10 or more after the short flush (225): under 5 after five minutes in 72%.
- City list of service pipes (`jqfp-uff7`, state of January 2026, joined to ZIP codes by the tax lot): share of lead pipes and share of "worse" .51, less than the ZIP code's own history.

## Claims for the exam (kits collected January 1, 2023 or later; committed before download)
1. Worse after the short flush in 5 to 9% of kits.
2. Better at least 2.5 times as often as worse.
3. Of kits with 10 ppb or more after the flush at least 50% had less than 10 in the first bottle; at 15 ppb at least 60%.
4. First bottle zero (under 0.5): at most 0.5% have 5 ppb or more after the flush.
5. First bottle 3 to under 5 ppb: at least 8% have 10 ppb or more after the flush.
6. Among kits whose copper fell by a fifth or more the share of "worse" is at least 0.8 times that of all kits.
7. The worst fifth of kits by ZIP code, named from all practice years, is worse at least 3 times as often as the best fifth and at least 1.5 times as often as all.
8. Retest kits with 10 or more after the short flush: under 5 after five minutes in at least 60%.
9. ZIP codes with 100 or more kits in both spans: the practice share orders the exam share better than the city's pipe list does, by at least .1 in rank correlation.

## Exam (opened once, December 27, 2026; 24,082 kits, January 2023 to December 2025): 8 of 9 claims held
| Claim | Result | |
|---|---|---|
| 1 worse in 5 to 9% | 9.4% (8.3 to 10.7) | **failed** (more) |
| 2 better at least 2.5 times as often | 25.4%, 2.7 times | held, barely |
| 3 high after the flush, not high in the first bottle | 64% at 10 ppb (1,138 kits), 77% at 15 (750) | held |
| 4 first bottle zero: at most 0.5% reach 5 | 0.24% of 15,277; 10 or more 0.07% | held |
| 5 first bottle 3 to under 5: at least 8% reach 10 | 11.0% of 1,898; 5 or more 24.5% | held |
| 6 copper fell: at least 0.8 times | 9.3 against 9.4% | held |
| 7 worst fifth of ZIP codes | 17.6%, best fifth 3.5%, all 9.4% | held |
| 8 retests: under 5 after five minutes | 74.6% of 279 | held |
| 9 ZIP code's history against pipe list | .84 against .58, 83 ZIP codes | held |

**Why claim 1 failed (`tapflush_break.py`, afterwards):** 4 to 5% in every quarter up to September 2024, then 13.1% in October to December 2024 with four times as many kits. In October 2024 the city wrote to about 250,000 owners of lead or unknown pipes (Brownstoner). With the ZIP codes held as in 2019 to 2022 it is still 9.9% in 2025: the change is in which homes ask, inside the ZIP codes. That is a reading, not a proof. If it is right, about 16% of the added kits get worse.
**Tries to break it:** second bottles shuffled inside the ZIP code: a zero first bottle then goes with 10 or more in 4.0% (real 0.07%), 3 to 5 ppb in 5.6% (real 11.0%). Without retests 8.4% worse, 65 and 78% missed. Without the ten worst ZIP codes 8.3%, 10.1%. Steps of 5 ppb or more: up 4.2%, down 5.0%; of 10 or more: up 2.6%, down 2.5%.
**What it says:** the first bottle at zero is an all-clear; at 1 to 5 ppb, within every limit, it is not. A short flush lowers as often as it raises big values. Five minutes help most, but that is seen only in retest kits (813), where values also fall by chance.
**Limits:** kits, not homes; people do it by themselves; no address, so no link to the single pipe; New York only.
**Read afterwards (December 27):** the city's 311 page says to run the tap at least 30 seconds, its water page 1 to 2 minutes; neither says anything different for a home with a lead pipe. The federal EPA says the time depends on the lead pipe and its length, and to ask the water company. The city's water commissioner told THE CITY (August 26, 2025, reprinted by Brownstoner) that after one to two minutes the water is likely from the service line and after three or so from the main. A retest goes out when either bottle is over 10 ppb. THE CITY counted the same kits (4.3% with one bottle over the limit) but not first against second bottle.

## Blind count (Gemini, G182, December 27, 2026): HOLDS
Same kits to the last one, same shares. Added: at most about 3% of people can have swapped the bottles (copper), and over nine tenths of the result stays without them. Retest kits still at 10 ppb or more on the same morning, in the first or the short-flush bottle: 90.7% are under 10 after five minutes (420 kits, 2023 to 2025), so that is not only chance falling back. The jump of October 2024: 86% of it inside the same ZIP codes.
**Correction to "not found":** a whole city had been counted before. Huynh, Chin and Kiang (JAMA Pediatrics 2024, 38,385 Chicago tests, read by us in full text) print 15 ppb or more in 4.45% of first draws, 8.7% after two minutes, 2.18% after five. Katner and others (2018, 376 New Orleans homes) had said that the usual flush advice may raise exposure. New here, as far as we found: home by home, what the first bottle says about the second.
