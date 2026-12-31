# In the federal Medicaid drug file, Iowa's numbers stand in Georgia's rows

**In plain words.** Every quarter, each state tells the federal government how much of every medicine Medicaid paid for there. The government puts it all in one [public file](https://data.medicaid.gov/dataset/737f7186-b4d5-5272-a997-0ee94f4d4c3b), going back to 1991. Researchers and reporters use it to follow prices, opioids, diabetes drugs and more. We checked all 36 years for numbers that are really somebody else's. The file is mostly clean. But we found these:

- **Georgia, 2008 and 2009:** for 3,440 lines, Georgia's numbers are Iowa's. That's $65.7 million of medicine.
- **Arizona, 2010 to 2012:** $62.7 million of medicine stands in the file twice, and probably a lot more.
- **Rhode Island, 2012:** the first and second quarter are the same.

![Left: how many products have the same numbers in Georgia and Iowa, by quarter. Right: Arizona's fee-for-service dollars, by quarter](img/drug-quarters.png)

**Georgia and Iowa.** From the first quarter of 2008 to the third of 2009, up to 1,096 products in a quarter have the same number of prescriptions and the same number of units in both states. In 3,381 of the 3,440 cases the dollars are the same too, to the cent. Before and after those seven quarters there are at most two such products per quarter. We compared every state with every other state over all 36 years, and no other two states share numbers like this.

*Whose are they?* Iowa's. We took products that one state normally uses a lot more than the other. In the shared lines the number is close to Iowa's normal level in 60 of 100 cases, and to Georgia's in 17 of 100. In Georgia's other lines it's the other way around: 58 against 15. So Georgia's own numbers for these products are missing.

**Arizona.** Medicaid pays for medicine in two ways: directly ("fee-for-service"), or through health plans ("managed care"). The file has a line for each. In Arizona almost everyone is in a health plan. But for eight quarters, from the second of 2010 to the first of 2012, the file also has $330 million under fee-for-service. Before that it's nearly nothing, and after it's $1.7 million a quarter or less, while the health plans' number doesn't go up.
- In 8,811 lines the two are the same, prescriptions and units. That's $62.7 million, for certain in there twice.
- In 27,749 lines ($268 million, the same ones included) the prescriptions are within 15% of each other. In a normal state that's true for about 1 line in 40. We think most of these are the same medicine counted twice, but we can't prove it line by line.

So if you add the two up for Arizona in those years, as people often do, you get too much. Maryland has the same thing on a small scale: $8.1 million, from 2010 to 2011.

**Rhode Island, and Georgia long ago.** In Rhode Island's fee-for-service lines for 2012, 1,224 of 1,244 products have the same numbers in the first and second quarter. The numbers look like a spring quarter: medicines for colds are low and those that go up in spring are high, like in other states' second quarters. None of 49 other states has a first quarter like that. So the first quarter's own numbers are probably the missing ones. In Georgia in 1992, two thirds of the lines are the same in the first two quarters. Those are the only two quarters like that, out of about 9,500.

**Missing quarters.** 94 times a state has a gap: nothing at all for a quarter, with numbers before and after. 76 of those are in the 1990s. Some of the 11 since 2020 may just be small programs, because numbers under 11 are hidden.

**Who it matters to**
- Anyone comparing states or years with this file. Leave out Georgia from 2008 to the third quarter of 2009, or at least the lines that match Iowa's. For Arizona from 2010 to early 2012, use the health plans' lines only.
- National totals hardly change. Arizona's extra lines are less than half a percent of the country's.

**What's already known.** The government's [help page](https://www.medicaid.gov/medicaid/prescription-drugs/state-drug-utilization-data/state-drug-utilization-data-faq) says states can send late or corrected numbers, and tells you to ask the state if something looks off. A [study of oxycodone](https://pmc.ncbi.nlm.nih.gov/articles/PMC12800563) that uses this file mentions odd numbers in the 2000s. We searched for a list of the mix-ups above and didn't find one. There may be one.

**What this doesn't say**
- Not that any money was lost or paid twice. This is a file of reports, not of payments. A federal [audit of Arizona](https://oig.hhs.gov/documents/audit/9459/A-09-16-02031-Complete%20Report.pdf) for about the same years found that its pharmacy drugs in health plans were billed to the drug makers correctly.
- Not who made the mistake, a state, a contractor or the federal office, or how. We can't see that.
- We only find numbers that are exactly the same. Other kinds of mistakes would get past us.

Data: all years 1991 to 2026 as downloaded December 31, 2026. We had used the years from 2018 on before, for other questions. Our guesses are in the rules, and one was wrong: we expected at least three fully copied quarters and got two. The 15% test for Arizona was added after we saw the exact matches. A second program, written from the rules alone, found the same states, quarters and amounts. Code: [drugquarters.py](../code/augur/drugquarters.py), rules: [drugquarters.md](../plans/drugquarters.md), numbers: [drugquarters_count.json](../results/drugquarters_count.json).
