# F509: do Connecticut businesses that buy power from an outside supplier pay more?

Written at 04:16 PM, December 29, 2026. Seen so far: the names of the columns, the years covered and the number of rows. No price has been looked at.

## Question
In Connecticut a customer can leave the utility's Standard Service and buy the electricity itself from an outside supplier. The state's consumer counsel publishes every month what that costs homes (since 2015 more than $200 million extra). It publishes nothing about businesses. We found no other count either. What did businesses pay?

## Data
The yearly federal survey of every power seller, form EIA-861 (sales to end customers, by state, seller and class of customer), as handed out by the open project PUDL (Catalyst Cooperative), file core_eia861__yearly_sales, years to 2025. Rows of kind "energy" are outside suppliers, "delivery" the utilities' delivery to those customers, "bundled" customers who stay with the utility.

## Rules
1. Price of a supplier = its yearly revenue from Connecticut commercial customers / kWh sold to them.
2. The survey does not split small from large firms. "Small-shop supplier" = supplier whose commercial customers use on average under 100,000 kWh a year (a small shop or office), at least 100 such customers. Others are shown apart.
3. Yardstick: the Standard Service supply rate for small business of the two utilities, averaged over the year's months, weighted 80/20 (Eversource / United Illuminating) unless the delivery rows give better weights. If the business rate cannot be found for a year, the home rate of the same half-year, said openly.
4. Extra = (supplier's price - yardstick) x kWh. Sum and share of suppliers above.
5. **Gate:** the same method for homes must come near the consumer counsel's own figures (sign and within 40%) for at least two years. If not, stop.
6. No supplier is named in public.

## Guesses
- A. Small-shop suppliers together cost more than the yardstick in at least 6 of the last 8 years.
- B. Their customers paid at least 15% more over 2018 to 2025 together.
- C. Suppliers with larger customers cost about the same or less (within 5%).
- D. At least 10 small-shop suppliers in 2025; the dearest at least 40% above.
- E. The extra for small shops is above $5 million a year on average.

## Limits
A supplier's price can hold extras (greener power, a price fixed for years) and may cover things that Standard Service has inside too (capacity, losses). Large firms do not get Standard Service at all. The survey's revenue is the suppliers' own word. A yearly average hides months.

## Result (first count, 04:20 PM, December 29, 2026)
**Years:** 2021 to 2025, because every half-year's Standard Service rate for that time stands in the consumer counsel's fact sheets. The business rate itself was found only for July 2020 (7.42 cents, homes 7.38) and July 2026 (11.229, homes 11.577), so the home rate is the yardstick, as the plan allows. It is within 3% where both are known.
**Gate:** homes by our method +$29.9M in 2021 and -$16.3M in 2022. The counsel's own chart: +$35.9M and -$12.4M. Passed (17% and 32% off).

| Year | Yardstick, cents | Suppliers of small shops (average under 60,000 kWh a year): cents | Extra, all their customers |
|---|---|---|---|
| 2021 | 7.92 | 9.9 | +$14.0M |
| 2022 | 11.51 | 12.0 | +$2.0M |
| 2023 | 18.80 | 13.3 | -$27.1M |
| 2024 | 12.41 | 12.5 | +$0.3M |
| 2025 | 10.98 | 12.2 | +$6.2M |

Together about $4.6M SAVED in five years, all of it from 2023, when the utility rate jumped. In a normal year they paid extra. (The 60,000 kWh line was drawn after the first look: under the planned 100,000 kWh line one very large supplier moves from one group to the other between 2022 and 2023. With the planned line: +14.0, +1.5, -263.9, -58.2, +3.9.) Larger customers paid 0.7% to 46% below the yardstick every year, but they may not get Standard Service at all.
**The tail:** one supplier was 51% above the yardstick in 2022, 59% in 2024 and about twice as high in 2025 (22.8 against 11.0 cents), with 810 business customers in 2025. That is about $2,400 a year for each.
**Guesses:** A failed (extra in 4 of 5 years for small shops, but the sum is a saving). B failed. C right in direction, the size is larger than guessed. D failed on the number (8 suppliers, not 10), right on the dearest. E failed.
**What it is good for:** a shop should compare the supplier line on its bill with the Standard Service rate twice a year, in January and July. Nearly all of the possible gain sits with a few sellers.

## Second count (December 29, 2026)
A helper that saw only the rules wrote its own code: the same yardstick, the same extra for every year (+14.0, +2.0, -27.1, +0.3, +6.2), the same tail. Its remarks: 2022 and 2024 are too close to call; the four years without 2023 add up to +22.5; the 60,000 kWh line is fragile; a mistake of 0.38 cent in the yardstick turns 2024 into a saving; six sellers present in all years give +5.4, +0.8, -27.0, +1.0, +6.1.
