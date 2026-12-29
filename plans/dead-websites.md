# F503. How many local businesses have a front door on the web that doesn't open?

Plan written 02:32 PM, December 29, 2026, before any site was checked.

**Why.** A shop whose website is dead, shows a safety warning or can't be read on a phone loses customers and may not know it. The fix is cheap, and the proof takes one click.

**Data.** Overture Maps places, release of December 16, 2026 (open data): name, kind, address, website. Stamford ZIP codes 06901 to 06907, confidence above 0.7, not marked closed, no chain brand. Own web address only (no Facebook, booking or directory pages).

**Check.** One visit to each home page, as a normal reader would do, plus the public address and mail records of the domain. A failed one is tried again later through a second name server. Classes: (1) name no longer exists, (2) name exists, nothing answers, (3) error page, (4) for sale or placeholder page, (5) safety warning (certificate expired or for another name) or no secure version, (6) opens, but no phone layout, (7) fine, (8) refuses robots or unclear: not counted as a fault.

Guesses:
A. At least 8 in 100 are dead (classes 1 to 4).
B. At least 5 in 100 of the rest show a safety warning or have no secure version.
C. At least 8 in 100 of those that open have no phone layout.
D. At least half of the domains that get mail don't tell other mail systems to block forged mail (DMARC missing or only watching).
E. Of the dead ones, at least half belong to a firm that still looks alive (state register: active).

**Limits.** The place file can hold old web addresses while the shop has a new one; then the shop is fine and its map entry is wrong. That is a finding for the shop too, but another one. Names stay private. Nobody is contacted.

## Result (05:44 PM, December 29, 2026)

Stamford first: 6,979 firms, 3,983 checkable addresses, 17.5% dead. Then all of Connecticut by the same rules: 70,419 addresses, 63,298 checkable, 14,697 dead (23.2%), 826 now gambling or adult pages (1.3%), 3,306 open with a safety problem (5.2%). 8,787 names no longer exist, 7,349 of them free to register.

A held (23.2 in 100), B held (6.9% of those that open), C missed (4.9%), D held (50.4% of Stamford domains don't ask for forged mail to be stopped), E missed statewide (40% of dead addresses belong to an active company).

Second count (blind, own program): dead 25.7% (23.4 to 28.2) on a random part, 95.6% of addresses in the same class, 69 of 71 takeovers shared.

(Two remarks in the first plan about offering repairs were left out here. They changed nothing in the rules.)
