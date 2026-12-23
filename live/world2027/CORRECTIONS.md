# Corrections

Written on 23 December 2026, some hours after [`2027.json`](2027.json) was stored. That file stays as it is, and its numbers are the ones that get scored. Beside them we show what we would say now.

## Nine bills that were not finished

We gave 96.5% to every bill that "both chambers had passed". That number is right only if both passed **the same words**. For nine bills they had not: one chamber had changed the text, twice by replacing it with a completely different law under the old number. The official status line, "passed Senate" and "passed House", looks the same in both cases.

Counted since 2004: of 504 bills that both chambers had passed in the same words by this point of a two-year Congress, 487 became law. Of 42 that both had passed in different words, 14 did.

| Call | Stored | Now | What we missed |
|---|---|---|---|
| Veterans Accessibility Advisory Committee Act: becomes law | 96% | 1% | The House put the SAVE America Act, a voting bill, in its place in February. The Senate never passed that. |
| Fallen Servicemembers Religious Heritage Restoration Act: becomes law | 96% | 1% | The House put a surveillance law and a ban on a digital dollar in its place in April. The Senate said no on June 5, 47 to 52. |
| National Park System Long-Term Lease Investment Act: becomes law | 96% | 10% | The Senate changed it. On December 16 the House failed to accept the change with two thirds. |
| TAS Act: becomes law | 96% | 33% | The chambers passed different words. Of 42 bills at this point since 2004, 14 became law. |
| Technical Correction to the Shoshone-Paiute Tribes of the Duck Valley Reservation Water Rights Settlement Act: becomes law | 96% | 33% | The chambers passed different words. Of 42 bills at this point since 2004, 14 became law. |
| Apache County and Navajo County Conveyance Act: becomes law | 96% | 33% | The chambers passed different words. Of 42 bills at this point since 2004, 14 became law. |
| North Dakota Trust Lands Completion Act: becomes law | 96% | 33% | The chambers passed different words. Of 42 bills at this point since 2004, 14 became law. |
| Common Sense 250 Act: becomes law | 96% | 33% | The chambers passed different words. Of 42 bills at this point since 2004, 14 became law. |
| Wabeno Economic Development Act: becomes law | 96% | 33% | The chambers passed different words. Of 42 bills at this point since 2004, 14 became law. |
| Nearly all the waiting bills become law | 72% | 5% | Nine of the 201 were not finished. The second batch has a new call on the 133 agreed bills that we list one by one (the other 59 agreed ones mostly give names to post offices and other buildings). |

One more title was wrong, with the right chance: H.R. 6207 bars companies that take federal chip money from buying chip-making machines from China, Iran, North Korea and Russia.

## Leaders whose date is already known

The model for leaders leaving office was tested on years it had not seen, and it did better than the simple rule. But it knows only the country, the office, the time in office and the calendar. It does not know that somebody has reached the last allowed term, has promised to hand over, or is far behind in the polls.

| Call | Stored | Now | What the model did not know |
|---|---|---|---|
| Micheál Martin is out in Ireland | 27% | 88% | The coalition deal hands the job to Fine Gael on November 16, 2027. |
| João Lourenço is out in Angola | 13% | 95% | The two allowed terms are used up; the party has named another candidate for the vote in August. |
| Kristen Michal is out in Estonia | 39% | 95% | The party named somebody else as its candidate and stands at 11% before the vote in March. |
| Petteri Orpo is out in Finland | 48% | 80% | The Social Democrats lead the polls before the vote in April. |
| Sadyr Japarov is out in Kyrgyzstan | 37% | 4% | There is no strong rival in the vote of January 27. |
| Nayib Bukele is out in El Salvador | 35% | 3% | Nearly nine in ten approve of the president before the vote of February 28. |
| José Ramos-Horta is out in East Timor | 57% | 80% | The president stands at 9% in the polls before the vote in March. |
| Xavier Espot Zamora is out in Andorra | 42% | 97% | No third term is allowed; the vote is due by June 5, 2027. |

## Second look, the same day

We looked up the news for 28 of the 183 leaders, read the others against the election calendar, and wrote a small program that looks for calls that contradict each other: one thing that must follow from another, one question asked twice, or a yes/no call that doesn't fit our own range for the same number. It found eight contradictions in 58 pairs.

