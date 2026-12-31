# The car counts at most rail crossings are ten years old, and one safety record in six is late

**In plain words.** The government keeps a record of every place where a road crosses a railroad: how many trains, how fast, which lights and gates, how many cars. States use it to decide which crossings get money for gates. A [federal rule](https://www.law.cornell.edu/cfr/text/49/234.409) says the main railroad must renew each record at least every three years. We checked the date of each.

**At 20,768 of 124,263 open public crossings, 17%, no railroad has sent in a new record for more than three years and three months. At 11,624, 9%, nobody has, not even the state.** Looking only at crossings where trains run today it's 16% and 8%.

![Share of crossing records not renewed, by size of railroad](img/crossing-records.png)

**The biggest railroads mostly do it, the smaller ones often don't.** States differ just as much: 1.5% in Virginia and 7% in Texas, 34% in Wisconsin, 40% in Michigan and 54% in Maine. In Connecticut it's 39 of 358, 11%.

**States fill part of the gap.** In Wisconsin and Illinois the state has renewed nearly all that the railroads hadn't. But the rule puts the duty on the railroad, which knows its trains.

## The car counts are older still

How many cars cross is one of the main numbers in the government's danger formulas. **For 59% of the crossings the count is from 2016 or before. For 29% it's from 2006 or before, and for 22% from 1996 or before.** The middle one is from 2013. These counts usually come from the state or the town, not from the railroad.

**Our first count was wrong.** We had 36% late. The government's history file leaves out each crossing's current record, and we had missed that. A second program, written from the rules alone, caught it before we published. If you use that file, add the current one.

**What it's good for**
- **For the Federal Railroad Administration:** the late ones can be listed from two public files.
- **For a town that wants gates:** look up your crossing in the [inventory](https://safetydata.fra.dot.gov/OfficeofSafety/publicsite/crossing/crossing.aspx) before you ask for money. If the car count is from 1996 and your town has grown, the formula thinks your crossing is safer than it is.

**What this doesn't say**
- An old record isn't always a wrong one. On a quiet line nothing may have changed. The rule wants it confirmed anyway.
- We count who sent the record. If a state sent it in for the railroad, the railroad may have done its duty and we count it as late. That's why we give both numbers: the truth is between 9% and 17%.
- A new date doesn't prove that anybody checked. Many records are renewed in bulk.
- Some lines may be exempt. The file doesn't say.
- Crossings without an assigned railroad (about 3,200) are in the total.
- No railroad and no crossing is named.

**What didn't work.** We had guessed that 10 to 30% would be late counting anybody's update. It was 9%.

Earlier work: we found no count of late records since the rule began. There may be one. In [finding 18](18-rail-crossings.md) we showed what else is wrong with the danger formula.

Data: U.S. Department of Transportation, [current](https://data.transportation.gov/d/m2f8-22s6) and [historical](https://data.transportation.gov/d/vhwz-raag) crossing inventory, read December 31, 2026. The second program got the same totals. Code: [federalclock.py](../code/augur/federalclock.py), plan: [crossbooks.md](../plans/crossbooks.md), numbers: [crossbooks_count.json](../results/crossbooks_count.json).
