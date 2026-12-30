# How much of their savings did Connecticut towns need in the last recession?

**Found December 30, 2026.** Every spring, towns argue about how much money to keep in reserve. The finance officers' association [says](https://www.gfoa.org/materials/fund-balance-guidelines-for-the-general-fund) at least two months of spending, which is about 17% of a year. We wanted to see what towns really used. So we took the state's yearbooks for all 169 Connecticut towns, 2003 to 2023, and measured how deep each reserve fell.

**In the years around the 2008 recession, 138 of the 169 towns never drew out more than 5% of a year's spending within three years. Nine in ten stayed within 7.4%. In fiscal 2023 the middle town held 19.4%.**

![What the middle town holds, against what nine in ten towns drew out in the recession](img/town-reserves.png)

## The reserves have grown a lot

| Fiscal year | All towns together | Share of a year's spending |
|---|---|---|
| 2007 | $1.08 billion | 9.5% |
| 2010 | $1.06 billion | 8.1% |
| 2019 | $1.98 billion | 12.9% |
| 2023 | $2.77 billion | 16.1% |

Stamford went from 1.3% in 2010 to 11.5% in 2023. That's a big climb, and still less than most towns hold: 143 of the 169 have a larger share.

In 2023, 105 towns held more than two months of spending. Together they had $461 million above that line. 64 towns were below it.

## Why a calm decade misleads

We first measured the years 2014 to 2019. By that measure 2.7% was enough for nine in ten cases. Then we tried the same number on the recession years, and it covered only 76% of the cases. Anyone who plans a reserve from the last ten years alone will plan too little.

## If you go to budget meetings

1. Look up your town in the [state's table](https://data.ct.gov/d/ej6f-y2wf). Divide "total fund balance" by "total expenditures and other".
2. Ask what the reserve is for. A roof, a storm, a slow tax year and a good credit rating are all good answers, and each needs a different amount.
3. Ask what the town did in 2008 to 2012. Did it draw on the reserve, raise taxes or cut?

## What this doesn't show

- **It doesn't show that towns hold too much.** Towns also raised taxes and cut spending to protect their reserves in the recession. Without that the falls would have been deeper.
- For some towns it was still a big hit. In one case in ten the town lost more than 41% of what it had saved.
- A large part of a balance can already be promised, for next year's budget or a building. We counted the whole balance.
- A better reserve can bring a better credit rating, and that makes borrowing cheaper. We didn't measure it.
- The accounting rules changed in 2011, and some funds were folded in. Leaving those years out makes the falls slightly smaller.
- 2023 is the newest year with all towns. Regional school districts keep their own reserves and aren't in here.

## How we did it

The figures for 2003 to 2013 come from three yearbooks ([2003 to 2007](https://portal.ct.gov/-/media/opm/igpp/munfinsr/fi200307finalpdf.pdf), [2006 to 2010](https://portal.ct.gov/-/media/opm/igpp/munfinsr/fi2006201012911v2with11012changespdf.pdf), [2009 to 2013](https://portal.ct.gov/-/media/opm/igpp/munfinsr/fi20092013asof2315pdf.pdf)), the later ones from the state's open table. A fall is the deepest point of the balance in the three years after a start year, divided by the start year's spending. The recession starts are 2007, 2008 and 2009, and for each town the worst of the three counts.

Six guesses were written down before the numbers were read. Five held. One was wrong: towns that had drawn on their reserve before were less likely to do it again, not more.

A separate AI agent counted everything again from the rules alone and got the same figures. It also stopped a sentence of ours. We'd written that nine in ten towns stayed within 5%, but that was nine in ten *cases*, with three per town. Counted by town it's eight in ten.

The plan is in [`plans/town-reserves.md`](../plans/town-reserves.md), the code in `code/augur/townreserve.py`.
