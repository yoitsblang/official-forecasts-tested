# F363. Just over the line: does a dog at the bottom of a flea-tablet weight band get more side effects?

Written December 27, 2026, before any reaction in these reports was counted. (Idea: Gemini's C61, second list. Changed here: brands check each other, and "it did not work" is the mirror test.)

**The rule.** Flea and tick tablets of one family (isoxazolines) come in weight bands. One tablet per band, so a dog just over a line gets about twice as much per pound as a dog just under it. The makers draw their lines at different weights: NexGard at 10, 24, 60 lb; Bravecto at 9.9, 22, 44, 88; Simparica and Simparica Trio at 5.5, 11, 22, 44, 88; Credelio at 6, 12, 25, 50. NexGard's third band is the widest (24.1 to 60 lb, 2.5 times). So at 26 lb a dog is at the bottom of NexGard's band and near the bottom of Simparica's, and at 23 lb at the top of the one and the bottom of the other.

**Why it could matter.** The FDA warns of tremor, staggering and seizures with this family. Trials gave up to five times the dose to healthy dogs without much harm, so there may be nothing here. Both answers are useful: an owner whose dog sits just over a line either has a question for the vet, or can stop worrying.

**Data.** openFDA, animal and veterinary reports (public, no names). Dogs, one animal, one product of the family by mouth, weight known, weight inside the label's range. Labels read on DailyMed on December 27, 2026.
- Practice: received 2014 to 2022 (about 105,000 before filters).
- Exam: received January 2023 to the end of the file (2026; about 81,000). Only the totals were seen. Not downloaded until the claims are committed.

**Measure.** r = tablet's mg per kg of dog by the label's band, divided by the label's minimum (1 = top of the band, 2 to 2.5 = just over a line). The weight is known, the tablet follows from the label; the strength written in the report is only a check.
1. Nerve signs (seizure, tremor, staggering and the like) as a share of the reports that are not about "did not work".
2. "Did not work" (fleas, ticks still there) as a share of all reports: should go the other way.
3. Numbers of reports, not only shares: reports per brand and weight, with a smooth curve for the weights of dogs and one for each brand.

**Model.** Chance of the outcome from brand, a smooth curve of weight shared by all brands, year, and log2(r). The number asked for is the effect of a doubled dose. Range from 400 redraws by weight in half-kilo groups within a brand.

**What kills it.**
- The same dogs measured with another brand's lines (wrong lines must show nothing).
- Vomiting has to do with swallowing a tablet more than with the dose per pound: compare.
- Lines that no brand has (moved by a third of a band).
- Without dogs that weigh a round number of pounds.
- Within small, middle and large dogs, and by brand.
- Owners who report know the weight; those at a line may round. If the strength in the report shows that dogs just over a line often got the smaller tablet, say so.

**One-line rival.** "Small dogs report more nerve signs" (weight alone, no lines).

**What it can never show.** How likely a side effect is: nobody knows how many dogs took the tablet without a report. And no advice to split, skip or change a dose: only a question for the vet.

**Stop rule.** If practice shows no effect of the dose on either outcome that beats the wrong lines, there is no exam for side effects; the result "no sign of it" is then tested once on the exam years with a claim about how small it is.

## Practice (received 2014 to 2022; 104,554 dogs, one tablet of one brand)
- The label is followed: 91% of the NexGard dogs had the tablet their weight asks for. Within 10% under a line 14 to 37% had the bigger tablet, within 10% above it 77 to 89%.
- **Shares mislead here.** "Did not work" falls as a share (odds 0.82 for a doubled dose), but only because the other reports grow. So the main measure is the NUMBER of reports per brand and pound of dog, with one term for each pound (how many dogs weigh that much, round numbers) and a smooth curve for each brand.
- A doubled dose: stomach reports 1.17 times as many (1.11 to 1.23), nerve signs without a seizure 1.23 (1.10 to 1.37), seizures 1.06 (0.96 to 1.19), "did not work" 1.00 (0.92 to 1.07).
- Lines moved by a quarter and more: 0.90 to 1.04, nothing. Lines moved by a tenth still catch part of it, as they should.
- Doubt: without weights that are multiples of five pounds the nerve signs shrink to 1.07 (0.97 to 1.17) and the stomach to 1.12 (1.06 to 1.20).
- The stop rule does not apply: the stomach effect beats the wrong lines.

## Claims for the exam (received January 2023 to the end of the file, all brands with 1,000 reports; written December 27, 2026, before the download)
Function `study("exam")`, unchanged. "Times" is for a doubled dose. Credelio Quattro is left out (newer, more drugs in it).
1. Stomach reports: more than 1, with the whole range above 1.
2. Stomach reports: between 1.06 and 1.30 times.
3. Nerve signs without a seizure: more than 1, with the whole range above 1.
4. Seizures: between 0.90 and 1.20 times.
5. "Did not work": between 0.90 and 1.10 times.
6. Stomach: the true lines give more than each of the lines moved to 0.71, 0.79, 1.26 and 1.41.
7. Stomach: above 1 for reports by owners and for reports by vets.
8. Stomach: above 1 whichever brand is left out.
9. "Did not work" as a share: odds between 0.72 and 0.93.
10. NexGard: at least 88% had the tablet for their weight.

## Exam, opened once (December 27, 2026)
9 of 10. Failed: 7 (vets 0.95). Seen only after the claims were committed: Gemini's own look at reports before 2025 (its C61), which found the share of nerve signs flat.
