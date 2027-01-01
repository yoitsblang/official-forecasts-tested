"""Where do newcomers get their first job from the State of Connecticut? (F437, business part)  count | page"""
import glob, sys
import numpy as np, pandas as pd
from augur import smallgoals as s
BUY = "AUGUR_DATA/ctbuy/"


def old():
    """every seller id paid by the state from July 2019 to December 2025, with the first month and the accounts"""
    out = []
    for f in sorted(glob.glob(BUY + "y20*_*.parquet")):
        y, p = int(f[-15:-11]), int(f[-10:-8])
        if y > 2026 or (y == 2026 and p > 6): continue
        d = pd.read_parquet(f, columns=["vendor_id", "account", "payment_status"]); d = d[~d.payment_status.fillna("").str.contains("ancel|oid|top", regex=True)]
        out.append(d[["vendor_id", "account"]].drop_duplicates().assign(m=y * 100 + p))
    return pd.concat(out).groupby(["vendor_id", "account"]).m.agg(["min", "max"]).reset_index()


def count():
    g, c, d = s.load(); d = d[~d.payment_status.fillna("").str.contains("ancel|oid|top", regex=True) & d.account.isin(g.account_code) & ~d.vendor_type.isin(["Governmental", "Not-for-Profit", "P-card Merchant"])]
    n = d[((d.fy == 2026) & (d.period >= 7)) | (d.fy == 2027)]; o = old(); seen = set(o.vendor_id); print("sellers before 2026:", len(seen), "months", o["min"].min(), o["max"].max())
    v = n.groupby(["account", "vendor_id"]).agg(amt=("amount", "sum"), cert=("cert", "max")).reset_index(); whole = v[v.amt > 0].groupby("account").amt.sum(); v = v[(v.amt >= 1000) & ~v.account.isin(["52031", "52050", "51640", "51710", "51860"])]; v["new"] = ~v.vendor_id.isin(seen)
    a = v.groupby("account").agg(spending=("amt", "sum"), sellers=("vendor_id", "nunique"), typical=("amt", "median"), top=("amt", "max")).reset_index()
    a = a.merge(v[v.new].groupby("account").agg(new_sellers=("vendor_id", "nunique"), new_money=("amt", "sum"), new_typical=("amt", "median")).reset_index(), how="left").fillna(0)
    a["certified"] = a.account.map(v[v.cert != ""].groupby("account").amt.sum()).fillna(0); a["certified_sellers"] = a.account.map(v[v.cert != ""].groupby("account").vendor_id.nunique()).fillna(0).astype(int)
    a["small"] = a.account.map(v[v.amt <= 250000].groupby("account").vendor_id.nunique()).fillna(0).astype(int); a["small_money"] = a.account.map(v[v.amt <= 250000].groupby("account").amt.sum()).fillna(0)
    a = a.merge(g[["account_code", "account_code_description", "naics_industry_category", "sbe"]], left_on="account", right_on="account_code"); a.to_parquet(s.D + "firstjob.parquet")
    t = v.groupby("vendor_id").agg(amt=("amt", "sum"), new=("new", "first")); k = v[v.account.isin(NAMES)].groupby("vendor_id").agg(amt=("amt", "sum"), new=("new", "first")); print("in the trades on the page:", len(k), "new", int(k.new.sum()), round(k[k.new].amt.sum() / 1e6, 1), "of", round(k.amt.sum() / 1e6, 1), "typical new", k[k.new].amt.median()); print("all sellers 2026", len(t), "new", int(t.new.sum()), round(t[t.new].amt.sum() / 1e6, 1), "of", round(t.amt.sum() / 1e6, 1), "typical new", t[t.new].amt.median())
    pd.set_option("display.width", 230); b = a[(a.sellers >= 10)].sort_values("new_sellers", ascending=False).head(70)
    print(b.assign(d=b.account_code_description.str[:32], M=(b.spending / 1e6).round(2), typical=b.typical.round(-1).astype(int), newM=(b.new_money / 1e6).round(2), new_typical=b.new_typical.round(-1).astype(int), top=(b.top / b.spending).round(2), cert=(b.certified / b.spending).round(3))[["account", "d", "M", "sellers", "typical", "top", "small", "new_sellers", "newM", "new_typical", "cert", "certified_sellers", "sbe"]].to_string(index=False))


NAMES = {  # account: (plain name, group)
    "53401": ("Building repairs and maintenance", "Buildings"), "53402": ("Building supplies and hardware", "Buildings"), "53380": ("Cleaning", "Buildings"), "53403": ("Lawn care and grounds work", "Buildings"), "53364": ("Fire alarms and sprinklers", "Buildings"),
    "55810": ("Building and renovating state buildings", "Buildings"), "51891": ("Road work", "Roads and cars"), "54070": ("Road supplies", "Roads and cars"), "53012": ("Car and truck repairs", "Roads and cars"), "53015": ("Car and truck parts", "Roads and cars"), "52513": ("Renting out trucks and machines", "Roads and cars"), "51761": ("Deliveries", "Roads and cars"),
    "51230": ("Consulting", "Office and advice"), "51210": ("Engineers and architects", "Office and advice"), "51510": ("Advertising and marketing", "Office and advice"), "51650": ("Graphic design", "Office and advice"), "51874": ("Printing", "Office and advice"), "54200": ("Promotional items", "Office and advice"), "54060": ("Office supplies", "Office and advice"), "52000": ("Translating and interpreting", "Office and advice"),
    "53920": ("Computer supplies", "Computers"), "53760": ("Software support", "Computers"), "53718": ("Online software", "Computers"), "51570": ("Catering", "Food and events"), "54050": ("Food and drinks", "Food and events"), "51590": ("Hosting workshops and seminars", "Food and events"), "51662": ("Performers", "Food and events"),
    "51290": ("Teaching and tutoring", "Teaching and care"), "50750": ("Training state workers", "Teaching and care"), "52070": ("Training other people", "Teaching and care"), "52742": ("Services for clients of state programs", "Teaching and care"), "52730": ("Therapy", "Teaching and care"), "51250": ("Medical services", "Teaching and care"),
    "54150": ("Tools and small equipment", "Supplies"), "55690": ("Larger equipment", "Supplies"), "52541": ("Equipment repair", "Supplies"), "52512": ("Renting out equipment", "Supplies"), "54020": ("Clothing and shoes", "Supplies"), "54010": ("Farm and garden supplies", "Supplies"), "54240": ("School supplies", "Supplies"), "54130": ("Workshop supplies", "Supplies")}


def page():
    import datetime, json
    a = pd.read_parquet(s.D + "firstjob.parquet"); r = []
    for x in a.itertuples():
        if x.account not in NAMES: continue
        n, g = NAMES[x.account]; r.append(dict(n=n, g=g, m=round(x.spending), s=int(x.sellers), t=round(x.typical), top=round(x.top / x.spending, 2), new=int(x.new_sellers), nm=round(x.new_money), nt=round(x.new_typical), sm=round(x.small_money), c=round(x.certified / x.spending, 3), cs=int(x.certified_sellers), goal=float(x.sbe)))
    assert len(r) == len(NAMES), set(NAMES) - set(a.account)
    f = "page_firstjob/index.html"; h = open(f, encoding="utf-8").read(); i = h.index("/*DATA*/"); j = h.index("/*END*/"); h = h[:i] + "/*DATA*/" + json.dumps(sorted(r, key=lambda z: -z["new"]), separators=(",", ":")) + h[j:]
    open(f, "w", encoding="utf-8", newline="\n").write(h); print(len(r), len(h))


if __name__ == "__main__":
    dict(count=count, page=page)[sys.argv[1]]()
