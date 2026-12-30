"""F538: children in public housing per school district, against who gets Impact Aid. python -m augur.impactaid get | ct | place | read      Rules: research/impactaid/PLAN.md"""
import json, sys, time
from pathlib import Path
from .paths import DATA
import pandas as pd, requests
from augur import floodnames as F

D = DATA / "impactaid"; D.mkdir(parents=True, exist_ok=True)
L = "https://services.arcgis.com/VTyQ9soqVukalItT/arcgis/rest/services/Public_Housing_Developments/FeatureServer/0/query"
KEEP = "OBJECTID,PARTICIPANT_CODE,FORMAL_PARTICIPANT_NAME,DEVELOPMENT_CODE,PROJECT_NAME,PD_STATUS_TYPE_CODE,TOTAL_DWELLING_UNITS,ACC_UNITS,TOTAL_OCCUPIED,NUMBER_REPORTED,PCT_REPORTED,PEOPLE_PER_UNIT,PEOPLE_TOTAL,CHLDRN_MBR_CNT,PCT_FEMALE_HEAD_CHILD,PCT_AGE62PLUS,STD_CITY,STD_ST,CURCOSUB_NM,PLACE_NM2KX,CURCNTY_NM,LAT,LON,LAST_UPDT_DTTM"


def get():
    R = []; at = 0
    while True:
        j = requests.get(L, params=dict(where="1=1", outFields=KEEP, returnGeometry="false", orderByFields="OBJECTID", resultOffset=at, resultRecordCount=1000, f="json"), headers={"User-Agent": "ResearchClient/1.0"}, timeout=120).json(); R += [x["attributes"] for x in j["features"]]; at += len(j["features"]); time.sleep(1)
        if not j.get("exceededTransferLimit"): break
    pd.DataFrame(R).to_parquet(D / "ph.parquet"); print("buildings", len(R)); A = []; p = 1
    while True:
        j = F.ask("search/spending_by_award/", dict(filters=dict(award_type_codes=["02", "03", "04", "05"], program_numbers=["84.041"], time_period=[dict(start_date="2022-10-01", end_date="2026-12-29")]), fields=["Award ID", "Recipient Name", "Recipient UEI", "Award Amount", "Start Date", "Base Obligation Date", "Place of Performance State Code", "Recipient Location"], limit=100, page=p, sort="Award Amount", order="desc")); A += j["results"]
        if not j["page_metadata"]["hasNext"] or p >= 95: break
        p += 1; time.sleep(.3)
    json.dump(A, open(D / "paid.json", "w")); print("awards", len(A), "pages", p)


def ct():
    d = pd.read_parquet(D / "ph.parquet"); print(d.describe().T.iloc[:, :8].to_string()); print(d.PD_STATUS_TYPE_CODE.value_counts().to_dict()); c = d[d.STD_ST == "CT"]; g = c.groupby("CURCOSUB_NM").agg(buildings=("OBJECTID", "size"), units=("TOTAL_DWELLING_UNITS", "sum"), occupied=("TOTAL_OCCUPIED", "sum"), people=("PEOPLE_TOTAL", "sum"), kids=("CHLDRN_MBR_CNT", "sum")).sort_values("kids", ascending=False); print(g.head(25).to_string())


def place(least=500):
    """the school district at each building's point, only in counties with enough children to matter"""
    d = pd.read_parquet(D / "ph.parquet"); d["kids"] = d.CHLDRN_MBR_CNT.clip(lower=0); k = d.groupby(["STD_ST", "CURCNTY_NM"]).kids.transform("sum"); d = d[(k >= int(least)) & (d.kids > 0) & d.LAT.notna()]; f = D / "dist.json"; Z = json.load(open(f)) if f.exists() else {}; print(len(d), "buildings", flush=True)
    for n, r in enumerate(d.itertuples()):
        key = f"{r.LAT:.5f},{r.LON:.5f}"
        if key in Z: continue
        got = None
        for layer in (14, 16, 15):  # unified, elementary, secondary
            try: j = requests.get(f"https://tigerweb.geo.census.gov/arcgis/rest/services/TIGERweb/School/MapServer/{layer - 14}/query", params=dict(geometry=f"{r.LON},{r.LAT}", geometryType="esriGeometryPoint", inSR=4326, spatialRel="esriSpatialRelIntersects", outFields="GEOID,NAME", returnGeometry="false", f="json"), headers={"User-Agent": "ResearchClient/1.0"}, timeout=60).json()
            except Exception: time.sleep(5); break
            if j.get("features"): got = [j["features"][0]["attributes"]["GEOID"], j["features"][0]["attributes"]["NAME"], layer - 14]; break
        Z[key] = got; time.sleep(.25)
        if n % 100 == 0: json.dump(Z, open(f, "w")); print(n, r.STD_ST, got, flush=True)
    json.dump(Z, open(f, "w")); print("done")


