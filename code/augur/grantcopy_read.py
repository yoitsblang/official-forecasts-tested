"""Reads one archived copy of the public grants list (zip) into a small file. Standard library only; run with python -I, since the zip comes from outside.
python -I augur/grantcopy_read.py copy.zip out.json"""
import json, sys, zipfile
import xml.etree.ElementTree as E
KEEP = ("OpportunityID", "OpportunityNumber", "OpportunityTitle", "AgencyCode", "PostDate", "LastUpdatedDate", "EstimatedSynopsisPostDate", "EstimatedSynopsisCloseDate", "ArchiveDate", "Version", "EstimatedTotalProgramFunding", "CFDANumbers", "CategoryOfFundingActivity", "FundingInstrumentType")
z = zipfile.ZipFile(sys.argv[1]); i = next(i for i in z.infolist() if i.filename.endswith(".xml")); assert i.file_size < 2e9; F, S, root = [], [], None
with z.open(i) as f:
    for ev, e in E.iterparse(f, events=("start", "end")):
        if root is None: root = e; continue
        t = e.tag.split("}")[-1]
        if ev == "end" and t.startswith("Opportunity") and "Detail" in t:
            d = {c.tag.split("}")[-1]: (c.text or "")[:300] for c in e}
            if "Forecast" in t: F.append({k: d[k] for k in KEEP if d.get(k)})
            else: S.append([d.get("OpportunityID"), d.get("PostDate"), d.get("OpportunityNumber"), d.get("OpportunityTitle")])
            root.clear()
json.dump(dict(forecasts=F, announced=S), open(sys.argv[2], "w", encoding="utf8")); print(sys.argv[1], "forecasts", len(F), "announcements", len(S))
