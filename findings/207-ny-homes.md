# In New York's table of homes for older adults, numbers slid to other homes

**In plain words.** New York's Department of Health has a [public table](https://health.data.ny.gov/d/h5s5-hcxg) of about 525 homes for older adults, with the number of people in each, every quarter since 2013. In four recent quarters some columns slid up by one, two or three lines. So the number beside a home belongs to another home further down the list. In other quarters columns stand under the wrong heading, one quarter is in there twice, and the column for people in enhanced assisted living seems to show beds.

![Left: how many homes fit their own numbers, as printed and after moving the column back. Right: the enhanced assisted living column](img/ny-homes.png)

**What's wrong, quarter by quarter**

| Quarter | What we found |
|---|---|
| 2024, second | The same as the third quarter, in all 537 homes. The second quarter's own numbers are probably missing. |
| 2024, fourth | "End census" (everyone in the home) shows only the people in the assisted living program. The next columns moved over too. The whole state adds up to 12,192 people, against about 38,900 in the quarters around it. The special needs column slid by two lines. |
| 2025, third | "End census" is empty for every home. Three columns slid by one line. |
| 2025, fourth | The four age groups slid by three lines. |
| 2026, first | Three columns slid by two lines. "Beginning census" shows the people who moved in during the quarter, in all 496 homes that have both numbers. |
| All, since the third of 2023 | People in enhanced assisted living = beds in enhanced assisted living, in every home. In the newest quarter that's 219 of 219. |

**How we know the columns slid.** A home doesn't change much in a few months. Normally the number of people in assisted living stays within 15% in 3 of 4 homes or more. In the third quarter of 2025 that was true for 22%. Move the column back down by one line, and it's 88%. No other move we tried gives more than 24%. Two more checks don't need another quarter:
- In the fourth quarter of 2025 the four age groups should add up to everyone in the home. As printed they do in 2 homes. After moving them by three lines, in 248. (In good quarters it's about half, because small numbers are hidden.)
- A home can't have special needs residents without enough beds for them. As printed, 62 of 176 homes had enough in the third quarter of 2025. After moving the column, 173.

**Enhanced assisted living.** This is for people who need more care but don't want to move to a nursing home. The table has a column for beds and one for people, and the two are the same in every home and every quarter. For the other kinds of care that's rare. Up to 2022 the number went up and down like people do, about 3,900 in all. From 2023 it stands still like a license, about 12,300 and up. In 93 of 219 homes the newest number is higher than everyone living there. So how many people really get this care now can't be read from the table. For one quarter it may have slipped through: in the fourth of 2024, a column under the wrong heading adds up to 4,588, and it's only filled in for homes with such beds.

**Who it matters to**
- **Families and reporters:** don't use these quarters to look up a single home. The newest one (third of 2026) looks fine for everyone in the home, but not for enhanced assisted living.
- **Researchers and auditors:** the State Comptroller used this table's yearly totals in a [2025 audit](https://www.osc.ny.gov/files/state-agencies/audits/pdf/sga-2025-23s34.pdf). Those are from quarters that look right (we get the same five totals). The next year in line, 2024, would come out as 12,192 people.

**What's already known.** The Comptroller's audit says the numbers for the end of 2022 weren't published "due to data integrity concerns", and that reporting was paused in 2020. That's why those quarters are missing. The state also says that the homes report the numbers themselves and nobody audits them. We found no list of the slips above. There may be one.

**What this doesn't say**
- Nothing about the homes. They sent in their numbers, and hundreds of homes can't all slip by the same number of lines. It looks like it happened when the table was put together. We name no home.
- We only looked at the public table. The state's own files may be right.
- That "people" means people before 2023 and beds after is our reading of how the numbers move.

Data: the table as downloaded December 31, 2026 (last updated December 1). We found the first sign of this while looking for [copied years](206-copied-years.md), so the rules were written after a first look. A second program, written from the rules alone, found the same quarters, columns and number of lines. Code: [nyhomes.py](../code/augur/nyhomes.py), rules: [nyhomes.md](../plans/nyhomes.md), numbers: [nyacf_count.json](../results/nyacf_count.json).
