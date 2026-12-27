# F376: Did Medicaid pay for care by people whose Connecticut license had ended?

Written December 27, 2026, about 6:24 PM, before the two files were joined. An audit of public records.

**Records.** (a) Connecticut's register of licenses (data.ct.gov, ngch-56tr): number, name, status, last day. (b) The federal register of provider numbers, where providers enter their license number and its state. (c) HHS's Medicaid payment file, service months 2018 to 2024.

**Rules, fixed now**
1. Only people (not companies), with a practice address in Connecticut and only Connecticut licenses in the federal register.
2. A match needs the same license number (digits, leading zeros dropped) **and** the same last name and first initial, in a health credential that lets someone treat patients by themselves or under supervision: physician, dentist, psychologist, clinical social worker, professional counselor, marriage and family therapist, alcohol and drug counselor, nurse practitioner, physician assistant, physical, occupational and speech therapist, chiropractor, podiatrist, optometrist, naturopath, midwife, dental hygienist, dietitian, behavior analyst.
3. A person counts as "ended" only if no health credential under the same name and first name in the state register is active, pending or in renewal. The end is the latest last day of all of them.
4. "After" means the service month begins at least 93 days after the end (the state lets people renew late within 90 days).
5. The person must be the one who gave the care (servicing number), or the biller where no other person is named.
6. Counted separately: license simply ended, and license suspended, revoked, surrendered or not renewed by agreement.
7. Comparison: the same for the year before the end.

**What it can and cannot show.** A hit is a mismatch. Innocent reasons: a license in another state not entered, a new license under a new name, a wrong number, a clinic that left an old number on its bills, care that needs no license. No names in public. Hits go to the state's Medicaid quality office, not on the internet.

**Before anything is said:** look at the biggest hits by hand in the state register, and a blind second count.

## Log, December 27, 2026
- 86,188 people in the federal register with a practice address in Connecticut; 45,439 matched to the state register by number and name; 7,366 of them with no live health license left.
- By the rules above: $59.1 million for care by 353 people 93 days or more after the end. Suspended, revoked or given up: $0.
- **That sum is not a finding.** 96% of it was billed by clinics outside Connecticut. These people had moved and never changed their address in the federal register. (The rules should have asked for a Connecticut biller. Added after the first look, and said so here.)
- Billed from Connecticut: $2.4 million, 90 people. The federal enrollment file says where they were enrolled in the month of care: for 64 of them only in other states ($1.8 million), for 16 in none ($0.3 million).
- Enrolled only in Connecticut: $205,000, 6 people, four of them trainees or holders of temporary permits, whose next license can be under another spelling.
- **Result: next to nothing.** The lock works as far as these files can show. One count, no second count, since nothing is claimed.
