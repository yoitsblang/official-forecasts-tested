# What a family's history says about how long someone lives

**Data.** 1.42 million people in Wikidata with birth and death dates and family links. Only totals are used here; nobody is named. These are mostly notable or noble people, not a cross-section.

**Result.** 166,261 people in 112,232 families, held back and opened once. Everything known about the family on a person's 50th birthday explains **1.9% (1.8 to 2.1) of the spread in age at death**. The typical miss goes from 9.12 to 9.02 years. Father 1.0, brothers and sisters 0.6, grandparents 0.55, mother 0.5, husband or wife 0.4, parents' ages at birth 0.3. Both parents dead before 60: 1.8 years less than expected. Both reached 80: 2.7 years more.

This agrees with a large 2018 study that put the inherited part of life length low. It confirms; it does not discover.

**Three patterns that fell apart, and why that is useful.**
- *Dying at the age a parent died.* Nothing, in 101,961 father pairs and 36,563 mother pairs.
- *Dying on the same calendar day as a parent.* It looked real: 318 cases against 261 expected. But being *born* on a parent's birthday was just as inflated (339 against 269), and one day either side there was nothing. That is what copying slips look like, about 1 record in 1,000. **Anyone using Wikidata dates should know this.**
- *Dying of grief.* Deaths cluster just before a parent's death as much as just after it, so they share a cause.

Code: `code/augur/families.py`. Numbers: `results/f4_final.json`.
