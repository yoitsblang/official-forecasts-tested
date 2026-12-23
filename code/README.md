# The scripts

Set `AUGUR_DATA` to a folder with room for downloads. Results are written to `research/` and sealed forecasts to `ledger/` next to the `augur` folder. `curl` must be on the path.

**These two run from nothing, on public files they fetch themselves:**

```
python -m augur.solarflux archive     # NOAA's yearly report archives, about 3 MB
python -m augur.solarflux load
python -m augur.solarflux run         # 2003 to 2025
python -m augur.solarflux fresh       # this year's reports
python -m augur.solarflux final       # the untouched year 2026
python -m augur.solarflux call        # a forecast for the next three days

python -m augur.coast fetch           # one small file a day since June 2021
python -m augur.coast gauges          # hourly tide gauges, takes a while: be kind to the server
python -m augur.coast build
python -m augur.coast table
python -m augur.coast run
python -m augur.coast call
```

**These need files you download first.** The loaders are not all here, so read the top of each script for what it expects.

| Script | Needs |
|---|---|
| `rivers.py`, `rivercall.py` | fetch their own data, one request at a time, for hours |
| `births.py`, `birthscan.py`, `births_pred.py`, `birthclock.py` | CDC natality "US" zip files in `births/zip`, and 7-Zip (`SEVENZIP` = path to it) |
| `waistrule.py` | NHANES files and a table of participants made from them |
| `families.py` | Wikidata exports as tab-separated files |
| `eurogrid.py`, `usgrid.py` | Open Power System Data; PUDL's EIA-930 table |
| `usiso.py`, `uswind.py` | public files of New York ISO, Southwest Power Pool, MISO |
| `outagedata.py`, `outagewx.py`, `outagetab.py`, `outage.py`, `outagecmp.py`, `outagelive.py` | in this order. The first two fetch outage records (about 11 GB) and storm model fields (many hours). Also needed and not fetched here: county outlines, centres of population and housing units (Census), the grid of the storm model, the storm outlook archive and the storm reports behind the storm squares. `outagelive.py` needs the trained models |
| `collegeget.py`, `collegetab.py`, `college.py` | in this order. The first fetches the quarterly aid files and cash monitoring lists. Also needed and not fetched here: the IPEDS tables from the Education Data Portal in `college/ipeds`, and an archived closed-school list in `college/closed` |
| `nursingget.py`, `nursingold.py`, `nursing.py` | in this order. The first fetches nine years of daily payroll by quarter and keeps small tables; the second fetches older copies of the star and citation files. The newest citation file must be downloaded by hand |
| `ustemp.py` | National Blend station bulletins from the Iowa archive |

Module names and references such as "Part AJ" point to working notes that are not public.
