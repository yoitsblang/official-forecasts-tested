"""F523: school aid and road aid listed for each Connecticut town against the state's payment file. Rules: research/schoolaid/PLAN.md
python -m augur.schoolaid"""
import re
import pandas as pd
D = "AUGUR_DATA/schoolaid/"


def norm(v, names):
    v = re.sub(r"[.,*]", "", str(v).upper()).strip(); v = re.sub(r"^(TOWN AND CITY|CITY AND TOWN|CITY & TOWN|TOWN|CITY|BOROUGH|VILLAGE)( OF)? ", "", v)
    h = [n for n in names if re.match(re.escape(n) + r"\b", v)]; return max(h, key=len) if h else None


def school():
    f = []
    for sh, hd in (("2012 - 2024", 7), ("2025-2027", 7)):
        x = pd.read_excel(D + "ecsentit_excel.xlsx", sheet_name=sh, header=None); c = x.iloc[hd]; x = x[pd.to_numeric(x[0], errors="coerce").between(1, 169)]
        for j in range(2, x.shape[1]):
            if re.match(r"20\d\d", str(c[j])): f.append(pd.DataFrame(dict(fy=int(str(c[j])[:4]) + 1, town=x[1].astype(str).str.upper().str.strip(), listed=pd.to_numeric(x[j]))))
    return pd.concat(f)


def main():
    s = school(); names = sorted(s.town.unique()); print(len(names), "towns")
    r = pd.read_csv(D + "tar_list.csv"); r["town"] = r.town.str.upper().str.strip()
    out = []
    for nm, l in (("school", s), ("road", r)):
        p = pd.read_csv(D + ("edu" if nm == "school" else "road") + "_pay.csv"); nn = names if nm == "school" else sorted(l.town.unique()); m = {v: norm(v, nn) for v in p.vendor.unique()}; p["t"] = p.vendor.map(m)
        print(nm, "payees without a town:", p[p.t.isna()].groupby("vendor").s.sum().round().to_dict()); q = p.groupby(["fiscal_year", "t"]).s.sum()
        l = l.groupby(["fy", "town"]).listed.sum().reset_index(); l = l[l.fy.between(2020, 2026)]; l["paid"] = [q.get((a, b), 0.) for a, b in zip(l.fy, l.town)]; l["gap"] = l.paid - l.listed; l["what"] = nm; out.append(l)
        g = l.groupby("fy").agg(n=("gap", "size"), equal=("gap", lambda z: (z.abs() <= 2).mean()), listed=("listed", "sum"), paid=("paid", "sum")); g["diff%"] = (g.paid / g.listed - 1) * 100; print(g.round(4).to_string()); print("equal", (l.gap.abs() <= 2).mean())
        print(l[(l.gap.abs() > 2)].sort_values(["town", "fy"]).round(2).to_string())
    pd.concat(out).to_pickle(D + "cmp.pkl")


if __name__ == "__main__": main()
