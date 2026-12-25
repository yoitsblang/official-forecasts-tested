# Where the data comes from

No raw data is stored here. Each script fetches its own from the public source.

| Source | Used for |
|---|---|
| NOAA Space Weather Prediction Center, [report archive](https://www.swpc.noaa.gov) | Sun's radio brightness, flares |
| NOAA [STOFS-2D-Global](https://registry.opendata.aws/noaa-gestofs/) and [CO-OPS](https://tidesandcurrents.noaa.gov) tide gauges | coastal high water |
| US National Weather Service text products through the [Iowa Environmental Mesonet](https://mesonet.agron.iastate.edu) | rivers, temperatures, thunder, gusts, rain |
| NOAA Storm Prediction Center | wind, hail, tornadoes |
| EPA AirNow files | air quality |
| [PUDL](https://catalyst.coop/pudl/) (Catalyst Cooperative, CC BY 4.0), US Energy Information Administration | US electricity |
| [Open Power System Data](https://open-power-system-data.org), [Energy-Charts](https://www.energy-charts.info) (Fraunhofer ISE) | European electricity |
| New York ISO, Southwest Power Pool, MISO, ONS (Brazil), AEMO (Australia) | multi-day demand, sun, wind |
| CDC/NCHS [natality files](https://www.cdc.gov/nchs/data_access/vitalstatsonline.htm), [NHANES](https://www.cdc.gov/nchs/nhanes/) | births, waist rule |
| CDC/NCHS [linked birth and infant death files](https://www.cdc.gov/nchs/data_access/vitalstatsonline.htm) | deaths after four weeks |
| Brazil's health ministry, [SINASC live births](https://www.gov.br/saude/pt-br/acesso-a-informacao/sic/dados-em-transparencia-ativa/svsa/natalidade) | the shift-change check in Brazil |
| Brazil's health ministry, [SINASC and SIM](https://opendatasus.saude.gov.br) (births and deaths) | hospital record habits (dropped) |
| Mexico's health ministry, [open data on births and deaths](http://www.dgis.salud.gob.mx/contenidos/basesdedatos/Datos_Abiertos_gobmx.html) (SINAC, DEFUN) | operating rooms at shift change |
| Mexico's statistics office INEGI, [fetal deaths](https://www.inegi.org.mx/programas/edf/) | the same |
| Oak Ridge National Laboratory, [EAGLE-I power outage records](https://doi.org/10.6084/m9.figshare.24237376) | power outages by county |
| NOAA's 3 km storm model, [HRRR archive](https://registry.opendata.aws/noaa-hrrr-pds/) | the same |
| US Census Bureau, housing units, county outlines, centres of population | the same |
| US Department of Education, Federal Student Aid: [loans and grants by school and quarter](https://studentaid.gov/data-center/student/title-iv), cash monitoring lists, closed-school list (archived copy of 1 April 2025) | college closures |
| US Department of Education, IPEDS, through the Urban Institute's [Education Data Portal](https://educationdata.urban.org) (ODC-By 1.0) | the same |
| US Centers for Medicare & Medicaid Services, [nursing home files](https://data.cms.gov/provider-data/topics/nursing-homes) (stars, citations; older copies from the Internet Archive) and [daily nurse staffing](https://data.cms.gov/quality-of-care/payroll-based-journal-daily-nurse-staffing) | nursing homes |
| US Department of Transportation, [crossing inventory, current and old records](https://data.transportation.gov/d/8uv2-y4is) and [crossing crash reports (Form 57)](https://data.transportation.gov/d/7wn6-i5b9); numbers read by hand from the public tool [GXAPS](https://safetydata.fra.dot.gov/gxaps-app/) | rail crossings |
| [BridgeSpan 1.1.0](https://zenodo.org/records/24915907) by Talukder and Sajib (CC BY 4.0), a yearly copy of the National Bridge Inventory 1992 to 2026, checked against the [official records](https://data.transportation.gov/d/pced-83j4) of 2024 and 2025; score formula from the [coding guide of 1988](https://rosap.ntl.bts.gov/view/dot/54178/dot_54178_DS1.pdf) | bridge closings |
| [Unified Agenda](https://www.reginfo.gov/public/do/eAgendaXmlReport), 60 editions, fall 1995 to July 2026, and the [review lists of the White House rules office](https://www.reginfo.gov/public/do/XMLReportList); the names and phone numbers of officials in the files are never read | federal rules |
| [EIA-860M](https://www.eia.gov/electricity/data/eia860m/), the monthly list of US generators, 138 workbooks 2015 to November 2026, and the yearly survey [EIA-860](https://www.eia.gov/electricity/data/eia860/) 2001 to 2014 from the [PUDL archive on Zenodo](https://zenodo.org/records/22710654) | power plants |
| [Federal Register API](https://www.federalregister.gov/developers/documentation/api/v1), every rule and proposal 1995 to December 23, 2026. One request at a time, it refuses more | federal rules |
| US Environmental Protection Agency, [Safe Drinking Water files and compliance download](https://echo.epa.gov/tools/data-downloads), third quarter of 2026, and seven older copies of the compliance download from the [Internet Archive](https://web.archive.org/web/*/https://echo.epa.gov/files/echodownloads/echo_exporter.zip), 2018 to 2025. The columns with the names and contacts of people are not read | tap water |
| US National Highway Traffic Safety Administration, [Fatality Analysis Reporting System](https://www.nhtsa.gov/research-data/fatality-analysis-reporting-system-fars), 2001 to 2024; Pennsylvania's [yearly crash files](https://gis.penndot.pa.gov/gishub/crashZip/Statewide/Statewide_2023.zip), 2006 to 2025 | deadly roads |
| US National Centers for Environmental Information, [Climate Normals 1991-2020 and 1981-2010](https://www.ncei.noaa.gov/products/land-based-station/us-climate-normals) (freeze days by station) and daily minimum temperatures of [GHCN-Daily](https://www.ncei.noaa.gov/products/land-based-station/global-historical-climatology-network-daily), 1961 to 2026, from its open copy on Amazon (`noaa-ghcn-pds`); NOAA Climate Prediction Center, [Oceanic Nino Index](https://www.cpc.ncep.noaa.gov/data/indices/oni.ascii.txt) | frost dates |
| US National Highway Traffic Safety Administration, [crash-test ratings of every rated car](https://static.nhtsa.gov/nhtsa/downloads/Safercar/Safercar_data.csv), with the fatal crash files 2011 to 2024 above. Some weights in it are wrong or missing | star ratings |
| US Geological Survey: [earthquake catalog](https://earthquake.usgs.gov/fdsnws/event/1/) with the archived aftershock forecasts (product type `oaf`), 2000 to December 2026 | aftershock forecasts |
| [Grants.gov](https://www.grants.gov): its public search service, and eleven daily copies of its full list (January 2019 to October 2025) from the [Internet Archive](https://web.archive.org) | grant forecasts |
| [FDA drug shortage list](https://www.accessdata.fda.gov/scripts/drugshortages/) (public), 150 copies of 2019 to 2026 kept by the Internet Archive | drug shortage dates |
| [ICS-209-PLUS](https://doi.org/10.6084/m9.figshare.19858927), version 3: US wildfire reports 1999 to 2020, cleaned file and original forms | wildfire containment dates |
| [simonw/pge-outages-pre-2024](https://github.com/simonw/pge-outages-pre-2024) (Apache 2.0) and [simonw/pge-outages](https://github.com/simonw/pge-outages): copies of PG&E's outage map, 2019 to 2022 and since 2024; [danp/nspoweroutages](https://github.com/danp/nspoweroutages): Nova Scotia Power since December 2020; [richardsondev/rmp-outages](https://github.com/richardsondev/rmp-outages): Rocky Mountain Power since August 2023 | power restoration times |
| English [Wikipedia](https://en.wikipedia.org) (CC BY-SA 4.0): "List of American films of" and "in video games" pages, versions of each quarter day 2011 to 2026 | release dates |
| [TVmaze](https://www.tvmaze.com) (CC BY-SA 4.0): list of shows and episode dates of 5,897 scripted English-language shows, taken December 25, 2026 | TV renewals |
| CDC forecast hubs, European respiratory hub | flu, COVID-19, RSV |
| [Wikidata](https://www.wikidata.org) (CC0) through [QLever](https://qlever.dev) | families |

Check each source's own terms before you reuse its data. CDC files may be used for statistics only; never try to identify anyone.
