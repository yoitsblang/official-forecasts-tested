# Which official forecasts can be beaten at all?

This is the part we would most like other people to test.

**1. How often a forecast is graded matters more than who makes it.** Of 42 repeated official forecasts we scored, ours was closer than 16 of 23 issued daily, 3 of 5 issued weekly, and 1 of 14 issued monthly or less often. Nine guesses based on this were written down before their scores existed; seven came true. Correcting an institution by its own average past miss made nine of ten slow, expert forecasts *worse* (Federal Reserve staff, Congressional Budget Office, crop yields, GDPNow and others). Daily forecasts for many places repeat the same small error. Yearly ones, made by people who study them, do not.

**2. You can tell beforehand.** For each of 82 grid operators and states one number was sealed from one early year of their own misses. The third with the highest numbers later lost to us by 26% on average, the third with the lowest by 10%. Rank correlation 0.45; no shuffled order reached it. While we were building it the figure was 0.72, so expect a real test to come in lower than your own.

**3. Forecasts fade along one shape.** For 48 daily series (city temperatures, rivers, sea temperature, market volatility and others) we measured how much uncertainty a simple forecast removes k days ahead. The fade follows `S(k) = S1 * exp(-((k-1)/tau)^b)` with a median b of 0.60 (0.49 to 0.79). Copies of the same series with one simple memory give 1.00. We froze b at 0.60 and fetched 72 new series (24 weather stations, 24 rivers, 24 Wikipedia pages, drawn by seed): b came out at 0.61 (0.50 to 0.68). From the first week alone the frozen shape predicted the skill left at 30 to 365 days with an average error of 3.6 points, against 6.4 for a plain exponential.
   It does not fit the size of single stocks' daily moves (b = 1.26). An earlier version of the test failed. Stretched exponentials and long memory are well known in physics and hydrology; we do not claim the shape is new, only that it carried over to unseen series here.

**Limits.** The same operators and seasons repeat, we chose what to take on, and 42 forecasts are not many.
