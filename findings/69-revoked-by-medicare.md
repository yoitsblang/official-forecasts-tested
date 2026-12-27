# After Medicare throws a provider out, Medicaid money falls by two thirds, not to zero

**Found December 27, 2026.** Medicare can throw out a doctor, clinic or lab: for a felony, for billing abuse, for a lost license or for paperwork. When that is final and for cause, every state's Medicaid program [must end the provider too](https://www.ecfr.gov/current/title-42/chapter-IV/subchapter-C/part-455/subpart-E/section-455.416). In 2026 the health department put out the files to check that, and we joined them.

![Money left in the year after, by kind of lock, and providers still listed](img/revoked-by-medicare.png)

## What the files show

We looked at 3,302 provider numbers on [Medicare's list of revoked providers](https://opendata.hhs.gov/datasets/medicare-revoked-providers-and-suppliers), with dates up to September 2024. Numbers that are also on the federal ban list are left out, since [finding 67](67-medicaid-blanks.md) has them.

| Medicaid payments, 2018 to 2024 | Dollars | Providers |
|---|---|---|
| For care more than a month after the date | $41.9 million | 207 |
| For care more than a year after the date | $18.9 million | 87 |

**It mostly stops, but less than after a ban.** Of the providers whose dates allow a fair comparison, 406 got Medicaid money in the year before and 130 in the year after. The money fell from $52.4 million to $17.8 million, by 66%. After a federal ban it falls by 89%, after a number is shut off by 94% ([finding 67](67-medicaid-blanks.md)). One COVID lab with $128.9 million in the year before is left out here. With it the drop would look like 90%.

**Many stay on the states' lists.** 1,766 of these providers were revoked for a felony, billing abuse or false information. Half a year later 644 of them still had an active entry in some state's [Medicaid enrollment file](https://opendata.hhs.gov/datasets/medicaid-provider-enrollment-segments). That leaves out California, Louisiana, South Carolina and West Virginia, which hardly ever close an entry. With them it is 786. An open entry doesn't mean anyone was paid.

## What this does not show

- **Not that a state broke the law.** The date on the list is often set backwards. For a felony it is [the day of the conviction](https://www.ecfr.gov/current/title-42/chapter-IV/subchapter-B/part-424/subpart-P/section-424.535), and the letter may come years later. About $5 million was paid before the letter could have been sent, if the usual limit of ten years for a bar holds. The files don't say when a state was told.
- **Not that it was fraud.** The biggest single case, $4.6 million, lost Medicare over a debt.
- For $8 million of the $41.9 million, the revoked provider gave the care but someone else, or no one, is named as the biller.
- The list only has providers still barred in February 2026. Money paid back later isn't in the file either.
- We name no one. The numbers are in public files.

**Known before:** the health department's inspector general found in 2020 that [11% of terminated providers](https://oig.hhs.gov/reports/all/2020/states-could-do-more-to-prevent-terminated-providers-from-serving-medicaid-beneficiaries) were still in some state's Medicaid program, and in 2026 that [private Medicare plans paid $72 million](https://oig.hhs.gov/reports/all/2026/medicare-advantage-organizations-and-prescription-drug-plans-paid-72-million-during-a-3-year-period-for-services-associated-with-excluded-providers-or-individuals-convicted-of-certain-felonies/) tied to revoked providers. We found no one who had put these two open files together for Medicaid.

**What went wrong on the way.** Our biggest case at first was a lab paid $3.4 million more than a year after its date. Then we saw that its bar ends in 2034. A bar normally lasts ten years at most, so the letter came around 2024, after the last payment. We tried a stricter rule for all dates, found that it proved nothing, and dropped it. Both steps are in the plan.

**Second count.** A separate Claude got the raw files and the rules, not our code or results. It got the same dollars. The wording above follows its objections.

Code: [`revoked.py`](../code/augur/revoked.py). Plan, written before we looked at any payment, with the changes: [plan](../plans/revoked.md). Numbers: [`revoked_audit.json`](../results/revoked_audit.json).
