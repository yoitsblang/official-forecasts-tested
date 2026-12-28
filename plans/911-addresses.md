# F392. Which real places are missing from Connecticut's published 9-1-1 address list? (plan written December 27, 2026, before the count)
How it came up: F391 used the list to check addresses, and large apartment buildings in New Haven and New London were not on it.
Data: "Connecticut 9-1-1 Address Points" (data.ct.gov m6xx-nb28, state emergency telecommunications division, file of October 23, 2026, 1,197,720 points; its own text: "used for locating 9-1-1 calls"). Real places from other official lists: public and private schools (education directory), nursing homes and hospitals (CMS), licensed child care, and every property record with a dwelling (2025 property file).
## Rules
A place is ON the list if its house number and street are there in the same town or zip code (spelling differences up to 0.82 similarity, directions and street types ignored). OFF if the street is there and the number is not, or the street is not there. Places without a house number, post boxes and crossroads are not counted. For places with coordinates: distance to the nearest point, so "another number at the same spot" (within 75 m) is told apart from "nothing there".
Main number: share OFF for each group; for homes by town, and the number of flats in buildings of 20 or more flats that are OFF.
Control: the same reader on addresses taken from the list itself (must be over 99% ON) and with the house number raised by 1000 (must be nearly 0% ON).
Thirty OFF places are looked at by hand (other official source or map) before anything is said.
## Limits
The published file may be older or thinner than what the call centres use: that has to be asked, not assumed. No claim that a call goes wrong. If it holds: a note to the state division (DESPP), then public by town and kind of place; no private home named.

## Reader fixed after the first look (December 27, 2026)
First pass: schools 24% OFF, day-care centres 23%, homes 6.9%. Reading 40 of them showed false OFFs where the mailing village is not the town (Danielson, Stafford Springs). Now: a zip code also opens every town that holds at least 1% of its points; with coordinates, the same number and street within 2 km counts as ON. The headline counts only "street on the list, number not".

## Result (December 27, 2026)
Schools 214 of 1,006 with the number missing (21.3%), child care centres 261 of 1,364 (19.1%), hospitals 3 of 27, apartment buildings of 20 or more homes 104 of 1,010 (Stamford 25 of 98), home addresses 3.3%. Blind second count G205: 21.0%, 18.8%, the same three hospitals, 104 of 1,019, the same 25 in Stamford. HOLDS as "not listed under the official number". Its cautions: 7 to 10 of 25 schools are probably there under another number; 7 of the 25 Stamford buildings have a possible stand-in; 66 Summer and 1011 Washington are probably one building; no dates on 54% of the points; condos are hard to read, so no claim on them. Public as finding 72.
