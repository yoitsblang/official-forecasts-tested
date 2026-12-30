# "The difference divides by 9, so two digits are switched": right less than half the time

**Finished December 30, 2026.** A list of amounts and its total don't match. Bookkeepers have old tricks for that. The best known says that if the difference divides by 9, two digits were switched somewhere. The tricks are [taught](https://www.accountingtools.com/articles/transposition-error) [everywhere](https://smallbusiness.chron.com/error-unadjusted-trial-balance-41139.html), but we didn't find a count of how often they're right. So we made one.

![How often each trick points at the right mistake](img/adding-up-tricks.png)

## The test

We took real lists: bills paid by Connecticut's state agencies and the invoices of a British gift wholesaler. In each list we made exactly one mistake and looked at the difference it left. Eight kinds of mistakes were equally common, and in one list in nine the difference was random. That makes 18,000 lists that no setting had been tried on.

| If the difference... | then look for | Right |
|---|---|---|
| is the same as one of the lines | a line left out or counted twice | 91% |
| is exactly twice one of the lines | a minus that should be a plus | 78% |
| divides by 9 | two switched digits | **47%** |
| divides by 9, and the answer is one digit followed by zeros | two switched digits next to each other | **93%** |

## Why "divides by 9" misleads

Switching two digits always leaves a difference that divides by 9. That part of the trick is true. But a decimal point in the wrong place nearly always does so too: $1,234.00 typed as $123.40 is off by $1,110.60, and that's 9 times $123.40. One random difference in ten also divides by 9.

**One more step makes the trick twice as good.** Count the difference in cents, divide by 9, and look at the answer. If it's a single digit with only zeros behind it, such as 4, 70 or 5,000, two neighboring digits were switched in 93 of 100 cases. It even tells you which digits: their difference is that single digit. If the answer looks like an ordinary amount, look for that amount with its decimal point moved.

Example: the difference is $450.00. That's 45,000 cents, and 45,000 divided by 9 is 5,000. So two neighboring digits that are 5 apart were switched in the hundreds and tens, like $1,274 and $1,724.

## What this doesn't show

- Nobody knows how common each mistake is in real books. We made them equally common. Where decimal points rarely slip, "divides by 9" does better.
- Each list had one mistake. With two at once, every trick can mislead.
- One wrong digit is the hardest case. In a long list almost any difference can be explained by a wrong digit somewhere.

A second count with its own program got the same picture: 52% and 42% for "divides by 9" in the two sources (ours 51% and 43%), and 94% and 93% for the sharper trick (ours 93% and 93%). The table of tricks was made after the test lists had been opened, so the second count matters here.

Data: [Connecticut's checkbook](https://data.ct.gov/d/ajdm-rvz7) and [Online Retail](https://archive.ics.uci.edu/dataset/352/online+retail) (UCI Machine Learning Repository, CC BY 4.0). Plan with our guesses: [addup.md](../plans/addup.md).
