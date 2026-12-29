# F508: does a missing yearly report tell that a Connecticut company is about to close?

Written at 04:05 PM, December 29, 2026, while the filing history was still downloading. No closing rate by filing behaviour has been looked at. Known already: 47,787 active companies owe only their 2026 report; the state dissolved 67,782 late companies in 2025 (F467).

## Question
Every Connecticut LLC files a short report between January 1 and March 31. Many small firms do this at the same time each year. When a firm that was always on time goes silent, how often is it closing? A supplier, landlord or lender could look this up for free the same day.

Earlier work: studies of the Estonian register found that weak firms hand in reports late (MDPI Risks 7(3):77; Sustainability 13(19):10862). Our search found no such test for an American state.

## Data
data.ct.gov filing history ah3s-bes7 (filings from 2017 on) and the business register n7gp-d28j as read December 29, 2026.

## Rules
1. Companies: LLCs registered in Connecticut (business_type LLC) whose first filing is before January 1 of year Y-3 and that filed a yearly report in each of the three calendar years Y-3, Y-2, Y-1, each by June 30.
2. Looking day: June 30 of Y. Out if a dissolution, cancellation, withdrawal, forfeiture or revocation is on file by then.
3. Three groups by what they did in year Y: filed by March 31; filed April 1 to June 30; nothing by June 30.
4. Main outcome: the company itself files a Certificate of Dissolution from July 1 of Y to June 30 of Y+1. The state's own dissolutions for not reporting are NOT counted, because they follow from the missing report by rule.
5. Second outcome, "gone": rule 4, or no yearly report in the 12 months after the looking day.
6. Practice: Y = 2021 to 2024. Exam, opened once: Y = 2025. (2020 is left out of the looking years: the pandemic.)
7. Model: day of filing, change against the firm's own earlier days, age, filings of other kinds in the past 12 months (agent resigned, address, agent, name, people), late reports before. Compared with (a) age only and (b) the one-line rule "nothing by June 30".
8. Outside check: for firms that stand on the open map with a web address (our own visits, December 2026), share of dead addresses by group for Y = 2026.
9. Placebo: a coming closing must not be told by the firm's report behaviour three years earlier once this year's is known.

## Guesses
- A. Nothing by June 30: at least 8% dissolve themselves within a year; filed by March 31: at most 2.5%.
- B. At least 40% of the silent ones are "gone"; among those on time at most 6%.
- C. Among firms on time, those that filed 45 days or more later than their own habit close at least 1.5 times as often as the rest.
- D. The model orders exam firms with at least 0.72 (0.5 is chance), age alone at most 0.60, the one-line rule between.
- E. The top 5% of the model's list holds at least 25% of the firms that close.
- F. Dead web addresses at least 1.5 times as common among the silent of 2026.

## What would make it useless
If the silent group is mostly people who forgot and file in autumn (gone below 15%), silence is no signal. If the state's reminder letters go out in July, a look on June 30 is only just earlier than the state.

## Limits
A closed LLC is not always a closed shop: owners reorganise. An LLC can be a holding or a house. No company is named in public; lists stay private.

## Practice, and the claims for the exam (fixed 04:14 PM, December 29, 2026, before opening 2025)
Practice 2021 to 2024, 226,303 firm-years: filed by March 31: 3.8% closed themselves within a year, 8% gone. Silent on June 30: 9.2% and 47%. April to June: 3.7% and 18%. Filing 45 days later than the own habit but on time: 5.7% against 3.7%. The learned model orders closings with 0.57 only (one-line rule 0.54, age 0.53): **guesses A (second half), D and E are already wrong**, the model is dropped.

Claims for Y = 2025: (1) silent firms close themselves at least 2 times as often as firms on time; (2) at least 38% of the silent are gone; on time at most 11%; (3) April to June closes no more often than on time (ratio 0.8 to 1.2): a late firm that does file is no warning.

## Result (December 29, 2026)

Exam 2025, opened once, 93,367 firms: silent on June 30: 6.6% closed themselves within a year against 3.1% of those on time (2.14 times, range 1.95 to 2.33); 46% of the silent were gone, 7% of those on time; April to June 2.6% (ratio 0.83). **All three claims held.** Of the first guesses only B held; A half; C, D and E were wrong, and the model is dropped.

A second count by a helper that saw only the rules agrees for all five years: 8.1% against 3.6% over 2021 to 2025. Its remarks: "gone" is partly circular, because it's measured by the next missing report; only 13 to 19% of firms that close themselves come from the silent group, because most close before June 30; 21 to 38% of the silent that were "gone" filed again later.

**Looking now.** 7,418 firms that had been on time three years running had filed nothing by June 30, 2026. By December 28, 2,878 had filed after all, 358 had ended, 38 both, and 4,220 were still silent.

**Outside check (guess F, once).** 455 silent and 6,129 punctual firms could be matched by name and town to a listed website. Dead or taken over: 16.0% against 10.6%, 1.52 times (range 1.19 to 1.86). The guess was at least 1.5: held, by a hair. Most silent firms still have a working website, so silence is mostly forgetting, not closing.
