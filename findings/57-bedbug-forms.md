# The bedbug form your New York landlord gives you: how often does it say zero where the city had found them?

**In plain words.** In New York City every owner of a building with three or more homes must report once a year how many apartments had bedbugs. The receipt goes to new tenants, or it hangs in the building. The city's own inspectors find bedbugs too, and what they write up can be looked up by anybody. We put the two next to each other for 137,310 forms.

- **In 600 buildings the city had found bedbugs during the very year the form is about. In 48% of them the form says 0 apartments.**
- **It is not only that owners did not know.** In 355 of these buildings the owner or manager had already signed to the city that the bedbugs were dealt with, before they made the form. 43% of those forms still say 0.
- **Small buildings are worse.** Under 20 homes 58% say 0, from 100 homes up 37%.
- **The city's record tells you more than the form.** Among buildings whose form says 0, the city found bedbugs again within the nine months after the form in 8% of those with a finding the year before, and in 0.6% of buildings of the same size and district without one. A tenant complained of bedbugs in 19% against 2.7%. Once the city has written up a building, it makes little difference what the form says.

![Forms that say zero where the city had found bedbugs](img/bedbug-forms.png)

**What to do with it.** Before you sign a lease in New York, look the building up on the housing department's page ([HPD Online](https://hpdonline.nyc.gov/hpdonline/)) and read the violations and the complaints for the last two years; search for "bedbugs". A form that says 0 is not an all-clear if the city's page says otherwise. Ask the owner about the difference. If a form says 1 or more, that is not the worst sign: this owner at least counts.

**The form is not worthless.** Owners report bedbugs in ten times as many buildings as the city finds. And where the city found nothing, a form with 1 or more goes with three times as many later findings as a form with 0. Neither list is complete: the way they overlap suggests that 6 to 8% of these buildings have bedbugs in a year, while 3.5% of the forms say so. That is a rough estimate.

**What the owner is asked.** The city wants "the number of units, as reported by a tenant or otherwise known to the property owner, to have had a bedbug infestation" from November to October ([the city's form](https://www.nyc.gov/assets/hpd/downloads/pdfs/services/bedbug-annual-filing-form.pdf)).

**How we counted.** Years ending October 2024 and October 2025. The last form made by the end of the following March counts; about 70% of the buildings with a finding had made one by then. A finding is a violation whose text names bedbugs. Ten claims were written down before any form for these two years was downloaded. **All ten came true**, one of them only just (we had said the city finds bedbugs again in at least 8%; it was 8.04%). In the two years before, 42% of the forms said 0.

**Second count.** A second program, written without seeing our code or numbers, found the same 600 buildings. By its count 47% of the forms say 0 (43% where the repair had been signed), and the later findings are 8 against 0.6%, the later complaints 19 against 2.7%. The small difference comes from owners who sent two forms on the same day. It checked twelve buildings by address, and all twelve were matched correctly. 98% of the city's findings name an apartment, so they are not about hallways. Even where the city had written up two or more findings in the year, 37% of the forms say 0. The paper form tells owners to enter a number in every box. Neither of us could see the online form behind the city's login; if it starts with a 0 in the box, some of these zeros are only boxes nobody touched.

**What this does not show.** We do not say that any owner lied, and we name no building. A form may be filled in by somebody who never saw the city's letter. More than half of the later findings are in the same apartment as before, so your own risk in another apartment is smaller than the building's. The city has written fewer bedbug violations since 2025, so an empty city record means less than it did.

**Known before.** The duty to file is well described. We did not find a comparison of the forms with the city's own findings.

Data: [Bedbug Reporting](https://data.cityofnewyork.us/d/wz6d-d3jb), [Housing Maintenance Code Violations](https://data.cityofnewyork.us/d/wvxf-dwi5), [Complaints](https://data.cityofnewyork.us/d/ygpa-z7cr). Code: `code/augur/bedbugs.py`, `code/augur/bedbugs_break.py`. Plan: `plans/bedbug-forms.md`.
