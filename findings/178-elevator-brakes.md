# Two days before New York's elevator brake deadline, 63% of this year's brake jobs aren't signed off

**In plain words.** From January 1, 2027, older rope elevators in New York City may no longer rely on a brake with a single plunger. If that one part sticks, the car can move with the doors open. Owners have to put in a brake with two plungers or a device that stops the car if it moves when it shouldn't. The work needs a permit, and it is finished in the city's books when it has been tested and signed off.

We couldn't find a count of how far along the city is, so we counted the permit filings on December 30, 2026.

| Filed in | Brake jobs | Buildings | Signed off by December 30, 2026 |
|---|---|---|---|
| 2022 | 234 | 197 | 220 |
| 2023 | 148 | 132 | 140 |
| 2024 | 362 | 269 | 330 |
| 2025 | 268 | 229 | 189 |
| **2026** | **1,286** | **1,130** | **471** |

(Withdrawn jobs are left out.)

**815 of this year's jobs are still open, 63%. The main reason is that they were filed late.** Two thirds came after June, 201 of them in December, and 455 of the open ones are 90 days old or less. The work itself isn't slower than before: 46% of this year's older jobs were signed off within 180 days, against 31% in 2025 and 44% in 2024. But 177 open jobs were filed more than 180 days ago.

Nearly all open jobs have their permit. 105 have already asked for the sign-off. For the rest the work, the test or the paperwork is missing.

![Brake jobs](img/elevator-brakes.png)

**What comes next? The last deadline of this kind gives a hint.** By January 1, 2020 elevators needed a monitor on their door locks. 14,082 filings came before that day and **13,633 after it**, 8,326 of them in 2020 alone. Of those filed in time, a third were done on the day itself, just over half by the end of March and 80% by the end of the year.

**Our forecast, written down on December 30, 2026:**
- 935 jobs filed since January 2024 were open. By March 31, 2027 about 310 of them will be signed off (230 to 430).
- By the end of 2027 it will be three in four (62% to 87%).
- About 900 more brake jobs will be filed during 2027, after the deadline (500 to 1,500).

We'll count again and give the result here, right or wrong. [Our list](../results/brakes_sealed_F616_2027.csv)

**What this doesn't say**
- **It isn't the number of elevators that break the rule.** The city doesn't publish which elevators still have a single plunger. That number may be much bigger or smaller. A building without a filing may have been fine all along.
- An open job isn't proof of an unsafe elevator. The new brake may be in and only the signature missing.
- We find the jobs by the words in their description (plunger, unintended movement, rope gripper, or the number of the rule). Some are part of a bigger modernization, and a few that use other words are missed. Our first search words also caught another part with a similar number. A second count found that, and the table is corrected. The forecast keeps the 935 jobs we had sealed; 926 of them fit the corrected rule.

**If you live in one:** ask the owner or the managing agent if your elevator has a single plunger brake and, if it had one, for the sign-off. The permits can be looked up by address in DOB NOW.

The rule: [notice of the Department of Buildings, July 29, 2026](https://www.nyc.gov/assets/buildings/pdf/final_brake_plungerelv-in.pdf). Data, read December 30, 2026: [DOB NOW elevator permits](https://data.cityofnewyork.us/d/kfp4-dz4h), first filings for alterations. Our guesses before counting: at least three times as many filings as in 2025 (it was 4.7 times), more than half in the second half of the year (66%), and fewer than half of all jobs since 2024 done (wrong: 51%). No building or company is named. A second program, written separately from the rules alone, got the same numbers. Code: [brakes.py](../code/augur/brakes.py), plan: [brakes.md](../plans/brakes.md).
