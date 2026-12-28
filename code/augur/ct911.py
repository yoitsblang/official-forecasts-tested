"""Real places missing from Connecticut's published 9-1-1 address list (F392). Rules: research/ct911/PLAN.md.   python -m augur.ct911 points|get|check|summary"""
import io, json, os, re, sys, difflib, urllib.request, urllib.parse
from concurrent.futures import ThreadPoolExecutor
import numpy as np, pandas as pd
C = "AUGUR_DATA/ct911/"; S = "https://data.ct.gov/resource/"


def grab(i, q):
    for k in range(4):
        try: return pd.read_csv(io.BytesIO(urllib.request.urlopen(urllib.request.Request(f"{S}{i}.csv?" + urllib.parse.urlencode(q), headers={"User-Agent": "ResearchClient/1.0"}), timeout=180).read()), dtype=str)
        except Exception as e: err = e
    raise err


def get():
    os.makedirs(C, exist_ok=True); sel = "link,town_id,location,property_city,address_number,street_name,state_use,state_use_description,living_area,occupancy,number_of_buildings,style_desc,model,assessed_building,collection_year,valuation_year"
    with ThreadPoolExecutor(3) as ex: L = list(ex.map(lambda o: grab("rny9-6ak2", {"$select": sel, "$order": ":id", "$limit": 50000, "$offset": o}), range(0, 1400000, 50000)))
    p = pd.concat(L); p.to_parquet(C + "parcels.parquet"); print("property records", len(p))
    for n, i in (("schools", "9k2y-kqxn"), ("care", "h8mr-dn95"), ("hosp", "r4ta-b48e")): d = grab(i, {"$limit": 200000}); d.to_parquet(C + n + ".parquet"); print(n, len(d), list(d.columns)[:40])
    m = json.load(urllib.request.urlopen(urllib.request.Request("https://data.cms.gov/provider-data/api/1/datastore/query/4pq5-n9py/0?limit=500&conditions[0][property]=state&conditions[0][value]=CT", headers={"User-Agent": "ResearchClient/1.0"}), timeout=120)); d = pd.DataFrame(m["results"]).astype(str); d.to_parquet(C + "nursing.parquet"); print("nursing", len(d), list(d.columns)[:14])


DIR = {"NORTH": "N", "SOUTH": "S", "EAST": "E", "WEST": "W", "SAINT": "ST", "MOUNT": "MT", "FORT": "FT"}
TYP = set("RD ROAD ST STREET AVE AV AVENUE DR DRIVE DRV LN LANE LA CT COURT CIR CIRCLE PL PLACE TER TERR TERRACE BLVD BOULEVARD HWY HIGHWAY WAY TRL TRAIL PKWY PARKWAY EXT EXTENSION RDG RIDGE SQ SQUARE TPKE TURNPIKE TPK LOOP RUN PATH ROW WALK".split())
clean = lambda x: " ".join(DIR.get(w, w) for w in re.sub(r"[^A-Z0-9 ]", " ", str(x or "").upper().replace("'", "")).split())


def core(s):
    w = s.split()
    while len(w) > 1 and w[-1] in TYP | {"N", "S", "E", "W"}: w = w[:-1]
    return " ".join(w)


class Book:
    def __init__(b, up=0):
        p = pd.read_parquet("AUGUR_DATA/ctcep/points.parquet"); u = lambda c: p[c].fillna("").astype(str)
        q = pd.DataFrame(dict(n=pd.to_numeric(p.Add_Number, errors="coerce").fillna(-1).astype(int), a=(u("St_PreDir") + " " + u("St_PreMod") + " " + u("St_PreTyp") + " " + u("St_Name")), c=u("St_Name"), full=(u("St_PreDir") + " " + u("St_PreMod") + " " + u("St_PreTyp") + " " + u("St_Name") + " " + u("St_PosTyp")), t=u("Inc_Muni").str.upper().str.strip(), z=u("Post_Code").str[:5])).drop_duplicates()
        for k in ("a", "c", "full"): m = {x: core(clean(x)) for x in q[k].unique()}; q[k] = q[k].map(m)
        b.H, b.S = set(), {}; b.raw = q
        for n, a, c, f, t, z in q.itertuples(index=False):
            for w in (t, z):
                for x in {a, c, f}: b.H.add((n, x, w)); b.S.setdefault(w, set()).add(x)
        c = q[q.z.str.match(r'0\d{4}') & q.t.ne('')].groupby(['z', 't']).size(); c = c[c / c.groupby('z').transform('sum') >= .01]; b.Z = {}; [b.Z.setdefault(z, []).append(t) for z, t in c.index]; b.memo = {}

    def look(b, n, street, town, z=""):
        """on / number (street known, number not) / street (not known) """
        s = core(clean(street)); W = [w for w in dict.fromkeys([str(town).upper().strip(), str(z)[:5].zfill(5)] + b.Z.get(str(z)[:5].zfill(5), [])) if w in b.S]
        if not W or n is None or n <= 0 or not s: return "untestable"
        if any((n, s, w) in b.H for w in W): return "on"
        k = (s, *W)
        if k not in b.memo: b.memo[k] = [x for w in W for x in difflib.get_close_matches(s, b.S[w], 4, .82)]
        if any((n, x, w) in b.H for x in b.memo[k] for w in W): return "on"
        return "number" if any(s in b.S[w] for w in W) or b.memo[k] else "street"


