# Half a year before the deadline, 119 of Connecticut's 169 towns use a .gov website

**Counted December 29 and 30, 2026.** A new law gives every Connecticut town until July 1, 2027 to move its website to a .gov address. Only governments can register one, so residents can trust what stands behind it.

**144 of the 169 towns own a .gov address today, and 119 show their website there. Fifty towns still have a step to take. No one is late.**

![Towns with a .gov address since January 2024, and where the 169 towns stand now](img/dotgov-towns.png)

## Where the towns stand

| | Towns |
|---|---|
| Own a .gov address and show the town website there | 119 |
| Own one, but it shows no town website of its own yet | 25 |
| Own none | 25 |

[The law](https://www.cga.ct.gov/2026/sup/chap_097.htm#sec_7-101b) asks a town to register the address, keep a website there from July 1, 2027, and either send its old web address to the new one or stop using it.

In January 2024, 91 towns owned a .gov address. A year later it was 105, at the start of 2026 it was 126, and now it is 144. If the pace of the last months simply goes on, about 151 towns will have one by the deadline. People often move when a deadline gets close, so our forecast is 154. We sealed it on December 30 and will check it in July 2027.

## Why an old address is worth keeping

The law lets a town stop using its old address. That is where a problem can start. Once a town gives a web name up, anyone can register it, and old links and old e-mails still lead there.

We found three former town addresses in Connecticut that belong to somebody else now. One opens a betting page, one an advertising page in another language, and one the parking page of a domain company. All three are set up to receive e-mail. We didn't test whether a mailbox really takes messages. Public pages still linked to all three. We told the towns or the offices whose pages had the links, and we don't name the towns here.

Keeping an old name usually costs little a year. The town can let it send visitors to the new address, and nobody else can use it.

## What this doesn't show

- Fifteen to nineteen town sites turn automated visitors away. We counted them as in use because a site answers at the .gov address.
- A few addresses that gave no answer may only have been out of reach from our connection.
- One small town's only .gov address belongs to its emergency office. We counted it as the town's.
- [A state paper from 2025](https://www.cga.ct.gov/2025/FC/PDF/2025SB-01189-R000028-FC.PDF) said 113 towns had no .gov address. By the federal list it was 55 to 64 between January and May of that year. The paper may have counted websites in use, not registered names.

## How we did it

We matched the [federal list of .gov addresses](https://github.com/cisagov/dotgov-data) with the 169 towns and opened the front page of each address. A separate AI agent did the same from the rules alone, without seeing our numbers. It got 144, 119, 25 and 25 as well.

Two guesses were written down first. We expected at least 15 towns with an address and no website there, and there were 25. We also expected at least ten towns that still show an old site beside the new one. That was wrong: we found about four. Most old addresses already send people on.

The plan is in [`plans/dotgov.md`](../plans/dotgov.md).
