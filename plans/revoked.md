# F377: does Medicaid go on paying, or go on listing, providers whom Medicare has thrown out? (audit, plan written December 27, 2026, before any payment was looked at)

**Why.** A provider whom Medicare revoked for cause must also be ended by every state's Medicaid program (42 CFR 455.416(c)), once the case is final and in the shared termination database. Finding 67 did the same check for the federal ban list. This is another, larger list.

**Files.** (1) Medicare-revoked providers under a running re-enrollment bar, snapshot of February 14, 2026, HHS Open Data. (2) Medicaid Provider Spending by HCPCS, 2018 to 2024. (3) Medicaid Provider Enrollment Segments, 2018 to 2024: what each state says about each provider and when.

Looked at before writing this: the columns, the reasons and years of the revocations, the status codes of the enrollment file. No payment and no match between the files.

## Rules
1. A provider is a provider number (NPI) on list 1. If a number has several revocations, the **latest** date counts. Only dates up to September 30, 2024.
2. Reason groups, by the worst reason of the number: **felony**; **billing abuse or false information** (424.535(a)(4), (a)(8)); **banned or ended by another program** ((a)(2), (a)(12)); **not licensed** ((a)(1) license); **all other** (failure to report, on-site visit, standards, paperwork). Only the first two groups may carry a headline.
3. Payment counts if the number billed or gave the care, and the month of care begins 31 days or more after the date. Second line: 366 days or more after. The placeholder number of finding 67 is out.
4. The same length of time before and after (a year each, numbers whose both years lie inside the file) shows whether the money stops.
5. Numbers also on the federal ban list are shown apart, since finding 67 has them.
6. Still listed: numbers of the first two groups for which a state has a segment with an ACTIVE status (codes 02 to 05; 01 is "do not pay" and stays out) that covers a day 180 days or more after the revocation. By state. A state that never closes any segment is left out of the count and named as such.
7. Deaths: numbers that a state marks "provider deceased" (code 80) and that are also on the list of shut-off numbers. Money for care 31 days or more after the shut-off date. This is a part of finding 67's sum, not a new one.

## Limits known beforehand
- Revocations are often made effective backwards (to the day of a conviction or of a lost license). Money right after the date may have been paid before anyone could know. So the line "a year or more after" matters more.
- The law speaks of final cases "for cause". The list doesn't say which revocations count as such.
- Only those still barred in February 2026 are on the list. The numbers are lower limits.
- The file shows payments, not whether they were taken back. Emergency care can be paid.
- No names of people or firms are published. Nothing here is called fraud.

## Order
Run, look at the largest cases by hand, then a blind second count by a separate Claude, then decide whether it is public.

## Change after the first look (December 27, 2026), making the count stricter
The largest case was a lab with an effective date in 2018 and a bar that ends in 2034. By 42 CFR 424.535(c) the bar begins 30 days after the notice is mailed and lasts at most 10 years (20 the second time). So that notice went out in 2024, and the payments of 2019 to 2022 came before anyone was told. An effective date alone would have accused the state wrongly.
- **New rule 1b:** only revocations whose bar ends a whole number of years (1 to 10, within 3 days) after the effective date. For these the bar started on the effective date, so the notice was out by then. All others are left out and counted separately.
- Everything else stays.

**The stricter rule 1b was wrong and is withdrawn (same evening).** For 2,505 of 2,832 felony entries the bar ends exactly 10 years after the effective date, also for dates before November 2019, when the longest bar was still 3 years. So for felonies the bar itself is counted from the effective date, and by 42 CFR 424.535(g)(2)(ii) that is the day of the conviction. A whole-year bar proves nothing about when the notice went out.
- Back to rule 1, all 4,417 numbers. The date means: **the day Medicare's ban counts from, for felonies normally the day of conviction.** When the state could know is not in the file.
- What the file does show: for 247 felony entries the bar ends more than 10 years after the effective date, so it began later. The delay is 1.5 years in the median, for a quarter of them 4.8 years or more.
- For the plain billing-abuse cases ((a)(8)), whose date is 30 days after the notice, the date is certain. They serve as the cross-check.

## Second count (G201, December 27, 2026): holds to the dollar
$41,943,781 (207 numbers) more than a month after, $18,869,755 (87) more than a year after, 406 numbers with money in the year before and 130 in the year after, 644 of 1,766 still listed. Its objections are in the wording of the public page: one COVID lab ($128.9 million before) would make the drop look like 90%; dates are set backwards; $5.0 million was paid before a notice could exist if ten years is the longest bar; an open entry is not a payment.
Rule 7 (deaths): not done. Only five states use the code, and its dates mean different things in each.
