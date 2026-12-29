# F502. "There is no pet shop here": does a gap mean one will open?

Plan written 02:27 PM, December 29, 2026, before any count.

**Why.** Firms sell reports that say which shops a town lacks, by comparing the number of shops with the number of people. A search found no test of whether such a gap comes true. If it does, we can tell a founder or a landlord which trades have room in a town; if not, that is worth knowing too.

**Data.** Census ZIP Code Business Patterns 2006, 2011, 2016 (every ZIP, every trade, exact counts; from 2017 on counts under 3 are hidden, so those years can't be the test). IRS income by ZIP 2006, 2011, 2016. Land area and position from the Census gazetteer. Consumer trades only: shops, food, repair, care, health offices, child care, fitness, lessons. Restaurant codes changed in 2012 and are joined to the older ones; trades whose code was split or merged between the years are left out.

**Places.** ZIP codes with 1,000 or more tax returns in the base year.

**The common way.** Expected number = the country's shops of that trade per tax return times the returns in the ZIP. Gap = expected minus actual.

**Our way.** One model per base year pair, fitted on 2006 to 2011 only: features are the actual count, tax returns, income per return, dependents per return, all businesses in the ZIP, land area, the same trade and the returns within 3 and 10 miles, and the trade. Target: at least one there five years later (for places with none), and the change in the number (for all).

**Exam, opened once.** 2011 to 2016.

Guesses:
A. For ZIPs with none of a trade in 2011, our model tells apart who has one by 2016 with an AUC of 0.80 or more (mean over trades).
B. The common way is at least 0.05 worse.
C. In the tenth with our highest chance, at least 4 times as many get one as on average.
D. Where a trade has at least 4 shops and 1.5 times or more what the common way expects, the number then moves at least 15 points worse in percent than where it has two thirds or less of what's expected (same trades, both with 4 or more shops).
E. Our chances are honest: in ten steps, said and right within 3 points on average.

**Limits.** One that opens isn't one that earns money. The Census puts a shop under its main trade. A ZIP isn't a market. Today's use needs another source for the small counts.

## Practice (2006 to 2011 only, half the ZIPs against the other half)

AUC 0.778 against 0.733 for the common way, top tenth 3.5 times the average, crowded trades -6.1%, thin ones +16.6%. So A, B and C probably fail as guessed. The guesses stay as they are. Added before the exam: how alike trades nearby go together, the number of consumer businesses in the ZIP and around it, and a plain table: none there, so many expected, how many got one.

## Results (December 29, 2026)
Exam opened once: 474,739 ZIP and trade pairs with none in 2011; 11.1% had one by 2016.

- A wrong, narrowly: AUC 0.782 (guess 0.80). B wrong, narrowly: 0.048 better than the common way (guess 0.05), better in 53 of 53 trades. C wrong: top tenth 3.63 times the average (guess 4), common way 2.63 times.
- D right on paper: crowded -1.2%, thin +17.3%. But the second count shows most of it is a return to the average: sorted by the 2016 numbers it nearly vanishes. Not used.
- E right: said and right 0.8 points apart on average, a little high.
- The plain table is the finding: none there and 1.5 to 2 expected 24.2% filled, 2 to 3 28.5%, 3 or more 34.7%. In circles of three miles 25.5%, 31.0%, 40.0%.
- Second count (rules only): the same numbers for ZIP codes, circles within 0.1 point. Its tests: time turned around 25.4%; without changed food codes 27.9%; shops that only changed their code could lower 30.6% to 23.2% at worst; ZIPs mostly of homes 21.6%, full of businesses 37.6%.
