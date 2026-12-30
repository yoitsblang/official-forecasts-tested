# Your bill died in Hartford. What are the odds it comes back as law next year?

![Share of dead Connecticut bills whose text was law a year later](img/dead-bills.png)

**In plain words.** Most bills that a committee of the Connecticut legislature sends on still die at the end of the session. But a dead bill isn't always gone: its text can return the next year under a new number, or tucked inside a bigger act. We compared the words of every bill that got a printed file copy with the words of every act that followed. Of the bills that died between 2022 and 2025, **about one in thirteen was law a year later.** If the bill had already passed the House or the Senate, it was **one in five.** If it had passed neither, one in twenty.

## What to do with this

1. **Look first whether it really died.** About one in four "dead" bills had at least half of its text in another act of the same year. Search the new acts for a phrase from your bill before you start over.
2. **Look up whether it passed one chamber.** The bill's page on [cga.ct.gov](https://www.cga.ct.gov) shows the votes. It is the clearest signal we found.
3. **The next session is the main chance.** Among bills from 2011 to 2021 that had passed one chamber, 18% were law after one year, 21% after two and 25% after five.

## What we counted

Bills that died, had enough new text to compare, and weren't already in an act:

| | Dead bills | Law a year later | Share |
|---|---|---|---|
| Had passed one chamber | 241 | 49 | 20% |
| Had passed neither | 972 | 46 | 5% |
| All, sessions of 2022 to 2025 | 1,213 | 95 | 8% |

"Law a year later" means that at least half of the bill's new wording, cut into runs of eight words, stands in one single act of the next year. The share differs a lot by year: from 5% for bills of 2023 to 13% for bills of 2024.

Three examples:
- A 2024 bill to license lactation consultants (HB 5318) passed the House and died. Its text came back in 2025 inside [Public Act 25-168](https://www.cga.ct.gov/2025/ACT/PA/PDF/2025PA-00168-R00HB-07287-PA.PDF), a very long act on many subjects.
- A 2022 bill for a working group on eel grass (SB 242) returned in 2023 as Special Act 23-7.
- A 2025 bill on digital maps of schools for emergency crews (SB 1382) returned in 2026 as Public Act 26-116.

## Where we were wrong

We wrote down five guesses before looking. Three held. Two didn't:
- We built a model that also looks at the committee, the length, earlier tries and the votes. On the four test years it did **no better than a simple table** with a few rows. So the table makes our forecast.
- We guessed that at least 25% of the model's 50 best candidates each year would return. It was 19.5%.

## How we tried to break it

- A second reader, given only the rules and the raw files, wrote a new program. It found 96 of 1,193 (8%), with the same 20% and 5%.
- Changing the rule doesn't change the picture. With longer or shorter runs of words, or with common sentences taken out, 7% to 9% came back, and bills that had passed one chamber always did so about four to five times as often. Against laws made three or four years later, new matches were rare: 1% to 2%.
- We read 30 matches side by side. 28 were the same rule. Two were false: short bills asking for "a study" that share only the standard wording for a report. The second reader found the same fault. Leaving out all four short study bills changes little: 91 of 1,202 (8%), again with 20% and 4%.

## Our forecast for 2027

278 bills that died in 2026 are on [our list](../results/deadbills_sealed_F603_2027.csv), each with its chance. Together we expect about 19 of them to be law by the end of the 2027 regular session. The list was fixed on December 30, 2026, a week before the session opens. We'll score it in summer 2027.

## What this does not show

- The same words coming back doesn't tell why, or who deserves the credit.
- A bill rewritten from scratch counts as gone, even if the idea became law.
- Votes that the House takes on a whole list of bills at once have no roll call of their own in the files. Some bills that passed that way are counted as "passed neither".
- We left out bills of 2019 and 2020, because the pandemic cut the 2020 session short.
- A chance isn't a judgment about whether a bill is good.

**A note on the source.** On December 30, 2026 the legislature's download archive had the 2025 file copies in its folder for 2026. The right 2026 files are on the website itself, and we used those.

**How it was done.** The texts are from the legislature's [public download archive](https://www.cga.ct.gov/asp/menu/legdownload.asp). Others have [predicted which state bills reach the floor](https://aclanthology.org/C18-1013/). We looked for a count like this one and didn't find any, but we may have missed it. The [plan](../plans/deadbills.md) and the [program](../code/augur/deadbills_table.py) are in this repository.
