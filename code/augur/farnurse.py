"""F715: where do Connecticut's new nurse practitioners live? (plan research/farnurse/PLAN.md).  python -m augur.farnurse
Counts only. Names are turned into codes in memory to see who also holds a nurse license; none is stored or shown."""
import hashlib, json
import pandas as pd, requests
U = {"User-Agent": "ResearchClient/1.0"}; URL = "https://data.ct.gov/resource/ngch-56tr.json"


def get(kind, where):
    L = []
    for o in range(0, 400000, 50000):
        j = requests.get(URL, params={"$select": "name,state,active,issuedate", "$where": f"credentialtype='{kind}' and {where}", "$limit": 50000, "$offset": o, "$order": "credentialid"}, headers=U, timeout=110).json(); L += j
        if len(j) < 50000: break
    d = pd.DataFrame(L); d["who"] = d.name.fillna("").str.upper().str.replace(r"[^A-Z ]", "", regex=True).str.split().map(lambda p: hashlib.sha256(" ".join(sorted(p)).encode()).hexdigest()[:16]); return d.drop(columns="name")


def main():
    a, rn = get("12", "issuedate>='2012-01-01'"), set(get("10", "issuedate>='1900-01-01'").who); a["m"] = a.issuedate.str[:7]; a = a[a.m <= "2026-12"]; a["out"] = a.state != "CT"; a["near"] = a.state.isin(["NY", "MA", "RI"]); a["rn"] = a.who.isin(rn); a["on"] = a.active.astype(str).str.lower().isin(["1", "true"]); y = a[a.m >= "2016"].assign(y=a.m.str[:4])
    M = a[a.m >= "2024-07"].groupby(["m", "out"]).size().unstack().fillna(0); A, B = M[M.index < "2025-10"], M[M.index >= "2025-10"]; p = a.m.map(lambda m: "before" if m < "2025-10" else "after"); z = a[a.m >= "2024-07"]
    O = dict(by_year={k: dict(ct=int((~g.out).sum()), near=int(g.near.sum()), far=int((g.out & ~g.near).sum()), outside=round(float(g.out.mean()), 3)) for k, g in y.groupby("y")}, month_mean=dict(outside_before=round(A[True].mean(), 1), outside_after=round(B[True].mean(), 1), ct_before=round(A[False].mean(), 1), ct_after=round(B[False].mean(), 1)),
             also_rn={f"{k[0]}_{'out' if k[1] else 'ct'}": round(float(g.rn.mean()), 3) for k, g in z.groupby([p[z.index], "out"])}, gone={f"{k[0]}_{'out' if k[1] else 'ct'}": round(float(1 - g.on.mean()), 3) for k, g in y[y.y.isin(["2022", "2023"])].groupby(["y", "out"])}, top=y[(y.y == "2026") & y.out].state.value_counts().head(8).to_dict())
    M.columns = ["ct", "outside"]; M.to_csv("research/farnurse/months.csv"); json.dump(O, open("research/farnurse/result.json", "w"), indent=1); print(json.dumps(O, indent=1))


if __name__ == "__main__": main()
