# F375: Medicaid money after the ban date

Written December 27, 2026, before any payment was looked at. An audit of public records, no forecast.

**Question.** Three public records should agree: what Medicaid paid each provider number each month (HHS, 2018 to 2024), who is banned from federal health programs and since when (HHS inspector general's list, December 10, 2026), and which provider numbers were shut off and when (CMS list, December 14, 2026). Was money paid for care in months after the ban or the shut-off?

**Done before by others.** OpenMedicaid (February 2026) matched the ban list to payments by number and found 40, and says it did not compare dates. Middesk (February 2026) counted $563 million to 1,175 numbers banned or shut off, also without dates. So the dates are the new part. The inspector general has audited single states for "terminated" providers.

**Rules, fixed now**
1. Match only on the exact ten-digit number. Never by name.
2. Ban list: rows with a real number. Rows with a waiver are left out and counted separately.
3. "After" means the service month begins at least 31 days after the ban date (the law allows some services for 30 days). For shut-off numbers the same 31 days.
4. Two separate counts: the number as biller, and the number as the one who gave the care while someone else billed. The total of both counts a row once.
5. Money below zero (corrections) stays in the sums.
6. Connecticut: by the address in the provider register; a shut-off number has no address there, so then by the other number on the row, and this is said.
7. A third check: service months that end before the number existed (register's start date), same 31 days.
8. The file hides rows with fewer than 12 claims, so sums are lower limits. It goes by service month, not by the day of payment.

**What it can and cannot show.** A hit is a mismatch between records. It is not proof of fraud: a wrong date, a number typed wrongly, a later correction, or a state that got its money back would look the same. No person or small practice is named in public; the numbers go to the offices whose job it is.

**Checks before anything is said:** the biggest hits looked up one by one in the register; the same count for a made-up date (one year before the ban) to see normal billing; a blind second count (G198 or the next free number).

## Added 6:20 PM, before the drug file was looked at
Second file: HHS "by NDC" (July 24, 2026): biller, the one who **prescribed**, drug code, month. Same rules 1 to 8. Drug codes made of one repeated digit are left out (HHS says those mean "missing").

## Log
- First pass over the first file (238,015,729 rows). The file adds up to $21,799,399,688,571. $20,280,888,888,686 of it is a filler: 22,816 claim lines of one number (5200000300, code "20") carry $888,888,888.88 each. In January, February and June 2018 every line does (to the cent); in 18 other months between 1 and 16 lines do, and without them the average is $34 to $40 a line, as in the 13 months with no filler. HHS's page has no warning. NYCuriosity (Substack, "Medicaid July 2026") had seen that four rows hold $20 trillion and called them junk; it does not say where the figure comes from.
- "Before the number existed": $1.5 billion, mostly states that moved old records to new numbers (North Dakota, Missouri and others start in 2020). Not a finding.
