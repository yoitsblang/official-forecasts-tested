"""F465. Town claims (tax liens) for unpaid business property tax in Connecticut.

python -m augur.townliens get     download the state's lien file (municipal kind), tax levies, town list
python -m augur.townliens count   claims per town, prints totals only
The files name businesses that owed tax. Nothing here prints or publishes a name.
"""
import re, subprocess, sys
from pathlib import Path
from .paths import DATA
import pandas as pd

P = DATA / "townliens"
API = "https://data.ct.gov/resource/"
ALIAS = {"WTBY": "WATERBURY", "MYSTIC": "GROTON", "WILLIMANTIC": "WINDHAM", "ROCKVILLE": "VERNON", "WINSTED": "WINCHESTER",
         "DANIELSON": "KILLINGLY", "JEWETT CITY": "GRISWOLD", "PAWCATUCK": "STONINGTON", "TERRYVILLE": "PLYMOUTH",
         "MOOSUP": "PLAINFIELD", "STORRS": "MANSFIELD", "COS COB": "GREENWICH", "RIVERSIDE": "GREENWICH",
         "HIGGANUM": "HADDAM", "UNCASVILLE": "MONTVILLE", "NIANTIC": "EAST LYME", "GALES FERRY": "LEDYARD",
         "UNIONVILLE": "FARMINGTON", "SOUTH NORWALK": "NORWALK"}
DIST = re.compile(r"DISTRICT|\bFIRE\b|WATER POLL|SEWER|WPCA|ASSOCIATION|BEACH|UTILIT|LIGHTING|SPECIAL")
# a public filer says so in its name; people and firms whose name happens to hold a town's name must not count
GOV = re.compile(r"\bT[O0]?W?O?N?\w{0,2} OF\b|\bTOWN|\bC[A-Z]{1,4} OF\b|\bCITY|\bTAX|\bCOL\w*T\w*R|\bCOLL|REVENUE|\bBORO")
FIRM = re.compile(r"\b(LLC|INC|CORP|BANK|LTD|LLP)\b")


def get():
    P.mkdir(parents=True, exist_ok=True)
    for f, u in {"muni.csv": "xfev-8smz.csv?$where=tx_lien_descript='MUNICIPAL'&$select=id_lien_flng_nbr,id_ucc_flng_nbr,cd_flng_type,lien_status,debtor_nm_bus,debtor_ad_city,sec_party_nm_bus,sec_party_ad_city,dt_lapse,dt_accept&$limit=500000",
                 "levy.csv": "he33-brru.csv?$limit=50000", "towns.csv": "5c5g-mddb.csv?$limit=500"}.items():
        subprocess.run(["curl", "-sfg", "-A", "ResearchClient/1.0", "-o", str(P / f), API + u.replace(" ", "%20")], check=True)


def clean(s):
    s = " " + re.sub(r"[^A-Z0-9 ]", " ", str(s).upper()) + " "
    for a, b in ((" E ", " EAST "), (" W ", " WEST "), (" N ", " NORTH "), (" NO ", " NORTH "), (" S ", " SOUTH "), (" SO ", " SOUTH ")):
        s = s.replace(a, b)
    return re.sub(r" +", " ", s)


