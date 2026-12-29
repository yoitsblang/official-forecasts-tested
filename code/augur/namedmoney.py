"""Money Congress gave to named local projects (HUD, program 14.251): how much has been paid? python -m augur.namedmoney [ST]"""
import csv, json, re, sys, zipfile
import pandas as pd
D = "AUGUR_DATA/namedmoney/"
STOP = set("the of inc and for city town county village corporation project center community llc housing authority borough township state new improvements".split())
PROJECTS = "60936B60AX9"            # HUD's own code for these projects in its account files (found by its size: it equals the law's total)
LAW = {2022: 1516409207, 2023: 2982285641, 2024: 3290054336}

def projects():
    out = []
    for f, y in (("2022-2023", None), ("2024", "2024")):
        rows = list(csv.reader(open(D + f"gao/{f} Tracking the Funds data.csv", encoding="utf-8-sig", errors="replace")))
        d = pd.DataFrame(rows[7:], columns=[c.strip() or f"c{i}" for i, c in enumerate(rows[6])])
        if y: d["Fiscal Year of Appropriation"] = y
        out.append(d[d.Agency.str.contains("Housing and Urban")])
    d = pd.concat(out, ignore_index=True)
    return pd.DataFrame(dict(fy=d["Fiscal Year of Appropriation"].str.extract(r"(20\d\d)")[0].astype(int), st=d.Location.str.strip().str.upper(),
                             proj=d["Project/Recipient"], amt=pd.to_numeric(d.Amount.str.replace(r"[^\d.]", "", regex=True))))

def grants():
    g = pd.DataFrame(json.load(open(D + "grants.json")))
    g = pd.DataFrame(dict(gid=g["Award ID"], rec=g["Recipient Name"], amt=g["Award Amount"].astype(float), paid=pd.to_numeric(g["Total Outlays"]).fillna(0)))
    g["fy"] = 2000 + g.gid.str[2:4].astype(int); g["st"] = g.gid.str.extract(r"^B-\d\d-\w\w-(\w\w)-")[0]
    return g

tok = lambda s: set(re.findall(r"[a-z]{3,}", str(s).lower())) - STOP

def match(h, g, shift=False):
    """one grant per project: same year, state and amount; the better the name fits, the earlier it is served"""
    h, g = h.reset_index(drop=True).copy(), g.reset_index(drop=True); T, U = h.proj.map(tok), g.rec.map(tok)
    where = {}
    for j in g.index: where.setdefault((g.fy[j], g.st[j], round(g.amt[j])), []).append(j)
    nxt = {s: t for s, t in zip(sorted(h.st.unique()), sorted(h.st.unique())[1:] + sorted(h.st.unique())[:1])}
    c = sorted(((len(T[i] & U[j]) / max(1, len(U[j])), i, j) for i in h.index for j in where.get((h.fy[i], nxt[h.st[i]] if shift else h.st[i], round(h.amt[i])), [])), reverse=True)
    m, used = {}, set()
    for o, i, j in c:
        if i in m or j in used: continue
        m[i] = j; used.add(j)
    h["gid"] = [g.gid[m[i]] if i in m else None for i in h.index]; h["paid"] = [g.paid[m[i]] if i in m else 0.0 for i in h.index]
    return h, len(g) - len(used)

def account():
    z = zipfile.ZipFile(D + "accounts/object_class_program_activity.zip"); d = pd.read_csv(z.open(z.namelist()[0]), dtype=str, low_memory=False)
    d = d[d.treasury_account_symbol.str.contains(r"-0162-000") & (d.program_activity_reporting_key == PROJECTS)]
    out = {}
    for y in LAW:
        r = d[d.treasury_account_symbol.str.contains(f"086-{y}/{y+3}-")]
        left = sum(pd.to_numeric(r[c]).sum() for c in ("obligations_undelivered_orders_unpaid_total", "obligations_delivered_orders_unpaid_total")); out[y] = left
    return out

def main():
    h, g = projects(), grants(); g = g[g.fy <= 2024]; m, over = match(h, g); acc = account()
    print("grants without a project:", over, "| control (next state's grants) would match", match(h, g, True)[0].gid.notna().sum(), "of", len(h))
    for y, x in m.groupby("fy"):
        z = x[x.paid == 0]; n = x[x.gid.isna()]
        print(f"{y}: {len(x)} projects ${x.amt.sum():,.0f} | paid ${x.paid.sum():,.2f} = {x.paid.sum()/x.amt.sum():.1%} | HUD account: ${LAW[y]-acc[y]:,.2f} | no dollar yet {len(z)} ({len(z)/len(x):.1%}) ${z.amt.sum():,.0f} | no public grant record {len(n)} ${n.amt.sum():,.0f}")
    z = m[m.paid == 0]; print("all:", len(m), m.amt.sum(), "| no dollar:", len(z), z.amt.sum(), "| no record", m.gid.isna().sum(), m[m.gid.isna()].amt.sum())
    m["size"] = pd.cut(m.amt, [0, 250e3, 1e6, 3e6, 1e9], labels=["to 250k", "to 1M", "to 3M", "over 3M"])
    print(m.groupby("size", observed=True).agg(n=("amt", "size"), norecord=("gid", lambda s: s.isna().mean()), nodollar=("paid", lambda s: (s == 0).mean())).round(3).to_string())
    s = m[m.fy < 2024].groupby("st").agg(n=("amt", "size"), a=("amt", "sum"), p=("paid", "sum"), z=("paid", lambda s: (s == 0).sum())); s = s[s.n >= 20]; s["share"] = s.p / s.a; s = s.sort_values("share")
    print(len(s), "states with 20 or more projects of 2022-23; lowest:", s.head(7).round(3).to_string())
    m.to_pickle(D + "matched.pkl")
    if len(sys.argv) > 1:
        c = m[m.st == sys.argv[1].upper()]; print(c.groupby("fy").agg(n=("amt", "size"), a=("amt", "sum"), p=("paid", "sum"), z=("paid", lambda s: (s == 0).sum())), len(c), c.amt.sum(), c.paid.sum(), (c.paid == 0).sum(), c[c.paid == 0].amt.sum())

if __name__ == "__main__":
    main()
