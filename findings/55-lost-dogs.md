# Your dog is lost and may be at the shelter: how many days do you have?

**In plain words.** A shelter has to keep a stray dog for its owner for some days. After that it may give the dog to somebody else. We followed 39,760 stray dogs that came into eight American shelters in 2025 and 2026 and counted, day by day, how many had already gone.

- **The end of the waiting time is a cliff.** In Dallas a dog without a chip is held for three days. On day 4, 23% of those still there leave to somebody else, against 3% the day before. With a chip it is five days, and the jump comes on day 6.
- **A chip bought two more days.** In Dallas 35% of dogs without a chip were gone by the start of day 5, and 16% of those with one (28% of Dallas's strays have no waiting time in the file and are left out here; the city's rule names puppies under six months, the file gives no ages).
- **The place matters as much as the day.** If the owner first comes on day 7, the dog is already gone in 56% of cases in Dallas, 37% in Austin, 24% in Long Beach and San Jose, 9% in Sonoma County.
- **Most owners who find their dog come early.** In seven of the eight places three quarters or more of all reunions had happened by the end of day 3; in Long Beach 65%.

![How fast dogs leave to somebody else, and how many are gone by day](img/lost-dogs.png)

**What to do with it.** Go to the shelter in person on the first day, and go again: the dog may come in days after it ran away, and the count starts when it comes in. Ask one question: "On what date does the stray hold end?" Have the dog chipped, and keep the phone number behind the chip up to date.

**Does a shorter waiting time cost dogs their way home?** In June 2018 Dallas cut it from ten days to five for dogs with identification. We found no sign that fewer dogs with a chip came home: 40.0% in the year before, 46.5% in the year after, while dogs without a chip went from 10.4 to 11.3%. Reunions on day 6 or later, the only ones a longer wait can protect, fell by about 1.5 in 100 dogs, and each dog spent 2.6 days less in the shelter. The gain itself should not be trusted: the same comparison moves by five points in ordinary years, and more chips were found from 2019 on. A second count that used only July to December of 2017 and 2018 found no difference (+0.2 points, range -3.8 to +4.4). In Montgomery County, Maryland, the law went from five days to three on June 30, 2025, but the shelter let dogs go only about a day sooner, and the numbers there are too small to say. Its home-comings had been falling for a year before, while the shelter filled up.

**How we counted.** Stray dogs, days from arrival to exit. "Gone" is adopted, handed to a rescue group, in foster care, moved, put down or died. Dogs fetched by their owner leave the count on that day. The rules, thirteen claims and their chances were written down before any dog of 2025 or 2026 was looked at. **Nine of thirteen came true.** Wrong were: Long Beach's owners come later than we said (two claims), the jump in Montgomery County after the new law came on day 7 and not on day 4, and the change in home-comings there was a little larger than we said.

**What this does not show.** It does not prove that a given dog was lost because its owner came late: dogs whose owners look for them early are different dogs. "Gone" includes foster care, where an owner may still have a claim. Counted as still there, foster dogs bring day 7 down from 56 to 39% in Dallas and from 18 to 6% in Louisville. But few come home from there: of 5,599 Dallas dogs placed in foster care, 65 later went back to their owner. Austin covers January to March 2025 only.

**Known before.** In Dallas 91% of reunions happened within the five-day hold ([Kremer and others, 2021](https://pmc.ncbi.nlm.nih.gov/articles/PMC8185155/)). We did not find a count of several cities by day, or one of what a shorter hold did to dogs' way home.

**Rules.** Virginia: [five days, five more with identification](https://law.lis.virginia.gov/vacode/title3.2/chapter65/section3.2-6546/). Dallas: [city page](https://dallascityhall.com/departments/dallas-animal-services/Pages/pet-laws.aspx). Your shelter's number may be different, and may have changed.

Data: open shelter records of Dallas, Austin, Long Beach, San Jose, Louisville, Norfolk, Montgomery County (MD) and Sonoma County. Code: `code/augur/lostdog.py`, `code/augur/lostdog_break.py`. Plan: `plans/lost-dogs.md`.

**Second count.** A different AI system (Gemini) counted the same question again from the raw files, with its own plan and program and without seeing our numbers. The jump came on the same day in all eight places. The shares agree within about a point, except in San Jose, where its count first included puppies listed apart (4 points or more higher; the same once these were left out), and in Austin, where its count ran three weeks longer (2 to 10 points lower).
