# The official aftershock forecasts hold up, once you put back the deleted ones

**In plain words.** After an earthquake of about magnitude 4 (US mainland) or 5 (Alaska and the islands) the US Geological Survey (USGS) publishes [the chance of more quakes](https://earthquake.usgs.gov/data/oaf/overview.php) within a day, a week, a month and a year. Since January 2025 a computer does this around the clock. We compared these forecasts with what came.

- **The archive leaves out the cases that matter most.** If a bigger quake follows, the agency's program withdraws the forecast of the first one, and a normal search no longer shows it. Of 15 forecasts that were followed by an equal or bigger quake within a month, 12 are gone.
- **So whoever checks the archive gets a wrong answer.** In what a normal search shows, 9.2 equal or bigger quakes were expected within a week, and 3 came. The official chances look three times too high. With the deleted forecasts put back, 13.2 were expected and 15 came. **That fits the forecasts**, though 15 cases are few. We fell into this trap ourselves.
- **After deep quakes the chances really are too high.** For 34 US quakes first reported 70 kilometers down or deeper, 9.9 were expected to have an aftershock within a month. One did (none, if you go by the depth as finally settled). Around the world the agency's method says 51% for 433 deep quakes, and 14% came.

![Expected and come: what a normal search shows and the complete record](img/aftershock-record.png)

**If you feel a quake: drop, cover and hold on. A low chance is not safety.** After about 1 in 20 of these quakes an equal or bigger one came within a month. Nobody can say after which.

## How to get the complete record

This is the useful part for anyone who studies these forecasts. The deleted ones are not lost. In the [USGS catalog search](https://earthquake.usgs.gov/fdsnws/event/1/):

- `producttype=oaf` lists 241 quakes since January 2025 (searched on December 24, 2026).
- `producttype=oaf&includedeleted=true` lists 353.
- `eventid=...&includesuperseded=true` shows every version of one quake's forecast, deleted ones too, with the numbers as they were issued.

Why the 112 were deleted, as far as the data shows it:

| Likely reason | Forecasts |
|---|---|
| The quake turned out smaller than the limit for a forecast | 53 |
| An equal or bigger quake came later, nearby | 36 |
| The quake was itself an aftershock of an earlier, bigger one | 16 |
| No earthquake, too old, or no reason to be seen | 7 |

The second group is the problem. Withdrawing them is on purpose and makes sense for the public: one burst of quakes, one forecast, and it belongs to the biggest quake. The rule stands in the agency's [published program](https://github.com/opensha/opensha-oaf/blob/master/src/main/java/org/opensha/oaf/aafs/ExGenerateForecast.java): if a larger quake "shadows" the main one, delete its forecast. Nobody hides anything. But it takes cases out **because of what came later**, and that spoils a count.

One more thing to know: the agency's settings also remove a forecast about 350 days after its last version. From the last days of December 2026 the forecasts of early 2025 should start to drop out of a normal search for that reason. Our counts are those of December 24, 2026.

## An equal or bigger quake within a week

| Forecasts | Quakes | Expected | Came |
|---|---|---|---|
| What a normal search shows | 224 | 9.2 | 3 |
| Only the deleted ones | 98 | 4.0 | 12 |
| **All** | **322** | **13.2** | **15** (0.6 to 1.7 times what was expected) |

Magnitude 5 or more within a week after a shallow quake: a normal search shows 13.8 expected, 6 came. All: 17.1 expected, 15 came.

Cases you will not find in a normal search:

| First quake | Official chance of an equal or bigger one within a month | What came |
|---|---|---|
| Magnitude 4.5 near Brawley, California, May 10, 2026 | 12% | 4.7, 3 and a half hours later |
| 5.3 south of Nikolski, Alaska, September 3, 2026 | 7% | 5.4, an hour and a half later |
| 5.0 south of Adak, Alaska, March 19, 2025 | 7% | 5.6, 20 hours later |
| 5.1 southwest of Nikolski, Alaska, September 4, 2025 | 7% | 5.2, an hour later |

(Sizes as in the first forecast.) A chance of 7% that comes true is not a mistake. About 7 in 100 should.

## Said and came, by how old the forecast is

Quakes with at least one aftershock in the next 30 days, of the smallest size the network sees reliably in that region (3, 4 or 5). All forecasts, deleted ones included; depth as first reported:

| Forecast made | Shallow: quakes | Said | Came | Deep: quakes | Said | Came |
|---|---|---|---|---|---|---|
| 10 to 20 minutes after the quake | 248 | 88 | 85 | 31 | 9.8 | 1 |
| 6 hours | 223 | 60 | 64 | 30 | 4.9 | 1 |
| 1 day | 209 | 48 | 50 | 30 | 3.6 | 1 |
| 3 days | 201 | 38 | 38 | 30 | 2.5 | 0 |
| 1 week | 199 | 33 | 33 | 30 | 1.8 | 0 |
| 2 weeks | 206 | 29 | 28 | 31 | 1.3 | 0 |
| 30 days | 200 | 21 | 22 | 28 | 0.8 | 1 |

For shallow quakes that is about as good as forecasts get.

## Deep quakes

![What the official method says and what came, by depth of the quake](img/deep-aftershocks.png)

That deep quakes have few aftershocks has been [known for decades](https://www.seismosoc.org/Publications/BSSA_html/bssa_94-5/03191.html). But in the issued files a quake 155 kilometers down gets the same starting value as one 10 kilometers down. After some days without aftershocks the forecast comes down by itself. The first hours, when people look, are the problem.

| Quake | Depth, first report | Official: magnitude 4 or more within a month | What came |
|---|---|---|---|
| 170 km west of Nikolski, Alaska, 6.4, September 17, 2026 | 115 km | **91%**, 0 to 95 of them | none |
| 237 km west of Adak, Alaska, 5.9, August 28, 2025 | 134 km | **71%**, 0 to 52 | none |
| 92 km from Aleneva, Alaska, 5.5, October 6, 2026 | 88 km | **54%**, 0 to 21 | none |
| 23 km north of Dutch Harbor, Alaska, 5.4, July 27, 2025 | 89 km | **50%**, 0 to 17 | none |
| 86 km from Unalaska, Alaska, 5.6, January 26, 2025 | 72 km, later corrected to 59 | **59%**, 0 to 26 | one: **the official number was right** |

Some deep quakes do have many aftershocks. The one of magnitude 8.2 under Fiji in August 2018, 600 kilometers down, had 33 of magnitude 5 or more within a month.

## The tests, and what failed

**First test: our own model against the agency, 224 quakes, 15,084 statements.** It had learned from 3,589 US quakes of 2001 to 2024. The [plan](../plans/aftershocks.md) with seven claims was stored before any outcome of 2025 or 2026 was scored. Three held, four failed.

| Claim | Result |
|---|---|
| Our model has less error than the official chances | **failed**: 7.3% less, but the range is -0.3 to 15.1 |
| A repair of two numbers has less error | **failed**: 4.8% less, range -1.3 to 9.7 |
| After deep quakes the official chances are at least twice what came | held: 4.5% said, 1.0% came (all versions, windows and sizes) |
| Low official chances after shallow quakes come true 1.5 times as often as said | **failed**: 0.85% said, 0.88% came |
| Official chances of 60% or more come true less often than said | held: 82% said, 71% came |
| Our model is honest overall, within a quarter | **failed**: 6.2% said, 4.8% came |
| Placebo: with places dealt out at random the lead falls to less than half | held: it is gone |

**Second test: deep quakes worldwide.** Four claims, written down before any aftershock outside the US was counted. All held.

| Claim | Result |
|---|---|
| Deep: said at least 3 times what came, low end of the range above 2 | 3.7 times, range 3.0 to 4.7 |
| Shallower: said between 0.6 and 1.67 times what came | 1.4 times, 1.3 to 1.5 |
| A repair fitted on US quakes only has less error on the deep ones | 42% less, range 26 to 56 |
| With a circle three times as wide, for quakes located badly, still at least twice | 2.2 times, 1.9 to 2.6 |

**Then we asked why our lead had shrunk** from 22% in the practice years to 7%. That is how we found the hole. The first test had been taken on a record from which cases were removed because of what followed.

**Third test: the complete record.** Five claims, written down after we had seen that quakes without an archived forecast were followed by a bigger one far more often, and before any deleted forecast was read. All held: in a normal search equal or bigger quakes came less than a third as often as said (just: 0.327); in the complete record between half and twice as often; at least three in four of the forecasts followed by one are deleted; shallow quakes had aftershocks within a quarter of what was said; deep ones less than half.

**The first test, repeated once on the complete record** with the same model, nothing tuned: 15.1% less error than the official chances, range 9.3 to 20.5, over 322 quakes and 18,857 statements. The low chances (below 3%) that had looked right came true 1.8 times as often as said. **This is a second look, so we do not count it as a win.** The model is frozen and will be judged on 2027.

**Built twice.** Two other AI agents wrote their own programs from the raw files, without our code, plan or numbers. The deleted forecasts: 3 came where 9.1 were expected, and 15 where 13.1 were (ours: 9.2 and 13.2). If the forecasts in a normal search were a fair sample, 3 or fewer would have a chance of about 2 in 100 for the week, 3 in 1,000 for the month. The world test: 3.7 times too many after deep quakes, range 3.0 to 4.7, and 1.4 for shallow ones, the same as ours. That second agent had seen one line of our log with a result in it; it had fixed its settings before it counted. The first one corrected us: we had blamed every deletion on a bigger quake.

## What this does not show

- The equal or bigger quakes are 15, three of them ties in size. The range is wide: the true figure can lie between 0.6 and 1.7 times what is said.
- Quakes come in bursts and are not independent. Later members of a burst supply 5 of the 15 cases. Counting only the first quake of each burst, a normal search gives 9.9 expected and 2 came within a month, the complete record 13.8 and 10 (0.3 to 1.2 times what was expected).
- "About right" is an average over places. In the first minutes' forecasts, more came than was said on the US mainland (1.2 times), fewer in Alaska (0.8), and none of 3.9 in the Mariana Islands.
- "Shallow is about right" holds for the forecasts issued in the US. In the world test the method said 1.4 times too much for shallow quakes too, inside its own small circle. With a circle three times as wide it was about right for them, and still 2.2 times too high for the deep ones.
- The world test uses the agency's values for subduction zones on every quake. It tests the method, not forecasts that were issued there. The bigger the quake, the smaller the gap: magnitude 6.0 to 6.4 says 39%, 5% came; 7 and more says 86%, 51% came.
- Our repair for deep quakes is too strong for big ones. Fitted on US quakes, mostly of magnitude 5, it leaves one aftershock in 56. For the deep quakes of magnitude 6 and more it then says 5% where 14% came.
- Eleven quakes were left out: the event was no earthquake, or it ended up below magnitude 3.5. Without all quakes that turned out too small for a forecast it is 13.9 expected and 13 came within a month.
- Quakes the network missed cannot be counted. That is why small sizes are left out where it does not see them.

## Stored for 2027

On December 24, 2026 we stored two files. [One](../live/world2027/aftershocks_2027.json), with the fingerprint of the model: our frozen model against the official forecasts of 2027, on the complete record (we give it 80%), and the hole in the archive again (85%; [a note](../live/world2027/aftershocks_2027_note.json) says how expired forecasts are counted). [The other](../live/world2027/deepquakes_2027.json): official forecasts for deep US quakes will again expect at least twice as many as come (93%). Both are scored in January 2028.

**Related work.** [Persh and Houston](https://www.seismosoc.org/Publications/BSSA_html/bssa_94-5/03191.html) (2004) measured how few aftershocks deep quakes have; [Gomberg and Bodin](https://www.washington.edu/news/2021/04/13/deep-earthquakes-within-the-juan-de-fuca-plate-produce-few-aftershocks) (2021) did it for the Pacific Northwest. The USGS has tested [its new system on simulated forecasts](https://hazards.colorado.edu/uploads/poster_session/Schneider_2025NHWPoster.pdf) and the [forecasts for Puerto Rico in 2020](https://www.usgs.gov/publications/prospective-and-retrospective-evaluation-us-geological-survey-public-aftershock). A [2026 preprint](https://arxiv.org/html/2607.24109v1) reports a model that beats the agency's method on quakes of 2024 and 2025 up to 30 kilometers deep; it computed the official method itself. A [student thesis](https://pdxscholar.library.pdx.edu/cgi/viewcontent.cgi?article=1001&context=geology_honorstheses) at Portland State University is described as finding the forecasts for southern Alaska too high; we could not open it. We found no check of the forecasts really issued since 2025, and no warning about the deleted ones. That does not prove there is none.

Code: [oafget.py](../code/augur/oafget.py), [oaf.py](../code/augur/oaf.py), [oafrecord.py](../code/augur/oafrecord.py), [oafdeep.py](../code/augur/oafdeep.py). Numbers: [first test](../results/aftershock_results_exam.json), [second test](../results/aftershock_results_deep.json), [third test](../results/aftershock_results_record.json), [repeat on the complete record](../results/aftershock_results_exam_full.json), [tables](../results/aftershock_tables_deep.json).
