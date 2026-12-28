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

E-mail to the hospital file contact named in its own listing: December 28, 2026, 6:47 AM (1a2bc7a62991355a).

## Part D2, written December 28, 2026, 6:52 AM: trying to break part D (after its first count, so this is a check, not an exam)
Same rows, same hospital rule (20 or more rows, for the subsets 10 or more). Each reading that could make the paid numbers right is given its best chance:
- a. Several units on one claim: only CT, MRI, PET and mammogram codes (70450-70498, 70540-70559, 71250-71275, 71550-71555, 72125-72159, 72191-72198, 73200-73225, 73700-73725, 74150-74185, 77046-77067, 78811-78816), which are done once per visit.
- b. List price changed since the claims: "above the list price" only counts over 20%; "fits" is widened to within 25% of the contract.
- c. Mixed claims: rows with 100 or more claims only.
- d. Hospitals that repeat one paid figure for several insurers on most codes are left out.
- e. Which way it misses: middle of paid / contract per hospital.
If fits within 25% goes above 75% at the middle hospital under any one of a to d, that reading explains it and the claim is dropped or narrowed.

**D2 result (6:52 AM).** "Above the list price" does not survive: for scans done once per visit it is 0% at the middle hospital (0 to 14), so several units on a claim explain most of it. That claim is dropped. "Does not fit the contract" survives: within 25% of the contract in 38% of rows for once-per-visit scans (21 to 61; 19 hospitals, 12 groups), 36% with 100+ claims, 48% over all. The middle ratio is near 1 (0.87 to 0.98), so the paid numbers scatter widely around the contract rather than lean one way. Not a proof of wrong filing.

## Part H, written December 28, 2026, 7:02 AM (no result of this kind seen yet): what the paid numbers say without any contract
Rows: used rows of the national sample, commercial, once-per-visit scans of part D2, paid median from 11+ claims, paid median not equal to both percentiles unless truly so. Hospitals that repeat one figure for all insurers (over 70% of codes) are left out.
- H1. Same hospital, insurer, plan and scan: 90th percentile divided by 10th. Middle row per hospital, then middle hospital; share of rows at 2 times or more.
- H2. Head to head: for one hospital and one code, two insurer families side by side (Aetna, Anthem and Blue Cross, Cigna, United), claims-weighted middle of their plans. Per pair: share of hospital-codes where the first pays less, per hospital, then hospital groups drawn again whole. A winner is named only if the range leaves one half out for every pair that contains it.
- H3. The same scan and insurer family across hospitals: highest tenth over lowest tenth.
Reading care: the spread within a plan can be real (site, contract changes in the 12 to 15 months, discounts for a second scan the same day), so it is described, not blamed.

**H, first count (7:03 AM).** H1: 22 hospitals, 13 groups, 1,600 rows: 90th over 10th percentile 1.5 at the middle hospital (1.25 to 2.8); a third of rows at 2 times or more (31 to 72%). Head CT 2.7 (20 hospitals), brain MRI 2.2 (14), belly CT 2.8 (29), mammogram 1.2 (29). H2: only Aetna against Anthem/Blue Cross has 4 groups or more, no winner. H3: tenfold and more between hospitals, some of it filing errors. Too few hospitals to publish; read many more files first.

