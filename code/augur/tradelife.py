"""F566: how long new firms keep their license, by trade, from Connecticut's license table. Rules: research/tradelife/PLAN.md
python -m augur.tradelife get | count"""
import io, sys
import numpy as np, pandas as pd, requests

D = "AUGUR_DATA/tradelife/"
T = {"NHC": "New home builders", "HCA": "Homemaker agencies", "BAK": "Bakeries", "LIR": "Restaurants, full bar", "LRW": "Restaurants, wine and beer", "LCA": "Cafes and bars", "LIP": "Package stores", "LGB": "Groceries selling beer", "RGD": "Gas stations", "ECD": "Vape sellers",
     "FDR": "Frozen dessert shops", "RDS": "Retail dairy stores", "CFO": "Home bakers (cottage food)", "DCFH": "Family child care homes", "DCCC": "Child care centers", "LSA": "Lottery agents", "GRF": "Pet groomers", "HCL": "Health clubs", "LCT": "Caterers", "DMCR": "Demolition firms",
     "HOD": "Heating fuel dealers", "PCY": "Pharmacies", "PMBR": "Pesticide firms", "MCO": "Major contractors", "MFG": "Bedding makers"}


def get():
    out = []
    for t in T:
        r = requests.get("https://data.ct.gov/resource/ngch-56tr.csv", params={"$select": "credentialid,type,credentialtype,credential,status,statusreason,issuedate,effectivedate,expirationdate,city,state", "$where": f"credentialtype='{t}'", "$limit": 60000}, headers={"User-Agent": "ResearchClient/1.0"}, timeout=300); r.raise_for_status(); x = pd.read_csv(io.StringIO(r.text), dtype=str); print(t, len(x), flush=True); out.append(x)
    h = pd.read_csv("AUGUR_DATA/contractorgap/hic.csv", dtype=str, usecols=["credentialid", "type", "credentialtype", "credential", "status", "statusreason", "issuedate", "effectivedate", "expirationdate", "city", "state"]); h = h[h.type.isin(["LIMITED LIABILITY COMPANY", "CORPORATION", "PARTNERSHIP", "LIMITED LIABILITY PARTNERSHIP", "LIMITED PARTNERSHIP", "GENERAL PARTNERSHIP", "BUSINESS"])]; out.append(h); pd.concat(out, ignore_index=True).to_parquet(D + "lic.parquet")


def load():
    d = pd.read_parquet(D + "lic.parquet"); d = d[~d.credential.fillna("").str.contains("TEMPORARY|PROVISIONAL|EXEMPT", case=False)].drop_duplicates("credentialid").copy(); d["trade"] = d.credentialtype.map({**T, "HIC": "Home improvement companies"})
    for c in ("issuedate", "expirationdate"): d[c] = pd.to_datetime(d[c], errors="coerce")
    d["on"] = d.status.fillna("").str.startswith("ACTIVE") | d.status.isin(["APPROVED"]); return unshift(d)


def unshift(d):
    """Places that serve on site got four free months in 2020 (Executive Order 7W, section 7). A last day 105 to 140 days past a yearly mark, from June 2020 on, is moved back by four months."""
    y = (d.expirationdate - d.issuedate).dt.days / 365.25; over = (y - np.floor(y)) * 365.25; k = d.credentialtype.isin(["LIR", "LRW", "LCA", "LCT"]) & (d.expirationdate >= "2020-06-01") & (d.issuedate < "2020-06-01") & over.between(105, 140) & ~d.on
    d["raw_end"] = d.expirationdate; d.loc[k, "expirationdate"] = d.expirationdate[k] - pd.DateOffset(months=4); d["shifted"] = k; return d


def alive(c, n):
    e = c.issuedate + pd.DateOffset(years=n); return (c.on | (c.expirationdate > e)).mean() * 100


def main():
    d = load(); print(d.groupby("trade").status.value_counts().unstack().fillna(0).astype(int).to_string()); d = d[d.issuedate.notna() & (d.on | d.expirationdate.notna())]
    x = d[d.issuedate.dt.year.between(2012, 2021)]; rows = []
    for t, c in x.groupby("trade"):
        a, b = c[c.issuedate.dt.year <= 2016], c[c.issuedate.dt.year >= 2017]; old = c[c.issuedate.dt.year.between(2017, 2018)]; new = c[c.issuedate.dt.year >= 2020]; s = {n: alive(c, n) for n in (1, 2, 3, 4)}
        rows.append(dict(trade=t, n=len(c), ended16=round((~a.on).mean() * 100) if len(a) else np.nan, y1=s[1], y2=s[2], y3=s[3], y5=alive(c, 5), haz1=100 - s[1], haz2=100 * (1 - s[2] / s[1]), haz3=100 * (1 - s[3] / s[2]), a3=alive(a, 3), b3=alive(b, 3), s1718=alive(old, 3), s2021=alive(new, 3), n_new=len(new)))
    r = pd.DataFrame(rows).sort_values("y3"); pd.set_option("display.width", 250); print(r.round(1).to_string(index=False)); k = r[(r.n >= 100) & (r.ended16 >= 10)]; print("kept", len(k)); print("A spread", round(k.y3.max() - k.y3.min(), 1)); print("C", (k.haz2 > k.haz3).sum(), "of", len(k)); print("D rank corr", round(k.a3.rank().corr(k.b3.rank()), 2)); print("E not shorter", (k.s2021 >= k.s1718).sum(), "of", len(k)); return k


if __name__ == "__main__": {"get": get, "count": main}[sys.argv[1]]()