| Call | Stored | Now | Why |
|---|---|---|---|
| Đuro Macut is out in Serbia | 38% | 98% | The model does not know that his side lost the vote of October 25; the winners named their candidate for the job on December 23, and a government is due by February 15. |
| Wesley Simina is out in Micronesia | 29% | 60% | The model does not know the rule there: the new congress of May 11 picks the president, and about one in three got a second term. |
| Hilda Heine is out in Marshall Islands | 25% | 7% | The vote is in November, but the new parliament only picks a president in January 2028. |
| Hamza Abdi Barre is out in Somalia | 48% | 60% | The president's own time is up in May 2027, and a new president picks a new prime minister. That vote may slip. |
| Gadi Eisenkot is out in Israel | 23% | 35% | The model does not know that he leads a minority: his government was sworn in on December 10 with 58 votes to 50. |
| Anwar Ibrahim is out in Malaysia | 30% | 40% | The model does not know that a partner left his government on December 21 and that he plans to vote around the end of August. |
| Milojko Spajić is out in Montenegro | 45% | 55% | The model does not know the polls: his party is second at 17% before the vote due by June 30. |
| Emomali Rahmon is out in Tajikistan | 14% | 30% | The model does not know that his son is being prepared to take over, and that a vote is due by the fall of 2027. |
| Paul Biya is out in Cameroon | 12% | 22% | The model puts too little weight on a leader's age. |
| Sitiveni Rabuka is out in Fiji | 25% | 36% | It contradicted our own call that he keeps the job after the vote of February 3 (68%); this puts them in line. |
| Donald Tusk is out in Poland | 37% | 47% | It contradicted our own call on the vote of fall 2027 (a coin flip); this puts them in line. |
| Miguel Díaz-Canel is out in Cuba | 11% | 27% | It contradicted our own call that his party loses control (22%); he can also be replaced while the party stays. |
| Mojtaba Khamenei is out in Iran | 16% | 18% | Our own call on the same question says 18%; this puts them in line. |
| Delcy Rodríguez is out in Venezuela | 11% | 30% | It ignored our own call that Venezuela votes in 2027 (52%); she could lose that vote, though a winner may only take over later. |
| Volodymyr Zelensky is out in Ukraine | 23% | 16% | Our own calls say 8% by June and 15% that a vote is held at all; this puts them in line. |
| 80% of the freelance jobs in the Remote Labor Index | 45% | 52% | We had two numbers for one question, 45% by judgment and 60% by counting. This is the middle. |
| AI reaches 80% on Remote Labor Index | 60% | 52% | We had two numbers for one question, 45% by judgment and 60% by counting. This is the middle. |
| Epoch capability index at 190 or more (177 now) | 68% | 60% | We had two numbers for nearly the same question, 68% here and 55% for a gain of 13 points. This is the middle. |
| The best AI gets as much better as it did this year | 55% | 60% | We had two numbers for nearly the same question, 55% here and 68% for an index of 190. This is the middle. |
| US unemployment climbs half a point from its low (the Sahm warning) | 38% | 31% | It has to be about as likely as a rate of 4.5%, which we put at 30%. |
| Fewer Americans in the information sector than a year earlier | 62% | 78% | Our own range for the same number (6.1% down to 1.2% down) leaves almost no room for a rise. This is between the two. |
| A training run of 2e27 operations or more (record now 9.4e26) | 45% | 57% | Our own range for the same number says about 70%. This is between the two. |

### Presidents in the middle of a fixed term

For 24 elected presidents no vote is due in 2027, and we had stored 10% to 21% for them. That is too high. Now we'd say **6%** for each: Chile, Cyprus, Dominican Republic, Ecuador, Ghana, Guyana, Honduras, Indonesia, Kiribati, Lithuania, Maldives, Mauritania, Mexico, Namibia, Palau, Panama, Philippines, Sierra Leone, South Korea, Sri Lanka, Suriname, São Tomé, Uruguay, Zambia.

How we got there, including the step that failed. In our test years 2005 to 2019 there were 440 such cases. The model said 12% on average, and 15 (3.4%) were gone a year later. So our first fix was a flat 4%, or 6% from age 72. Then we tried that on 2021 to 2025, which it had not seen, and there it did **worse** than the model (log loss 0.303 against 0.279): 12 of 145 were gone. Four of those 12 were not early exits at all: two scheduled handovers and two prime ministers filed under presidents. Without the misfiled countries and those two handovers, 8 of 128 were gone, 6%. We cleaned that list after seeing the result, so take the 6% as a sensible number and not as a tested one.
