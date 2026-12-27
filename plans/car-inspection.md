# F365: How far must you drive before the car can pass inspection? (plan, December 27, 2026)

**The everyday question.** A new battery, or a repair where the shop clears the code, wipes the car's memory of its own self-tests. Most state
inspections (New Jersey, New York, Pennsylvania, Texas and others) then turn the car away as "not ready", although nothing is wrong. The advice everywhere is loose:
"a few days of mixed driving", "50 to 100 miles". How many miles does it really take, and for which makes?

**The rule.** New Jersey: gasoline cars of model year 2001 and newer are turned away with two or more unfinished self-tests
(N.J.A.C. 13:20-43; 1996-2000: three or more). One unfinished test is allowed.

**The record.** New Jersey "Vehicle Inspection Data" (data.nj.gov, gvur-kt7q): 2,314,032 inspections of 2025. Each has the make, model, year, the result of
each self-test, the ready / not ready result, the trouble codes, and what the car's own computer says about miles driven and warm-ups since its codes were last cleared.

**Seen before this plan:** only the column list with the most common values and the number of empty cells. No result by miles, make or month.

**Halves.** Practice: tests of January to June 2025. Exam: July to December 2025, not downloaded until the claims are committed. Cars are due every two years, so
the halves are nearly all different cars. (Weakness to say: one state, one year.)

**Cars counted.** Gasoline, model year 2001 or newer, first test of a cycle or retest, plugged in and answered (communication passed), not exempt from
the readiness rule, a miles-since-cleared value present. A value of 0 miles with many warm-ups is a car that does not count miles: left out. 65,535 is the
counter's end, kept as "far".

**What practice looks at.**
1. The share turned away as not ready, by miles since clearing (0-10, 10-25, 25-50, 50-100, 100-200, 200-500, more).
2. The miles at which 9 of 10 cars are ready: all cars, by make, by age.
3. What counts more, miles or the number of warm-ups (cold starts), each with the other held equal.
4. Which self-test is the last to finish, by make.
5. The other side: how many cars that pass soon after a clearing carry a light or code again further on (share with a code by miles since clearing).
6. How many cars arrive within 50 miles of a clearing, and whether first tests in the last days before the sticker runs out have more of them.

**One-line habits to beat.** "100 miles is enough for any car", and "all makes take the same".

**Tries to break it (after the exam).** First tests only against retests; same model year for the make order; model against model inside a make; state lanes against
private garages; leaving out cars with any trouble code; summer against winter months; warm-ups in place of miles.

**What would make it useful.** A table by make: drive this many miles and have this many cold starts before you go.

**Counted a second time** by someone who only gets the rules, not the numbers. Failures are reported.

---
## Claims, fixed after practice (January to June 2025), before July to December was downloaded

**Changed from the plan after practice:** the main group is *first* tests only. Cars back for a retest were just turned away, so the slow ones pile up there.
Miles needed = where the share turned away falls to one in ten. Makes with at least 200 first tests at 50 to 150 miles since clearing.

Practice: 889,660 first tests with a known distance, 40,653 turned away as not ready. The share turned away: 82.7% within 10 miles, 30.5% at 26-50, 18.1% at 51-100, 10.8% at 101-150, 5.6% at 201-300, 0.2% beyond 5,000.
Nine of ten ready: 135 miles for all cars, 38 for Toyota and Lexus, 220 for General Motors.

For the exam:
1. After 51-100 miles at least 15% are still turned away.
2. All cars: nine of ten ready at 110 to 165 miles.
3. Toyota and Lexus: nine of ten ready within 60 miles.
4. Chevrolet, GMC, Buick, Cadillac: only at 170 to 290 miles.
5. At 50-150 miles GM cars are turned away at least 6 times as often as Toyota and Lexus.
6. The four GM makes are the four worst of all makes counted.
7. The order of the makes stays: rank correlation 0.88 or more.
8. The miles needed per make are within a factor of 1.35 of practice for at least 75% of makes.
9. Hyundai Sonata and Elantra: 22% or more each at 50-150 miles.
10. At 101-200 miles, cars with 0-2 starts since clearing are turned away at least twice as often as cars with 7-14 starts.
11. At 201-400 miles, 0-4 starts at least twice as often as 7-20 starts.
12. The fuel-vapor (EVAP) test is still open at 50-150 miles in 90% or more of GM cars and in 25% or less of Toyota and Lexus.
13. Of first tests that fail the computer check, 65% or more were "not ready", and 85% or more of those had no warning light on.

Code that judges them: `augur/obdready.py`, function `judge`.
