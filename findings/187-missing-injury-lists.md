# One in five large workplaces that must hand in every injury handed in none

**In plain words.** Since 2024, a workplace with 100 or more workers in certain industries has to send OSHA, the federal agency for safety at work, a list of every single injury. It also sends a one-page yearly summary with totals. OSHA publishes both. So we put them side by side: who reports injuries in the summary, but has no list?

**For 2024 it was 10,983 of 52,554 workplaces, or 21%.** By their own summaries they had about 142,000 injuries and illnesses that year, 19% of the total. None of those cases can be found in OSHA's public file.

| Workplaces that had to send a list and had at least one case | Total | No list | Share |
|---|---|---|---|
| 2024 | 52,554 | 10,983 | 21% |
| 2025 (sent by August 31, 2026) | 51,734 | 9,921 | 19% |
| Connecticut, 2024 | 633 | 103 | 16% |

- **It repeats.** Of the workplaces without a list in 2024 that we could find again in 2025, 60% had none again. Of those with a list in 2024, only 5% had none the next year.
- **It's everywhere.** Among states with 300 or more such workplaces, the share runs from 15% in Nebraska to 30% in Texas. States with their own safety agency look the same as those under federal OSHA.
- **Size helps a little.** 22% have no list at 100 to 249 workers, 18% at 500 and more.

**What it's good for.** OSHA doesn't need an inspector to find these. It holds both files, and its [own guide](https://www.osha.gov/sites/default/files/ITA_data_users_guide.pdf) says that a missing list can mean a workplace had to send one and didn't. A reminder to about 11,000 addresses would be a start. An employer can check in a minute whether its list arrived. And anybody who studies these lists should know that nearly a fifth of the injuries is not in them.

**What this doesn't say**
- It isn't proof that anybody hid something. The injuries are in the summary for everybody to see. Many may simply not know the new rule.
- Some may be in the wrong industry in the file, or may have sent the list under a second account. If we count a workplace as fine whenever the same company sent a list from the same ZIP code, it's 20%. One company alone has 694 of the missing ones.
- We used the yearly average number of workers. The rule counts anybody who worked there at any time in the year, so more workplaces have to send a list than we counted.
- About 2,400 summaries had been sent twice, with the same numbers. Our first count, 24%, had them in twice. The second count found it, and we took them out.
- We name no workplace.

Earlier work: the [GAO](https://www.gao.gov/assets/gao-21-122.pdf) estimated in 2021 how many employers don't send the summary at all. We found nobody who had counted the missing lists.

Data: [OSHA, Injury Tracking Application](https://www.osha.gov/Establishment-Specific-Injury-and-Illness-Data), read December 31, 2026. The list of industries: [29 CFR 1904, subpart E, appendix B](https://www.osha.gov/laws-regs/regulations/standardnumber/1904/1904SubpartEAppB). A second program, written from the rules alone, gave exactly the same numbers. Code: [injuryfiles.py](../code/augur/injuryfiles.py), plan with all guesses, also the ones that failed: [injuryfiles.md](../plans/injuryfiles.md), numbers: [injuryzero_lists.json](../results/injuryzero_lists.json).
