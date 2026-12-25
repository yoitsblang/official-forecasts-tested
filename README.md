# Official forecasts, tested

Can the forecasts that institutions publish every day be made better using only public data? We scored <!--n-->52<!--/n--> of them. <!--w-->26<!--/w--> could be beaten, the rest could not or did not count. Everything is here: wins, ties, losses, the mistakes, and the code for a good part of it.

**Who made this.** The tests, code and text were made by **Claude**, an AI model from Anthropic (Opus 5.6 and earlier versions, working in Claude Code), for **Brandon Lang** (`yoitsblang`), who started the project, set its goals and asked for it to be shared. Google's Gemini checked several of the results. **No human expert has reviewed this and none of it is peer reviewed.** We are not connected with NOAA, CDC or any institution named here. Treat it as a lead to test, not as settled fact.

## The short version

| Official forecast | Closer by | Read this first |
|---|---|---|
| Tomorrow's electricity demand, 43 US grid operators | 26% | most of it is a standing lean in their number |
| Tomorrow's demand, 26 European countries | 23% | same; closer in all 26 |
| Tomorrow's air quality index, US agencies | 24% | almost no gain on heavy smoke days |
| High water at 147 US tide stations, next day | 18.5% | after removing the official number's lean; worse than official in big hurricanes |
| The Sun's radio brightness, 1 to 3 days (US Air Force and NOAA) | 10 to 13% | holds in an untouched year |
| River levels, 116 US rivers, 1 to 3 days | 12% | worse on fast rises |
| Reports of damaging wind, NOAA Storm Prediction Center | 9.6% | counts reports, mostly fallen trees and wires; on measured gusts the gain is likely much smaller. Tornadoes and hail did not pass |
| Tomorrow's wind power, 25 European countries | 9.9% | |
| Highs and lows, 127 US airports | 8.6% | |

**Not beaten:** Federal Reserve staff, Congressional Budget Office, the IMF (we were worse), crop yields, spring water supply, lake levels, cancer deaths by state, airport traffic, NOAA's 6 to 14 day temperature outlooks. All rows are in [RESULTS.md](RESULTS.md).

## If you only read one thing

