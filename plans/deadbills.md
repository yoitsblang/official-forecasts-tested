# F603. When a bill dies in Hartford, does its text become law the next year?

Written 02:34 PM, December 30, 2026, before any outcome was counted. **Why:** most bills die, and people stop watching them. But a text can return, under another number or inside a bigger act. If that can be ranked, a small firm, a town or a reporter can know in December which dead ideas to watch when the new session opens on January 6, 2027. **Before us:** text reuse between bills is an old method (Wilkerson, Smith and Stramp 2015, Congress); a study of all states forecasts floor votes (Eidelman and others 2018). Our F244 forecast bills in Congress under their own number and could not follow texts into bigger laws. **Already seen:** folder lists of 2012 and 2025, bill_history.csv of 2026 (kinds of steps only).

**Data.** The General Assembly's own open archive (ftp.cga.ct.gov, linked from its download page), sessions 2011 to 2026: file copies (the text of a bill after committee), public and special acts, roll calls, committee reports. Left out as starting years: 2019 and 2020 (the 2020 session was cut short).

**Rules.**
- BILL: House or Senate bill with a file copy in the regular session; its last file copy counts. DEAD: no public or special act of that year carries its number.
- NEW WORDS: in sections that change an existing law, only the underlined words; in other sections all words. Cut into runs of 8 words. A bill needs at least 30 different runs.
- SAME YEAR LAW: at least half of the runs stand in one act of the same year or an earlier one. Those bills are not dead ideas; they are counted and set aside.
- COMES BACK AS LAW: at least half of the runs stand in one single act of the next year.
- Known on December 31 only: how far it got (committee votes, roll calls in each chamber and their margin), committee, chamber, length, how many earlier sessions had the same text (half of the runs in a file copy), part of it already law, odd or even year, words of the title.

**Practice:** bills that died in 2011 to 2018 and 2021. **Exam, opened once:** died in 2022, 2023, 2024, 2025, each forecast by a model fitted on earlier years only. **Rival:** a table by "passed a chamber or not" and "tried before or not", same years.

**Guesses (chances from my own record).**
A. In the exam at least 5% of the dead bills come back as law the next year (share, 57%).
B. Bills that passed one chamber come back at least twice as often as the others (direction, 67%).
C. Our model has a smaller log loss than the table over the four exam years, and in at least three of them (model, 65%).
D. Of the 50 bills a year that we rank highest, at least 25% come back as law (share, 57%).
E. At least one in ten bills that look dead by their number became law the same year inside another act (share, 57%).

**Trying to break it.** Threshold 30% and 70% instead of 50%; runs of 6 and 12 words; standard sentences (runs that stand in more than 20 bills of a year) taken out; pairs shuffled between years as a placebo; 30 hits read by eye; a second count by a helper with the rules only.

**Then** the bills that died in 2026 get a chance for 2027, sealed before January 6, 2027, scored after the session ends in June 2027.

**Wording.** A bill that comes back is neither good nor bad. No lawmaker is ranked. The chance is for the text, not for a vote.

## Practice (03:36 PM, December 30, before any exam year was counted)
2,512 dead bills of 2011 to 2018 and 2021: 7.7% were law a year later, 18% of those that had passed a chamber, 4.4% of the others. 28 hits looked at by title and share only (corrected at 3:55 PM: this line first said "read by eye: all real", which was more than had been done; the real reading is below). Log loss 0.2157 for the picked model (trees) against 0.2232 for the table; the top 50 of a year came back about 17 to 20% of the time, so guess D (25%) looks too high. It stays as written.
Known gaps: a bill passed on the House consent calendar has no roll call of its own, so "passed a chamber" misses some; an act the governor vetoed can still carry a number and counts as law. The file reader had been run on 2023's texts to test the download; nothing about their fate was looked at.