GEN = set("THE OF SCHOOL SCHOOLS DISTRICT DISTRICTS BOARD EDUCATION EDUC PUBLIC CITY COUNTY CO UNIFIED INDEPENDENT ELEMENTARY AREA AND FOR INC TOWN TOWNSHIP PARISH CENTRAL DIST DEPARTMENT DEPT ISD NO MUNICIPAL COMMUNITY SYSTEM METROPOLITAN CONSOLIDATED IN UNIT CORPORATION EXEMPTED VILLAGE LOCAL PUBLICAS ESCUELAS DE UNION HIGH".split())
words = lambda x: frozenset(w for w in "".join(c if c.isalnum() else " " for c in str(x).upper()).split() if w not in GEN)


def read():
    d = pd.read_parquet(D / "ph.parquet"); Z = json.load(open(D / "dist.json")); d["kids"] = d.CHLDRN_MBR_CNT.clip(lower=0); d["g"] = [Z.get(f"{a:.5f},{b:.5f}") for a, b in zip(d.LAT.fillna(0), d.LON.fillna(0))]; d = d[d.g.notna()]; d["id"] = [x[0] for x in d.g]; d["district"] = [x[1] for x in d.g]; g = d.groupby(["STD_ST", "id", "district"]).agg(kids=("kids", "sum"), buildings=("kids", "size"), hidden=("CHLDRN_MBR_CNT", lambda x: int((x < 0).sum())), city=("STD_CITY", lambda x: x.mode().iloc[0]), rad=("PCT_REPORTED", "median")).reset_index().sort_values("kids", ascending=False)
    A = json.load(open(D / "paid.json")); a = pd.DataFrame([dict(name=x["Recipient Name"], st=x["Place of Performance State Code"] or (x["Recipient Location"] or {}).get("state_code"), city=(x["Recipient Location"] or {}).get("city_name") or "", amt=x["Award Amount"], first=x["Base Obligation Date"] or "") for x in A]); a = a[a["amt"] > 0]; a["w"] = a.name.map(words); a["year"] = a["first"].str[:4]; R = []
    for r in g[g.kids >= 400].itertuples():
        b = a[a.st == r.STD_ST]; w = words(r.district); near = b[pd.Series([len(w & x) > 0 or str(c).upper() == str(r.city).upper() for x, c in zip(b.w, b.city)], index=b.index, dtype=bool)]; y = near.groupby("name").amt.agg(["sum", "size"]); R.append(dict(st=r.STD_ST, id=r.id, district=r.district, city=r.city, kids=int(r.kids), buildings=r.buildings, near="; ".join(f"{n} [{int(v['sum'])}/{int(v['size'])}]" for n, v in y.iterrows())[:300]))
    r = pd.DataFrame(R); r.to_csv(D / "read.csv", index=False); print(len(r), "districts with 400 or more;", (r.kids >= 800).sum(), "with 800 or more"); print("no payee with a like name or city:", ((r.kids >= 800) & (r.near == "")).sum(), "of these;", ((r.kids.between(600, 799)) & (r.near == "")).sum(), "of 600 to 799"); print(r[r.kids >= 600].to_string())


