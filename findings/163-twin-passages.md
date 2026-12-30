# When Connecticut changes one law, does its near-copy get changed too?

![Five rules and their near-copies](img/twin-passages.png)

**In plain words.** A law book often says the same thing twice, once for one group of people and once for another. When lawmakers change one of the two passages, the other one can stay as it was. We wrote a program that finds such pairs in Connecticut's law book and ran it over the changes of 2025 and 2026. 324 changed passages had a near-copy somewhere else with the same old words. In 184 cases (57%) all copies were changed together. In the other 140 at least one copy still has the old words.

Most of those 140 have a plain reason, or nothing hangs on them. Here are five where a second reader found the difference real and we found no reason in the official summaries. That doesn't prove anybody made a mistake. A copy can be left alone on purpose.

## 1. Asking for a hearing: a letter is enough for one contractor, not for the other

When a customer asks the state's guaranty fund to pay for a contractor's unpaid judgment, the contractor has 15 days to ask for a hearing. Since June 24, 2025 a builder of new homes only has to ask in writing. For a home improvement contractor the law still says "by certified mail". That passage was printed again in a 2026 act, with the words still in it. The state's privacy fund has the same words too.

**What it means:** a home improvement contractor who wants a hearing should send the request by certified mail. We don't know whether the department would turn down an ordinary letter.

## 2. Crime victims: one state office may use e-mail if you choose it, for the other the law says mail

Victims can ask to be told when a prisoner asks for release or another change. Since October 1, 2025 the Office of Victim Services sends these notices by first-class mail or e-mail, whichever the person picks. The Department of Correction has its own unit for the same kind of notice, and its law still says "by mail". In 2017 both passages were changed together.

**What it means:** if you signed up with both, keep your street address up to date as well as your e-mail. We don't know how the department handles it in practice, and nothing in the law stops it from sending an e-mail too.

## 3. Allergy medicine: the nasal spray was added for school staff, not in every helper's passage

Epinephrine, the emergency medicine for a severe allergic reaction, now also comes as a nasal spray. In July 2025 the law that protects helpers from being sued was widened to sprays and other approved devices for school staff, day care and camp staff and school bus drivers. The passage for trained volunteers in nonprofit programs for children still speaks only of an injector. So does the one for trained bystanders.

Many of these people are probably covered by other parts of the law: one protects unpaid helpers who are trained in CPR, whatever device they use, and another covers organizations that have set up a plan with a doctor or other prescriber. A third passage lets pharmacists give an "epinephrine cartridge injector, as defined in" a section that no longer defines those words.

**What it means:** programs that keep a spray may want to ask their lawyer or insurer which part covers them. It's no reason to hold back in an emergency.

## 4. A bank's new name: 15 days to object, or 30

If an existing bank wants another name, the public has had 15 days to object since July 1, 2025. Before, it was 30. If a bank that hasn't opened yet changes its planned name, it's still 30 days. Hardly anybody will ever notice this one.

## 5. Charity fund-raising: $50,000 or $20,000

A firm that advises charities on fund-raising and handles their money must post a bond of $50,000 since October 1, 2025. It was $20,000. A firm that is paid to ask people for donations still posts $20,000. The same act opened both passages, side by side, so this one may well be a choice.

## How it was done

The program cut 25,342 sections of the 2025 edition into passages of at least 25 words, found the 4,706 that were changed by the 2026 supplement or a 2026 act, and looked for passages elsewhere that were at least 90% the same. A pair only counts if the near-copy had the very same old words, with four words around them, and still has them today. After taking out changes of wording alone, 144 different changes were left to go through. A second reader checked the ten most interesting against the law, the acts and the official summaries. Three were dropped or need a longer explanation, and two more probably have a good reason: the rules for geese and for deer, and two kinds of payments from the state's injury fund.

Before the search we had guessed at least 40 such pairs (there were 278), at least five with no visible reason (exactly the five above), and that in more than half of the cases all copies are changed together (57%). All three held, the second one narrowly.

**What this does not show.** It isn't a list of errors, and we can't see why a passage was left alone: we read the official summaries and some committee reports, not every debate. Other passages may cover the same people. We didn't compare with other states. This is general information, not legal advice.

**Where to look it up.** Connecticut General Statutes, 2025 edition and 2026 supplement: (1) sections 20-417i(h), 20-432(h) and 42-472a; (2) 54-230 and 54-230a; (3) 52-557b(a), (e), (f) to (i), 19a-909 and 20-633(b); (4) 36a-82(c) and 36a-70(k); (5) 21a-190e(b) and 21a-190f(b). Public acts 25-91, 25-104, 25-111, 25-143 and 26-100. The plan, with the guesses made beforehand, and the program are in this repository: [plan](../plans/twinlaw.md), [code](../code/augur/twinlaw.py).
