# New and big at once: which Medicare billers end up barred

*December 29, 2026*

Every year a few companies come out of nowhere and take a noticeable part of the whole country's Medicare money for one service. How often does the government act against them later?

We looked at Medicare's public payment files for 2013 to 2024 and then at two public lists: companies barred from federal health programs, and companies that lost the right to bill Medicare.

![Newcomers with a large share of the country are barred far more often](img/market-jump.png)

## What we found

**Companies that were both new and big ended up on the lists far more often than companies that were only one of the two.**

| Share of the country's money for one service | New, 2019 to 2022 | There before | New, 2023 and 2024 | There before |
|---|---|---|---|---|
| under 0.1% | 1.0% | 0.2% | 1.0% | 0.1% |
| 0.1 to 0.3% | 1.2% | 0.8% | 1.7% | 0.3% |
| 0.3 to 1% | 2.4% | 1.2% | 6.3% | 0.5% |
| 1 to 3% | 4.3% | 1.3% | 9.4% | 0.5% |
| 3% or more | **8.0%** | 1.3% | **23.9%** | 0 of 358 |

The numbers show how many of the companies are on one of the two lists today. "New" means that two years earlier the company had at most a tenth of that money, or none. "There before" means at least half.

In plain words: of the companies that had been there and held at least 3% of the country, about 1 in 80 ended up on a list. Of the newcomers with the same share it was 1 in 12, and for 2023 and 2024 already almost 1 in 4.

**It took years.** For the take-overs of 2019 to 2022 the middle time between the end of the first big year and the government's step was almost three years.

A second count, made from scratch with Medicare's own national totals, gives almost the same table: 8.7% and 26.4% for the big newcomers, 1.7% and none for the big ones that were there before.

## What it doesn't show

**A jump proves nothing about a company.** About three out of four big newcomers of 2023 and 2024, and eleven out of twelve before, are on no list. There can be plain reasons: a national laboratory moves its business to another billing number, a pharmacy gets a costly new drug, one company buys another. So we name nobody.

**Most of the gap is the service, not the company.** Some kinds of equipment and laboratory tests attract trouble. When we compared only companies with the same service in the same year, big newcomers were still barred about twice as often as small ones (1.9 times the odds, 79 cases where chance would give 62), but not five times.

**It is clear only for medical equipment.** There it was 2.7 times the odds. For laboratories the difference could be chance. For all other services there was no case among 139 big newcomers.

**3% isn't a magic line.** The risk climbs step by step. And we can't separate a big share from simply being a young firm with a lot of dollars: when both were held equal, what was left could be chance.

**2023 and 2024 lean on one product.** All 13 companies that were new and big in one kind of catheter are on a list.

**The lists are not complete.** They leave out settlements and payment stops. The list of lost billing rights only shows bans that still run, so older cases are missing. New companies are also checked more often.

## How we did it

We wrote the rules and four guesses down before opening the files and tried them on 2015 to 2018. Then we repaired them once (companies only, no single doctors), added three guesses, and opened 2019 to 2022 once.

- 22 of 190 companies that suddenly took at least 3% of a service, with at least $1 million, were on a list. Among companies of similar size that had grown slowly it was 4 of 159.
- Five guesses held. Two failed. We had expected at least 15% for all take-overs, doctors included, and it was 8.8%. And a reader who searched the press for 60 mixed names found cases for 5 of 30 take-overs and 7 of 30 slow growers, so old headlines don't help.
- A separate AI agent counted again from the rules alone: 22 of 190 against 6 of 223. It also saw that newcomers in general do worse. That made us draw the picture above, which the same agent then counted a second time. **The picture was not planned**, so it needs a test on years to come.

We sealed that test today. Of 112 big newcomers from 2023 and 2024 that are on neither list, we expect about 6 (2 to 14) to be there by the end of 2028.

The government's own inspectors looked at [new equipment suppliers in 2011](https://oig.hhs.gov/reports/all/2011/program-integrity-problems-with-newly-enrolled-medicare-equipment-suppliers) and advised early visits to those that get the most money. What we add is a number anyone can work out from public files: the newcomer's share of the whole country.

Sources: Medicare's files by [provider and service](https://data.cms.gov/provider-summary-by-type-of-service/medicare-physician-other-practitioners/medicare-physician-other-practitioners-by-provider-and-service) and by [supplier and service](https://data.cms.gov/provider-summary-by-type-of-service/medicare-durable-medical-equipment-devices-supplies/medicare-durable-medical-equipment-devices-supplies-by-supplier-and-service), the [federal exclusion list](https://oig.hhs.gov/exclusions/exclusions_list.asp) and Medicare's list of revoked providers and suppliers. The plan is in [`plans/market-jump.md`](../plans/market-jump.md).
