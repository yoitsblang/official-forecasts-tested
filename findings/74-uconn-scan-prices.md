# UConn's hospital posted one Aetna price, $3,519, for 422 kinds of scans. In Aetna's own file only PET scans cost that

**Found December 28, 2026.** Every US hospital must [post what each insurer pays it](https://www.law.cornell.edu/cfr/text/45/180.50). In the [file of UConn's John Dempsey Hospital](https://uconnhealth.pt.panaceainc.com/MRFDownload/uconnhealth/uconnhealth), a state hospital, a chest X-ray, a mammogram and a brain MRI all have the same Aetna price: $3,519. We compared that with the price file Aetna has to post.

![The Aetna price in the hospital's file and in Aetna's file](img/uconn-scan-prices.png)

## What we found

- **The hospital's file gives $3,519 for 517 outpatient imaging lines, 422 different codes.** 439 of the lines are above the hospital's own full list price. 204 are more than five times above it.
- A chest X-ray has a list price of $290, or $578 on a second line. The cash price is $174, or $346.80. The Aetna price is $3,519 on both.
- **In Aetna's file this hospital gets $3,519 for PET scans only.** Four of the 422 codes are PET scans, so for those the price fits.
- **For 229 other codes Aetna's file says something else.** 52 are $1,176, nearly all MRIs. 177 are 65.9% of the bill, such as a chest X-ray, a mammogram or a head CT. The last 189 codes have no price of their own there.
- **We found it nowhere else.** We ran the same check on 95 other US hospitals' files from a random draw. None had one flat price across all its X-rays. (52 of the 215 files we drew couldn't be used.)
- On the middle line we could compare, the posted price is 5.6 times Aetna's figure.
- Outside imaging there are 1,306 more lines of this kind that both files price. On 1,298 they agree to the dollar. So this looks like the same contract, with one price copied onto the wrong lines.
- Three sister plans in the hospital's file have the same pattern on the same 517 lines, at $3,167, $3,255 and $3,273.

## Why it matters

These files exist so people can compare prices before they go. Someone with Aetna who looks up a mammogram here sees $3,519. Aetna's own file points to about $395, and many screening mammograms cost the patient nothing.

## What this does not show

- **Not that anyone was charged or paid $3,519 for an X-ray.** We saw price lists, not bills.
- **Not why it happened.** "One price copied onto the wrong lines" is our reading.
- **Not the exact right price for X-rays, ultrasounds and CTs.** At some other Connecticut hospitals Aetna's file also says "share of the bill" where the hospital posts a fixed fee. And where the UConn hospital's file uses a share for Aetna, it's mostly about 70%. So 65.9% may be a stand-in, or newer. The MRI and PET prices are plain dollar amounts and don't depend on that.
- The files are from different days. The hospital's says its data is as of May 15, 2026 and was updated July 1. Aetna's is from December 5. The contract could have changed in between. We used one Aetna file, which covers its Choice POS II plans among others.
- The hospital calls the $3,519 a "case rate" and doesn't say what it covers.

## How we checked

We wrote down what each possible answer would mean before opening Aetna's file. If Aetna had shown $3,519 for X-rays too, the finding would have been a very high price, not a mistake.

**Second count.** A separate Claude got the question, the two files and our draft sentence to attack, not our code or counts. It got the same counts, and it found two mistakes in our draft: we had written that Aetna's file has $3,519 on four codes only, when it's 21, all PET scans, and we had left out the 189 codes with no price there.

Code: [`uconnaetna.py`](../code/augur/uconnaetna.py), [`aetnafile.py`](../code/augur/aetnafile.py), [`ctprice.py`](../code/augur/ctprice.py). Rules and results: [plan](../plans/hospital-prices.md). Numbers: [`ctprice_uconn_audit.json`](../results/ctprice_uconn_audit.json) and the [list of all 517 lines](../results/ctprice_uconn_list.csv).
