# Cold medicine shows which state paid its drugstores late

**In plain words.** Every winter people buy cough and cold medicine. In a file of what Medicaid paid for, that winter peak should show up in winter. But for prescriptions the state pays for directly, the federal file counts a prescription when the state **paid** for it, not when somebody picked it up. So if a state pays its drugstores two months late, its winter comes two months late.

That means you can read how far behind a state is on its bills from a file that has no payment dates in it. We tried it on 35 years of the [federal drug file](https://data.medicaid.gov/dataset/737f7186-b4d5-5272-a997-0ee94f4d4c3b), with every medicine that has a season, not just cold medicine.

![Days later than the middle state, by year; and the same number against a survey of drugstores in 2006](img/pay-clock.png)

**What came out: Illinois.** It runs with the other states in the late 1990s. It starts slipping in 2000, and from 2008 to 2011 its seasons come about 40 days later than in the middle state. By 2013 it's back with the rest. That fits what was going on. Illinois got into deep money trouble and let its bills wait:
- The state's own [auditor](https://auditor.illinois.gov/Audit-Reports/Performance-Special-Multi/Performance-Audits/FY07-HFS-Prompt-Pay-Mgmt-Full.pdf) says drugstores' bills were held for 50 days in the 2007 budget year.
- [In 2003](https://www.stlpr.org/other/2003-07-29/some-pharmacists-stop-accepting-new-medicaid-customers) some drugstores stopped taking new Medicaid customers.
- [In 2009](https://www.nprillinois.org/2009-10-01/pay-delay-despite-receiving-extra-federal-funds-illinois-budget-banks-on-delaying-payments) the budget was built on paying late.

Hawaii comes out late too, about 35 days in the later 1990s.

**How we tested it**
- We took states that were on time, made them late on the computer, and checked if the clock saw it. It does, but it reads a bit short: a delay of 91 days comes back as about 80.
- In 2006 a [survey](https://mpi-group.com/wp-content/uploads/2012/05/CostofDispensingStudy_GT.pdf) asked drugstores how long each state's Medicaid takes to pay. We wrote down how we'd compare before we opened its table. The order of the 44 states fits well: 0.59, where 1 is a perfect match and 0 is luck. Without Illinois it's still 0.56.
- A second program, written from the rules alone, found the same late states and the same years for Illinois.

**Where it falls short**
- A [second survey](https://hfs.illinois.gov/content/dam/soi/en/web/hfs/sitecollectiondocuments/reference1thecostofdispensingstudyccpa.pdf), from 2013, fits only weakly (0.35), and not at all if you use the middle answer instead of the average. By then Illinois had caught up and there was less to see.
- It's good for big delays. Differences under about 25 days can come from other things, like who is in the program. In a part of the file where payment dates play no role, states still differ by up to about 30 days, and the gaps stay about the same.
- So don't read it as "this state paid in 43 days". It says a state's seasons moved, and when.
- From 2015 to 2018 Illinois reads earlier than the others. Paying fast can't explain all of that, and we don't know what does.
- It can't see 2005 or 2020. The new drug plan for older people and the pandemic moved everything at once.
- Three of our guesses about it were wrong or half right. They're in the rules.

We searched and didn't find anyone who used seasons to read how late a government pays. There may be someone.

**Why it's useful.** Most states don't publish how late they pay. This works on any file that counts things when they're paid, for anything with a season.

One thing nearly fooled us. The file has [broken lines worth $190 billion](210-drug-billions.md), and they pulled the clock off in some of the years before 2007. This is the count with those lines repaired.

Code: [seasonclock.py](../code/augur/seasonclock.py), rules, guesses and all results: [seasonclock.md](../plans/seasonclock.md), numbers for every state: [seasonclock_clock.csv](../results/seasonclock_clock.csv).
