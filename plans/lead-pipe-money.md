# F446. How much of the lead pipe money has been paid out, state by state? (rules written December 28, 2026, before any payment was pulled)

The infrastructure law of 2021 gave the states five yearly rounds of money to dig up lead water pipes, about $15 billion. It runs through each state's drinking water loan fund (assistance listing 66.468). The last round was announced in May 2026.

**Seen before writing:** the paid and unpaid sums of two Connecticut grants under this listing ($28.65 million and $7.64 million with nothing paid by September 30, 2026), without knowing which kind of grant they are. No other state.

**Data:** USAspending, all grants of listing 66.468 signed since January 2022 that carry infrastructure law money, payments up to September 30, 2026. EPA's yearly tables of what each state was given. EPA's count of lead pipes by state.

**Rules**
1. A lead grant = the description names lead service lines. Grants whose description doesn't say what they are for are listed apart and looked up one by one if they belong to Connecticut or to the ten largest.
2. By state and year of the grant: promised, paid, share. Same for the other two kinds of infrastructure law money in the same fund (general, and new pollutants such as PFAS), as a yardstick.
3. Age matters: shares are compared only between grants of the same age.
4. A state that took no lead money, or gave a part back, is shown as such, with EPA's own table as the source.
5. Lead pipes per state (EPA's 2025 count or newer) next to money unpaid.
6. Before anything is said about Connecticut: the state's own yearly plan for the fund, and the grant's own record.

**Guesses**
1. Under 35% of all lead grants signed 2022 to 2024 has been paid by September 30, 2026.
2. Lead money moves slower than general money of the same year in at least two thirds of the states.
3. At least eight states with a lead grant two years old or older have been paid nothing on it.
4. Connecticut is below the national share.

**Not shown:** loans already promised to towns. In this fund money is paid when the work is billed, so "not paid" is not "not promised". No town, firm or person is named for being late without its own document.

## Added at about 10:30 PM the same evening, after the sums by state were seen

Looking for earlier work I found a public statement by the head of EPA of November 25, 2025: Massachusetts had spent "zero" of the "$155+ million" in lead pipe money it had received since the start of fiscal 2023. The sums by state had already shown me that Massachusetts was not at zero in September 2026, and I had looked at the monthly payments of its three lead grants before writing this. So this part is a check of a statement, not a blind test.

7. The monthly payment records (USAspending, `awards/funding`) are pulled for every infrastructure grant of the listing. Within a fiscal year the payments are running totals, so paid by a date = the last figure of each finished year plus the running figure of the open year.
8. For every state: lead grants signed and paid by September 30, 2025, the last month before the statement with a finished federal year. Which states really stood at zero then?
9. Massachusetts: the three grants, each reading of "since the start of fiscal 2023" (with and without the grant of August 2022), and a second source that is not USAspending.
10. "Paid" means drawn from the Treasury by the state. That is what the word "spent" can fairly be tested against; it isn't proof that a pipe was replaced.

## Result (December 28, 2026, about 11 PM)

First count and blind second count agree to the cent. Lead grants signed 2022 to 2024: $5,660,037,842.87 promised, $1,797,830,710.58 paid (31.76%); general grants of the same years 74.23%; lead slower in 45 of 51 places. Massachusetts: $52,918,641.19 paid by September 30, 2025. No payment on record by that day: Iowa, North Carolina, Nevada. Guess 1 holds, 2 holds, 3 holds grant by grant (19 places) and fails for whole states (Nevada only), 4 fails (Connecticut 53%).
