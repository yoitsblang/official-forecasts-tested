# Your dog weighs just over the line on the flea tablet box. Does the bigger tablet cause more trouble?

**In plain words.** Flea and tick tablets come in weight bands, one tablet for each band. A dog just over a line gets about twice as much per pound as a dog just under it. The makers draw their lines at different weights, so at the same weight one brand gives a lot per pound and another gives little. That makes the brands a check on each other. We compared 66,632 reports to the FDA from January 2023 on, after practicing on 104,554 older ones.

- **Stomach: owners report somewhat more, vets do not.** With twice the dose per pound there are 23% more reports of vomiting or diarrhea (range 15 to 33%). In the years before it was 17%. In the reports sent by vets alone the rise is missing, so this is a hint and not proof.
- **Seizures: no sign of it.** 6% fewer in the new years, 6% more in the years before; together 1% more, with a range from 7% fewer to 11% more.
- **Tremor or staggering without a seizure: open.** 18% more (2 to 36%). This one is less sure: it shrinks when dogs with round weights like 20 or 25 pounds are left out.
- **The smaller dose works as well, as far as reports show.** Reports that fleas or ticks were still there do not depend on the place in the band.

![Dose per pound and reports](img/flea-tablets.png)

**Where the lines are (US labels, pounds).**

| Tablet | A dog just over one of these gets the most per pound |
|---|---|
| NexGard | 10, 24, 60 |
| NexGard Plus | 8, 17, 33, 66 |
| Bravecto | 9.9, 22, 44, 88 |
| Simparica, Simparica Trio | 5.5, 11, 22, 44, 88 |
| Credelio | 6, 12, 25, 50 |

**What to do with it.** Weigh the dog before you buy, on a scale, not by guess: near a line the tablet doubles. If your dog sits just over a line and gets an upset stomach from the tablet, ask the vet about a brand whose line lies elsewhere. A dog of 26 pounds is at the bottom of the band for NexGard and Credelio, but in the middle for NexGard Plus. Do not split tablets, do not skip doses, and do not take the smaller tablet on your own: the label's dose is the least that is known to work.

**If your dog has had seizures,** this changes nothing: the FDA's [warning](https://www.fda.gov/animal-veterinary/animal-health-literacy/fact-sheet-pet-owners-and-veterinarians-about-potential-adverse-events-associated-isoxazoline-flea) is about this whole family of tablets, so talk to the vet first.

**How we counted.** For each brand and each pound of dog we counted the reports. How many dogs weigh 20 or 21 pounds is the same for every brand, apart from a smooth curve for each brand; what is left is the jump at the lines. 91% of the NexGard dogs had the tablet that the label names for their weight, so the lines are real. When we give the brands each other's lines, or move the lines by a quarter, nothing is left. Ten claims were written down before the reports from 2023 on were downloaded. **Nine of ten came true.** The miss: in the reports sent by vets the stomach effect was not there in the new years (it was there before, and is there over all years).

**Second count.** A separate Claude that saw only the rules, not our code or numbers, built it again from the raw reports. For twice the dose it found 1.30 times the stomach reports (1.17 to 1.46), 1.22 times those of tremor or staggering (1.01 to 1.48; nothing left without round weights), 0.98 for seizures and 0.98 for "did not work". Wrong lines gave nothing here either. It adds two reasons for care. Owners' reports show the stomach effect (1.41), vets' reports do not (0.91). And reports about other things, such as tiredness or poor appetite, rise as well (1.19, range 0.99 to 1.42), so part of it may be that owners write in more easily after a big tablet.

**A trap on the way.** At first it looked as if the higher dose worked better, because "did not work" was a smaller share of the reports. It was only a smaller share because the stomach reports grew.

**What this does not show.** Not how likely a side effect is: nobody knows how many dogs took a tablet and were fine. A report is not proof that the tablet did it. A bigger tablet may be harder on the stomach whatever is in it. For seizures, "no sign" still leaves room for a rise of up to about 20%.

**Known before.** The labels describe tests with up to five times the dose in healthy dogs. We did not find a comparison of side-effect reports by place in the weight band.

Data: [openFDA, animal and veterinary](https://open.fda.gov/apis/animalandveterinary/event/); labels at [DailyMed](https://dailymed.nlm.nih.gov/). Code: `code/augur/petdose.py`, `code/augur/petdose_break.py`. Plan: `plans/flea-tablets.md`.
