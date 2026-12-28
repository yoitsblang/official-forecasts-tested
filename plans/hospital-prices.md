# F401: what the same hospital service costs, by hospital, insurer and cash

Written December 28, 2026, before any price was looked at (only file sizes, header lines and column names were).

**Source.** The price files every US hospital must post (45 CFR 180.50), found through each hospital's `cms-hpt.txt`.
Only files that answer an ordinary automated request are read. A file behind a bot check is not worked around; it is listed as "not readable by a program".

**Known before.** National studies already found cash prices below insurer prices for a large share of services. So that by itself is no news. New here can only be: which hospitals, which services, how much, today.

**Rules**
1. Services: 20 common outpatient codes, fixed now: 70551, 70553, 72148, 73721, 74177, 70450, 71046, 76700, 77067, 77063, 45378, 45380, 43239, 80053, 80061, 85025, 84443, 83036, 99283, 99284.
2. A row counts if one of its codes is exactly the code (type CPT or HCPCS), the setting is outpatient or both, there is no modifier, and it is the facility's own charge (billing class facility, both or not given). Professional-only rows are left out.
3. Prices: gross, discounted cash, and negotiated dollar amount. Percentages and formulas are not turned into dollars; they are counted.
4. If one hospital has several rows for a code and payer plan, the median is taken and the number of rows kept. If the highest is over 3 times the lowest, the cell is marked "unclear" and leaves the comparisons.
5. Commercial plans only for "insured" prices. Medicare, Medicaid, exchange-with-Medicaid, workers' compensation and veterans plans are separated by plan name.
6. Main numbers: (a) share of hospital x code x commercial plan cells where cash is below the plan's price; (b) for the same insurer and code, highest divided by lowest hospital; (c) for each hospital, highest divided by lowest commercial plan.
7. Before anything is called an error of a hospital: look at the raw row, look for a second reading, and say "the file says".
8. A second count by a fresh helper from these rules (G208) before anything is public.

**Limits known now.** Doctor's bills can come on top. A plan's price is not what a patient pays. Cash prices can need an application. Files are dated April 1, 2026. Prices can be per unit or part of a package.

## Part B, written December 28, 2026, 5:15 AM: do the files contradict themselves?
Seen before writing this: Westchester Medical Center gives percentages such as 6500 for "percent of total billed charges". Nothing else was counted.
Each row of the whole file (all services) is tested. A test needs both numbers in the row.
P1 percentage over 100; P2 percentage over 1,000. M1 lowest price above highest price. M2 a plan's dollar price outside the row's own lowest-highest. Q1 10th percentile above 90th. Q2 the paid median outside 10th-90th.
C1 cash price above list price. N1 a negative price. A1 a percentage or formula given with neither a paid median nor a count. D1 file date older than 12 months.
Exact counts and one example each. A tolerance of 1 cent. Reported as "the file says"; the hospital's name may be given (public institutions, public files), never the attester's name.

## Part C, written December 28, 2026, 5:25 AM: what insurers really paid, across the country
**Why.** Since January 1, 2026 (enforced from April 1) hospitals must also post what insurers really paid: the middle amount, the 10th and 90th percentile and the number of claims, wherever the price is a percentage or a formula.
A search on December 28 found compliance counts (PatientRightsAdvocate.org, September 2026) and no test of these new numbers. Seen before writing this: the 13 files of parts A and B, and the lists of files (not the files) of 75 hospital groups, 1,397 files.

**Sample.** From each group's `cms-hpt.txt`, 3 files drawn at random (seed 401; all if fewer; the 13 files already seen are left out). A file that refuses automated reading, or is over 600 MB as sent, or 8 GB unpacked, is counted and left out. No block is worked around.
**Rows used.** Billing class not professional, no modifier, setting not inpatient only, a CPT or HCPCS code. "Commercial" = plan and payer name without: medicare, medicaid, advantage, managed care medicaid names (chip, husky, star, tenncare, badger, mychoice), workers, auto, tricare, veteran, va, champus, dual, senior, mcr, mcd, hmo snp, exchange kept.
"Paid" = the posted median, only with 11 or more claims (a range such as "1 through 10" is not used).

**Questions, each answered once**
- C1. Rows with a posted dollar price and a paid median: share where paid is within 10% of posted; share above twice; share below half. Per hospital, then the middle hospital.
- C2. Cash against insurance, only for scans and lab tests (codes 70000-89999), rows not priced as a case rate or per day: share where the posted cash price is lower than what the insurer really paid. Per hospital, then the middle hospital, and the share of hospitals where it is over a quarter and over half.
- C3. Emergency visit 99284: the paid median by hospital and insurer family (Aetna, Anthem and Blue Cross, Cigna, United): lowest and highest tenth of hospitals.
- C4. Contradictions of part B: share of hospitals with any percentage above 1,000; with any cash price above list price; with any other test hit.
- C5. How many hospitals give no paid number at all, though they price some rows by percentage or formula.
Uncertainty: hospital groups drawn again whole.
**What would make it wrong.** Paid amounts of a packaged visit sit on one line and look too high for that line (so C2 is kept to scans and labs, and both the median and the 10th percentile are shown). Files of one group are alike (so groups are drawn, not files). A cash price can need conditions.
**Check.** A second count by a fresh helper on 12 of the files before anything is public.

