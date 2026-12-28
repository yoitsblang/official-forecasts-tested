# F425. Which federal money for Connecticut's public bodies is close to lapsing, or has lapsed?

Written December 28, 2026, 3:26 PM, before any amount was looked at.

**Sources.** (a) USAspending: grants to Connecticut public bodies, amount promised (obligated), amount paid out (outlays), end date. (b) The Federal Highway Administration's yearly list of old earmarks with money never committed. (c) EPA's tables of lead pipe and drinking water money by state, including the money taken back and handed to other states.
Whichever of these isn't clean enough is dropped, with the reason.

**Questions**
1. Which grants to Connecticut public bodies end within 12 months (by December 28, 2027) with a large share not paid out?
2. Which ended already with money left?
3. How does Connecticut compare with other states on the same measure?
4. Anything for Stamford?

**Rules set before looking**
- Grants only, no loans, no direct payments to people, no insurance. New awards from October 1, 2020 on, because outlays are often missing before. An award without any outlay figure is "not reported", never zero.
- Public bodies only (state, county, city, township, special district, school district, public housing authority, public college). Private recipients are not listed.
- Before a gap is called idle: take grants whose end date passed 12 to 36 months ago. How often is 25% or more still unpaid today, by agency? How often was the end date extended?
- A grant counts as "worth asking about" only with at least $250,000 and 50% unpaid.
- Unpaid isn't lost: states pay first and are paid back later.

**Guess.** Among grants that ended 12 to 36 months ago, fewer than 10% have a quarter or more unpaid. Connecticut is in the middle third of the states. On the earmark list Connecticut has 10 to 40 lines worth $5 million to $40 million. Connecticut isn't among the states whose 2022 lead pipe money was taken back.

## Result (December 28, 2026, 3:40 PM)

Counted by `python -m augur.idlegrants report`, numbers in `audit.json`.

**The guess against the count**
- Grants that ended 12 to 36 months ago with a quarter or more unpaid: 96 of 823 (11.7%), so the guess (under 10%) was wrong. Without FEMA 54 of 735 (7.3%); FEMA alone 42 of 88.
- Old earmarks: 68 lines, not 10 to 40. $29.5 million, inside the guess. 30 of the 68 are 10.14% leftovers ($5.2 million).
- Place among the states: 17th of the 56 entries (states and territories) by dollars left on old earmarks. The top third, not the middle.
- Lead pipe money: Connecticut $0 in the May 2026 table of money handed on. That table doesn't show who lost money, so the question stays open.

**Kept:** the highway earmark lists (three dates, law text).
**Dropped as proof of idle money:** USAspending payouts. The state's own report shows at least $49.4 million spent from the Capital Projects Fund by June 30, 2026, while USAspending shows $38.8 million paid through September 2026. The end date there (December 31, 2026) is also out of date: Treasury moved it to December 31, 2027.
**Couldn't be read:** transit lapses and the FY2026 highway list (the sites refuse automated reading). HUD's lists were not looked at.

**Second count (G229).** A fresh helper with only the three lists and the rules found the same totals, lines and places. Corrected through it: the 10.14% leftovers are the part that Congress never gave permission to spend, so they aren't idle money.
