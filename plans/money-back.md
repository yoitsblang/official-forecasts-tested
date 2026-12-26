# F330: you complain to the federal consumer agency about a bank, card or loan. Does money come back? (registered December 26, 2026)

Seen before this plan: file structure, counts by product, company and month, and the yearly totals of the answers (about one complaint in ten closed "with monetary relief"). NOT seen: which companies, issues or people get money.
Use: a complaint is free. The chance says when it is worth filing, and which companies pay.
Data: CFPB complaint database, file of December 26, 2026, without credit reporting and debt collection (almost never money). Complaint texts are no longer in the file.
Outcome: "Closed with monetary relief" (the company says it; the amount is not in the file). Out: "In progress". "Untimely response" counts as no money.
Known when filing: product, sub-product, issue, sub-issue, company, state, tags (older American, servicemember), way of filing, month; and the past record of that company, issue and pair up to 60 days before (answers take up to 60 days).
Practice: complaints of 2025 (learn before). Exam, once: January 1 to August 31, 2026 (answers final by now).
Forecasts: (t) table: company-and-issue rate of the last 12 months pulled toward the company's and the issue's rate; (g) boosted trees. Rivals: overall rate of the product; rate of the company; rate of the issue.
Claims are added after practice and before the exam, in this file.
Then a blind second count of the shares.
Limits known now: people who complain are not all alike; a company may pay without saying so; relief can be small.

## After practice (2025: 309,948 complaints, 7.9% paid), before the exam (written December 26, 2026)
Changed in practice: credit-report issues filed under a bank product are dropped; the trees also see the last 90 days and whether the company is being flooded with complaints.
Practice: error per complaint (log loss) product rate 0.2602, issue rate 0.2540, company rate 0.2150, table 0.2133, trees 0.2124. Honest up to 30%; above that too high (0.39 said 0.33 came, 0.58 said 0.29 came), because of one flood at Navy Federal in January 2025.
Like for like = every company weighted to the same mix of issues and sub-issues.
Claims for January 1 to August 31, 2026 (trees = the forecast; companies = those with 600 or more complaints about the product in the exam window):
1. The company matters more than the problem: the company rate has a lower error than the issue rate, by 8% or more.
2. The forecast's error is at least 10% below the issue rate's, and below the company rate's (any amount).
3. Bands up to 30%: said and came within 4 points in each.
4. Bank accounts, like for like: the best-paying company pays at least 10 times as often as Capital One.
5. The order repeats: rank correlation of like-for-like shares, 2025 against 2026, 0.7 or more for bank accounts and for cards.
6. Bank of America pays 25% or more on bank accounts; Capital One under 4%; Block (Cash App) under 1%.
7. Cards: "fees or interest" 25% or more paid; "getting a credit card" under 4%.
8. Inside the same company and problem, phone against web, and older people against others, differ by less than 2 points (the raw gap for older people, 13 against 7.5%, is only about which companies they use).
9. When a company gets 2 or more times its usual number of complaints in the last 90 days, the table's forecast is too high.

## Exam (January 1 to August 31, 2026; opened once, December 26, 2026): 208,741 complaints, 10.7% paid. 8 of 9 claims held
1. Held: company rate 0.2772 against issue rate 0.3055 (9.3% lower error). 2. Held: forecast 0.2587, 15% below the issue rate, 7% below the company rate. 3. Held: every band up to 50% within 1.0 point. 4. Held: Bank of America 38.9% like for like, Capital One 2.9% (13 times). 5. Held: rank correlation 0.93 (19 companies, bank accounts) and 0.90 (16, cards). 6. Held: 38.7%, 2.8%, 0.1%. 7. Held: 29.0% and 2.1%. 8. Held: phone 11.5 against 12.2%, older 13.7 against 13.3%, inside the same company and problem.
9. FAILED: with a flood of complaints (2 times the usual or more) the table said 4.1% and 4.8% came: not too high.
Blind second count (Gemini G160, from the raw file and the written definitions only): the same 208,741 complaints and 10.73%, the same company shares; its own adjustment gives rank repeats of 0.95.
What it does not say: that a complaint causes the payment. Companies that pay may refund anyway; the amounts are not in the file; who complains differs by company.