def num(a):
    m = re.match(r"\s*(\d+)\s*(?:-\s*\d+|[A-Z]\b|1/2)?\s*(.*)", re.sub(r"(#| APT| UNIT| STE| SUITE| FL\b| FLOOR| BLDG|,).*$", "", str(a or "").upper())); return (int(m[1]), m[2]) if m else (None, "")


def lcc(lat, lon):
    """degrees to the Connecticut state plane, feet"""
    a = 6378137.0; f = 1 / 298.257222101; e = np.sqrt(2 * f - f * f); r = np.radians; k = 0.3048006096012192; p1, p2, p0, l0 = r(41.2), r(41 + 52 / 60), r(40 + 50 / 60), r(-72.75)
    m = lambda p: np.cos(p) / np.sqrt(1 - (e * np.sin(p)) ** 2); t = lambda p: np.tan(np.pi / 4 - p / 2) / ((1 - e * np.sin(p)) / (1 + e * np.sin(p))) ** (e / 2); n = (np.log(m(p1)) - np.log(m(p2))) / (np.log(t(p1)) - np.log(t(p2))); F = m(p1) / (n * t(p1) ** n); R = lambda p: a * F * t(p) ** n; h = n * (r(lon) - l0)
    return (304800.6096 + R(r(lat)) * np.sin(h)) / k, (152400.3048 + R(p0) - R(r(lat)) * np.cos(h)) / k


def near(K):
    """places with coordinates: same number and street within 2 km is ON; also the nearest point and its metres"""
    from scipy.spatial import cKDTree
    P = pd.read_parquet(C + "pts.parquet"); T = cKDTree(P[["x", "y"]].values); N = pd.to_numeric(P.Add_Number, errors="coerce").fillna(-1).astype(int).values; W = P.St_Name.fillna("").astype(str).values; L = P.St_PosTyp.fillna("").astype(str).values; K["m"] = np.nan; K["near"] = ""
    for i, a in K.addr.fillna("").items():
        g = re.search(r"\((4\d\.\d+), (-7\d\.\d+)\)", a)
        if not g: continue
        x = lcc(float(g[1]), float(g[2])); d, j = T.query(x); K.loc[i, "m"] = d * .3048; K.loc[i, "near"] = f"{N[j]} {W[j]} {L[j]}"
        if K.loc[i, "at"] in ("number", "street"):
            n, s = num(a.split("\n")[0]); s = core(clean(s)); q = [j for j in T.query_ball_point(x, 2000 / .3048) if N[j] == n]
            if any(core(clean(W[j])) == s or difflib.SequenceMatcher(None, core(clean(W[j])), s).ratio() >= .82 for j in q): K.loc[i, "at"] = "on"


