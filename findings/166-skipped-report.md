# Did you skip a yearly report? Half of these Connecticut LLCs were closed within the year

![What happened in 2026 to LLCs with and without a missed yearly report](img/missed-report.png)

**In plain words.** Every LLC in Connecticut owes the state a short report each year, filed [between January 1 and March 31](https://portal.ct.gov/sots/press-releases/previous-years/2021-press-releases/secretary-of-the-state-merrill-reminds-businesses-they-can-file-annual-reports-directly-at). It costs [$80](https://business.ct.gov/knowledge-base/articles/domestic-limited-liability-companies-forms-and-fees). We looked at who had missed one as of January 1, 2026, and then at what the state did over the year. Of 43,655 LLCs that had just missed a report, 64% got a "Notice of Intent to Dissolve/Revoke" that summer, and 52% are now closed by the state. Of 273,334 LLCs that were up to date, 0.5% got a notice and 0.3% were closed.

## Check yourself in a minute

Search your company on [business.ct.gov](https://business.ct.gov) and look at its filing history. The state's next letter is likely if, today, one of these is true:

1. **Your last yearly report was filed in 2025.** You skipped 2026.
2. **You founded the company in 2025 and never filed a yearly report.** The first one was due by March 31, 2026, because the first report is due the year after the company is formed.

**What to do.** File the missing report on business.ct.gov. If the business is over, close the company there yourself. The Secretary of the State's office says that costs nothing for a Connecticut company. In both cases do it before summer: the last two rounds of notices went out between June and September, and the state [gives 90 days](https://portal.ct.gov/sots/business-services/notice-of-intent-to-dissolve-or-revoke) from the date of the notice. Then it closes the company on paper. Coming back costs more than the report did ([finding 165](165-closed-on-paper.md)).

If you founded your company in 2026, you owe nothing yet. Your first report is due between January 1 and March 31, 2027.

## What we counted

LLCs that were open on January 1, 2026:

| | LLCs | Got a notice, July to September 2026 | Closed by the state by December 29, 2026 |
|---|---|---|---|
| Last yearly report filed in 2024 | 27,086 | 57% | 43% |
| Founded in 2024, never a report | 16,569 | 76% | 67% |
| Up to date (report filed in 2025, or founded in 2025) | 273,334 | 0.5% | 0.3% |

About a third of the first group filed before July. Of those who still hadn't filed by July 1, 91% got a notice.

Another 12,477 LLCs fit none of the rows, mostly because their last report is older or a notice had already gone out. Stock companies follow the same pattern more weakly: 22% of those that had missed a report got a notice.

## Where we were wrong

We wrote the rule down from the 2025 round and then tested it once on 2026. We expected it to catch at least 70% of all notices. It caught 51%. The reason is that the state widened its round: in 2025 it hardly wrote to companies that had never filed anything (3.5% got a notice), in 2026 it wrote to nearly nine in ten of them. We saw that second group only after the test, so it still has to prove itself.

A second reader who saw only the rules repeated the July count. The first group came out identical. In the second group the reader counted 81% instead of 89%, because applications that the state had rejected were left in. The January figures in the table were counted once.

**Our forecast, made on December 30, 2026:** about 38,900 companies of all kinds are in one of the two groups today. We expect about 23,000 of them to get a notice between June and September 2027 (range 11,000 to 27,000). The low end is what happens if the state skips the never-filed companies again. We'll look in October 2027.

## What this does not show

- A notice isn't a fine, and most of these companies may simply have stopped. We can't see which ones are still in business.
- The state decides each year whom it writes to. No letter doesn't mean no report is owed.
- We name no company.

**How it was done.** We rebuilt each company's position on a past day from the state's [filing history](https://data.ct.gov/d/ah3s-bes7) and its [company register](https://data.ct.gov/d/n7gp-d28j), using only what had been filed by then. This is general information, not legal advice. The [plan](../plans/nextnotice.md) and the [program](../code/augur/nextnotice.py) are in this repository.
