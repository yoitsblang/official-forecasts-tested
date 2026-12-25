# A medicine runs short and its maker names a date. Is it back by then?

**In plain words.** When a drug runs short in the US, the [FDA's shortage list](https://www.accessdata.fda.gov/scripts/drugshortages/) often carries the maker's own date, such as "Estimated recovery: February 2027". Hospitals and patients wait for it. We took 150 copies of the whole list, kept by the [Internet Archive](https://web.archive.org) between October 2019 and December 2026, and followed the first date given for every package.

For 1,535 packages with a first date seen since October 2022:

- **By the promised day, about 1 in 5 had been listed as available again** (21%).
- **45 days later it was about half** (47%), after 90 days 63%.
- **After half a year it was 77%, after a year 87%.** So the date is usually too early, but most medicines do come back.
- **When the date has passed, a new one is often already there.** Of those still missing or limited at that point, 51% named a later date.
- **"Next release" is weaker than "estimated recovery".** By the promised day 12% against 31%, after 45 days 41% against 53%. A release is one shipment, not the end of the shortage.
- **We could not tell the good dates from the bad ones.** Neither the maker's record nor the length of the wait nor the number of other makers helped enough to be of use.

![Share of packages listed as available again by days after the promised date: 21% on the day, 47% after 45 days, 77% after 180 days, 87% after a year for dates given 2022 to 2026; lower for 2019 to 2021](img/drug-shortage-dates.png)

**What this does not say.** The list shows what the maker reported, not what a pharmacy had on its shelf. A shipment can arrive on time, sell out, and be missing again when the next copy is taken. Many of those not "available" were "limited": 35 to 55 days after the date 50% were available and another 16% limited. It does not say that anyone misled anyone; factories, ingredients and demand all move dates. And it is no reason to change a treatment. That is a question for a doctor or pharmacist.

## Dates people waited for

| Package | First date seen | What the list said later |
|---|---|---|
| Cisplatin, a cancer drug, 50 mL, Fresenius Kabi | March 2023 | moved to April, then October 2023; first copy showing it available: February 28, 2024 |
| Cisplatin, 100 mL, Hikma | March 2023 | first copy showing it available: June 8, 2024 |
| Carboplatin, a cancer drug, 60 mL, Fresenius Kabi | May 2023 | limited in November 2023, available February 28, 2024 |
| Mixed amphetamine salts (generic Adderall), 7.5 mg, Teva | July 2023 | available December 7, 2023 |
| Mixed amphetamine salts, 15 mg, SpecGx | April 2023 | **available in the next copy after it**, May 14, 2023 |
| Saline bags, Baxter | April 2024 | **early**: available April 9, 2024 |
| Penicillin G benzathine (Bicillin L-A), 4 mL, Pfizer | December 2024 | **kept**: listed as available on December 13, 2024; limited again by June 2025 |

The days are those of the copies. The true day lies between two copies, sometimes months apart in 2023.

## How to read a date on the list

Take it as the earliest day, not the likely one. For planning, the middle case is about two months after the date, and one package in eight is still not back a year later.

**Look for an earlier date.** A date that has been moved before is worth less. For the first date of a shortage 76% were back half a year later (counted a little differently from the 77% above), for the second 72%, for the third or any later one 60% (difference to the first: 5 to 21 points when whole makers are drawn again). After 45 days it was 47, 43 and 37%, a difference that could still be chance. Of the 215 packages with a date ahead on December 22, 2026, 93 had already been moved at least twice.

**The closer the date, the less the odds from above apply.** They count from the day the date was first named, and the quick returns are gone by then. Of medicines still short 3 to 14 days before their date, 15% were listed as available within a week after it, and 46% about six weeks later. With 15 to 45 days to go it was 27% and 47%.

These two paragraphs were added on December 25, 2026, after the test below. They were not among the claims, and nobody has rebuilt them yet.

## The test

The rules were [written down](../plans/drug-shortage-dates.md) before any date was compared with what happened. We practiced on dates given in 2019 to 2021, wrote four claims, then opened October 2022 to November 2026 once.

| Claim | Result | |
|---|---|---|
| 13 to 33% are listed as available in the first copy after the due day | 34% | **failed**, slightly more were back |
| Half a year after the due day at most 65% are | 62% | held |
| Of those still out or limited, at least half already name a later date | 51% | held, barely |
| Knowing the maker does not help: less than 0.005 gained in squared miss | 0.000 | held |

These four use only packages with a copy of the list soon after the date (1,223). The numbers at the top were worked out afterwards, over all packages, and count one that was available at any time since the date was given. That is why half a year reads 62% here and 77% there. Our small forecast had already failed in practice and was dropped.

**Built twice.** A separate agent rebuilt it from the raw copies with its own code, without seeing ours. It got the same 23% (2019 to 2021) and 34% (2022 to 2026) for the first claim, and 21, 47, 64, 78 and 88% where we have 21, 47, 63, 77 and 87%. It read 40 lines by eye and found none clearly misread, two doubtful. It also changed this page:

- Our first sentence was going to be "a third are back within six weeks". That was wrong: the first copy after the date usually comes only 8 to 12 days later. So the page now counts days.
- **Old text matters.** For 64 of 100 votes the line had last been updated before the due day. Some of those medicines were probably back already. With only lines updated since then, 46% were available in that first copy, not 34%. The archive also has gaps, so the true share after 45 days may lie anywhere from 47% up to about 66%.
- **We do not claim that makers got better since 2021.** The older dates did worse (8% on the day, 23% after 45 days, 54% after half a year). But without Pfizer and its Hospira unit the difference could be chance, and within 2022 to 2026 there is no steady rise.

## What was known

[Chicoine and Griffin](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12517479/) (2025) compared the release dates given to one large US hospital system during COVID with real deliveries and found them unreliable. We found no test of the dates on the FDA's national list. If you know one, please tell us.

## Locked for 2027

On December 25, 2026, 216 packages had a date ahead, 39 of them December 2026 and 26 as far off as December 2029. Their chances are [stored here](../live/drugs/drugs_2026-12-25.json): for each kind of date, the share that was back by the day, 45 and 180 days later. They are group averages, not forecasts for one medicine. **Correction, the same day:** for the 39 December dates the stored share for the day itself is too high, because these medicines were still short days before. We expect about 15% within a week after the date, not the 24% that the file averages. The file stays as it was locked. First count in February 2027.

## Details

- **Package:** one NDC number. Packages of the same maker and drug first seen in the same copy share one vote.
- **Date:** the last day of the month, quarter or day named; "early" and "mid" get the whole month. A year alone was left out.
- **First date:** the first copy in which a missing or limited package shows a date still ahead. Later dates for the same shortage are moves, not new promises.
- **Not back** includes packages given up for good. Those dropped from the list, about 1 in 100, count as not back too.
- Ranges: the 34% lies between 29 and 37% when whole makers are drawn again.
- Code: `drugshort.py`, `drug_chart.py`. Data: the FDA's list is public; the copies are at the Internet Archive.
