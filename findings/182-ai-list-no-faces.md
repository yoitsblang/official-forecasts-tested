# Connecticut must list every AI tool its offices use. The list never mentions face matching at the DMV

**In plain words.** Since 2023 a Connecticut law says that every year, by December 31, the state must publish a list of all systems that use artificial intelligence and are in use by any state agency. The list names Grammarly, Canva and the chatbot on the insurance department's website. It doesn't name the one that looks at people's faces.

| List of | Systems | Mention faces, fingerprints, the DMV or driver's licenses |
|---|---|---|
| December 2023 | 10 | 0 |
| December 2024 | 19 | 0 |
| December 2025 | 28 | 0 |

**How we know the DMV uses it**
- The DMV's own report to the governor for [2019-20](https://portal.ct.gov/-/media/das/communications/communications-list-docs/digest/digest-2019-2020/motor-vehicles-department-of.pdf) says that one of its units "manages the Facial Recognition System". The report for [2018-19](https://portal.ct.gov/-/media/das/communications/communications-list-docs/digest/digest-2018-2019/motor-vehicles-department-of.pdf) says nearly the same. It's there to catch people who get a second license under another name.
- In April 2025 the company that makes the licenses listed "Facial Recognition" and "Multi-State Facial Recognition" among its [services in Connecticut](https://na.idemia.com/wp-content/uploads/2025/05/Connecticut-4.2025.pdf).
- On November 18, 2026 the DMV started its phone ID. The same company says the app compares a [selfie one to one with the DMV's record](https://na.idemia.com/ct-mid-about/ct-mid-faqs/). This app is newer than the last list, so only the older system was missing so far.

**Why it matters.** The same law tells the state to keep checking the AI systems its agencies use, so that none leads to unlawful discrimination. The public can only see what's on the list, and face matching is the kind of AI people ask about most.

**It isn't small.** The state's payment records show $7.7 million to this company in fiscal 2026 and $4.5 million so far in fiscal 2027. That's for everything it does, fingerprints and plastic cards included. The records don't show how much was for face matching.

**Does it count as AI?** The law's own words include systems that solve tasks "requiring human-like perception". Matching faces is close to a textbook case. But that's our reading, and the state may read it differently.

**There may be a reason we can't see.** The state says on its [page about the list](https://portal.ct.gov/das/knowledge-base/articles/bits/ai-inventory?language=en_US) that it leaves out what would put the security of a system at risk. If that's why, a line saying "one system is left out" would settle it. We also couldn't find a state paper after 2020 that names the older system, so it may have changed since.

**Our forecast, written down on December 30, 2026:** the list for 2026 is due December 31. We give it a 75% chance that it doesn't mention face matching or the phone ID either. We'll write here what it says.

Data, read December 30, 2026: the [state's AI list](https://data.ct.gov/d/8kut-uzcx) and [payments](https://data.ct.gov/d/ajdm-rvz7). The law: [Section 4a-2e](https://www.cga.ct.gov/2024/sup/chap_057.htm). Before looking we guessed that at least 5 paid AI tools would be missing (60%). We don't claim that number, because a payment alone doesn't show what was bought. A second program, written separately from the rules alone, searched all 57 rows and found the same: no mention. Code: [ailist.py](../code/augur/ailist.py), plan: [ailist.md](../plans/ailist.md).
