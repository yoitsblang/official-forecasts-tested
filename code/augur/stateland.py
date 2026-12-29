"""F456: does Connecticut's list of state property explain what towns are paid, and what state property isn't on it?
python -m augur.stateland pay | missing TOWN"""
import sys, io, urllib.parse, urllib.request
import numpy as np, pandas as pd
def get(i, **k):
    u = f"https://data.ct.gov/resource/{i}.csv?" + urllib.parse.urlencode({"$" + a: b for a, b in k.items()})
    return pd.read_csv(io.BytesIO(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "ResearchClient/1.0"}), timeout=120).read()), dtype=str)
def land():
    l = get("meyk-xprb", limit=50000); l["town"] = l.town.str.strip()
    # every row stands there twice, once with a shortened description
    l = l.drop_duplicates(["town", "ref_no", "exempt_code", "address", "facility", "acres", "volume_and_page", "land_assessment", "building_assessment", "total_assessment"]).copy()
    l["k"] = l.town.str.lower()
    l["v"] = pd.to_numeric(l.opm_assessment, errors="coerce").fillna(0); return l
def pay():
    """Rebuild the fiscal 2025 grant: listed value x rate of the October 2022 list x 45% (prisons 100%) x 33, 43 or 53%."""
    l = land(); m = get("emyx-j53e", where="fiscal_year='2024'", limit=5000); m = m[m.service_district_code == m.town_code]
    rate = pd.to_numeric(m.mill_rate_real_personal.fillna(m.mill_rate)); rate.index = m.municipality.str.strip().str.lower()
    p = get("sdcm-adr4", select="grantee,tiered_pilot", where="fiscal_year='2025'", limit=500); paid = pd.to_numeric(p.tiered_pilot); paid.index = p.grantee.str.strip().str.lower()
    full = (l.v * np.where(l.exempt_code == "OCBX", 1, .45)).groupby(l.k).sum() * rate / 1000
    d = pd.DataFrame({"full": full, "paid": paid}).dropna(); d["share"] = d.paid / d.full; d = d[d.full > 0]
    n = {s: int((abs(d.share / s - 1) < .001).sum()) for s in (.33, .43, .53)}; print(len(d), "towns; rebuilt within 0.1%:", n, "together", sum(n.values())); return d
def norm(s): return s.fillna("").str.upper().str.replace(r"\bBV$", "BLVD", regex=True).str.replace(r"^0+", "", regex=True).str.replace(r"[^A-Z0-9]", "", regex=True)
def missing(town, least=1e6):
    """State parcels in the town's own 2026 file with no row on the list by address, deed page or value. Leads only: read the town's rows by eye."""
    l = land(); l = l[l.k == town.lower()]
    p = get("ibe8-9i3q", select="property_city,location,owner,assessed_total,book_page,land_acres", where=f"property_city='{town}' and upper(owner) like '%STATE OF CONN%'", limit=5000).drop_duplicates()
    v = pd.to_numeric(p.assessed_total); p = p[v >= least]; v = v[v >= least]
    deed = p.book_page.fillna("").str.replace(r"\b0+(?=\d)", "", regex=True); ld = l.volume_and_page.fillna("").str.replace(r"\s", "", regex=True).str.replace(r"\b0+(?=\d)", "", regex=True)
    ok = norm(p.location).isin(set(norm(l.address))) | (deed.isin(set(ld)) & deed.str.match(r"[1-9]\d*/[1-9]")) | v.isin(set(l.v))
    print(p[~ok][["location", "assessed_total", "book_page", "land_acres"]].to_string())
if __name__ == "__main__": pay() if sys.argv[1] == "pay" else missing(sys.argv[2])
