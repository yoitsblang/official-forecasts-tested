# Connecticut firms with a cash advance lien: one in six has a closing on file a year later. Many were in trouble before

**Found December 28, 2026.** A merchant cash advance gives a business quick money and takes a share of its daily sales until it's paid back. It's a hot topic in Connecticut. NPR reported in March 2026 how [these companies use the state's law](https://www.npr.org/2026/03/25/nx-s1-5745122/small-business-cash-advance-loans-connecticut) to freeze bank accounts all over the country. We looked for numbers on what happens to Connecticut's own businesses and found none, so we counted.

When a lender takes a claim on a business, it can file a lien, and Connecticut [puts these liens online](https://data.ct.gov/d/xfev-8smz). So is the [register of businesses](https://data.ct.gov/d/n7gp-d28j), with [every closing](https://data.ct.gov/d/ah3s-bes7). We put them together.

![Closings after the lien, and firms already behind before it](img/quick-cash-closings.png)

## What we found

- **About 18% of the 609 firms with a lien from a cash advance company had a closing on file within a year. For similar firms with a bank lien it's about 2%.** After two years it's 37% against 5%.
- That's a big gap, and it stays when we leave out the three largest companies, or compare only firms of the same trade, age and legal form.
- **But many were in trouble already.** On the day of the lien 24% hadn't filed their yearly report with the state for 15 months or more. For the bank group it's 5%.
- Counting only firms that were up to date, it's 8.2% against 0.9%.
- Owners closed 6% of the firms themselves, against 0.8%. The rest were closed by the state, and 84% of those were already behind on reports when the lien was filed.
- **More than one such lender made no difference we could see.** We had expected it would: 6 of 39 firms closed, against 101 of 570 with one.

## Why this doesn't show that the money did it

- **A firm in trouble goes where it can still get money.** A bank says no, a cash advance company says yes. That alone would give a gap.
- **The lien isn't always filed when the money goes out.** In an Arizona bankruptcy case one company on our list began taking daily payments in November 2022 and filed its lien in May 2023, twelve days before the bankruptcy. If that's common, some of these liens mark the end of a story and not its start.
- Of the firms with such a lien in 2024 and 2025, 11% had a closing on file in the year *before* it, and 12% in the year after. (The count above leaves out firms that were already closed.) Only closings by the owners clearly come after: 4 before, 20 after.
- When we also match firms by whether they were behind on reports, the gap shrinks from 9 times to under 3 times.

## Other limits

- We only see lenders that file under their own name. In about 8% of all liens since October 2024 a stand-in is named instead, so nobody can tell who lent.
- "Cash advance company" means it's on Virginia's or Connecticut's list of registered providers. Some of them make other loans too.
- "Closed by the state" is a paperwork closing. The shop may still be open, and some firms are reinstated later.
- We match firms by name. Of 20 matches checked by hand, 13 had the same address in both files, 7 didn't, and at least one of those looks wrong.

## What would help

Connecticut has had [a list of these companies](https://portal.ct.gov/dob/consumer-credit-licenses/consumer-credit-licenses/commercial-financing-providers-and-brokers-registered-in-ct) since October 2024, but nothing we found says how their customers do. The state already holds both files. If the date of the money were on the lien, anyone could check it.

## How we checked

The rules were written down before we looked at any closing: firms with a first lien from January 2023 to December 2025, matched by half-year, age and kind of firm. We said the cash advance group would close at least twice as often (it did) and that several lenders would make it worse (it didn't).

**Second count.** A separate AI helper got only the rules and counted again: 17.6% against 1.9%, where our first count had 16.1% against 1.8%. The numbers on this page are from the second count. Everything under "Why this doesn't show that the money did it" comes from its attempts to break the result.

We don't name firms or lenders. The [totals](../results/ctlenders_audit.json) and the [rules](../plans/quick-cash-closings.md) are here. If you know of an earlier count like this, please open an issue.
