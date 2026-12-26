# F342: Which nearby airport is really cheaper, and does it stay so? (registered December 26, 2026)

Why: people near New York, Washington, Chicago, Los Angeles, Miami, San Francisco, Boston and some more can choose between airports. The advice "look at the other airport" is old. Nobody says how often it pays, how much, and whether last year's cheaper airport is still the cheaper one.
Data: US Department of Transportation, Consumer Airfare Report, Table 1a (`tfrh-tu9e`): average fare paid per airport pair and quarter for areas with more than one airport, from the 10% ticket sample. Searched in `research/FINDINGS.md`, all plans and `augur/`: never used here (F339 used flight times, not fares).
Seen before writing: the list of columns and one row of another table (first quarter of 2026 is the newest). No fare by airport.

## Unit
One area, one destination (city market), one quarter: the airports of the area with at least 10 passengers a day to it. Fare = average paid, one way, taxes in, bags not in.

## Questions
- **A.** How far is the cheapest airport below the one most people use? Middle, and the share of markets with $20 or $50 one way.
- **B.** Is the airport that was cheapest in the same quarter a year ago still the cheapest? What does a traveler save who follows last year's table, against the busiest airport and against an even mix?
- **C.** From which difference last year can one trust it (still cheaper this year in 90%)?
- **D.** Does a forecast from the last eight quarters and the airlines at each airport beat "as a year ago"?
- **E.** Areas: where is the choice worth most?

## Split
Practice: until 2022 (2020 and 2021 shown apart, the pandemic). **Exam, once: 2023 to the first quarter of 2026.** Following rule fixed on practice.

## What could fool us
- **Bags.** Low-cost airlines sell the seat without a bag. Test: add $45 one way to airports by their share of such airlines (only the largest and the lowest airline are in the table).
- **Who flies.** Business travelers pay more and like the near airport. An average is not a quote.
- **Nonstop or not.** A cheap average may come from flights with a stop. Not in this table.
- **Picking the lowest of several is partly luck:** always measure in another year than the one that picks.
- The way to the airport costs money and time. Not included; the page would ask for it.

## If it holds
A page "Which airport is cheaper?" and a public finding. Claims after practice and before the exam. Then a blind second count.

## Fixed after practice (2015 to 2019, 2022; 2020 and 2021 apart), before the exam
- Rule: take the airport that had the lowest average fare in the same quarter a year before. "Gap" = how far it was below the second one then. "Busiest" = most passengers a year before. The newest table is about half a year old when it appears, so the quarter of a year before is always known when one flies.
- An average of four quarters does not beat the same quarter of last year (.787 against .794 and .791 against .797), so question D is answered with the simple rule. Bag test: $45 one way for the share of Spirit, Frontier, Allegiant, Sun Country, Breeze and Avelo.
- The exam runs to the second quarter of 2026 (the newest in the file).

## Claims (exam: first quarter of 2023 to second quarter of 2026; "each" = 2023, 2024, 2025, 2026). In brackets: 2015 to 2019; 2022
1. Last year's cheapest airport is again the cheapest in 72 to 85% of the choices, in each (79; 78).
2. In 48 to 70% of the choices it is not the busiest airport, in each (54; 64).
3. Then it is $25 to $55 one way below the busiest in the mean, in each (33; 44), and dearer than the busiest in 22% or less (18; 11).
4. By last year's gap: under $10 again cheapest in 45 to 65%; $30 to $60 in 86% or more; $60 and more in 92% or more, all years (54, 91, 96; 57, 90, 95).
5. With a $45 bag on the no-frills airlines the saving at the other airport stays at 80% or more of claim 3's (91; 91).
6. Dallas (Love Field), Chicago (Midway) and Houston (Hobby): the cheapest stays the cheapest in 84% or more in each of the three areas, all years (89, 90, 91; 91, 95, 95).
7. New York is the least sure of the areas with 400 choices or more: 45 to 70% (66; 49).
8. San Francisco area: not the busiest airport in 65% or more, then $30 or more below it (73, $41; 86, $64).
9. A table two years old still names the cheapest in 66 to 80% (74; 73).
10. Trips under 750 miles are surer than trips of 1,500 miles and more, by 4 points or more (10; 9).
