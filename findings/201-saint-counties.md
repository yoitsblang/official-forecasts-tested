# Two New York State sites put foster care numbers beside the wrong county

**In plain words.** New York publishes how many children are in foster care in each county. In the state's [open table](https://data.ny.gov/d/hfc5-3hsu), six counties and the St. Regis Mohawk area carry each other's numbers for 2016. Schenectady County shows 10 children in care. It should be 228. The state's other site, the [Kids' Well-being Indicators](https://kwic.ny.gov/get_data/indicator_profile.cfm?subIndicatorID=51), has 2016 right. But it has the same mix-up for 2015.

| Children in care, December 31, 2016 | Open table | The other state site | Whose number the table shows |
|---|---|---|---|
| Schenectady | 10 | **228** | St. Regis Mohawk |
| Schuyler | 228 | **23** | Schenectady |
| St. Lawrence | 23 | **171** | Schuyler |
| Saratoga | 171 | **50** | St. Lawrence |
| Seneca | 53 | **38** | Schoharie |
| Schoharie | 50 | **53** | Saratoga |

![Children in foster care in Schenectady and Schuyler counties, 2010 to 2023](img/saint-counties.png)

**How it most likely happened.** In a plain alphabet, "St. Lawrence" comes after "Seneca". If you file "St." as "Saint", it comes before "Saratoga". It looks as if names in one order were laid beside numbers in the other. That moves exactly these places. All 18 numbers we could compare for 2016 fit this order, and none of the other 5,039 orders does. It's the same kind of slip as [the Connecticut mix-up](200-swapped-towns.md), where the space in "West Haven" did it.

**How we know which one is right.** Children in care last year, plus those who came, minus those who left, should give about the number in care now. With the open table's 2016 numbers, Schenectady is off by 201 children. With the numbers moved back it's off by 9.

**What else is wrong**
- **2015 on the other site.** Foster care admissions and discharges of the same six counties carry each other's numbers, and so do the rates. Schoharie shows [167 admissions](https://kwic.ny.gov/get_data/indicator_profile.cfm?subIndicatorID=91&indYear1=2015&indYear2=2016). It had 13.
- **2015 and 2016 on the other site.** The same six counties also carry each other's numbers of [children in reports of abuse or neglect that the state found credible](https://kwic.ny.gov/get_data/indicator_profile.cfm?subIndicatorID=107&indYear1=2015&indYear2=2016). Schoharie shows 987 children for 2015. Its own number, 162, stands beside Schuyler. Number and rate together imply 35,900 young people there. Schoharie has about 6,500, Schenectady about 36,000.
- **2005 in the open table.** From Hamilton on, 37 counties show the admissions of the next county on the list. Monroe shows 52. The other site says 760. New York City shows 6,337, which is the total of all the other places.
- **2016, children served.** The whole column holds the numbers of 2017.
- **2015 discharges in the open table.** St. Lawrence shows 11 and St. Regis Mohawk 95. The Mohawk area had only 33 children in care that year, so these two are swapped.

**What it's good for**
- **For the two state offices:** the exact cells to repair, in the results file below. The mix-ups of 2015 and 2016 don't change the state totals, so checking totals won't find them.
- **For county boards, reporters and grant writers:** don't use the open table's 2016 numbers for these counties, or its 2005 admissions. For 2015 don't use the other site, and for abuse reports skip 2016 too.
- **For anyone with a list of counties:** Saint counties are a trap. Join by county code, never by order.

**What this doesn't say**
- No child was moved and no care changed. These are slips in published tables.
- We don't know who made them, or when. Two sites with the same mix-up may share an older list. We can't show that.
- For 2015 a list in the order of the state's county codes explains the numbers just as well as "Saint" does.
- For 2006 to 2009 the two sites differ a little in many counties. Those look like older and newer editions, not like mix-ups.

**What we checked beyond that.** We tested 75 of the other site's 82 topics, births, schools, crime and poverty among them. We found the mix-up in three: foster care admissions, foster care discharges, and children in abuse reports. Our test can miss a case where the six counties have similar numbers.

Data: [data.ny.gov](https://data.ny.gov/d/hfc5-3hsu) (Office of Children and Family Services) and [kwic.ny.gov](https://kwic.ny.gov) (Council on Children and Families), read December 31, 2026. A second program, written without knowing the answer, found the same mix-ups, and it was the one that found the slip of 2005 and the column of 2017. We found no earlier report of these slips. There may be one. Code: [nyfoster.py](../code/augur/nyfoster.py), plan: [nyfoster.md](../plans/nyfoster.md), numbers: [nyfoster_count.json](../results/nyfoster_count.json).