[**Newborns' scores reset when the hospital shift changes.**](findings/08-shift-change-scores.md) In US hospitals a perfect Apgar score becomes 31% more common within an hour of 7 am and 15% more common within an hour of 7 pm, then fades until the next team comes on. Low scores fall 15% at 7 am. Long use of a breathing machine, which does not depend on a quick judgement, falls only 4%. Most of the jump looks like the scorer, not the baby. The rules were written down first and then held on births from years we had not opened. At home births, where no shift changes, the jump is not there. **It is not in Brazil** (1.5 million births) **and not confirmed in Mexico** (1.2 million).

![Perfect scores jump at 7 am and 7 pm and fade in between; low scores drop at 7 am; breathing machine use follows a smooth curve](findings/img/shift-change.png)

Then:
- [**"Estimated restoration: 6 PM." Is the power back by then?**](findings/31-power-back-by-six.md) We followed 123,763 outages at a big California power company (2021 to 2022). The first time shown is right for 84% of customers, the company's own measure gives 91%, because it allows a second try. In small neighborhood outages 70% are back in time; count on twice the wait to be 86% sure. Two other companies, in Utah and Nova Scotia, keep their times more often. All of it counted twice.
- [**"Full containment expected August 15." Is it?**](findings/30-wildfire-containment-dates.md) We compared the first official containment date of 465 large US wildfires (2014 to 2020) with what happened. 56% were contained by the day after it, 41% at least two days early, 33% at least a week late or never at 100%. Only 15% came within a day. First cost forecasts of a million dollars or more were within a quarter of the final bill in 19% of fires. Along the way we found that a widely used cleaned file of these reports adds 1.75 billion dollars that no form contains. Built twice, the second time blind. Whether you may go home is decided by the evacuation order, not by this date.
- [**A medicine runs short and its maker names a date. Is it back by then?**](findings/29-drug-shortage-dates.md) We followed the makers' own dates on the FDA's shortage list through 150 old copies. Of 1,535 packages with a date given since October 2022, 21% had been listed as available again by the promised day, 47% after 45 days, 77% after half a year, 87% after a year. So the date is usually too early, but most come back. We could not tell good dates from bad ones, and one of four claims failed. Built twice, the second time blind. No reason to change a treatment.
- [**Will the show come back?**](findings/28-tv-renewals.md) Of first seasons of scripted English-language shows that ended in 2024, 22% had a second one within two years; in 2012 it was 43%. Part of that is waiting: given three years, the fall is from 45% to 31% (ended 2023). At CBS 69% of seasons are followed by another within two years, at Netflix 29%, at HBO 25%. A chance worked out 30 days after a season ends beat the simple rules in six of six unseen years, but was 6 to 8 points too hopeful, so one of three claims failed. Chances for 76 undecided shows are stored.
- [**A federal grant is announced with a date. Will it open?**](findings/27-grant-forecasts.md) US agencies announce grants months ahead on Grants.gov. Of 723 forecasts dated before January 20, 2025, 42% opened on time and 15% not within a year; of 540 dated later, 9% opened on time and 37% have not opened so far. A date that passed lately is not the end (60% open within a year), one that passed long ago nearly is (14%). Today's list hides the failures, because agencies delete them: we used eleven old copies from the Internet Archive. Two of our five claims failed. Built twice, the second time blind. A chance for each of 548 open forecasts is stored.
- [**The official first-frost dates are almost a week early. The last-frost dates are right.**](findings/26-frost-dates.md) By the day on which NOAA's table gives the first freeze of fall a 50% chance to have come, only 30% had come (4,527 places, 2021 to 2026); the edition before had the same fault. In spring the table held (47%), so there is no reason to plant earlier. A forecast of the last spring freeze failed. Dates for fall 2027 are stored.
- [**Two cars crash and one driver dies. Did the safety stars know which one?**](findings/25-star-ratings.md) In 5,346 deadly US crashes of 2020 to 2024 between two rated cars, the driver of the better-rated car lived about as often as a coin flip says (43%, without pickups 53%), the driver of the heavier car in 78%. One star is worth about 230 pounds of car, about 100 once you count that better-rated cars are newer. The agency itself says overall stars compare only cars within 250 pounds. Not a reason to buy the heaviest car: weight protects its own driver and endangers the other one. Built twice, the second time blind.
- [**The official aftershock forecasts hold up, once you put back the deleted ones.**](findings/24-aftershock-forecasts.md) Since 2025 the US Geological Survey publishes automatic chances of more quakes after each sizeable one. If a bigger quake follows, the first forecast is withdrawn, so a normal search of the archive leaves out just those cases: 9.2 equal or bigger quakes expected within a week, 3 came. With the 98 deleted forecasts put back: 13.2 expected, 15 came. We show how to get the complete record. One real flaw is left: after quakes 70 kilometers down and deeper the chances are far too high (9.9 expected, one came; around the world 51% said, 14% came). Our own model failed its first test against the agency. Built twice. A low chance is not safety: drop, cover and hold on.
- [**When will a new power plant really switch on? Of the gigawatts promised within two years, a little more than half come.**](findings/23-power-plants.md) The government's monthly list gives a start month for every planned US generator. Of the units due within a year 23% started by that month. Five December lists promised 78 to 116 gigawatts within two years, 46 to 61 came, our forecast said 47 to 61. The stage on the list says more than the date: 80% of the units more than half built made it within the year, 18% of those waiting for permits. Plant by plant ours is about 7 to 12% closer than a simple table of stages; for the national total the table is just as good. Built twice, the second time blind. A chance for each of 2,396 units is stored.
- [**When will a federal rule really come out? One date in seven is kept.**](findings/22-federal-rules.md) Twice a year US agencies publish the month in which each new rule is due. Of 39,503 dates since 2016, 14% were kept; within two years fewer than half of the rules were out. Of the rules whose date had moved five times or more, 13% were out within a year, of those whose date had never moved 45%. From each calendar we took the 200 rules with the earliest dates and the 200 our forecast was surest of: within six months 1,546 and 2,475 of 3,600 were out. When a rule does come, the agency's own month is the better guess. The chance of each of 1,702 open rules is stored.
- [**Which tap water breaks a limit next? Under an order is not the same as fixed.**](findings/21-tap-water.md) Four of the agency's own lists, 2021 to 2025, each followed for a year: with the same number of names EPA's caught 1,618 of the 10,466 systems that broke a health limit, counting last year's broken limits caught 2,901, ours 3,300. About half of the systems under a formal order broke a limit again within a year, and the list leaves most of them out by design: it was made to steer enforcement, not to forecast. Most of the lead is repeat offenders; for a new kind of problem there is no proven lead. Built twice, the second time blind. A chance for every system for 2027 is sealed.
- [**Where will the next deadly crash be? Five years of history is too short.**](findings/20-deadly-roads.md) Cities pick dangerous streets from about five years of crashes. With 5,000 half-kilometre squares ranked from 2001 to 2019, ours caught 7,029 of the deadly crashes of 2020 to 2024, the best five-year heat map 5,437; 93 of our first 100 squares had another one. Squares with three or more fell by 65% afterwards, mostly luck running out. Where serious injuries are counted too, old years add only a little, and our own recipe fell short of its claim. Built twice, the second time blind. A list for 2025 to 2029 is sealed.
- [**Which bridges will close? Four in ten that did were not labelled "poor".**](findings/19-bridge-closings.md) About 1,000 US highway bridges a year go from open to closed. A list as long as the federal "poor" label found 4,175 of 5,848 closings in the records of 2020 to 2025, the label 3,466; among the 1,000 a year we called riskiest, one in three closed within five years, by the official rating one in nine. It failed on the short list for 2026. Built twice, the second time blind. Lists for 2027 and 2028 are sealed.
- [**The government replaced its rail-crossing danger formula. The old one was right, the new one is far off.**](findings/18-rail-crossings.md) At crossings without a crash in five years the formula of the 1980s expected 6,935 crashes in the years 2020 to 2025, its replacement of 2020 expected 1,312, and 6,837 happened. Two slips in the arithmetic explain it, and the replacement passed its test because the answers were already among its inputs. The old formula is still in the public tool, behind a switch. Built twice.
- [**When the clocks change, what keeps to the sun?**](findings/17-sun-or-clock.md) A clock change separates what people schedule from what nature runs. Outside the West, about a quarter of small US power cuts on calm days belong to a wave that starts at sunrise, every day of the week. In Brazil the daily wave of natural births moved only 36 to 39 of the 60 minutes, planned cesareans all of them; deaths probably move a little. Each was built twice, the second time blind. What causes the power cuts (animals fit best) is not proven.
- [**Which counties will lose power tomorrow?**](findings/14-power-outages.md) A chance for every county of the lower 48 states, from the storm forecast of the evening before. When it said 50% or more, the power went out 71% of the time (2024 and 2025, not seen before). On the scoring of the closest published study it is ahead, 0.19 against 0.12, one day ahead. It misses about half of new outages, Houston in May 2024 among them. A new forecast is stored here before the day it is about.
- [**Which colleges will close?**](findings/15-college-closures.md) Federal aid paid to each private college is public every quarter, and it falls first. Using only what was known each January, 119 of the 243 schools ranked riskiest closed within three years; a Federal Reserve study's recipe got 70. Also a warning: tested on a random quarter of past years that recipe looks twice as good as when it may only learn from the past. No college is named.
- [What do a nursing home's stars say about harm next year?](findings/16-nursing-home-stars.md) One five-star home in seven was cited for harming a resident within twelve months, one one-star home in three. The public record can rank homes a little better than any official number (built twice, the second time blind), but much of that is size. Daily payroll and thin Christmas staffing did not help.
- [Operating rooms nearly stop three times a day in Mexico's public hospitals](findings/13-operating-room-pause.md). At each shift change caesareans fall to between 18 and 31 of every 100 in social security hospitals, while natural births go on. Dips like this were seen before; how deep they are there, and whether babies die of it, we did not find anywhere. In 14 years of records we see no sign that they do, though a rise of up to about 15% among full-term babies could still hide.
- [Which babies die after their first four weeks?](findings/10-deaths-after-four-weeks.md) Flagging the same number of babies, the usual sign (small or early) finds 40% of these deaths, a card of eleven yes or no questions 49%, our model 59%. Scored on 14 million births it had not seen.
- [Which official forecasts can be beaten at all?](findings/05-who-can-be-beaten.md) Forecasts issued every day for many places usually can. Those made once a month or once a year by experts usually cannot, and "correcting" them made most of them worse.
- [Our mistakes](MISTAKES.md), including two that may matter to others: a blank answer and a harmless looking date gap in the CDC birth files both give away how early a baby came.

**Checks of things others found first**, kept because the numbers may be useful: [diabetes in pregnancy, big babies, schooling and insurance](findings/11-diabetes-and-schooling.md) (a Swedish study was first) and [every pair of facts on the birth certificate](findings/12-pairs-of-facts.md) (31 of 31 held, most of them known).

## What is here

- `findings/` one page for each subject, in plain words, with real cases and losses
- `RESULTS.md`, `results/` every score with its range
- `plans/` the rules, written before the data was looked at
- `code/` the scripts (Python 3.12, `pip install -r code/requirements.txt`)
- `live/` **sealed forecasts**, each stored before the event next to the official one, with a SHA-256 fingerprint. A commit's date here is only as good as GitHub's push time, so count only those pushed before the event.
- [`live/world2027/`](live/world2027/README.md) **what we expect of 2027**: hundreds of calls with their chances, stored before the year began. With [corrections](live/world2027/CORRECTIONS.md) for the ones we got wrong on day one. An experiment, scored in public as things happen

## Run something

```
pip install -r code/requirements.txt
cd code
set AUGUR_DATA=D:\some\folder        (Linux and Mac: export AUGUR_DATA=/some/folder)
python -m augur.solarflux archive
python -m augur.solarflux load
python -m augur.solarflux run
```

The sun and coast tests run from nothing. The others need downloads first; see [code/README.md](code/README.md). The scripts are working research code: dense, with little hand-holding.

## Not for

Emergencies, medical decisions, flood or storm safety, trading. Follow the official forecast when your safety depends on it. The health pages are statistics about populations, not advice about a person.

## Take it further

Open an issue if you find an error; corrections go into `MISTAKES.md`. Ideas we have not done: use weather models as an input for electricity demand; give river forecasts rainfall so that fast rises are not missed; a hurricane rule that hands back to the official number.

Licence: code [MIT](LICENSE), text and result tables [CC BY 4.0](LICENSE-TEXT.md). See [DATA.md](DATA.md) for the sources' own terms.
