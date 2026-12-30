# Signposts in Connecticut's law book that point to the wrong place

**Found December 30, 2026.** A law often says "as defined in section so-and-so" instead of repeating itself. Connecticut's General Statutes do that tens of thousands of times. We had a program follow every one of those signposts and see whether the place it names exists.

**There are 71,943 signposts in 15,842 sections. Almost all of them work. We found 60 that name the wrong place, and lawmakers had already dealt with six of them in 2026. The other 54 are still there.**

![Six of the 54 signposts, what is printed and what was probably meant](img/law-signposts.png)

## What goes wrong

| Kind | Still open | Example |
|---|---|---|
| The number doesn't fit | 34 | [Section 8-37r](https://www.cga.ct.gov/current/pub/chap_127c.htm#sec_8-37r) takes its meaning of "dwelling unit" from section 47-1, which is about land grants from colonial times. The definition is in 47a-1. |
| The section moved, the old number stayed | 12 | Four sections still send the reader to 10a-142 for campus police. It became 10a-156b. |
| The letters of the paragraphs changed | 8 | [Section 16-50v](https://www.cga.ct.gov/current/pub/chap_277a.htm#sec_16-50v) points to paragraph (d) of 16-50n for consultants. Since a change in 1989 that is paragraph (e). |

Many are one slip of a finger. Nine lost or gained a single letter "a". Two have the digit 1 where a small letter l belongs, so 23-65l became 23-651.

One stands in a law on reporting child abuse. [Section 17a-101i](https://www.cga.ct.gov/current/pub/chap_319a.htm#sec_17a-101i) lists the crimes it covers and starts with "53-70". No such section is in force. Sexual assault in the first degree is 53a-70, and the numbers right after it in the list all start with 53a. It was typed that way in a 2015 act that has the right number in other places.

## Does it matter?

Mostly to people who look things up. A tenant, a teacher or a small firm that follows the printed number lands in the wrong place or nowhere. **It doesn't mean a law is invalid or that anybody can get around it.** Courts look at what a law plainly means. We aren't lawyers, and this isn't legal advice.

It also isn't a sign of a badly kept book. Fewer than one signpost in a thousand is on our list. The Legislative Commissioners' Office cleans up slips like these in regular technical acts. Those acts were also a good test for us. The 2026 acts repaired five signposts on our list. Four times they put in exactly the number we had worked out, and the fifth now points to a newer law. We've sent the office the open ones.

## What this doesn't show

- 60 is a lower limit. When we planted 100 mistyped numbers, the program caught 70. Most of the others had landed on another section that exists.
- More signposts lead to repealed sections than the ones we list. Some of those are right, because the sentence is about the past. We only count the ones where two readers agreed.
- For five of the 54 the right place is our best guess.
- We read the web edition, revised to January 1, 2025, with the 2026 Supplement, and then checked the acts of 2026. The next edition may have repaired more.

## How we did it

The rules were fixed on the first twelve titles of the book and then used once on all the others. Six guesses were written down before that. Four held. Two were wrong: we expected 50 signposts to missing paragraphs and there were 33, and a test that looks for definitions found fewer real slips than we thought.

A separate AI agent then got 65 of our cases mixed with 25 good signposts, without knowing which was which. It passed all 25 good ones. Of our 65 it agreed with 60, called three fine and two unclear. Only the 60 are counted here.

The plan is in [`plans/law-signposts.md`](../plans/law-signposts.md), the code in `code/augur/deadlaw.py`. Sources: the [General Statutes](https://www.cga.ct.gov/current/pub/titles.htm), the [2026 Supplement](https://www.cga.ct.gov/2026/sup/titles.htm) and the [list of sections changed in 2026](https://www.cga.ct.gov/lco/pdfs/2026/RT3sar.pdf).
