# The state has closed 26,700 companies on paper since October. Some still hold a license

![Companies closed by the state of Connecticut in 2026, by month](img/closed-companies.png)

**In plain words.** A company in Connecticut has to send the state a short report every year. If the reports stop, the state sends a notice and later closes the company on paper. It does this in waves, and one is running now: 26,717 companies were closed between October 1 and December 30, 2026. The state's [own page](https://portal.ct.gov/sots/business-services/certificate-of-dissolution-or-revocation) says that such a business may only wrap up its affairs, and that its name is free for others. Some of these firms are clearly still at work: 636 active state licenses belong to a company that the state's register shows as closed for this reason.

## If you own a company

1. **Look it up today.** Search your company on [business.ct.gov](https://business.ct.gov). The status should say Active.
2. **If it says Forfeited and you're still in business,** the state says to reinstate it as soon as possible.
3. **For an LLC it's cheaper by December 31.** The state's form lists $120 in all, with the yearly report included. From January 1, 2027 the fee is $200, according to a [notice on the state's page](https://business.ct.gov/knowledge-base/articles/reinstatement). The yearly report of an LLC alone costs $80, so letting it lapse is the dearer way.

4. **If you got a "Notice of Intent to Dissolve/Revoke", count about three months.** Since June 2025 the closing came 91 to 98 days after the notice in nearly every case. From July to September 2026 the state sent 31,771 notices. By December 30 it had closed 26,702 of these companies (84%). About 15% had sent in a yearly report after the notice.
5. **Coming back is common.** Of the 13,142 companies the state closed from September to December 2025, 2,868 (22%) had been reinstated by December 30, 2026. Half of those were back within about two months. So more than one in five of these companies wasn't finished at all. Of the 26,717 closed since October 2026, 941 were back by December 30.

## What we counted

| Kind of license | Active, company found in the register | Company closed by the state |
|---|---|---|
| Liquor permits | 6,157 | 161 |
| Lottery sales agents | 674 | 14 |
| Major contractors | 1,684 | 28 |
| Home improvement contractors | 17,830 | 217 |
| Bakeries | 943 | 11 |
| Charities | 2,478 | 26 |
| New home builders | 2,601 | 26 |
| All other business licenses | 18,563 | 153 |
| **Total** | **50,930** | **636** |

- **It isn't only the new wave.** 279 of the 636 licenses began their present period after the company had been closed, 217 of them a year or more after. So a license can be renewed while the company behind it is closed on the other list.
- **It's a small share.** Between one and two in a hundred of the active business licenses that we could match, depending on how strictly place names are compared. For liquor permits it's about three to four in a hundred.

## What this does not show

- **Nothing here says that a firm works illegally.** A reinstatement may be on its way, the business may have moved to a new company, or it may have stopped while its license runs out. We name no firm.
- **It's a cautious count.** A license counts only if the company name matches the register exactly, there is only one such company, and the street or the town agrees. Firms with a likely successor of nearly the same name are left out. About a quarter of the business licenses found no exact match and aren't judged.
- We don't know whether license offices learn that a company has been closed. The license office of the Department of Consumer Protection says this is a question for the Secretary of the State. We've asked there.

**How it was done.** We joined the state's [license table](https://data.ct.gov/d/ngch-56tr), its [company register](https://data.ct.gov/d/n7gp-d28j) and the [filing history](https://data.ct.gov/d/ah3s-bes7), all read between December 28 and 30, 2026. A second reader who saw only the rules counted again and got 614 licenses, 278 of them with a period that began after the closing, and the same monthly numbers for the wave. Of 15 cases that this reader looked at by hand none was a wrong match. Of our four guesses, two held: liquor permits have a higher share than building contractors, and one kind of listing is far above the rest (pesticide products, mostly sold by firms from other states; it is left out above). Two failed: with every kind of closing included the share was 4.9%, more than the 2 to 4% we expected, and fewer than half of the license periods began after the closing.

**Added 12:28 PM, December 30, 2026:** the count of companies that came back. A second reader who saw only the rules got the same four numbers. **Our forecast, made the same day:** of the 26,717 companies closed since October, 19% will have a certificate of reinstatement by December 30, 2027 (we expect 14% to 24%). We'll look on December 31, 2027.

This is general information, not legal advice. The plan and the program are in this repository: [plan](../plans/closedholder.md), [code](../code/augur/closedholder.py).
