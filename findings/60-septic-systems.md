# Buying a house with a septic system? Look up the permit before you make an offer

**In plain words.** In Delaware a home with its own septic system must be inspected before it is sold. The state publishes every inspection and every permit for a new system. We put the two together: 13,636 inspections from January 2019 to 2026, after practicing on 11,647 older ones.

- **About half of the inspections (52%) end "unsatisfactory".** Often it is the tank or the box, which cost less. In 25% it is the drain field, the expensive part.
- **The date of the last permit tells you most of it, and you can look that up before the inspection.** Drain field bad: 8% if the permit is under 10 years old, 12% from 10 to 20, 18% from 20 to 30, 25% over 30, and 49% when there is no permit on record at all.
- **A pass is worth something.** Of the systems found satisfactory, 2 in 100 got a new system in the following three years. "Satisfactory with concerns" was no worse than that.
- **A bad drain field does not always get fixed.** Half had a permit for a new system within three years, most of them within six months. For 38% we found no permit of any kind.
- **Cesspools and seepage pits** must by the state's rules be replaced within one year once they are found. 53% had a permit for a new system by then.

![Bad drain fields by age, and what came after](img/septic-systems.png)

**What to do with it.** Before you make an offer, look up the permit by parcel number: in Delaware on the state's page for [septic permits](https://dnrec.delaware.gov/water/digital-resources/septic-system-applications/) and [inspection reports](https://dnrec.delaware.gov/water/digital-resources/septic-system-inspections/); elsewhere the county health department usually has them. No permit on record means the odds are close to even that the drain field is bad, so have it inspected before you agree on a price. If the house had a bad inspection before, ask for the permit that shows the repair.

**The inspector matters too.** Among the 14 who did 200 and more inspections, the share of bad drain fields runs from 13 to 48%. The age of the systems explains only part of it. If a lot of money hangs on the answer, a second look is not silly.

**The month matters a little.** From January to April, when the ground is wet, 2.6 more in 100 inspections find a bad drain field than from July to November (range 0.6 to 4.6). For tanks there is no clear difference.

**How sure is it?** Twelve claims were written down before any inspection from 2019 on was downloaded. **Ten came true.** Both misses are about systems that passed: we had said that at most 2.0% are replaced within three years (it was 2.2%), and that "with concerns" is at least twice as bad (it is the same). The order by age is the same in the two southern counties, and for the plainest kind of system alone. The count for cesspools was added afterwards; it was 56% in the years before.

**Second count.** A separate Claude that saw only the rules, not our code or numbers, built it again from the raw files: 9, 13, 19, 26 and 54% bad drain fields by age, a new system within three years after 52% of the bad fields and 1.2% of the good ones, no permit of any kind after 39%. It adds three cautions. In New Castle County the share is flat after ten years (16 to 18%); only "under ten years" and "no permit on record" stand out there. The difference by month is weak: it shows in five of eight years. And about a quarter of the homes without a permit have an older one under a neighboring parcel number, so ask before you conclude there never was one.

**What this does not show.** "No permit found" can also mean that the parcel got a new number, and searching within 40 meters, as we did, can also catch a neighbor's permit. A few systems may have been put right without a permit, or the house joined a sewer. Homes for sale are not all homes. Delaware is flat and its groundwater is high; elsewhere the numbers will differ, the order probably not.

**Known before.** That old systems fail more often is common knowledge, and many web pages give percentages without a source. We did not find measured numbers by age from inspections at a sale, or a count of what happens after a bad one.

Data: [Class H Inspections](https://data.delaware.gov/d/cnha-4fxm), [Permitted Septic Systems](https://data.delaware.gov/d/mv7j-tx3u). Rule: [7 DE Admin. Code 7101](https://documents.dnrec.delaware.gov/Water/Septics/delaware-on-site-regulations-with-exhibits.pdf), 5.4.6.3. Code: `code/augur/septic.py`, `code/augur/septic_break.py`. Plan: `plans/septic-systems.md`.
