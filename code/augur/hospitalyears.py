"""F695. One year shown three times in Virginia's table of hospital infections: whose numbers are they?  python -m augur.hospitalyears <folder with the state's tables>"""
import sys, json, pandas as pd, numpy as np

K = ["Hospital", "HAI Type", "Unit"]; N = ["days", "events", "predicted"]; W = "SIR Interpretation"
NAMES = (("bon secours mercy health ", "bon secours "), ("novant health uva health system ", "uva "), ("vcu health community", "vcu community"))  # the same hospitals under a newer name


def num(x): return pd.to_numeric(x.astype(str).str.replace(",", "").str.strip(), errors="coerce")


def load(D):
    h = pd.read_csv(f"{D}/t_acute-hospital-specific-report.csv"); h = h.rename(columns={h.columns[4]: "days", h.columns[5]: "events", h.columns[6]: "predicted"})
    a = pd.read_csv(f"{D}/t_acute-device-associated-events.csv").rename(columns={"Number of Device Days": "days", "Number of Observed Infections": "events", "Number of Predicted Infections": "predicted"}); a["src"] = "device"
    b = pd.read_csv(f"{D}/t_acute-laboratory-identified-events.csv").rename(columns={"Patient Days": "days", "Number of observed events": "events", "Number of predicted events": "predicted"}); b["Unit"] = "total"; b["src"] = "lab"
    c = pd.read_csv(f"{D}/t_acute-surgical-site-infections.csv").rename(columns={"HAI Type": "x", "Procedure Type": "HAI Type", "SIR Model": "Unit", "Number of Procedures": "days", "Number of Observed Infections": "events", "Number of Predicted Infections": "predicted"}); c["src"] = "surgery"
    a["Unit"] = a.Unit.map({"All ICUs and Wards (total)": "total", "Adult and Pediatric Wards (only)": "adult and pediatric wards", "Adult and Pediatric ICUs (only)": "adult and pediatric icus", "Neonatal ICUs (only)": "neonatal icus"}); h["Unit"] = h.Unit.fillna("total"); s = pd.concat([a, b, c], ignore_index=True)[K + ["Year", "src", W] + N]
    for d in (h, s):
        for v in N: d[v] = num(d[v])
        for k in K: d[k] = d[k].astype(str).str.strip().str.lower().str.replace(r"\s+", " ", regex=True)
        for a, b in NAMES: d["Hospital"] = d.Hospital.str.replace(a, b, regex=False)
        d[W] = d[W].fillna("no conclusion").astype(str).str.strip().str.lower().str.replace("«", "").replace({"n/a": "no conclusion", "": "no conclusion"})
    return h, s.drop_duplicates(K + ["Year"]), pd.read_csv(f"{D}/t_acute-statewide-sir.csv")


if __name__ == "__main__":
    h, s, st = load(sys.argv[1]); out = {}
    print("kinds", h["HAI Type"].value_counts().to_dict(), s.groupby("src")["HAI Type"].value_counts().to_dict()); print("units", sorted(h.Unit.unique()), sorted(s.Unit.unique()))
    V = [c for c in h.columns if c != "Year"]; g = {y: pd.Series(["|".join(map(str, r)) for r in x[V].to_numpy()]) for y, x in h.groupby("Year")}
    for x in (2020, 2021, 2022):
        for y in (2020, 2021, 2022):
            if x < y: out[f"same {x}={y}"] = [int(len(set(g[x]) & set(g[y]))), int(len(g[x]))]
    T = {}
    for y in sorted(h.Year.unique()):
        for z in sorted(s.Year.unique()):
            m = h[h.Year == y].merge(s[s.Year == z], on=K, suffixes=("", "_s")); T[(int(y), int(z))] = (len(m), *[round(float((m[v] == m[v + "_s"])[m[v].notna()].mean()), 3) for v in N])
    print("table year, sister year: lines, share equal days / events / predicted"); [print("  ", k, v) for k, v in T.items() if v[1] > .2 or k[0] == k[1]]; out["match"] = {f"{a}-{b}": v for (a, b), v in T.items()}
    R = []
    for y in (2020, 2021, 2022):
        m = h[h.Year == y].merge(s[s.Year == y], on=K, suffixes=("", "_s"))
        for k, q in m.groupby("HAI Type"): R.append((y, k, len(q), q.events.sum(), q.events_s.sum(), round(q.predicted.sum(), 1), round(q.predicted_s.sum(), 1)))
    for y in sorted(h.Year.unique()):
        m = h[(h.Year == y) & (h.Hospital != "all hospitals")].merge(s[s.Year == y], on=K, suffixes=("", "_s")); x = m[m[W] != m[W + "_s"]]; both = x[(x[W] != "no conclusion") & (x[W + "_s"] != "no conclusion")]; w = m[m[W + "_s"] == "worse"]; u = m[(m[W] == "worse") & (m[W + "_s"] != "worse")]
        out[f"rating {y}"] = dict(lines=len(m), differs=len(x), hospitals=int(x.Hospital.nunique()), both_rated=len(both), really_worse=len(w), of_these_not_shown=int((w[W] != "worse").sum()), shown_worse_but_not=len(u)); print(y, out[f"rating {y}"])
    r = pd.DataFrame(R, columns=["year", "kind", "lines", "shown", "real", "shown_pred", "real_pred"]); print(r.to_string()); out["totals"] = r.to_dict("records"); print(st.to_string()); json.dump(out, open(sys.argv[1] + "/count.json", "w"), indent=1, default=float)
