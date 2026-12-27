# Your insurer is stalling. Complain to the state now, or wait for the no?

**In plain words.** In Connecticut anybody can complain about an insurer to the state's Insurance Department, for free. The state publishes how each complaint ended and how much money the customer got. We went through 21,085 complaints from January 2022 to June 2026, after leaving out those marked as coming from doctors' offices.

- **A complaint about a claim that is stuck brings money back far more often than one about a claim that was denied.** Home insurance, January 2025 to June 2026: money came back in 25% of the complaints about late claims and in 4% of those about denials. Car insurance: 18 and 7%.
- **It is real money.** When money came back on a late claim, the middle amount was $8,867 for homes and $2,780 for cars.
- **It is quick.** Half of the complaints were closed within about five weeks.
- **It hardly matters which insurer it is.** Knowing the kind of insurance and the reason sorts the complaints well. Adding the insurer's own past made the forecast less than one percent better.
- **Health insurance is different.** After a denial 39% got money back (middle amount $606). Only 1% did when the insurer said "not medically necessary", but there it is the treatment that counts, and that has its own review by outside doctors: ask for it. Some complaints by doctors' offices are probably still among the health numbers, because the file does not always say who complained; home and car are free of them.

![Share of complaints that brought money back](img/insurance-complaints.png)

**What to do with it.** If a car or home claim is not moving, write down the dates, ask the insurer once in writing for a decision by a date, and then complain to the state while the claim is still open. In Connecticut that is [the department's complaint page](https://portal.ct.gov/cid/file-a-complaint); every state has one. If you already have a no, the complaint is still free, but do not count on it: read the reason, and think of the policy's appraisal clause or a lawyer if the sum is large.

**How sure is it?** The gap between late and denied claims was there in each of the nine half-years, for cars and for homes, within the same insurer, without the ten biggest insurers, and when only sums of $500 and more count. Ten claims were written down before any complaint from 2025 or 2026 was opened. **Eight of ten came true.** Wrong were: cancelled health insurance was put right less often than before (39%, we had said at least 45%), and our highest chances were too high (we said 32%, it was 23%). Complaints about late health claims also brought money much less often in early 2026, when many came in about one insurer.

**Second count.** A second program made its own groups from the raw file and got 18% against 6 to 7% for cars and 23 to 25% against 3 to 4% for homes, in all nine half-years. Its middle amount for late home claims is higher ($12,700), because it rests on only about 80 payments and the groups differ a little. It also found that the insurer's own past adds next to nothing.

**What this does not show.** It does not prove that the complaint brought the money. A stuck claim may be a good claim that would have been paid later anyway, and a denied one may have been denied for good reason. The file has no people who did not complain. So this tells you what to expect from a complaint, not how much more you get by making one. Two things speak against "the check was in the mail anyway": in 57% of the late car and home claims that brought money the department marked the complaint as justified (16% where no money came), and only 8% of them were closed within two weeks.

**Known before.** The department publishes yearly totals. We did not find the odds by reason, or a test of whether the insurer matters.

Data: [Insurance Company Complaints, Resolutions, Status, and Recoveries](https://data.ct.gov/d/t64r-mt64). Code: `code/augur/ctinsure.py`, `code/augur/ctinsure_break.py`. Plan: `plans/insurance-complaints.md`.
