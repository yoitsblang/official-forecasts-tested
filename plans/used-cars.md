# F336: how long will a used car still last? (registered December 26, 2026, before any file was opened)

Why: a used car is one of the biggest things people buy, and the advice ("under 100,000 miles", "one with low miles for its age", "this make lasts forever") is rarely counted. Britain publishes every yearly safety test (MOT) of every car, with a number that follows the car from year to year, its age, miles, make, model, engine and every fault found.
Data: DVSA/DfT anonymised MOT tests, results and faults, open licence. Searched in `research/FINDINGS.md`, all plans and `augur/`: never used here, so all periods are fresh.
Seen before writing: the list of files. Known from others, so not new: pass rates by model are published often; Japanese makes do well in such lists; average life of a scrapped car in Britain about 14 years.

## Unit and outcome
A car (class 4) at its first test between January 1 and June 30 of year T, age 3 to 20 years. **Still on the road five years later** = it has any test between 4.5 and 5.5 years after that day. Not tested again = scrapped, exported or parked for good; the file cannot tell these apart.

## Questions
- **A.** Chance to be still on the road in five years from age, miles, make and model, fuel, engine size, test result and faults.
- **B.** Years or miles: what does a car more harm? Same model, same age, 30,000 miles more against same model, same miles, 3 years more.
- **C.** Is "low miles for its age" a good buy? Miles per year in the last year (from the test before) against the average.
- **D.** Which faults announce the end: rust, engine and emissions, brakes, tires, suspension? Rust noted only as advice, against none, same model, age and miles.
- **E.** Do models keep their place? Ranking of models in the practice years against the exam years, age and miles held equal.

## Split
Practice: tests of 2012 (seen in 2016/17) teach, tests of 2013 (seen in 2017/18) are forecast. Exam, once: tests of January to June 2019, seen in 2023/24; the forecast learns from 2013 only, whose outcomes were complete by the end of 2018.

## Rulers
(a) one share for all; (b) share by age; (c) share by age and miles; (d) ours. Log loss, whole models resampled.

## What could fool us
- 2020: tests were put off by six months. The window of a year around five years should absorb it; check with 4 and 5.5 years.
- Cars are exported or scrapped for prices of scrap and rules (low emission zones hit old diesels after 2019). A model's place can change for that reason, not for quality.
- Miles are typed by hand, sometimes in kilometers, sometimes turned back. Impossible values out, share reported.
- People who drive a lot take care differently; taxis. So B is about cars as they are used, not an experiment.
- The vehicle number may break when a plate changes. Check: share of 4-year-old cars never seen again; few of these are really dead.
- British roads: salt and rain. Rust may matter less in dry places. Models sold in the US differ in part.

## If it holds
Page "How long will this car last?" (age, miles, model, rust), public finding, numbers for the car purchase of anyone.
Claims are added after practice and before the exam. Then a blind second count.

## After practice (tests of January to June 2012 and 2013, followed for five years), December 26, 2026, before the exam
13.6 million cars in 2013, 62.3% tested again 4.5 to 5.5 years later. By age: 3 years 91%, 5 years 87%, 8 years 68%, 10 years 50%, 12 years 32%, 15 years 25%, then rising (kept cars). The car number holds: of cars aged 3 to 5, 94% are seen again after three years.
A year of age does as much harm as 9,400 miles (ages 4 to 7: 5,400; ages 8 to 12: 10,600). 30,000 miles more and three years more: 13.8 points each.
Same model, fuel, age and miles: under 2,000 miles last year +3.4 points, over 20,000 -5.9. Rust failed -7.6 alone, body failed -8.5, brakes -5.8, lights -5.0. Clean sheet against the rest +3.7.
Models at equal age and miles: the middle 80% of 339 models lie between -18 and +17 points. Best big makes Audi, Volvo, Honda, Volkswagen, Toyota; worst Rover, Fiat, Renault.
Forecast learned from 2012 for 2013: 10.9% less error than the table by age and miles (9.5 to 12.6), 85 of 100 pairs right, no band off by more than a point.
A reading fault found in practice: a stray quote mark swallowed a fifth of the 2018 file; fixed (quote marks are plain letters now).

Claims for the exam (tests of January to June 2019, followed to the end of 2024; everything learned from 2013 only):
1. 62 to 75% of all cars aged 3 to 20 are tested again five years later.
2. By age: 3 years 86 to 96%; 8 years 67 to 85%; 12 years 33 to 58%.
3. A year of age is worth 7,000 to 12,500 miles (ages 4 to 12), and less at ages 4 to 7 than at 8 to 12.
4. Same model, fuel, age and miles: cars with under 4,000 miles in the last year are at least 3 points better than cars with 12,000 or more.
5. Failed for rust, body, brakes, steering, suspension, tires, exhaust, lights: each alone goes with 2 to 12 points less.
6. A sheet without any fault: 2 to 7 points better than the rest.
7. The middle 80% of models at equal age and miles spread over at least 20 points.
8. Models keep their place: rank correlation 2013 against 2019 at least .5 for models with 2,000 cars or more in both; makes with 15,000 or more at least .65.
9. Of the makes with 100,000 cars or more in 2019, Honda, Toyota, Volvo and Audi are all in the better half; Renault, Fiat, Vauxhall and Peugeot all in the worse half (as far as they have 100,000).
10. Our forecast: at least 6% less error than the table by age and miles.
11. At least 82 of 100 pairs right.
12. In every band of our chances said and came differ by 10 points at most.

## Opened (once, December 26, 2026, 2:38 PM)
A first run stopped after the computing, at a label for the table of models; only the overall share (69.6%) had been printed. The label was fixed and the exam run again with the same rules.
14.9 million cars. Claims 1 to 11 held, claim 12 failed: up to 15.5 points too low (said 35%, came 50%), because cars lasted longer in 2019 to 2024 than in 2013 to 2018.
1: 69.7%. 2: 91, 81, 52%. 3: 7,277 miles (ages 4 to 7: a year at equal miles costs nothing; 8 to 12: 10,730). 4: +1.9 against -3.1. 5: -3.7 (tires) to -7.7 (rust). 6: +2.4. 7: -12.5 to +9.1. 8: .86 (205 models), .873 (30 makes). 9: yes. 10: 7.6% (5.6 to 9.7). 11: 83.2.

Attacked afterwards: window 4 to 5 years (ages 4 to 7: -4.8 for the miles, +0.3 for the years; rank .869) and 4.9 to 5.5 (-7.2, +1.9; .792): same picture. Without cars that are in both years: rank .77 (158 models). Diesel minus petrol: -0.1.
Blind second count (another model, own rules): 14,853,092 cars, 72.1% in a window of 4.25 to 5.5 years; miles -5.4 and -13.1, years 0 to -4 (ages 4 to 7, depends on method) and -16.2; models .88, makes .86; own forecast 8.9% better than the table; the same level fault. Structural rust -10.6 failed, -6.1 noted; spring rust -1.7. Trap: odd vehicle numbers are much newer cars than even ones.
Page model (table, model, last year's miles, faults; `page_car/model.py`): learned from 2013 it has 5.3% less error than the table in 2019, so the form carries over; the page uses 2019.
