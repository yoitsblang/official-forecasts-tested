# The federal Medicaid file counts blanks as $20 trillion

**Found December 27, 2026.** In February 2026 the U.S. health department put out a file of what Medicaid paid each provider, 2018 to 2024: [Medicaid Provider Spending by HCPCS](https://opendata.hhs.gov/datasets/medicaid-provider-spending/). Add it up and you get $21.8 trillion. All but $1.5 trillion of that comes from a "no value" code that was added up as if it were money.

We also used the file to ask a second question: does Medicaid money stop when a provider is banned, or when its number is shut off? Mostly yes.

![The file's total with and without the blanks, and payments in the year before and after a ban or shut-off](img/medicaid-blanks.png)

## $888,888,888.88, 22,816 times

The $20 trillion sits under one "provider number", 5200000300, which can't be a real one (they start with 1 or 2), with the procedure code "20" and about 840 to 1,160 patients a month.

Divide its amounts by $888,888,888.88 and they come out even. In January, February and June 2018, every claim line is exactly that amount, to the cent. January: 7,368 lines, $6,549,333,333,267.84. In 18 other months only 1 to 16 lines have it. Take those out and what's left is $34 to $40 a line, the same as in the 13 months that have none.

A row of 8s is how states [mark a field as "not applicable"](https://www.medicaid.gov/tmsis/dataguide/v5/technical-instructions/reporting-reminder-8-filling-and-9-filling-continuous-data-elements-in-t-msis/) in the system this file is made from. So these are blanks: 22,816 of them, counted as $20,280,888,888,686.

**Not first to see the rows.** [NYCuriosity](https://data.nycuriosity.com/posts/medicaid-provider-spending/methodology/) wrote earlier that four junk rows hold $20 trillion, and drops them. We found no one who says what the number is. The file's own page has no warning (looked at December 27). The page of its sister file, on drugs, does warn about placeholder codes.

**If you use the file:** drop servicing number 5200000300, or your totals are 14 times too high.

## After a ban, after a shut-off

Two other federal lists have dates: [who is banned](https://oig.hhs.gov/exclusions/exclusions_list.asp) from federal health programs, and [which provider numbers were shut off](https://download.cms.gov/nppes/NPI_Files.html). [OpenMedicaid](https://www.openmedicaid.org/insights/banned-but-billing) and [Middesk](https://www.middesk.com/blog/what-business-identity-data-reveals-about-medicaids-biggest-billers) matched such lists to the payments in February, and neither compared the dates. We did, by exact number, and counted only care in months that began at least 31 days after the date.

| | Banned | Number shut off |
|---|---|---|
| Paid for care after the date, 2018 to 2024 | $7.9 million | $224.9 million |
| Numbers with money after the date | 12 | 361 |
| Same length of time, before and after: the year before | $6.6 million | $388.7 million |
| The year after | $0.7 million | $22.1 million |
| Drop | 89% | 94% |

- Five numbers make up 98% of the money after a ban, and 61% of the money after a shut-off.
- Drugs ordered by a banned prescriber: $4,562 in seven years, one prescriber. That lock works.
- In Connecticut: nothing after a ban.

## What this does not show

- **It is not a list of fraud.** A shut-off number on a bill is often just an old number that a working clinic never changed. Emergency care can be paid even after a ban. Money may have been paid back later, and the file doesn't show that.
- **It is a lower limit.** Only about 1 in 9 entries on the ban list has a provider number. About a quarter of the money in the file has no number at all. Rows with fewer than 12 patients or claims are left out. Providers who were let back in are no longer on the lists.
- We name no one. The numbers are in public files, and the code below finds them.

**Second count.** A separate Claude got the question and the raw files, not our code or results. It got the same dollars for all of the above. The limits follow its objections.

Code: [`medicaid.py`](../code/augur/medicaid.py). Plan, written before we looked at any payment, with a log: [plan](../plans/medicaid.md). Numbers: [`medicaid_audit.json`](../results/medicaid_audit.json).
