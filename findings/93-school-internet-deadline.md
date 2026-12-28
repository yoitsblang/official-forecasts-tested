# $56 million approved for school and library internet is still untouched. The deadline is January 28

**Written December 28, 2026. This one has a date on it.** The federal [E-Rate program](https://www.usac.org/e-rate/) pays part of what schools and libraries spend on internet and networks. After a request is approved, somebody still has to send in the bill. If no bill comes in time, the money isn't paid. We went through the [public list of requests](https://opendata.usac.org/E-Rate/E-Rate-Request-for-Discount-on-Services-FRN-Status/qdmp-ygft) as it stood today.

![Approved money with nothing paid out yet, by state](img/erate-january.png)

## What we found

- **2,404 approved requests with a January 28, 2027 deadline haven't been paid a cent.** Together they're worth $56.1 million, for 1,794 schools, districts, libraries and groups.
- Counting the requests that were partly paid, $180.1 million is still open in 6,193 requests. Part of that will never be billed, because the job came in cheaper. Ten requests hold 39% of it, and New York City's largest one alone is $30.5 million.
- Most are small: 4,575 of the 6,193 are $10,000 or less.
- **In each of the last three years, about 60 to 66% of the untouched money at this point was still paid later.** If that happens again, roughly $20 million of the $56 million never will be.
- Over the long run, 13.6% of what was approved for 2017 to 2023 was never collected: $2.3 billion of $16.9 billion.

Connecticut does better than most, with 9.5% never collected. It has $857,377 open in 61 requests for January 28. Another $1,193,274 in 75 requests is due February 25, and those already show an extension.

## If you work at a school or library

1. Look up your requests in USAC's [invoice deadline tool](https://opendata.usac.org/E-Rate/E-Rate-FRN-Invoice-Deadline-Tool/sfyf-vvtz). It shows the deadline and what's left.
2. If the work was done, send the bill, or ask your supplier whether they did.
3. If you can't make it, **ask for more time**. USAC calls it a [one-time automatic extension](https://www.usac.org/e-rate/applicant-process/invoicing/invoice-deadline-extensions/) of 120 days. You have to ask before the deadline or within 15 days after it, so by February 12. After that you need a waiver from the FCC.
4. If the list says "invoicing ready: No", a form is missing or only partly approved. That's 168 requests, $3.1 million.

In the January group, 6,086 of the 6,193 requests show no extension request yet.

## What this doesn't show

- **Not billed isn't the same as wasted.** A project may have been cancelled, or paid for another way.
- For nearly all of these the work had to be finished by September 30, 2026. The list doesn't say whether it was. If it wasn't, there may be nothing to bill.
- A bill that was sent but not approved yet doesn't show up in this list. For 164 of the 2,404 ($1.9 million) another USAC file has an invoice, and for seven ($0.5 million) a payment.
- That money goes unused isn't new. The [GAO](https://www.gao.gov/products/gao-09-253) wrote about it in 2009, and USAC and consultants remind schools every year. What we add is how much is left right now, and where.

## How we checked

The questions and guesses were written before we looked at the amounts. Most guesses were wrong: we expected at least $300 million in one-time purchases for 2025 to be open for this deadline, and it's $68 million. The share never collected was inside our guess of 12 to 20%.

**Second count.** A separate AI helper got the rules and the raw files, without our numbers. It got the same 6,193, $180.1 million, 2,404, $56.1 million, 1,794 and 13.6%, and the same numbers for all states. It measured the past years in its own way and got somewhat different shares, from 45 to 75% of the untouched money. So take the $20 million as rough.

**A forecast to hold us to.** By July 1, 2027, 30 to 52% of the $56.1 million will still be unpaid. Our single best guess is 40%. We'll check it against the same list of requests.

[All states](../results/erate_january_states.csv), the [totals](../results/erate_january.json), the [rules](../plans/erate.md) and the [code](../code/augur/erate.py) are here. If you see a mistake, please open an issue.
