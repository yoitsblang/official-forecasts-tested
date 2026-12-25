# When will a federal grant really open? (Claude, started December 25, 2026)

**Written before any outcome was counted.** What had been seen by then: the size of the public list (83,820 opportunities, 548 of them open forecasts) and the raw record of one forecast (355824, last changed March 2025, planned opening April 14, 2025, still a forecast today).

## Question
On Grants.gov an agency can announce a grant ahead of time as a "forecast" with an *estimated* date on which applications open. Nonprofits, towns and labs plan staff and writers by it. How often does the grant open by that date, how often never, and can we say it better?

## Data
`augur/grantget.py`: the public Grants.gov service, every opportunity first posted since 2016, with every earlier version of its forecast (dates, money, kind of grant, agency).

## What counts
- **Snapshot:** for each forecast, its state on the first day of every quarter (January 1, April 1, July 1, October 1) on which it was a forecast: the newest version saved before that day. Only what the version of that day said is used.
- **Opened:** the first version that is a real announcement (a synopsis), by its posting date. A forecast that never turned into one has not opened.
- **On time:** opened no later than 14 days after the estimated date in the snapshot.
- Forecasts whose estimated date had already passed on the snapshot day are counted separately ("overdue").
- Same grant announced under a new number: looked for by agency, program number (CFDA) and near-equal title within 12 months; reported beside the main count, since a person following the forecast would miss it.

## Forecast
Chance of opening within 90, 180 and 365 days of the snapshot, from: days until the estimated date, how often and how far the date had moved, age of the forecast, agency's record in earlier years, month, size, kind, first-year-of-a-president flag. Learned only from snapshots whose outcome was known before the test year began.

- **Practice years:** snapshots 2018 to 2022. **Exam:** snapshots 2023 to the end of 2025, opened once, after the claims below have numbers in them.
- **To beat:** (a) the agency's own date taken at its word; (b) the date moved by the usual delay; (c) the agency's own past rate.

## Claims (numbers to be filled in from the practice years, before the exam)
1. Share of forecasts, not overdue, that open on time.
2. Share that never open within a year of the estimated date.
3. Our 180-day chance beats (b) and (c) on squared error, in each exam year.
4. Of the forecasts we call the surest hundred per snapshot, more open on time than of the hundred soonest by the agency's date.

## Could fool us
- Old versions missing from the service (check: revision numbers must run without gaps).
- A forecast deleted by the agency would be absent from the list (check: numbers of the identifiers that are missing cannot be told apart from never-published ones; compare with old copies of the site's extract in the Internet Archive).
- 2025 and 2026: many grants were cancelled by the new administration; report the years one by one.

---

# Second part, written December 25, 2026, before any copy later than March 2021 was opened

**The first part's exam is cancelled, unopened.** Its own check ("a forecast deleted by the agency would be absent") failed: three copies of the full list kept by the Internet Archive (January 19, 2019; October 16, 2020; March 18, 2021) hold 257 different forecasts that are no longer in today's list, and the service answers "no record found" for 255 of them when asked one by one. Today's list keeps the successes and has lost the failures, so nothing about failure can be learned from it.

**New method** (`augur/grantcopies.py`): take every forecast standing in an archived copy and find out what became of it. Opened: a real announcement under the same record, or under another record with the same number or a near-equal title (0.85) from a month before the copy to a year after the planned date, looked up in today's list and in every archived copy we hold. On time: no later than 14 days after the date the copy shows. Never: no announcement found.

**What the three practice copies say** (328 forecasts whose date was still ahead): on time 24%, 24%, 22%; never opened 15%, 20%, 40%; of the never-opened, 77 of 80 records are deleted; counted from today's list alone, "never" would look like 1%.

**Exam:** eight later copies: January 20, May 13, September 20 and November 11, 2024; January 27, April 6, July 1 and October 1, 2025. A forecast counts once its answer is known by December 23, 2026 (two weeks after its date; for "never" in the 2024 copies, a year after it). The 2025 copies are reported apart, because the new administration stopped many grants.

**Claims**
- A. Date still ahead: between 15% and 35% open on time in the 2024 copies together, and fewer than 40% in each of the eight copies.
- B. Date still ahead: at least 15% never open in the 2024 copies together, and at least 10% in each of the four.
- C. Of all forecasts in the 2024 copies that never opened, at least 60% have had their record deleted.
- D. Counted from today's list alone, "never" (date ahead, 2024 copies) comes out at less than half of the true share.
- E. The small model learned on the three practice copies (state of the date, distance, versions, days since the last change, age, agency) has a smaller squared miss than the plain past share and than the agency's own date, for opening within 180 and within 365 days, in the 2024 copies and in the 2025 copies.

**Known before:** a former NIH officer counted NIH forecasts past their date in March 2026 (205 of 336), without earlier years, other agencies or deletions.

**Could still fool us:** a grant that opened and was deleted between two copies we hold would count as never opened (announcements are rarely deleted: 609 of about 63,000 are known only from the old copies); titles rewritten completely between forecast and announcement.

**Change before any count (04:52):** the archive lists the copy of November 11, 2024 but answers "not found"; the next day, November 12, is used instead.

---

# Result (opened once, December 25, 2026, 04:58)

| Claim | Exam | Verdict |
|---|---|---|
| A. 15 to 35% on time in the 2024 copies, under 40% in each | 40% together; 49, 64, 35, 35% | **failed** |
| B. at least 15% never open together, 10% in each | 33% together; 14, 29, 37, 41% | held |
| C. at least 60% of the never-opened deleted | 1,117 of 1,586, 70% | held |
| D. today's list alone shows less than half of "never" | 13% against 33% | held |
| E. model closer than both, 180 and 365 days, 2024 and 2025 | 2024 yes, both; 2025 at 365 days no (0.300 against 0.267) | **failed** |

**Correction after the exam (a fault in the matching, found by our own check):** forecasts called "Notice of Intent to Publish a Funding Opportunity Announcement for X" were deleted and X was announced under a new record; the near-equal-title rule missed those. With the wider rule (the meaningful words of both titles overlap by 0.7) the 2024 copies read 42% on time and 28% never; B, C (69%) and D (11% against 28%) still hold, A still fails. So a deleted record is not always a failed grant.

**Each forecast once, date still ahead, wider matching** (`once`): 848 forecasts in the copies of 2019 to 2024: 39% on time, 20% never. 547 in the four copies of 2025: 4% on time, 42% not opened by December 23, 2026.
