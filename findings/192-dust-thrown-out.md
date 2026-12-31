# Coal dust readings over the legal limit: six in ten were thrown out

**In plain words.** Breathing coal dust causes black lung. Since August 2016 the limit is 1.5 milligrams per cubic meter of air. Coal companies measure it themselves, with a monitor that miners wear, and send every reading to the Mine Safety and Health Administration (MSHA). Some readings don't count: the device had a fault, the shift was too short, the mine wasn't producing enough. We asked whether that happens as often to high readings as to low ones.

**It doesn't. From August 2016 to December 2026 companies sent in 14,085 monitor readings over the limit. 8,718 of them, 62%, were thrown out. Of readings a little under it, between 1.0 and 1.3, it was 25%.**

![Share of readings thrown out, by dust level](img/dust-thrown-out.png)

| Readings over 1.5 | Sent in | Thrown out | Share |
|---|---|---|---|
| Companies' monitors | 14,085 | 8,718 | 62% |
| Companies' monitors, only 1.5 to 2.0 | 9,192 | 4,704 | 51% |
| Government inspectors' filters | 2,026 | 493 | 24% |

The share has crept up, from 58% in 2017 to 68% in 2026. It isn't a few mines: at the middle mine with 50 or more such readings it's 62% as well.

**Is that cheating? The file can't say, and there is a good innocent reason.** A broken monitor often reads too high. Four in five of the thrown-out high readings carry the code "EFI". The file doesn't explain it. MSHA [said in 2014](https://arlweb.msha.gov/endblacklung/stakeholder/2014-09-10-PDM-void-codes.pdf) that it would void readings for faults such as a kinked hose, a dropped device or a dying battery. Readings above 3.0 are thrown out nine times in ten, and many of those can't be real. And after a thrown-out high reading the next good one at the same spot is a bit lower than after a high one that counted, so part of them were false.

**But part of them were probably real.** A reading of 1.5 to 2.0 is nothing strange in a coal mine, and half of those are gone too. A thrown-out reading can't lead to a citation. The share rises smoothly with the dust; it doesn't jump at the limit.

**What it's good for**
- **For MSHA:** ask for a new measurement within days whenever a high reading is thrown out, and publish the share for each mine. The agency has all it needs.
- **For miners:** you may see your own results. If a high one was voided, ask for the reason and for a repeat.

**What this doesn't say**
- No mine is named and nobody is accused.
- Inspectors use another device, a filter that is weighed later. So the 24% is a hint, not a fair comparison.
- We don't know how many of the 8,718 were right.

**What didn't work.** We first thought that companies' readings drop suddenly just over the limit. In our first count they did. The second count showed that it depends on how you draw the curve, so we don't claim it.

Earlier work: researchers of NIOSH [found in 2022](https://stacks.cdc.gov/view/cdc/215544/cdc_215544_DS1.pdf) that far fewer readings are over the limit since miners wear the monitor. They looked at the readings that counted. NPR and the Center for Public Integrity [reported in 2012](https://www.npr.org/2012/07/10/155981916/black-lung-rule-loopholes-leave-miners-vulnerable) on loopholes in the older sampling. We found no earlier count of thrown-out high readings; there may be one.

Data: [MSHA open data](https://arlweb.msha.gov/OpenGovernmentData/OGIMSHA.asp), coal dust samples, read December 31, 2026. A second program, written from the rules alone, got the same numbers. Code: [minefiles.py](../code/augur/minefiles.py), plan: [coaldust.md](../plans/coaldust.md), numbers: [coaldust_count.json](../results/coaldust_count.json).
