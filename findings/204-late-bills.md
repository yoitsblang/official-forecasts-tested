# If you bill a town, the first month of its budget year is usually the slow one

**In plain words.** We looked at 3.8 million bills paid by eight cities and counties and measured how long each one waited, from the date on the bill to the date it was paid. In six of the eight, bills dated in the first month of the budget year waited longer than bills from the month just before. That happened in 45 of 47 cases. The first month is July in most places, and January in some.

![Share of bills not paid within 30 days, first and last month of the budget year](img/late-bills.png)

| Place | Bills | Budget years | Usual wait | Not paid in 30 days, first month | Last month | Same vendors, difference |
|---|---|---|---|---|---|---|
| [Framingham, MA](https://data.framinghamma.gov/d/cqve-ehkr) | 266,543 | 2014 to 2019 | 23 days | 57% | 17% | +25 points |
| [Fulton County, GA](https://sharefulton.fultoncountyga.gov/d/kp4p-scak) | 139,006 | 2022 to 2025 | 31 days | 63% | 47% | +11 |
| [Moreno Valley, CA](https://moreno-valley.data.socrata.com/d/qpw5-2938) | 137,386 | 2013 to 2026 | 21 days | 51% | 37% | +8 |
| [West Hollywood, CA](https://data.weho.org/d/5d72-njxw) | 97,430 | 2019 to 2026 | 25 days | 49% | 39% | +7 |
| [Baton Rouge, LA](https://data.brla.gov/d/7qhq-wwsg) | 517,058 | 2018 to 2025 | 15 days | 31% | 25% | +13 |
| [Montgomery County, MD](https://data.montgomerycountymd.gov/d/vpf9-6irq) | 2,416,264 | 2014 to 2026 | 11 days | 18% | 13% | +8 |
| [Carson City, NV](https://carsoncity.data.socrata.com/d/ewzk-zvc2) | 74,133 | 2013 to 2018 | 9 days | 1% | 1% | -1 |
| [Los Angeles, CA](https://controllerdata.lacity.org/d/5ru3-n8sy) | 142,934 | 2013 | 29 days | 40% | 58% | -19 |

"Usual wait" is the middle one: half the bills waited less, half more. The last column looks only at vendors who sent bills in both months of the same year, so it isn't about different kinds of companies.

**How we tested it.** We saw the pattern in four places first. Then we wrote the rule down, before opening any new place. Of the new ones, three had enough data. In all three the first month was slower than the last, though in Carson City hardly at all. Los Angeles had less data than our rule asked for, and it goes the other way. We show it anyway.

**It isn't one single cause.**
- In Baton Rouge, Fulton County and West Hollywood the first month is slow, and the last is about normal or a bit slow too.
- In Montgomery County the first month is normal, and the last month is quick.
- In Framingham and Moreno Valley it's both.
- In Fulton County hardly any bills are paid in the first week of January.

We tried to make it go away by leaving out bills dated on the first or last day of a month, very long waits, utility bills, and the biggest vendor or department. It stayed in all six places. It's weakest in West Hollywood.

**What it's good for**
- **For a small company that bills a town or county:** ask when the budget year starts. If you can, send the bill before it. If it falls in the first month, plan for a longer wait, and ask if the order for the new year is already open.
- **For a town:** you can check this with your own payment file.

**What's already known.** For Paraguay, [researchers found the same](https://pdfs.semanticscholar.org/7101/0c72fa975e9a06ce363c8ff333b8f5e98356.pdf) in the government's payments: 66 days for bills from the first three months, 34 for the end of the year. City auditors here have written about late bills, for example in [Atlanta](https://www.atlaudit.org/uploads/3/9/5/8/39584481/timeliness_of_payments_-_april_2025.pdf). We found no count by month of the budget year for American cities and counties. There may be one. [An advice page for vendors](https://www.lunchpayments.com/resources/fiscal-year-end-vendor-payment-cliff) says the slow time starts in the last weeks of the old year. In these six places, the month after was slower.

**What this doesn't say**
- The date on a bill is the vendor's own. We can't see when it reached the town. In Los Angeles we can see part of it: of the bills that took more than 60 days, three quarters had waited longer before the city's receipt date than after it. So a long wait isn't always the town's fault.
- Eight places aren't the country. They are the ones that publish both dates.
- We can't say which single bill will be late. We tried, and a vendor's own past was hardly better than the town's usual wait.
- In Los Angeles no payments show between June 20 and July 2, 2013, so June bills got stuck that year. With one year, we can't tell if that's usual.
- Carson City's date seems to be the day the bill was entered, so it can't show much.

Read December 31, 2026. Voided checks, bank cards and wires (where the file marks them) are left out. A second program, written from the rules alone, got the same numbers in all eight places, apart from a handful of vendors in Moreno Valley, and found the 45 of 47. Code: [latebills.py](../code/augur/latebills.py), plan: [paywait.md](../plans/paywait.md), numbers: [paywait_count.json](../results/paywait_count.json).