## Exam, opened once (December 30, 2026, starting years 2022 to 2025)
- A passed: 95 of 1,213 dead bills (7.8%) were law a year later (2022 5.5%, 2023 4.6%, 2024 13.3%, 2025 8.1%).
- B passed: 49 of 241 that had passed one chamber (20.3%) against 46 of 972 others (4.7%), about four times as often.
- C FAILED: the model did not beat the simple table (log loss 0.2530 against 0.2524; gain -0.0006, range -0.0089 to 0.0070; better in 2 of 4 years, not 3).
- D as a yearly share for the model's top 50: 12%, 10%, 30%, 26%; the average, 19.5%, is under the 25% guessed, so FAILED.
- E passed: 25.8% of dead-looking bills with enough text stood at least half in an act of the same year (29.5% with acts of earlier years).
- Other thresholds: at 30% of the text 11.6% came back (25.6% against 7.8%), at 70% 4.7% (14.0% against 2.5%). The gap holds at each.
- Because C failed, the chances sealed for 2027 come from the simple table. The trees' numbers stand beside them.

## Looked at after the exam (a description, not a tested claim)
Of the same 618 bills of 2011 to 2021 that had passed a chamber, 17.8% were law after one year, 21.4% after two, 23.8% after three, 25.2% after five. Others (1,897): 4.4%, 5.4%, 6.5%, 8.0%. Most returns come in the very next year.

## Source fault found
The archive's folder 2026/fc/pdf holds files of 2025, not 2026 (seen December 30, 2026). A first table for 2026 built on it was wrong and is thrown away. The real texts are taken from the legislature's website by the file numbers in the bill history. Exam years are not touched: their folders hold files of their own year only.

## Second count G314 (a helper with the rules and raw files only, own code)
Same years: 1,982 dead (same as ours), 1,708 with 30 runs, 96 of 1,193 back (8.0%; ours 95 of 1,213, 7.8%). Passed a chamber: 48 of 237, 20.3% (ours 49 of 241, 20.3%). Others: 48 of 956, 5.0% (ours 46 of 972, 4.7%). At 30%: 11.7% (ours 11.6%), at 70%: 4.5% (ours 4.7%). It agrees.
Its reading by eye: 9 of 10 returns were the same rule; one (2024 SB120) was a false match on standard wording. So "about one in thirteen" is the safe wording, not a number with decimals.

## Sealed 03:51 PM, December 30, 2026, before the session of January 6, 2027
sealed_F603_2027.csv: 278 bills that died in 2026 with enough text and not already in a law; the simple table expects 19.1 of them back as law in 2027. sha256 9829fe2d0f50d59db4d3770b144110a8aeba4b4b571a092a5d50aa22b78bc2c5. The 2026 list was checked against the official bill history: 670 bills with a file copy, 182 law, no difference.
Score in July 2027, when the acts are numbered: same reader, same rule (half the runs in one act of 2027).

## Reading by eye, done properly (30 random returns of the exam years, longest shared passage beside the bill)
28 are the same rule. 2 are false: short bills for "a study of ..." (2024 HB5143, SB120) that share only the standard wording for a report with sections of PA 25-174. All four such short study bills of the exam years point to that act. Without them: 91 of 1,202 (7.6%), passed a chamber 48 of 239 (20.1%), others 43 of 963 (4.5%). The result stands; a known weakness of the rule.

## Breaking tests, all done
| | Back | Passed a chamber | Others |
|---|---|---|---|
| Runs of 8 (the rule) | 95 of 1,213, 7.8% | 20.3% | 4.7% |
| Common sentences out (in more than 20 bills of a year) | 95 of 1,266, 7.5% | 19.8% | 4.5% |
| Runs of 6 | 106 of 1,130, 9.4% | 22.3% | 6.0% |
| Runs of 12 | 83 of 1,260, 6.6% | 18.7% | 3.7% |

Other years as a control (bills of 2011 to 2021, against acts of a year further off, not law before): 17.8% and 4.4% one year later, 2.4% and 1.1% three years later, 1.0% and 1.1% four years later. The plan said "pairs shuffled between years"; this is how it was done. A first run of this control showed 0.0% because of a mistake in the program (year against distance), fixed.

Fingerprint note: the sha256 above is of the file with Windows line endings. The same file as GitHub serves it (plain line endings) has sha256 5b69a3e316c759fb7c2e7c33aa890225f1fc890960d179b90debe2a08c0bea84. The content is the same.
