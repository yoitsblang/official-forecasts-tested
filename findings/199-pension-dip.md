# California's pension chart shows a $47 billion drop in 2017 that didn't happen

**In plain words.** Public pension plans often owe more than they have saved. The California State Controller adds up that gap for the public plans that report to it, and shows it as a [22-year trend](https://bythenumbers.sco.ca.gov/d/ph46-hvim). The number for 2017 is about $100 billion too low.

| Fiscal year | Gap in the state's trend | Sum of the state's own [plan by plan table](https://bythenumbers.sco.ca.gov/d/yp57-bgvx) | With the unit slips below repaired |
|---|---|---|---|
| 2016 | $254.2 billion | $254.2 billion | $254.2 billion |
| **2017** | **$207.6 billion** | **$304.8 billion** | **$310.7 billion** |
| 2018 | $318.2 billion | $318.2 billion | $322.0 billion |
| 2019 | $342.8 billion | $342.8 billion | $342.8 billion |

**In the trend, the gap shrinks by $47 billion in 2017 and then jumps by $111 billion. In the state's own table it grows in both years,** by $51 billion and by $13 billion.

![The gap as the state's trend shows it, and as the state's own table adds up](img/pension-dip.png)

**What's probably missing.** The trend is $97.2 billion short of the table. The teachers' pension system alone has a gap of $96.7 billion in the 2017 table. That's its gap as of June 2016, as the [state's Legislative Analyst](https://lao.ca.gov/Publications/Report/3873) shows it: plans report the newest count they have, often a year old. It's in the table, and seems to have been left out of the total. In every other year from 2018 to 2025 the two agree to the dollar.

**A second slip, smaller.** 21 of the 772 rows in the table, from 8 plans, are in thousands of dollars. All others are in dollars. For the biggest plan among them the table shows $25.7 million in promised pensions for 2017. Its [own report](https://cdn.mysfers.org/uploads/2022/08/SFERS-Actuarial-Report-2019.pdf) says $25.7 billion. In 2017 this hides $35.9 billion of all promised pensions, 3.4% of the total. Most of that is covered by savings, so the gap itself is only $5.8 billion too low. Since 2019 the slip hides under half a percent of the promises a year. The page doesn't say which unit to use.

**What it's good for**
- **For the Controller's office:** one number in the trend and 21 rows to repair. Both files were updated on December 29, 2026, and the slips are still there. **Update, December 31, 2026, 4:39 PM Eastern:** the Controller's office wrote back the same day, thanked us for informing them of the error, and is looking into what caused it. Changes can come next week, when its technicians are back.
- **For reporters, researchers and voters:** don't use the 2017 total. If you add up the table yourself, first multiply the 21 rows by 1,000. They are in the results file below.

**What this doesn't say**
- No money is missing. These are slips in a published table, not in the pension funds.
- We don't know who made them. The site says it shows what each plan sent in. The 2017 total is the state's own.
- That the teachers' system was left out is our reading of the size. It leaves $0.5 billion we can't explain.
- The dip in 2022 is different: there the total and the table agree.
- Fifteen of the 21 rows we couldn't match with the plan's own report. For twelve of those another state table shows the full size.

**What didn't work.** We had guessed that more than 10% of a year's promised pensions would be missing through the unit slip. It was 3.4%.

Data: California State Controller, [trend](https://bythenumbers.sco.ca.gov/d/ph46-hvim), [2017 to 2025](https://bythenumbers.sco.ca.gov/d/yp57-bgvx) and [2003 to 2016](https://bythenumbers.sco.ca.gov/d/xd4u-ydgs), read December 31, 2026. A second program, written from the rules alone, found the same 21 rows and the same totals, and it was the one that noticed the 2017 trend. We found no earlier report of either slip. There may be one. Code: [pensionunits.py](../code/augur/pensionunits.py), plan: [pensionunits.md](../plans/pensionunits.md), numbers: [pensionunits_count.json](../results/pensionunits_count.json).
