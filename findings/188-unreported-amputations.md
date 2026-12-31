# About one in four amputations in employers' own injury lists seems never to have been reported to OSHA

**In plain words.** When a worker loses a finger or part of one, the employer has to [tell OSHA within 24 hours](https://www.osha.gov/laws-regs/regulations/standardnumber/1904/1904.39). Since 2024, large workplaces also send OSHA a list of all their injuries once a year. So there are two records of the same accident. We took every amputation that employers wrote down in their own 2024 lists and looked for the 24-hour report.

**Of 553 amputations we found no report for 119. After taking out matches that are only chance, that's about one in four (26%, range 21 to 30%).** A second program, written from the rules alone, with every unmatched case read by hand, got 24% (20 to 28%).

**How we matched them.** A report counted as found if it was in the same state, within seven days, and had the same address or a word of the company's name in common. That's generous on purpose. Some matches will be chance, so we ran the same search with the date moved by 60 days: 15% still "matched". The estimate takes that out.

**What it's good for.** OSHA has both files. Once a year a computer could list the amputations without a report, and somebody could call. Nobody has to visit anybody to find them.

**What this doesn't say**
- It isn't a list of broken laws. OSHA's definition leaves out some injuries that people call an amputation, like torn-off skin. And it only asks for a report if the loss happens within 24 hours of the accident, not if a surgeon takes the finger off a week later. Leaving out those we could spot didn't change the result. An employer may also have reported under another name or address.
- It's a floor for the whole country. These are employers honest enough to write "amputation" in a list they send to the government. Small workplaces send no list at all.
- Only the 29 states and Washington, D.C., where federal OSHA covers private companies are in it.
- We read samples by hand and left out words like "nearly amputated" and accidents in surgery.

**Smaller ones report less.** In the second count it was 32% at workplaces with under 250 workers and 19% at larger ones.

**What didn't work.** We first asked the opposite: when an employer has reported a hospital stay or an amputation, does the same workplace claim zero injuries for that year? We guessed 2 to 8 in 100. It was 1.6 in 100. That's good news: what is reported at once is nearly always in the yearly summary too.

Earlier work: [Friedman and colleagues (2025)](https://pmc.ncbi.nlm.nih.gov/articles/PMC12088877/) compared the reports with hospital records in Illinois and found that 42% of the amputations that had to be reported were. Their hospitals see every workplace. Our files only hold large ones that sent a list, so a better score is no surprise.

Data: [OSHA, injury lists for 2024](https://www.osha.gov/Establishment-Specific-Injury-and-Illness-Data) and [severe injury reports](https://www.osha.gov/severe-injury-reports), read December 31, 2026. Code: [injuryfiles.py](../code/augur/injuryfiles.py), plan: [injuryfiles.md](../plans/injuryfiles.md), numbers: [injuryzero_reports.json](../results/injuryzero_reports.json).
