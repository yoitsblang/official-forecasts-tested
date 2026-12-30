# F538. School districts that could ask for Impact Aid for children in public housing

Written 11:52 PM, December 29, 2026, before any count of children was looked at.
Seen so far: the rules, and who was paid in Connecticut (Groton, Ledyard, Bridgeport, New Haven, Waterbury; New Haven 40,000 to 75,000 dollars a year, Bridgeport 68,000 to 169,000, Waterbury 28,000 to 66,000).

**The program.** Impact Aid, section 7003 (assistance listing 84.041), pays school districts for children tied to federal property. Children who live in federal low-rent housing count too, at a small weight. A district qualifies with 400 such children in average daily attendance, or 3% of its attendance (34 CFR part 222). Only traditional public housing counts. Housing vouchers, project-based Section 8, converted (RAD) buildings and tax credit housing don't. The district counts the children on one day between the fourth day of school and January 30, and the housing authority can confirm the addresses. The application for fiscal 2028 opened on December 7, 2026 and is due Monday, February 1, 2027.

**Data.** Children in public housing: HUD's map layer of public housing developments (field for child members, occupied units), one row per building. School districts: Connecticut by town, elsewhere the unified or elementary district at the building's point (Census map service). Who is paid: USAspending, 84.041, fiscal 2023 to 2026.

**Count.** Children under 18 in public housing per district. Not all go to public school or are of school age, so a district is a "candidate" only with 800 or more children under 18 and no 84.041 payment in the four years. (About 7 in 10 children under 18 are 5 to 17, and most of these go to public school.) Between 600 and 800 it is "worth a look".

**Guesses, with the chance from our own record**
A. At least two Connecticut districts are candidates. (count: 60)
B. At least 60 districts in the country are candidates. (count: 60)
C. Among all districts with 800 or more such children, fewer than half were paid. (share: 55)
D. The three Connecticut cities that are paid each have 600 or more children in the layer. If not, the layer or my reading of it is wrong. (exists: 65)

**Limits.** The layer lags. Since the count was made buildings may have been converted, and then they no longer count. A district may have looked and decided that the paperwork isn't worth the money. A payment is not promised: Congress funds only part of the formula. So: "could ask", never "lost", "missed", "failed to apply" or "owed".

## Result (12:28 AM, December 30, 2026)

The second source turned out to be the best one: the Education Department's own table of every application and payment, fiscal 2021 to 2028.

82 districts have 800 or more children under 18 in public housing. 39 were paid at least once for fiscal 2023 to 2026, 43 were not (64,618 children), and 39 of the 43 aren't in the table at all since 2021. Between 600 and 799 children: 35 districts, 28 of them without a payment.

- A failed: no Connecticut district is a candidate. Hartford has 438 such children, Norwalk 406.
- B failed: 43 districts, not 60.
- C held, just: 39 of 82 were paid (48%).
- D failed: New Haven has 524 children in the layer and was paid until 2024. It is probably near the line of 400 pupils.

Found on the way: five large districts were paid in 2023 or 2024 and for neither 2025 nor 2026.

**Second count (G291, blind): the same numbers in every line.** 20 districts without the extra payment for disabled children of military or tribal families got a middle value of $62 per public housing child for 2024, from $22 to $155. So this is about tens or a few hundred thousand dollars a year per district. The pot is fixed by Congress, so a new district takes a small share from the others.

**Answer of the program office, December 30, 2026:** it's a yearly grant, not an entitlement; a district has to survey its children and apply every year; the eight districts we named had not applied. We didn't ask about the other 35 one by one.

Wording: "could ask", "shows no payment". Not "owed", not "eligible", not "never applied" (the table starts in 2021).
