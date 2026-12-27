# F348: forecasts that tell each other (written 2026-12-26, before the exam is opened)

World model, second building step. Every model of ours looks only at its own series. Question: does a model get better when it also hears what the others say about the same hour?

**Where the idea came from, honestly.** After the exam of F347 I read the list of the 25 days on which Europe's forecasts missed most together. Several lie on sunny or windy weekends (April 5, 2026: wind 16 GW and sun 7 GW under forecast). So the idea was born from exam years. The size of the effect, the model and the claims below come only from data up to December 31, 2023; the numbers of 2024 to 2026 by share or price have not been looked at.

**Mechanism.** When wind and sun together promise more than Europe can use, the price drops under zero and wind farms are switched off. The wind forecast says what the wind could make. It cannot know about the switch.

**Data.** Our walk-forward forecasts for wind, sun and demand (F217, F215, F205), 26, 24 and 29 countries, hourly; the official forecasts; Germany's day-ahead price (SMARD), public at 1 PM the day before. Everything used is known the evening before.
**Model.** A correction of our own forecast, trees, learned on all days before each half year, refit every six months. Wind and sun: learned and used only in hours with more than 40% (learning: 30%) wind and sun in Europe's demand or a German price at or under 1 euro (learning: 20). Inputs: share for Europe, its highest of the day, the country's own share, the West's share, weekday, holiday, hour, width, own forecast, how such hours went lately, country, price. Demand: used in every hour, with the same plus its own past misses.
**Rivals.** *ours* = the forecast as it was; *alone* = the same correction without anything from the others (shows whether it is the talking that helps, not the second look); *noprice* = everything but the price.

**Practice, July 2022 to 2023.** Wind came short of our forecast by 15 to 37% in Germany, the Netherlands and Denmark at prices of minus 20 euro and less, by 1% at 60 and more. Correction: hours at zero or less 6.5% closer (4.3 to 8.0), in the West 19% (12 to 26), hours over 50% share 6.6%; high share with a normal price: nothing (-0.3%). Demand: 0.6% closer. Sun: 0.9% WORSE, so no claim for it.

**Exam: January 1, 2024 to December 21, 2026, once.** (My chance.)
1. Wind, hours with a price at or under 1 euro: closer than *ours* by at least 4%, 95% range above zero (75%).
2. The same in Germany, the Netherlands, Denmark, Belgium: at least 10% (70%).
3. The same hours, all countries: closer than *alone*, range above zero (75%). This is the test of the talking itself.
4. Wind, all hours together: closer than *ours*, range above zero (75%).
5. At prices of minus 20 or less, wind comes short of the OFFICIAL forecast by at least 15% in each of Germany, the Netherlands and Denmark; at 60 and more by under 5% in Germany and the Netherlands (70%).
6. High share (over 40%) but price over 20: change between -2 and +2%, so it is the price and not the wind (75%).
7. After the correction the shortfall at or under 1 euro is less than half of what it was (80%).
8. Demand, all hours: closer than *ours*, range above zero (60%), and closer than *alone*, range above zero (70%).
Sun: reported, no claim (I expect a loss or nothing; the number of hours under zero has grown a lot, so it may turn).
