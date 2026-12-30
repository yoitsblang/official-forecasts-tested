"""F521: state grants listed for each town against what the state's checkbook shows as paid. Rules: research/grantpaid/PLAN.md
python -m augur.grantpaid"""
import re
import numpy as np, pandas as pd
D = "AUGUR_DATA/grantpaid/"


def load():
    t = pd.read_csv("AUGUR_DATA/filedoctor/data_ct_gov/csv/5w85-2euh.csv", dtype=str); t["v"] = pd.to_numeric(t.grant_amount.str.replace(r"[$,]", "", regex=True), errors="coerce"); t["code"] = pd.to_numeric(t.town_code, errors="coerce")
    names = t[t.code.between(1, 169)].groupby("code").town_name.first().str.upper().str.strip().tolist(); p = pd.read_csv(D + "pay.csv")

    def town(v):
        v = re.sub(r"^(TOWN AND CITY|CITY AND TOWN|CITY & TOWN|TOWN|CITY)( OF)? ", "", str(v).upper()); h = [n for n in names if re.match(re.escape(n) + r"\b", v)]; return max(h, key=len) if h else None
    town_ = {v: town(v) for v in p.vendor.unique()}; ok = {v for v in town_ if re.match(r"(TOWN|CITY)\b", str(v).upper()) or "TREASURER" in str(v).upper()}; p["t"] = p.vendor.map(lambda v: town_[v] if v in ok else None)
    t["t"] = t.town_name.str.upper().str.strip(); t["fy"] = pd.to_numeric(t.grant_year); print("not used", sorted(v for v in town_ if town_[v] and v not in ok)[:80]); return t, p, names


def main():
    t, p, names = load(); print("payments to towns", p.t.notna().sum(), "of", len(p), "| others", p[p.t.isna()].vendor.value_counts().head(8).index.tolist()); p = p[p.t.notna()]; out, bad = [], []
    P = p.groupby(["fiscal_year", "department", "t"]).s.sum(); E = p.assign(c=p.s.round(2)).groupby("t").c.apply(lambda z: np.sort(z.values)); allsum = p.groupby(["t", "fiscal_year", "department", "payment_date"]).s.sum().round(2).reset_index().groupby("t").s.apply(lambda z: np.sort(z.values))
    near = lambda a, v: len(a) and np.abs(a - v).min() <= 1.0
    for (g, y), x in t[t.fy.between(2020, 2026) & t.t.isin(names)].groupby(["grant_name", "fy"]):
        f = x.groupby("t").v.sum(); f = f[f > 0]
        if len(f) < 20: continue
        best = (0, None, None)
        for yy in (y, y + 1, y - 1):
            if yy not in P.index.get_level_values(0): continue
            for d, q in P[yy].groupby(level=0):
                q = q.droplevel(0); j = pd.concat([f, q], axis=1, keys=["file", "paid"]).dropna(); s = ((j.file - j.paid).abs() <= 1).sum() / len(f)
                if s > best[0]: best = (s, d, yy)
        exact = np.mean([near(E.get(a, np.array([])), v) or near(allsum.get(a, np.array([])), v) for a, v in f.items()])
        out.append((g, y, len(f), f.sum(), round(best[0], 3), best[1], best[2], round(exact, 3)))
        if best[0] >= .6:
            q = P[best[2]][best[1]]; j = pd.concat([f, q], axis=1, keys=["file", "paid"])
            for a, r in j.iterrows():
                if pd.isna(r.file) or pd.isna(r.paid) or abs(r.file - r.paid) > 1: bad.append((g, y, a, r.file, r.paid, bool(not pd.isna(r.file) and (near(E.get(a, np.array([])), r.file) or near(allsum.get(a, np.array([])), r.file)))))
    o = pd.DataFrame(out, columns="grant fy towns listed equal label paidfy anywhere".split()); b = pd.DataFrame(bad, columns="grant fy town file paid elsewhere".split()); pd.set_option("display.width", 220); print(o.to_string()); m = o[o.equal >= .6]
    print("A program years with a counterpart", len(m), "of", len(o), "| B equal", round((m.equal * m.towns).sum() / m.towns.sum(), 4)); print(b.groupby(["grant", "fy"]).agg(n=("town", "size"), only_file=("paid", lambda z: z.isna().sum()), only_paid=("file", lambda z: z.isna().sum()), elsewhere=("elsewhere", "sum")).to_string()); o.to_pickle(D + "o.pkl"); b.to_pickle(D + "b.pkl")


if __name__ == "__main__": main()
