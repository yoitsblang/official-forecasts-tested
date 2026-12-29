# When an area "lacks" a shop, seven times in ten it still lacks it five years later

**Found December 29, 2026.** Reports for towns, landlords and people who want to open a shop often list what an area is missing. The usual sum is simple: take the country's shops per household, multiply by the area's households, and compare that with what's there. The difference is called a [gap or leakage](https://economicdevelopment.extension.wisc.edu/articles/evaluating-retail-service-business-opportunities/), and it's read as room for a new business. We searched for a test of whether such gaps get filled and didn't find one, so we ran it for every ZIP code in the country.

![How often a missing shop had arrived five years later](img/missing-shops.png)

## Most gaps stay

We took 53 everyday trades, from dentists to car washes, in 17,453 ZIP codes. In 2011 there were 33,858 cases where the sum said at least two should be there and there wasn't one. By 2016:

| The sum said there should be | Cases with none in 2011 | At least one by 2016 |
|---|---|---|
| 1.5 to 2 | 22,170 | 24.2% |
| 2 to 3 | 19,981 | 28.5% |
| 3 or more | 13,877 | 34.7% |

**ZIP borders aren't the reason.** We drew circles of three miles around each ZIP code and counted again. Where two to three should have been in the circle and none was, 31.0% had one five years later. With three or more expected it was 40.0%.

**Even that is mostly ordinary coming and going.** We turned time around: of the places that had none in 2016, 25.4% had one in 2011. So shops arrive in "gaps" only a little more often than they vanish from them.

## Which gaps fill

Areas with none in 2011 where at least 1.5 were expected:

| Fills rarely | | Fills more often | |
|---|---|---|---|
| Funeral home | 12.5% | Tax preparer | 46.9% |
| Dentist | 14.0% | Car wash | 46.8% |
| Shoe store | 15.0% | Nail salon | 46.3% |
| Hotel | 16.4% | Massage, tanning and similar | 45.8% |
| Glasses shop | 17.6% | Gym | 45.5% |

The kind of area matters too. In ZIP codes that are mostly homes, 21.6% of the gaps filled. In ZIP codes full of businesses it was 37.6%. **People don't always shop where they sleep, and the simple sum doesn't know that.**

## Can it be done better?

A little. We trained a model on 2006 to 2011 that also looks at income, other shops nearby and the size of the area, and tested it once on 2011 to 2016. Its top tenth of places got the shop 3.6 times as often as average. For the simple sum it was 2.6 times. The model's chances were honest: when it said 25%, it happened 23% of the time.

## What this doesn't show

- Whether a shop that opened there made money, or whether one that never opened would have. A gap can be a chance that nobody took. It can also be there for a good reason.
- Businesses without employees aren't in the file. A one-person barber may be there already.
- The years are 2011 to 2016. Since 2017 the Census hides counts under three, so newer years can't be tested this way.

## How we checked

[The rules and guesses](../plans/missing-shops.md) were written before we counted. Three guesses about the model were too hopeful and narrowly failed. A second count, by a helper that saw only the rules, gave the same numbers for ZIP codes, and within 0.1 point for the circles. It also tried to break the result, and the test with time turned around is its work.

Sources: [Census ZIP Code Business Patterns](https://www.census.gov/programs-surveys/cbp.html), [IRS income by ZIP code](https://www.irs.gov/statistics/soi-tax-stats-individual-income-tax-statistics-zip-code-data-soi).