def claims():
    """one row per first filing: town, kind (town / district / other), day, end"""
    towns = sorted(pd.read_csv(P / "towns.csv").municipality.str.upper().str.strip().unique(), key=len, reverse=True)
    d = pd.read_csv(P / "muni.csv", dtype=str, encoding_errors="replace")
    o = d[d.cd_flng_type == "ORIG FIN STMT"].fillna({"sec_party_nm_bus": "", "sec_party_ad_city": ""})

    def find(s):
        s = clean(s)
        return next((t for t in towns if f" {t} " in s), None) or next((t for a, t in ALIAS.items() if f" {a} " in s), None)

    u = o[["sec_party_nm_bus", "sec_party_ad_city"]].drop_duplicates()
    rows = []
    for n, c in zip(u.sec_party_nm_bus, u.sec_party_ad_city):
        k = clean(n)
        kind = "town" if "POMFR" in k else "district" if DIST.search(k) else \
               "town" if (GOV.search(k) and not (FIRM.search(k) and not re.search(r"COLLECTOR|TAX", k))) or k.strip() in towns else "other"
        if "STATE OF CONN" in k or "REVENUE SERVICES" in k: kind = "other"
        rows.append((n, c, find(n) or find(c), kind))
    o = o.merge(pd.DataFrame(rows, columns=["sec_party_nm_bus", "sec_party_ad_city", "town", "kind"]), on=["sec_party_nm_bus", "sec_party_ad_city"])
    o["day"] = pd.to_datetime(o.dt_accept.str[:10]); o["end"] = pd.to_datetime(o.dt_lapse.str[:10], errors="coerce")
    o["rank"] = o.kind.map({"town": 0, "district": 1, "other": 2})
    return o.sort_values("rank").drop_duplicates("id_lien_flng_nbr")[["id_lien_flng_nbr", "town", "kind", "day", "end"]], sorted(towns)


def levy(towns):
    """tax billed on business equipment, fiscal 2022 to 2026. Norwalk books its tax under numbered districts, so they are added"""
    L = pd.read_csv(P / "levy.csv", dtype=str)
    L = L[L.fiscal_year.isin(["2022", "2023", "2024", "2025", "2026"])]
    L = L.assign(v=pd.to_numeric(L.net_personal_prop_tax_levy), t=L.municipality_district.str.upper().str.strip())
    s = L[L.district_code.isna()].groupby("t").v.sum().reindex(towns).fillna(0)
    s["NORWALK"] += L[L.t.str.startswith("NORWALK - ")].v.sum()
    return s


def table():
    o, towns = claims(); m = o[o.kind == "town"]; y = m.day.dt.year
    n = lambda q: m[q].groupby("town").size().reindex(towns, fill_value=0)
    r = pd.DataFrame(dict(n5=n(y.between(2021, 2025)), n26=n(y == 2026), before=n(y < 2021))); r["levy5"] = levy(towns)
    return o, r


def count():
    o, r = table(); z = r[r.n5 == 0]; e = r[(r.n5 == 0) & (r.n26 == 0)]; tot = r.levy5.sum()
    print("claims", len(o), "kinds", o.kind.value_counts().to_dict(), "town claims without a town", int(o[o.kind == "town"].town.isna().sum()))
    print("no claim 2021-2025:", len(z), "of", len(r), f"${z.levy5.sum()/1e6:,.1f}M of ${tot/1e6:,.1f}M = {z.levy5.sum()/tot:.1%}")
    print("none through 2026:", len(e), f"{e.levy5.sum()/tot:.1%}", "began or resumed 2026:", z[z.n26 > 0].n26.to_dict())
    print("ten or fewer:", int((r.n5 <= 10).sum()), f"{r[r.n5 <= 10].levy5.sum()/tot:.1%}", "never in file:", int((r[["n5", "n26", "before"]].sum(axis=1) == 0).sum()))
    print("claims 2021-2025", int(r.n5.sum()), "ten busiest", f"{r.n5.nlargest(10).sum()/r.n5.sum():.1%}")
    g = (r.n5 / (r.levy5 / 1e6)).sort_values(); print("per $M: middle", round(g.median(), 2), "top tenth from", round(g.quantile(.9), 1))
    print(r.sort_values("levy5", ascending=False).head(36).assign(levy5=lambda d: (d.levy5 / 1e6).round(1)).to_string())
    m = o[(o.kind == "town")]; x = m[m.end != m.day + pd.DateOffset(years=15)]
    d = (m.end - m.day.map(lambda a: a + pd.DateOffset(years=15))).dt.days.abs(); print("end more than a day off fifteen years", int((d > 1).sum()))
    s = m[m.town == "STAMFORD"]; print("Stamford by year", s.day.dt.year.value_counts().sort_index().to_dict(), "last", s.day.max().date())
    return r


if __name__ == "__main__":
    {"get": get, "count": count}[sys.argv[1]]()
