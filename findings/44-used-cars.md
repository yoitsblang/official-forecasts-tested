# How long will a used car last? Years, miles, model or rust

**In plain words.** Great Britain tests every car every year and publishes each test. We took 14.9 million cars tested in the first half of 2019 and looked who came back for a test about five years later. 70% did.

- **For a newer car, look at the miles and not at the year.** At 4 to 7 years, 30,000 more miles cost 6.5 percentage points. Three more years at the same miles cost little: nothing in our count, up to 4 points in the second one. From 8 to 12 years both count: 14 points for the miles, 16 for the years.
- **The model matters as much as the age.** Same age, same miles: a Toyota Prius is 19 points above the average, a Honda CR-V 15, a Hyundai Tucson 10 below, a Peugeot 206 23 below.
- **Models keep their place.** The order counted from 2013 was nearly the same in 2019 (rank correlation 0.86).
- **Rust is the worst thing on the test sheet.** Failing on rust goes with 7.7 points less, exhaust 6.8, brakes 5.0, tires 3.7. Rust that is only noted: 2.3.
- **A car that suddenly drives little is not a warning sign.** Under 4,000 miles in the last year goes with 2 points more, over 20,000 with 5 less.

![Percentage points above or below the average car of the same age and miles, still on the road after five years. Toyota Prius plus 19, Honda CR-V plus 15, Volkswagen Golf plus 7, Ford Focus minus 1, Volkswagen Jetta minus 6, Hyundai Tucson minus 10](img/used-cars.png)

**What to do with it.** Between two cars of 4 to 7 years, take the one with fewer miles, even if it is older and cheaper for that. Read the last inspection for rust. And choose the model first: a good one with 30,000 more miles often still wins.

## Still on the road five years later

| Age at the test | Share | Age at the test | Share |
|---|---|---|---|
| 3 years | 91% | 11 years | 59% |
| 5 years | 90% | 12 years | 52% |
| 7 years | 85% | 13 years | 45% |
| 8 years | 81% | 15 years | 36% |
| 9 years | 77% | 17 years | 32% |
| 10 years | 69% | 20 years | 36% |

Very old cars do a little better again, because the ones that are left are looked after.

Makes, points at equal age and miles: Lexus +10, Honda +10, Land Rover +9, Volvo +9, Toyota +7, Audi +7, Volkswagen +6, Nissan +5, BMW +3, Ford 0, Hyundai −1, Mazda −2, Kia −2, Fiat −5, Peugeot −8, Renault −8, Vauxhall −8, Chevrolet −22 (sold in Europe until 2015, mostly small cars from Korea). All 328 models: [`carlife_models.json`](../results/carlife_models.json).

## The test

The [plan](../plans/used-cars.md) was written before any file was opened. We practiced on cars tested in 2012 and 2013, wrote twelve claims, and opened the years after 2019 once. Everything the forecast knew came from 2013 to 2018.

| Claim | Result | |
|---|---|---|
| 62 to 75% of all cars are tested again five years later | 69.7% | held |
| By age: 3 years 86 to 96%, 8 years 67 to 85%, 12 years 33 to 58% | 91, 81, 52% | held |
| One year of age is worth 7,000 to 12,500 miles, less for younger cars | 7,277 miles; ages 4 to 7 nothing, 8 to 12 10,730 | held |
| Under 4,000 miles in the last year at least 3 points better than 12,000 or more | 5 points | held |
| Each of eight kinds of failure goes with 2 to 12 points less | 3.7 to 7.7 | held |
| A sheet without any fault: 2 to 7 points better | 2.4 | held |
| The middle 80% of models spread over at least 20 points | 21.6 | held |
| Models keep their place: rank correlation at least 0.5, makes 0.65 | 0.86 and 0.87 | held |
| Honda, Toyota, Volvo, Audi in the better half of the big makes; Renault, Fiat, Vauxhall, Peugeot in the worse half | yes | held |
| Our forecast: at least 6% less error than a table by age and miles | 7.6% (5.6 to 9.7) | held |
| It puts at least 82 of 100 pairs of cars in the right order | 83 | held |
| What we say and what comes differ by 10 points at most | **15.5 points in one band** | **failed** |

**Eleven of twelve held.** The failure is a real change: cars lasted longer after 2019 than after 2013. Where our forecast said 35%, 50% came. New cars were scarce and used ones expensive in those years, which is a likely reason. So the order of the cars held, the level did not. Two claims held only barely: the clean sheet and the spread of the models.

**Second count.** Another AI, which did not see our code, rules or results, worked from the same files with its own definitions. It counted 14,853,092 cars (ours 14,941,804). With its slightly wider window 72.1% were tested again (ours 69.7%).
- **It agrees on** the shares by age, the harm of miles (5 points for 30,000 more at ages 4 to 7, 13 at 8 to 12), both counting about equally from 8 years on, rust as the worst fault, and the lasting order of the models (rank correlation 0.88, makes 0.86). Its own forecast had 8.9% less error than the table (ours 7.6%) and was too low in the same way.
- **It is more careful about years.** At ages 4 to 7 three more years cost between nothing and 4 points, depending on the method. In 2013 they still cost 11.6. So "miles matter more than years" holds for young cars, "years do not matter" is too strong.
- **Rust depends on where.** Rust in floor, sills and frame costs 11 points when it fails and 6 when it is only noted. Noted rust on springs hardly matters.
- **Little driving helps old cars more.** From 13 years on, 1,000 to 2,500 miles in the last year go with 10 points more, at 4 to 7 years with only 1.
- **Value plays a part.** Within one model, a bigger engine goes with a longer life, because dearer cars are worth repairing. And for young cars alone the order of the models lasts less well (0.61).
- **A trap in the files.** Odd car numbers belong to much newer cars than even ones. Whoever splits the cars that way gets a false result.

## What this does not say

- Not tested again can mean scrapped, sold abroad, or parked. The files cannot tell these apart.
- An expensive car gets repaired when a cheap one is scrapped. Part of a good place is the price of the car, not its quality.
- These are cars as they are used. People who drive a lot differ from people who drive little.
- British roads: wet, salted in winter, no desert heat. Some models sold in the US under the same name are different cars, and pickups and most American makes are missing.
- Known before: which models pass the test more often, and that Japanese makes do well. We found no public count of years against miles at equal model, or a test whether the order of the models lasts.

## Details

Source: [anonymised MOT tests and results](https://www.data.gov.uk/dataset/c63fca52-ae4c-4b75-bab5-8b4735e1a4c9/anonymised-mot-tests-and-results), Driver and Vehicle Standards Agency, Open Government Licence v3.0. "Five years later" means a test between 4.5 and 5.5 years after the first one; with other windows (4 to 5 and 4.9 to 5.5 years) the results on years, miles and models stay the same. Code: [`carlife.py`](../code/augur/carlife.py). Tables: [`carlife_practice.json`](../results/carlife_practice.json), [`carlife_exam.json`](../results/carlife_exam.json).