## Part I, written December 28, 2026, 7:03 AM: the other local hospitals against Aetna's file
The 36 common codes already pulled out for 11 hospitals. Hospital rows: Aetna by name, commercial (part C's word list), outpatient or both, no modifier, not professional, a dollar price. Aetna rows: institutional, a dollar price (percentages apart). A hospital-code agrees if any pair is within 1%. A contradiction is a code where every hospital price is over 1.5 times or under two thirds of every Aetna price. Reported per hospital: codes compared, agree, contradict, share-of-bill in Aetna's file only. Any hospital with 5 contradictions or more is read row by row. Seen before: emergency visit prices agree at most of them.

**I, first count (about 7:04 AM).** Dollar prices agree or are close wherever both files give dollars; only UConn has real contradictions (5 of 9 codes). But on 168 hospital-codes at 7 local hospitals Aetna's file gives a share of the bill where the hospital posts a fixed fee. Turned into dollars, Aetna's is 3.1 times the hospital's at the middle; over 3 times on 85. St. Mary's brain MRI $355 against $2,594; St. Vincent's metabolic blood panel $10.60 against $370.

## Part J, written December 28, 2026, 7:04 AM: is the share of the bill a stand-in, across the country?
**Idea.** Hospitals' lab tests are nearly always paid by a fee schedule. If Aetna's file gives a share of the bill for them at most hospitals, its file is filled with the contract's general clause instead of the price that applies, and the file can't tell a patient the price.
- J1. Aetna's file `pl-4s`, institutional, five lab codes (80053, 85025, 80061, 84443, 83036), five scans (71046, 70450, 70551, 77067, 76700) and two emergency visits (99283, 99284). Hospitals = general acute hospitals in the NPPES list (taxonomy 282N), one line per NPI. Per code: share of hospitals with a share of the bill only, a dollar price only, both.
- J2. The other side, from hospitals' own files (the national sample, read again when the PC is free): for the same code, Aetna commercial, does the hospital post a fixed fee? Where Aetna gives only a share and the hospital a fixed fee: Aetna's share times the list price, over the fee. Middle hospital, groups drawn again whole. **Claim if the middle is 1.5 times or more, range not touching 1.2, with 30 hospitals and 15 groups or more.**
- J3. Who is right? At hospitals that post what Aetna really paid (median, 11+ claims) next to a fixed fee or a share: is the paid amount nearer to the hospital's figure or to Aetna's?
**Known.** That the two kinds of files often disagree is published (Trilliant; AJMC). New would be the reason, its size, and who is right.

**J1 result (7:05 AM).** 5,472 hospital NPIs in Aetna's file. Only a share of the bill, no dollar price: metabolic blood panel at 2,553 of 4,317 hospitals (59%), the other labs the same, chest X-ray 62%, head CT 49%, brain MRI 48%, emergency visits 55%. Middle share 74%. The federal guidance (FAQ Part 53, 2022) allows a percentage only where the plan "agrees to pay an in-network provider a percentage of billed charges" and no dollar amount can be set in advance; the final rule of October 6, 2026 keeps that and new files are due April 1, 2027 (as summarized by Groom Law Group).

**J2 and J3, details fixed before any national row was read (December 28, 7:11 AM; code `augur/ctjoinsum.py`).** A hospital is matched by the NPIs in its own file's head. Only outpatient, facility, commercial rows without a letter modifier; Medicare, Medicaid, exchange, workers' compensation and student plans are left out. "Fixed fee" = a dollar amount with no percentage and a method that isn't a percentage. A dollar amount that is only the percentage times the list price stays in and counts as agreement (ratio 1). Per hospital and code the middle fee and the middle list price; per hospital the middle ratio over its codes; every hospital counts once. The eleven Connecticut-area files were seen before and are not part of the claim unless the national draw holds them; then the result is also given without them. J3 uses rows where the two figures differ by more than 25% and 11 or more claims were paid. J3 has no pass mark; it is reported whichever way it falls.

**G211, blind recount of J1 (December 28, 7:12 AM): HOLDS for the country, FAILS for "every hospital in Connecticut".** Same 2,553 of 4,317 (59.1%); one line per organization and state 58.3% of 3,313; without Maryland 58.9%; without VA, military and Indian Health names 57.9%. The middle share at share-only hospitals is 70%, not 74% (74% is over all percentage rows). Connecticut's 23 numbers are about 15 hospitals, and Middlesex (another registration type) lists a dollar price, $14.37. At 13.6% of the share-only hospitals the same number has a dollar price under doctors' bills ("professional"). The four largest claims to make: country share, middle 70%, Connecticut "all 23 numbers of about 15 hospitals, not Middlesex".
Own check: 2,002 of the 2,402 hospitals with a share only at 8 or more of the 12 services have ONE identical share for all of them, a blood test, a brain MRI and an emergency visit alike.
**Added to J2 before the national read:** the result is also given (a) without hospital numbers that have a dollar price under doctors' bills for the same code, and (b) only for rows whose method the hospital itself calls "fee schedule".

**J2 result (December 28, 10:29 AM, opened once): FAILS.** 215 files drawn, 163 read (32 too big, 17 not readable, 3 a web page), 96 hospitals found in Aetna's file by number. Only 14 hospitals in 10 groups could be compared (30 and 15 were needed); middle ratio 2.27, range 0.86 to 6.64. J3 has no rows. After the test: at hospitals where Aetna's file gives a share, the hospital's own file gives a share for 196 of 392 hospital-codes and both kinds for 46; where both files name a share, it is the very same number at 8 of 20 hospitals (57.31, 71.05, 79.5). So Aetna's shares are often the real contract, not a stand-in. The idea is dropped for the country. J1 stays as a plain count (59% of hospital numbers have no dollar price for a common blood panel), not as an error.
**Part F result (10:29 AM).** 95 hospitals in 41 groups had plan prices for 3 or more of the X-ray codes. Flagged: none. The same program flags UConn's own file (four Aetna plans, 422 imaging codes each). So a flat scan price on X-rays wasn't found anywhere else in this sample; 52 of the 215 files couldn't be read or were too big.
