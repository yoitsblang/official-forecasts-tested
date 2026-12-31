# Eighteen Connecticut towns carry each other's tax credit numbers

**In plain words.** Connecticut publishes how many tax returns in each town claimed the earned income tax credit, a refund for working people with low pay. In the state's [open table](https://data.ct.gov/d/4vva-amjy), 18 of the 169 towns show another town's numbers for tax years 2011 and 2013. The tax office's [own report](https://portal.ct.gov/DRS/DRS-Reports/Income-Tax-Reports/2011-Individual-Income-Tax-Reports) for 2011 has them right.

| Tax year 2011 | Returns with the credit, open table | Tax office's report | Whose numbers the table shows |
|---|---|---|---|
| West Haven | 218 | **3,916** | Westbrook |
| East Hartford | 1,421 | **4,905** | East Haven |
| East Hampton | 4,905 | **355** | East Hartford |
| New London | 933 | **2,730** | New Milford |
| Westbrook | 2,010 | **218** | West Hartford |

![Returns with the credit in 18 towns, in the open table and in the tax office's report](img/swapped-towns.png)

**How it most likely happened.** There are two ways to sort names by alphabet. If you count the space, West Haven comes before Westbrook. If you don't, Westbrook comes first. It looks as if a list of towns sorted one way was laid beside numbers sorted the other way. That moves exactly 18 towns, all starting with East, New, South or West. The other 151 match the report to the dollar.

**Why nobody has to notice.** The state's totals stay right, and every number in the table is a real number. It's just beside the wrong town.

**Two more tables, found the same day**
- **A copied year.** In the table of [people with HUSKY and other medical help by town](https://data.ct.gov/d/jv24-edbx), all 1,177 numbers for 2019 are the same as for 2018. In a normal year about 1 in 100 stays the same. The numbers are the real ones for 2019, so 2018 is lost. For one of the programs a [sister table](https://data.ct.gov/d/vvvu-dkxn) proves it: its 2019 numbers match in all 171 places, its 2018 numbers in 4. Anyone who compares the two years sees no change in any town.
- **School vaccinations.** In the [table by county](https://data.ct.gov/d/8kid-pp5k), Windham County's preschool row for 2012-13 shows the whole state: 452 schools and 20,397 children. It should be about 768 children. For 7th grade in 2024-25 the state row has 26,635 children, while the [statewide table](https://data.ct.gov/d/rsry-2bcn) has 36,687. The Hartford area was left out of the sum. One region is shown as 993% compliant, a decimal point lost. In all we count eight clear slips in these two tables. The state's vaccination rates hardly change: 97.1% against 97.4% for measles.

**What it's good for**
- **For the three state offices:** the exact rows to repair, in the results file below.
- **For towns, reporters and nonprofits:** for 2011 and 2013 use the tax office's own reports. Don't use this table to compare 2018 and 2019 in HUSKY.
- **For anyone who joins two lists:** match them by name or code, never by their order. The [test for this slip](../code/augur/cttables.py) is a few lines long.

**What this doesn't say**
- Nobody got a wrong refund and nobody's benefits changed. These are slips in published tables.
- For 2013 the proof is a bit weaker. The tax office later revised that report, so nothing matches to the dollar. But 17 of the 18 towns are closer to the neighbor our rule names than to themselves. The eighteenth, New Milford, is about the same size as its neighbor.
- For most kinds of coverage the copied 2018 numbers are only a few percent off, because 2018 and 2019 were alike.
- We don't know who made the slips or when.

**It isn't only Connecticut.** We found the same kind of slip in [New York's foster care numbers](201-saint-counties.md). There "St." was filed as "Saint" on one side.

**What we couldn't explain.** In 2013 four small towns (Lisbon, Lyme, Union and Warren) are far too low in the open table, and the alphabet has nothing to do with it.

Data: [data.ct.gov](https://data.ct.gov) and the Department of Revenue Services, read December 31, 2026. A second program, written without knowing the answer, found the same 18 towns, the same copied year and more of the slips in the vaccination tables than we had. We found no earlier report of these slips. There may be one. Code: [cttables.py](../code/augur/cttables.py), plan: [cttables.md](../plans/cttables.md), numbers: [cttables_count.json](../results/cttables_count.json).
