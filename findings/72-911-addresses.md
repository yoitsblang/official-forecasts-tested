# One in five Connecticut schools isn't listed under its own address in the state's 9-1-1 address file

**Found December 27, 2026.** Connecticut publishes [the address file](https://data.ct.gov/d/m6xx-nb28) it says is "used for locating 9-1-1 calls". It has 1.2 million points. We looked up the official addresses of schools, child care centers, hospitals and homes in it.

![Share of official addresses missing from the file](img/911-addresses.png)

## What we found

- **Schools: 214 of 1,006 (21%)** have a street that is in the file and a house number that isn't.
- **Child care centers: 261 of 1,364 (19%).**
- **Three of 27 hospitals:** Bridgeport Hospital (267 Grant Street), Danbury Hospital (24 Hospital Avenue) and Charlotte Hungerford in Torrington (540 Litchfield Street).
- **Apartment buildings with 20 or more homes: 104 of 1,010 (10%).** Stamford has the biggest gap: 25 of 98 buildings, with more than 5,000 homes. That's about four in ten homes in its large buildings. Another seven are on streets that aren't in the file at all, mostly new ones by the harbor. New Haven comes next, with 25 buildings and about 2,500 homes.
- **Ordinary homes do well.** Only 3% of all home addresses are missing, and about 1% of clearly single-family houses.

So the file is good at houses and weak at big places where many people are at once.

## Why it matters

The state's 9-1-1 mapping office [says](https://portal.ct.gov/despp/division-of-statewide-emergency-telecommunications/geographic-information-systems) these points go into the next generation 9-1-1 system, together with a street map, to place calls more exactly. The same page says 99.42% of phone records could be placed in April 2019. That's a different measure. It can be high while a whole apartment tower is missing, because a street map can still guess the spot between two house numbers.

## What this does not show

- **Not that 9-1-1 can't find these places.** We can't see what the call centers use. They also have the street map, the phone's own location and local knowledge.
- **Not that the building is missing.** The file may have it under a neighboring number. In a sample of 25 schools that looks likely for 7 to 10. For 7 of the 25 Stamford buildings there's a possible stand-in next door.
- **Not whose job it was.** The points come mostly from town property records, and new buildings take time.
- An official address can be a mailing address or a driveway.
- Our reader can be wrong in single cases. Condo complexes are hard to read, so we don't use them for any claim.

We wrote to the state's 9-1-1 mapping office on December 27, 2026. Its answer will be added here. The [list](../results/ct911_list.csv) has the schools, hospitals and large apartment buildings. It's a list to check, not a list of errors. We leave the child care centers out of it.

## How we checked

A place counts as listed if its number and street are in the file in the same town, in the same zip code, or within 2 km where we have coordinates. Small spelling differences are fine. Two controls: addresses taken from the file itself were found 100% of the time, and the same addresses with 5,000 added to the number almost never.

**Second count.** A separate Claude got the raw files and the rules, not our code or results. It wrote its own reader and found 21.0% of schools, 18.8% of child care centers, the same three hospitals and the same 25 buildings in Stamford. The limits above are mostly its doing. It also saw that two Stamford addresses are probably one building.

Code: [`ct911.py`](../code/augur/ct911.py). Plan with all changes: [plan](../plans/911-addresses.md). Numbers: [`ct911_audit.json`](../results/ct911_audit.json).