def check():
    b = Book(); O = {}; r = b.raw.sample(20000, random_state=1); O["control on"] = float(np.mean([b.look(n, f, t, z) == "on" for n, a, c, f, t, z in r.itertuples(index=False)])); O["control +5000"] = float(np.mean([b.look(n + 5000, f, t, z) == "on" for n, a, c, f, t, z in r.itertuples(index=False)])); print(O)
    d = pd.read_parquet(C + "schools.parquet"); d = d[~d.organization_type.fillna("").str.contains("District|Regional Education", regex=True)]; T = [("schools", d.name, d.address + "\n" + d.geocoded_column.fillna("").str.extract(r"(\(4\d\.\d+, -7\d\.\d+\))")[0].fillna(""), d.town, d.zipcode)]
    d = pd.read_parquet(C + "care.parquet"); d = d[(d.status == "ACTIVE") & (d.statecode.fillna("CT") == "CT")]; T += [(k, x.name, x.address2, x.city, x.zipcode) for k, x in d.groupby("licensetype") if "Camp" not in k]; d = pd.read_parquet(C + "hosp.parquet"); T.append(("hospitals", d.hospital_name, d.address, d.town, d.zip_code)); K = []
    for k, n, a, t, z in T:
        x = pd.DataFrame(dict(kind=k, name=n.values, addr=a.values, town=t.values, z=z.fillna("").values)); x["at"] = [b.look(*num(a), t, z) for a, t, z in zip(x.addr, x.town, x.z)]; K.append(x); v = x[x["at"] != "untestable"]; print(k, len(x), v["at"].value_counts().to_dict(), "off", round((v["at"] != "on").mean(), 4))
    K = pd.concat(K, ignore_index=True); near(K); K.to_parquet(C + "places.parquet"); [print(" after the 2 km rule", k, len(v), v["at"].value_counts().to_dict(), "number missing", round((v["at"] == "number").mean(), 4)) for k, v in K[K["at"] != "untestable"].groupby("kind")]
    p = pd.read_parquet(C + "parcels.parquet"); p["area"] = pd.to_numeric(p.living_area, errors="coerce").fillna(0); p["n"] = pd.to_numeric(p.address_number.str.extract(r"^(\d+)")[0], errors="coerce"); p = p[(p.area > 0) & p.n.gt(0) & p.street_name.notna()]; p["town"] = p.property_city.str.upper().str.strip(); u = p.state_use_description.fillna("").str.upper(); p["home"] = u.str.contains("RES|FAM|CONDO|APART|APT|DWELL|MULTI|HOUS|MOBILE"); h = p[p.home & ~u.str.contains("VAC|LAND|LND")]
    h["units"] = pd.to_numeric(h.occupancy, errors="coerce").fillna(1); g = h.groupby(["town", "n", "street_name"]).agg(rec=("area", "size"), units=("units", "max"), area=("area", "sum"), use=("state_use_description", "first")).reset_index(); g["at"] = [b.look(int(n), s, t) for n, s, t in zip(g.n, g.street_name, g.town)]; g.to_parquet(C + "homes.parquet"); v = g[g["at"] != "untestable"]; print("home addresses", len(g), v["at"].value_counts().to_dict(), "off", round((v["at"] != "on").mean(), 4))
    t = v.assign(off=v["at"] != "on").groupby("town").agg(n=("off", "size"), off=("off", "sum")); t["share"] = t.off / t.n; print(t.sort_values("share", ascending=False).head(25).round(3).to_string()); print("towns under 1% off:", int((t.share < .01).sum()), "of", len(t), "median", round(t.share.median(), 4)); json.dump(dict(O, towns=t.reset_index().to_dict("records")), open("research/ct911/audit.json", "w"), default=float)


def points():
    """the state's file (data.ct.gov m6xx-nb28, unzipped into gdb/) as two tables; needs pyogrio"""
    import struct; sys.path.append("AUGUR_DATA/ctcep/lib"); import pyogrio
    g = "AUGUR_DATA/ctcep/gdb/CT911_CTData.gdb"; c = ["Add_Number", "St_PreMod", "St_PreDir", "St_PreTyp", "St_Name", "St_PosTyp", "St_PosDir", "Unit", "Inc_Muni", "Post_Code", "Placement", "DateUpdated"]; t = pyogrio.read_arrow(g, columns=c)[1]; w = [x for x in t.column_names if x not in c][-1]; d = t.drop([w]).to_pandas(); d["x"], d["y"] = np.array([struct.unpack("<dd", b[5:21]) if b else (np.nan, np.nan) for b in t[w].to_pylist()]).T; d.to_parquet(C + "pts.parquet"); d.drop(columns=["x", "y"]).to_parquet("AUGUR_DATA/ctcep/points.parquet")


def summary():
    """the numbers of the finding"""
    k = pd.read_parquet(C + "places.parquet"); h = pd.read_parquet(C + "homes.parquet"); O = json.load(open("research/ct911/audit.json")); O.pop("towns", None); f = lambda v: dict(testable=len(v), on=int((v["at"] == "on").sum()), number_missing=int((v["at"] == "number").sum()), street_missing=int((v["at"] == "street").sum()), share_number_missing=round(float((v["at"] == "number").mean()), 4)); k = k[k["at"] != "untestable"]; h = h[h["at"] != "untestable"]
    O["places"] = {n: f(v) for n, v in k.groupby("kind")}; O["home_addresses"] = f(h); u = h.use.fillna("").str.upper(); a = h[(h.units >= 20) & (h.n < 20000) & u.str.contains("APART|APT|MULTI")]; g = lambda v: dict(f(v), homes=int(v.units.sum()), homes_number_missing=int(v[v["at"] == "number"].units.sum()))
    O["apartment_buildings_20_or_more"] = dict(state=g(a), by_town={t: g(v) for t, v in a.groupby("town") if len(v) >= 10}); O["schools_by_town"] = {t: f(v) for t, v in k[k.kind == "schools"].groupby("town") if len(v) >= 10}; json.dump(O, open("research/ct911/audit.json", "w"), indent=1); print(json.dumps({x: O[x] for x in ("places", "home_addresses")}, indent=0)[:1500], O["apartment_buildings_20_or_more"]["state"], O["apartment_buildings_20_or_more"]["by_town"]["STAMFORD"])


if __name__ == "__main__": globals()[sys.argv[1]]()
