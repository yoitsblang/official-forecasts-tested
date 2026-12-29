# F468: can anybody send e-mail in a Connecticut town's name?

Written December 29, 2026, before any of the look-ups.

## Question
A public setting called DMARC tells other mail systems what to do with a message that pretends to come from an address: nothing, put it in junk, or refuse it. Without it, a fake "tax bill" from a town's own address may land in the inbox. How many of the 169 towns have it switched on?

## Data
Mail addresses that the state lists for each town's tax collector (OPM tax collector list), assessor list where that is missing. The settings are public DNS records, read once through public resolvers. No mail is sent, no system of a town is touched.

## Rules
1. One main domain per town: the domain of the tax collector's address. Private mail providers (gmail, yahoo and so on) are a group of their own.
2. Record = TXT record at _dmarc.<domain> that starts with v=DMARC1. If missing, the parent domain's record counts.
3. Four groups: no record; p=none (watch only); p=quarantine; p=reject. A pct below 100 is noted.
4. Second look-up through another resolver; a difference is looked at by hand.
5. Public text gives totals only. No town is named as open.

## Guesses before looking
- At least a quarter of the towns have no record.
- Fewer than half are at quarantine or reject.
- Towns with a .gov domain are at quarantine or reject at least 1.3 times as often as the others.

## Results (December 29, 2026)
Second count by a helper that saw only the rules; both agree town by town. No setting 58, watch only 40, a part 7, junk 45, refuse 19. So 98 of 169 ask for nothing to be stopped, 64 are fully on. Towns with .gov: 39 of 93 fully on; the others: 25 of 76.

Guess 1 (at least a quarter without a record) held: 34%. Guess 2 (fewer than half at junk or refuse) held: 38%. Guess 3 (.gov at least 1.3 times as often) failed narrowly: 1.27.

A first run gave 39 towns as watching only. One town has the setting on junk for 0% of the fakes, which stops nothing, so it belongs there too. Twelve towns use two addresses; with the other one 97 are open. Two towns' collectors use a neighbour's address; the town's own was taken.
