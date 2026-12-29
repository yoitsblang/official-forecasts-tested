# The head of EPA wrote that Massachusetts had spent "zero" of its lead pipe money. EPA's own payment records show $52.9 million

*December 28, 2026. Public records only. Counted twice, the second time by a counter who saw the rules but not our numbers. Both counts agree to the cent.*

![Payments by month on the three lead pipe grants, with the date of the post](img/lead-pipe-money.png)

On November 25, 2025 the administrator of the Environmental Protection Agency [wrote on X](https://x.com/epaleezeldin/status/1993404838596792723) about the "$155+ MILLION" in lead pipe money that Massachusetts had received from EPA since the start of fiscal year 2023. How much had the state spent? "ZERO! NOTHING! ZILCH!" The post has been seen more than 438,000 times.

The state called that ["patently untrue"](https://www.wbur.org/news/2025/12/16/epa-massachusetts-lead-pipe-replacement) and pointed to about $102 million it had awarded to projects. In the reports we found, neither side showed what had really been paid out. That is on record in two places.

## What the records say

Three federal lead pipe grants add up to the $155 million: $155,340,000.

| Grant | Signed | Amount | Paid by EPA by September 30, 2025 |
|---|---|---:|---:|
| 99191L22 | August 17, 2022 | $71,545,000 | $40,944,812 |
| 99191L23 | April 19, 2024 | $33,700,000 | $8,229,311 |
| 99191L24 | March 26, 2025 | $50,095,000 | $3,744,518 |
| **Together** | | **$155,340,000** | **$52,918,641** |

These are EPA's payments to the state, as the agency reports them to USAspending.gov. The date is eight weeks before the post. By November 30 it was $56.6 million, and by September 30, 2026 it was $78.2 million.

**The state's audits show the spending too.** The Massachusetts Clean Water Trust holds this money and has its books checked by independent auditors every year. They list each grant by number:

| Year to June 30 | 99191L22 | 99191L23 | 99191L24 | Audit public since |
|---|---:|---:|---:|---|
| 2023 | $144,796 | | | October 30, 2023 |
| 2024 | $13,179,025 | $588,364 | | [November 26, 2024](https://app.fac.gov/dissemination/summary/2024-06-GSAFAC-0000066684) |
| 2025 | $25,294,148 | $8,006,553 | $2,065,898 | [March 13, 2026](https://app.fac.gov/dissemination/summary/2025-06-GSAFAC-0000407585) |

That is $49.3 million by June 30, 2025, nearly all of it passed on to others. On the day of the post, the public could see the first two audits, with $13.9 million. The third came later.

The two tables show largely the same money, once as cash from EPA and once in the state's books. They must not be added together.

## Is there a reading that makes "zero" true?

We looked for one. The best we found goes like this. Count only the grants signed after fiscal year 2023 began, on October 1, 2022. Count only federal cash. And stop at June 30, 2025. On those two newer grants, no federal cash had been drawn until July 2025, so the answer is zero. That may be where the claim came from; we don't know.

But those two grants add up to $83.8 million, not $155 million. The sum in the post only works with the 2022 grant, and by June 30, 2025 that one alone had $37.3 million paid. By the end of September the two newer grants weren't at zero either: $12.0 million.

EPA's [press release](https://www.epa.gov/newsreleases/epa-announces-3-billion-new-funding-states-reduce-lead-drinking-water) about that year's lead money said that states which had neither committed nor spent any of it since at least fiscal year 2023 must first send in a plan. It names no state.

We found no correction by EPA. If there is one, we will link it here.

## What is fair to say on the other side

- Two thirds of the $155 million had not been paid out by then.
- The $102 million was awarded to projects, not paid out. At least one news report called it "spent".
- "Paid" doesn't mean that a pipe was replaced. Much of this money went into planning and into finding out where the lead pipes are.

## Which states really were at zero?

By September 30, 2025, EPA had paid the states $954 million of $7.58 billion in lead pipe grants signed by then, or 12.6%. Massachusetts, at 34%, had the ninth highest share of the 51 places with such a grant (49 states, Washington, D.C. and Puerto Rico; Oregon has none).

Three states had no federal payment on record by that day: **Iowa** (three grants, $108.1 million), **North Carolina** (three grants, $250.6 million) and **Nevada** (one grant, $4.3 million). Iowa and North Carolina have been paid some since then. "No payment on record" doesn't mean that nothing was done there: a state can commit the money, or pay from its own fund first and collect later.

The money is slow almost everywhere. Of the lead pipe grants signed in 2022 to 2024, 32% had been paid by September 30, 2026. Of the general drinking water grants from the same law and the same years, 74% had. The lead money was behind in 45 of 51 places. The two kinds have different rules, and we didn't test why.

Every state: [`leadmoney_states.csv`](../results/leadmoney_states.csv).

## How it was counted

All grants of federal program 66.468 (the state drinking water funds) signed since January 2022 that carry infrastructure law money: 706 grants. A lead pipe grant is one whose description names lead service lines: 211. "Promised" is today's amount of the grant.

The second counter read the descriptions as well and found that the word search takes nine grants of other kinds for lead grants and misses one. With that fixed, the 32% becomes 31%. The three states at zero stay the same, and nothing changes for Massachusetts.

The rules for the state comparison were written before any payment was pulled. The check of the post was added the same evening, after we had seen that Massachusetts wasn't at zero, so that part is a check of a statement and not a blind test. Of our four guesses two held. One was wrong: we expected Connecticut to be behind the national share, but it is ahead, at 53%. One was badly worded: we expected at least eight states with nothing paid on a lead grant two years old or older. Grant by grant that is true for 19 places (this number was counted once), but only Nevada has nothing paid on all of its grants.

Rules: [`plans/lead-pipe-money.md`](../plans/lead-pipe-money.md). Numbers: [`leadmoney_summary.json`](../results/leadmoney_summary.json). Code: [`leadmoney.py`](../code/augur/leadmoney.py).

This page is about one sentence and the records behind it. It says nothing about why the sentence was written.
