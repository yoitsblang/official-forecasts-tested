# Zero lead in the first bottle is good news. "Low" is not

**In plain words.** The usual advice against lead in tap water is to let it run for a short while before drinking. New York City gives away home test kits with two bottles: one filled right after opening the tap, one after the water has run for one to two minutes. We compared the two bottles in 24,082 kits from 2023 to 2025.

- **A first bottle at zero is close to an all-clear.** Of 15,277 such homes only 11 had 10 parts per billion (ppb) or more after the run.
- **"Low, but not zero" is not.** With 3 to 4 ppb in the first bottle, which is far under the federal action level of 10 to 15 ppb, 11% had 10 ppb or more after the run. With 5 to 9 ppb it was 26%.
- **So the first bottle alone misses most of the bad homes.** Of those with 10 ppb or more after the run, 64% had shown less than 10 in the first bottle. At 15 ppb it was 77%.
- **A short run helps many and harms some.** Lead went down in 25% of the kits and up in 9%. For big steps, 10 ppb or more, it went up as often as down.

![Homes with 10 parts per billion or more after one to two minutes, by the lead in the first bottle: at 0, 0.1%; at 1, 0.5%; at 2, 3.2%; at 3 to 4, 11.0%; at 5 to 9, 25.9%](img/tap-flush.png)

**Why.** The water that comes out first stood in the pipes of the home. Behind it is the water that stood in the pipe between the house and the street, and in older houses that pipe can be lead. After one to two minutes that water can be the one in the glass. New York's water commissioner [has described it the same way](https://www.brownstoner.com/interiors-renovation/lead-pipe-water-testing-nyc). The city's advice is still to run the tap [at least 30 seconds](https://portal.311.nyc.gov/article/?kanumber=KA-01403) or [one to two minutes](https://www.nyc.gov/site/dep/water/monitoring-for-lead.page), and those two pages say nothing different for homes with a lead pipe.

**What it can be used for.** Look at both bottles, not at the first. If either shows lead, find out what the pipe to the street is made of, and use a filter certified to remove lead until you know. A longer run does more than a short one: of 420 homes tested again that were still at 10 ppb or more in one of the first two bottles, 91% were under 10 after five minutes. The federal EPA told [Chicago](https://19january2025snapshot.epa.gov/il/advice-chicago-residents-about-lead-drinking-water) three to five minutes or longer for homes with a lead pipe. No amount of lead is known to be safe, so these numbers say where to look, not what is harmless.

## The test

The [plan](../plans/tap-flush.md) was written before any value was seen, the nine claims after learning from 30,226 kits of 2014 to 2022. The kits of 2023 to 2025 were downloaded after that and opened once. Eight of nine claims held.

| Claim | Result | |
|---|---|---|
| More lead after the short run in 5 to 9% of kits | 9.4% (8.3 to 10.7) | **failed**, it is more |
| Less lead at least 2.5 times as often as more | 2.7 times | held |
| High after the run but not in the first bottle: at least 50% at 10 ppb, 60% at 15 | 64% and 77% | held |
| First bottle zero: at most 0.5% reach 5 ppb | 0.24% | held |
| First bottle 3 to 4 ppb: at least 8% reach 10 | 11.0% of 1,898 | held |
| The same where copper fell as it should | 9.3 against 9.4% | held |
| Worst fifth by ZIP code, named from the older years: 3 times the best fifth, 1.5 times all | 17.6%, 3.5%, 9.4% | held |
| Tested again and high after the short run: at least 60% under 5 after five minutes | 75% of 279 | held |
| A ZIP code's own past orders it better than the city's list of pipes | .84 against .58 | held |

**Why the first claim failed.** Until September 2024 the share was 4 to 5%. In the last three months of 2024 it was 13%, with four times as many kits. In October 2024 the city had [sent 250,000 notices](https://www.brownstoner.com/interiors-renovation/lead-pipe-water-testing-nyc) to owners whose pipe is lead or may be. Most likely more of the homes with a lead pipe have asked for a kit since. We cannot see the pipe of a single home, so this is a reading and not a proof.

**We tried to break it.** With the second bottles shuffled among homes of the same ZIP code, the pattern is gone: a first bottle at zero then goes with 10 ppb or more in 4.0% instead of 0.07%. It stays without the homes that were tested again and without the ten worst ZIP codes. If people mix up the bottles, copper, which comes from the pipes of the home, should rise instead of fall. That limits mix-ups to about 3%, too few to matter.

**Second count.** Another AI, which did not see our code, plan or results, worked from the raw data. It got the same shares.

## What this does not say

- **Not that the short run is new as a problem.** In [38,385 tests from Chicago](https://pmc.ncbi.nlm.nih.gov/articles/PMC10949143/) 4.5% of the first bottles had 15 ppb or more, 8.7% after two minutes and 2.2% after five. A study of [376 homes in New Orleans](https://pmc.ncbi.nlm.nih.gov/articles/PMC6068841) warned in 2018 that the usual advice may raise exposure. What we did not find is what a home's first bottle says about its second. We may have missed it.
- These are kits, not all homes. People who worry ask for one, and they fill the bottles themselves.
- One test is one morning. Lead can come and go.
- It is New York. Where more pipes are lead, a zero may mean less.

## Details

Source: [NYC Open Data, free residential at-the-tap lead and copper data](https://data.cityofnewyork.us/d/k5us-nav4), 54,355 kits, no names or addresses; results come in whole ppb. Pipes: [service line list](https://data.cityofnewyork.us/d/jqfp-uff7). Ranges from redrawing whole ZIP codes. Code: [`tapflush.py`](../code/augur/tapflush.py), [`tapflush_break.py`](../code/augur/tapflush_break.py). Tables: [`tapflush_practice.json`](../results/tapflush_practice.json), [`tapflush_exam.json`](../results/tapflush_exam.json).