## Part D, written December 28, 2026, 5:28 AM: can the new "paid" numbers be right?
**Seen before writing this:** the first 44 files in passing (summary of C1 to C3) and the raw rows of NYU Tisch (22) and Advocate Lutheran (28). There, contracts of 65% and 72.7% of the bill stand beside "paid" amounts of 100% and of 270% of the list price. So C1 and C2 cannot be read as real prices; they are reported as what the files say, and D is the main question.
**Test.** Rows where the contract is a share of the bill (percentage above 0 and up to 100, method not case rate or per day) and the same row gives the list price and a paid median from 11+ claims; scans and lab tests only (70000-89999), one unit of one service; not inpatient, not professional, no modifier; all insurers.
- D1. Share of rows where the paid median is above the full list price (over 1%). Under such a contract that cannot be the payment for this one service.
- D2. Share where it is within 10% of percentage times list price, which is what the contract says.
- D3. Share where it equals the list price (within 0.5%) although the contract is 95% or less.
Per hospital with 20 or more such rows; then the middle hospital, and the share of hospitals with D1 above one quarter. Groups drawn again whole. The two hospitals already seen are left out of the middle values and shown apart.
**Honest other readings to check before saying anything:** several units on one claim; the amount of the whole visit written on each line; list prices changed since the claims (12 to 15 months); the federal instructions may ask for exactly this. The federal text is read before the wording is chosen.

## Part E, written December 28, 2026, 5:45 AM: UConn's flat $3,519 for Aetna (before Aetna's own file is read)
**Seen:** in the file of John Dempsey Hospital (state-run; data as of May 15, 2026, updated July 1) 517 outpatient imaging rows of Aetna "All Products" carry one price, $3,519, called a case rate: chest X-ray, wrist X-ray, mammogram, ultrasound, CT and MRI alike. 439 of 530 case-rate imaging rows are above the hospital's own list price, 204 over five times. Counted twice (G209a agrees). The same file has fee-schedule rows without a list price: chest X-ray $74.27 + $31.50.
**Question:** does Aetna's own published file (December 5, 2026, a plan of a Connecticut employer) give the same price?
- Aetna shows about $3,519 (or 3,167, 3,255, 3,273) for plain X-rays: the price is confirmed by both sides. Then members are exposed to it, and that is the finding.
- Aetna shows ordinary prices (under $600 for a chest X-ray): the state hospital's legally required file is wrong or misleading for these 433 codes, and patients who look will be scared off or misled. Then that is the finding.
- Aetna shows both, or nothing for this hospital: say so; ask the hospital what the rate covers.
**Limits kept in any wording:** the file calls it a case rate and does not say what it covers; no claim counts; nobody is shown to have paid it.

## Results (December 28, 2026, 6:20 AM; first count)
**E. UConn's flat price is a filing mistake.** Aetna's own file (Dec 5, 2026) gives this hospital $3,519 on PET scans only (corrected after the second count G210: 21 PET codes in the whole file; 78608, 78814, 78815, 78816 are the four among the hospital's 422). By code: 4 same, 229 different (52 at $1,176, 177 at 65.9% of the bill), 189 without a price of their own. The hospital's file puts it on 517 rows, 422 imaging codes. Of these 297 rows have a price in Aetna's file: 4 the same, 236 are 65.9% of the bill, 57 another dollar price ($1,176 for MRI). The hospital's own $1,176 sits only on MR angiography. Outside imaging the two files agree to the dollar on 1,298 of 1,306 case-rate rows (1,297 of 1,305 in the first run, which dropped one row), so it is the same contract. Middle row: posted price 5.6 times what Aetna's file gives; 159 of 297 over five times.
Care: at other Connecticut hospitals Aetna's file also says "share of the bill" for scans and lab tests where the hospitals post a fixed fee (Norwalk, Danbury, Saint Francis, St. Mary's), so 65.9% may itself be a stand-in for X-rays. The MRI and PET rows do not depend on that.
**C and D, national sample:** 215 drawn, 164 read, 64 groups. Under a contract for a share of the bill, the "paid" median is within 10% of what the contract says in 25% of scan and lab rows at the middle hospital (range 14 to 41; 29 hospitals, 17 groups, 33,438 rows); above the full list price in 7% (3 to 19); over a quarter of rows above list at 21% of hospitals (4 to 41). C1: posted dollar price and paid median within 10% in 10% of rows (8 to 18; 43 hospitals). C2 (cash below paid, 57%) cannot be read as a saving, because the paid numbers do not fit.

## Part F, written December 28, 2026, 6:26 AM: does UConn's mistake happen elsewhere?
Same 215 drawn files, only those that could be read. For 14 plain X-ray codes (hospital price, no modifier, not inpatient): the lowest dollar price a plan has, divided by the list price. A hospital is **flagged** if some plan (3 or more of these codes) is over 5 times the list price on more than half of them. For each flag: is it one flat amount, and on how many imaging codes. Reported: flagged hospitals out of those with such prices, and groups. A flag is a sign, not proof: a case rate for a whole visit gives the same picture. Proof needs the insurer's own file, as at UConn. The raw rows of each flagged hospital are read before anything is said.
