# After a Medicare renewal date, one enrollment in five drops off the list

**Found December 29, 2026.** Medical practices, pharmacies, ambulance services and other organizations have to renew their Medicare enrollment, most of them every five years. Medicare publishes a [list of the renewal dates](https://data.cms.gov/tools/medicare-revalidation-list) every month. We compared the monthly lists to see what happens after such a date.

**About one enrollment in five disappeared from the list within the next seven months.** Among enrollments that had no date in the same months, it was about one in twenty. Four in ten of those that disappeared were back on the list by December 1, 2026. The middle gap was about two months.

![Share of enrollments that disappear, by time since the renewal date](img/medicare-renewals.png)

## Why it matters

An organization that isn't on the list has no approved enrollment. We checked that against Medicare's own file of approved enrollments for three dates in 2026, and the two agreed almost completely. While an enrollment is switched off, [Medicare doesn't pay for care given in that time](https://www.law.cornell.edu/cfr/text/42/424.540), and renewing later doesn't bring the money back. The patients still need the care.

## The numbers

| | With a date, July to December 2025 | Without a date, same months |
|---|---|---|
| Enrollments counted | 45,919 | 106,796 (sample) |
| Disappeared 2 to 7 months later | 21% | 6% |
| Of these, back by December 1, 2026 | 40% | 12% |
| Disappeared and came back, of all | 8.4% | 0.8% |

- **Most of it happens in one step.** About 90 days after the date, 14% leave the list at once. That fits Medicare's rules: first a pause of up to 60 days, then the enrollment is switched off. The files don't give the reason, so this is our reading.
- **Small ones are hit more often.** Among group practices, about 26% of those with one member disappeared, against 13% of those with 50 or more.
- Independent laboratories left most often, at around 40%, and few came back. Hospitals (7%) and dialysis centers (5%) rarely left, and most of those returned.
- Dates from January to March 2026 give the same picture.

## If you run a practice

1. **Look up your date.** It's public, on [Medicare's list](https://data.cms.gov/tools/medicare-revalidation-list), about seven months ahead. In Connecticut, 474 enrollments have a date from January 31 to May 31, 2027. Later dates aren't posted yet.
2. **You can send the renewal as soon as the date is posted.** Medicare returns it only if the date is [more than seven months away](https://www.cms.gov/medicare/provider-enrollment-and-certification/revalidations).
3. **Check your mailing address with Medicare.** The notice goes there by post or e-mail three to four months before the date.
4. **If you were switched off and are back, check the new start date right away.** Under a [rule that begins on January 4, 2027](https://www.federalregister.gov/documents/2026/11/09/2026-22750/), you have 15 days to object to it.

## What this doesn't show

- **We can't say that anybody missed a renewal.** An organization can also leave the list because it closed, was sold, moved to another number or stopped seeing Medicare patients. A renewal can be sent on time and handled late.
- A date in the past doesn't mean that a renewal is late. Medicare leaves old dates on the list after the renewal is done.
- We don't know how much money was lost, or whether any was. The gap on the list isn't exactly the unpaid time.
- One owner can hold several enrollments, so this isn't a count of businesses. Medicare isn't setting dates for single doctors at the moment.
- We looked for a published figure for this and found only older totals.

## How we did it

We read Medicare's monthly lists from January 2025 to December 2026. For each date we took the enrollments from a list made at least two months earlier, kept those that were still there on the first list after the date, and followed them. Four guesses were written down first. Three held: people with a date leave at least twice as often, at least 15% come back, and Connecticut has at least 200 dates in early 2027. The fourth was about single doctors. It can't be answered, because they have no dates.

A second count was made from scratch by a separate AI agent that saw only the questions. It found 20.4% where we found 21.2%, 39.8% back where we found 39.6%, and a middle gap of 63 days where we found 62. It built a closer comparison group of the same kind, size and age, and got 4.6% there. The figures by kind and size above are from its count.

The plan is in [`plans/medicare-renewals.md`](../plans/medicare-renewals.md).