def official():
    """the department's own two payment tables (all applicants and payments, fiscal 2021 to 2028), out of the pages' data block"""
    for n, o in (("individual-impact-aid-payments-grouped-fiscal-year", "ed_paid"), ("total-impact-aid-basic-support-payments-detail", "ed_detail")):
        t = requests.get(f"https://impactaid.ed.gov/report/{n}/", headers={"User-Agent": "ResearchClient/1.0"}, timeout=120).text; d = pd.DataFrame(json.JSONDecoder().raw_decode(t[t.index("var tableData = ") + 16:])[0]); d.to_parquet(D / f"{o}.parquet"); print(o, len(d), d.FISCAL_YEAR.value_counts().sort_index().to_dict()); time.sleep(2)


ST = dict(zip("Alabama,Alaska,Arizona,Arkansas,California,Colorado,Connecticut,Delaware,District of Columbia,Florida,Georgia,Hawaii,Idaho,Illinois,Indiana,Iowa,Kansas,Kentucky,Louisiana,Maine,Maryland,Massachusetts,Michigan,Minnesota,Mississippi,Missouri,Montana,Nebraska,Nevada,New Hampshire,New Jersey,New Mexico,New York,North Carolina,North Dakota,Ohio,Oklahoma,Oregon,Pennsylvania,Puerto Rico,Rhode Island,South Carolina,South Dakota,Tennessee,Texas,Utah,Vermont,Virginia,Virgin Islands,Washington,West Virginia,Wisconsin,Wyoming,Guam".split(","), "AL,AK,AZ,AR,CA,CO,CT,DE,DC,FL,GA,HI,ID,IL,IN,IA,KS,KY,LA,ME,MD,MA,MI,MN,MS,MO,MT,NE,NV,NH,NJ,NM,NY,NC,ND,OH,OK,OR,PA,PR,RI,SC,SD,TN,TX,UT,VT,VA,VI,WA,WV,WI,WY,GU".split(",")))


def match(least=600):
    """each district with enough children, beside every applicant of its state with a like name"""
    d = pd.read_parquet(D / "ph.parquet"); Z = json.load(open(D / "dist.json")); d["kids"] = d.CHLDRN_MBR_CNT.clip(lower=0); d["g"] = [Z.get(f"{a:.5f},{b:.5f}") for a, b in zip(d.LAT.fillna(0), d.LON.fillna(0))]; print("asked, no district found", sum(1 for v in Z.values() if v is None), "of", len(Z)); d = d[d.g.notna()]; d["id"] = [x[0] for x in d.g]; d["district"] = [x[1] for x in d.g]
    g = d.groupby(["STD_ST", "id", "district"]).agg(kids=("kids", "sum"), buildings=("kids", "size"), city=("STD_CITY", lambda x: x.mode().iloc[0])).reset_index().sort_values("kids", ascending=False); a = pd.read_parquet(D / "ed_detail.parquet"); a["p"] = pd.to_numeric(a.PAYMENT_7003, errors="coerce").fillna(0); a["st"] = a.STATE.map(ST); print("states not known", a[a.st.isna()].STATE.unique())
    y = [str(k) for k in range(2021, 2029)]; w = a.pivot_table(index=["st", "IMPACT_AID_NUMBER"], columns="FISCAL_YEAR", values="p", aggfunc="sum")[y]; nm = a.groupby("IMPACT_AID_NUMBER").agg(name=("LEA_NAME", "last"), county=("COUNTY_NAMES", "last")); R = []
    for r in g[g.kids >= int(least)].itertuples():
        b = w.loc[r.STD_ST] if r.STD_ST in w.index.get_level_values(0) else w.iloc[:0]; mine = words(r.district) | words(r.city); near = [(i, nm.name[i]) for i in b.index if mine & words(nm.name[i])]
        R.append(dict(st=r.STD_ST, id=r.id, district=r.district, city=r.city, kids=int(r.kids), buildings=r.buildings, near="; ".join(f"{n} #{i} " + "/".join("-" if pd.isna(v) else str(int(v / 1000)) for v in b.loc[i]) for i, n in near[:6])))
    R = pd.DataFrame(R); R.to_csv(D / "match.csv", index=False); print(len(R), "districts;", (R.kids >= 800).sum(), "with 800 or more; no applicant with a like name", ((R.kids >= 800) & (R.near == "")).sum())


if __name__ == "__main__": globals()[sys.argv[1]](*sys.argv[2:])
