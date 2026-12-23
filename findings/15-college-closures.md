# Which colleges will close? Watch the federal aid, by the quarter

**In plain words.** The government publishes, every quarter, how much federal loan and Pell money each college drew for its students. When a private college or trade school is on its way out, that number falls first. We added it to the usual yearly facts (enrollment, staff, finances) and asked each January from 2013 to 2021 which 27 schools were most at risk, using only what was public by then. **Of those 243 names, 119 closed within three years. The recipe of a Federal Reserve study, given the same yearly facts, named 70. Ours without the quarterly aid named 63.**

**A second result is a warning about how such models are tested.** If you test on a random quarter of past college-years, the same college is usually in the training data too, and so are later years. In our copy of the study's recipe, 71 of the 100 riskiest closed when tested that way, and 32 when the model may only learn from the past.

No college is named here, and nobody should read this as a statement about one.

## A rule anybody can use

Private colleges and trade schools, 2013 to 2021. Federal loans and grants in the last year against the year before (counted afterwards, so a description and not a test):

| Federal aid | College-years | Closed within three years |
|---|---|---|
| fell by more than 30% | 2,590 | 19% |
| fell by 20 to 30% | 2,509 | 14% |
| fell by 10 to 20% | 4,784 | 9% |
| changed less than that, or grew | 22,287 | 4% |

The files are free: [studentaid.gov, Title IV program volume reports](https://studentaid.gov/data-center/student/title-iv).

## The test

32,476 college-years, 2,261 of them closed within three years. Rules written first. "Average precision" runs from 0 to 1; choosing blindly gets 0.07.

| | Closed, of the 243 riskiest | Average precision |
|---|---|---|
| **Ours** | **119** | **0.226** (0.188 to 0.271) |
| The study's recipe, its better setting | 70 | 0.140 |
| The study's recipe, standard setting | 54 | 0.115 |
| Ours without the quarterly aid | 63 | 0.151 |
| Only the fall in aid | 27 | 0.134 |

Ours is ahead of the better setting by 0.086 (0.068 to 0.106, owners resampled).

This is the **strict** version, and the one to quote. Our first look had older leaks in it that helped every method: finances of two years back are often filed late, and are missing for a quarter of the schools that shut early in the year; and the government's list of closures is completed late. With them the count was 138 against 93.

| Strict version, only | Ours | The study's recipe |
|---|---|---|
| without closures from January to June | 98 of 243 | 59 |
| schools still drawing aid last quarter | 123 | 73 |
| one school per owner | 95 | 57 |
| four-year nonprofit colleges | 49 | 32 |

- **Is it the aid?** Swapping the aid numbers between colleges at random removed the whole gain. Adding 5% random error to every one changed almost nothing (both in the first version).
- **Its high chances are too high.** Said over 50%: 44% closed. Said 30 to 50%: 28%. Said 10 to 20%: 15%.

## Closures nobody had used yet: 2024 and 2025

Neither the study nor our tuning had seen these. 3,210 schools, 77 closed, forecast as of 1 January 2024. Of the 50 riskiest: ours 14, the study's recipe 12, ours without the quarterly aid 9. **The lead over the study's recipe here is not certain** (0.035, -0.006 to 0.084). Here ours used two-year-old finances; with only facts already public that day it was 5 against 2, weak for both.

**The first run of this exam failed, through our bug.** The column with the answers had slipped in among our inputs, and ours got 0 of 50. We wrote the fix down, ran it again, and every other method's score came out the same as before. It is a rerun, and should be read as one.

## About the study

[Kelchen, Ritter and Webber](https://www.federalreserve.gov/econres/feds/files/2025003pap.pdf) (2025) is the most careful public work on this subject and the reason we could do ours. Its headline is that 84 of the 100 riskiest college-years closed within three years.

- The paper says the observations were split 75 to 25 and **does not say how they were drawn**. Its counts of closures in the two parts fit a random draw and do not fit a split by time, so we tested what a random draw does. If the split was made in another way, our warning does not apply to it. A later version of the paper exists that we could not open.
- Our copy gets 71 where the paper has 84, and 0.871 on its other measure (AUC) where the paper has 0.886. We did not have its county economy data. So compare our two numbers with each other, 71 and 32, **never our 32 with their 84**.
- It is the peeking, not the smaller training set: with as few training rows, but drawn at random, 68.
- The paper itself warns that anyone using such a model must watch how it does over time.

## What else is out there

[A public GitHub project](https://github.com/atnickallen/college-closure-early-warning) ranks degree-granting colleges and already tested forward in time (trained to 2016, tested on 2020 and 2021) before we did. We found no quarterly aid among its inputs. Earlier work: [Philadelphia Fed](https://www.philadelphiafed.org/-/media/frbp/assets/working-papers/2024/wp24-20.pdf), [Education Next](https://www.educationnext.org/colleges-are-closing-who-might-be-next-how-machine-learning-fill-data-gaps-forecast-future/). We did not find anyone who had used the quarterly aid files to forecast them, or who had measured what the random split does. If you know one, please open an issue.

## Weak spots

- **Most of what it catches are small career schools.** Only 7 of the 243 were four-year nonprofit colleges, the ones that make the news. Looked at alone, ours leads there too (table above), but in the independent rebuild that lead was not certain (-0.003 to 0.056).
- The 119 are 94 different schools. Some come from one chain that shut, and 16 closed within the first three months of the year, when it may already have been announced.
- Falling aid can be the effect of a decision already taken inside the school. For a forecast that is fine. It is not a cause.
- The government re-issued the quarterly aid files two to three years later, and we use those. In eight quarters compared with archived first versions the typical change was 0.0%, for schools that later closed too; in one quarter it was more than 2% for 22% of them.
- Public colleges are left out; they hardly ever close.

**Checked by.** A second AI agent rebuilt both results from the raw files with its own code, without seeing ours or our numbers. The random split: 67 of 100 against 30 when only the past is known (ours 71 and 32). The forecast: 143 of 243 against 99 (ours 138 and 93); under its own stricter rules 0.23 to 0.25 against 0.18 to 0.20. It found the two leaks that the strict version removes. No human expert has looked at it.

**Stored for later.** Chances for 3,088 private colleges for 2027 to 2029 were sealed on 23 December 2026 and stay private, because a public list could itself hurt a school. SHA-256 of the file: `3a1296f3e9d67115aa5c3aa6b83b8155eead9e2fa9cf2a89eafcc69223cf7903`. It expects 45 closures in 2027 and 136 by the end of 2029. The count will be reported here each January, whichever way it falls.

Code: `code/augur/college.py`, `collegeget.py`, `collegetab.py`. Rules, written first, with every change: `plans/college.md`. Numbers: `results/college_*.json`. Data: US Department of Education (Federal Student Aid; IPEDS).
