"""F409: average flow equal to the highest day at plants that say they measure non-stop. python -m augur.flowmax pull|look <year>"""
import csv, io, sys, zipfile
import pandas as pd
from .dmrcopy import D

COL = "EXTERNAL_PERMIT_NMBR PERM_FEATURE_NMBR LIMIT_SET_DESIGNATOR MONITORING_LOCATION_CODE STATISTICAL_BASE_CODE NMBR_OF_REPORT NMBR_OF_SUBMISSION LIMIT_FREQ_OF_ANALYSIS_CODE MONITORING_PERIOD_END_DATE DMR_SAMPLE_TYPE_CODE DMR_FREQ_OF_ANALYSIS_CODE DMR_VALUE_NMBR DMR_UNIT_CODE DMR_VALUE_QUALIFIER_CODE".split()


def pull(y):
    z = zipfile.ZipFile(D + f"fy{y}.zip"); n = [i for i in z.namelist() if i.lower().endswith(".csv")][0]; f = io.TextIOWrapper(z.open(n), encoding="latin-1", newline=""); h = next(csv.reader([f.readline()])); ix = [h.index(c) for c in COL]; ip = h.index("PARAMETER_CODE"); iv = h.index("DMR_VALUE_NMBR")
    R = [[r[i] for i in ix] for r in csv.reader(l for l in f if "50050" in l) if r[ip] == "50050" and r[iv] != ""]
    pd.DataFrame(R, columns=COL).to_pickle(D + f"flow_{y}.pkl"); print(y, len(R))


def table(y):
    d = pd.read_pickle(D + f"flow_{y}.pkl"); K = pd.read_pickle(D + "kinds.pkl"); d = d[(d.NMBR_OF_REPORT == "1") & d.DMR_VALUE_QUALIFIER_CODE.isin(["=", ""])]; d["v"] = pd.to_numeric(d.DMR_VALUE_NMBR, errors="coerce"); d = d[d.v > 0]
    k = ["EXTERNAL_PERMIT_NMBR", "PERM_FEATURE_NMBR", "LIMIT_SET_DESIGNATOR", "MONITORING_LOCATION_CODE", "DMR_UNIT_CODE", "MONITORING_PERIOD_END_DATE"]
    a = d[d.STATISTICAL_BASE_CODE.isin(["MK", "DB", "AB", "3K"])].drop_duplicates(k); b = d[d.STATISTICAL_BASE_CODE.isin(["DD", "MX"])].drop_duplicates(k); m = a.merge(b[k + ["v", "DMR_VALUE_NMBR"]], on=k, suffixes=("", "_max")); m["same"] = m.v == m.v_max; m["kind"] = m.EXTERNAL_PERMIT_NMBR.map(K.FACILITY_TYPE_INDICATOR); m["name"] = m.EXTERNAL_PERMIT_NMBR.map(K.PERMIT_NAME)
    m["dig"] = m.DMR_VALUE_NMBR.str.replace(".", "", regex=False).str.lstrip("0").str.len(); m["fr"] = m.DMR_FREQ_OF_ANALYSIS_CODE.map({"99/99": "non-stop", "01/01": "daily", "05/WK": "5 a week", "01/07": "weekly", "01/30": "monthly", "02/30": "2 a month", "": "not said"}).fillna("other"); m["bigger"] = m.v > m.v_max; return m


def look(y):
    m = table(y); p = m[m.kind == "POTW"]; print(y, "plant-months", len(m), "public", len(p)); print(p.groupby("fr").agg(n=("same", "size"), same=("same", "mean"), avg_above_max=("bigger", "mean"), permits=("EXTERNAL_PERMIT_NMBR", "nunique")).round(4).to_string()); print("3+ digits"); print(p[p.dig >= 3].groupby("fr").agg(n=("same", "size"), same=("same", "mean"), avg_above_max=("bigger", "mean")).round(4).to_string())
    q = p[p.fr.isin(["non-stop", "daily"])]; g = q.groupby(["EXTERNAL_PERMIT_NMBR", "PERM_FEATURE_NMBR", "MONITORING_LOCATION_CODE", "name", "fr"]).agg(n=("same", "size"), same=("same", "mean"), dig=("dig", "median"), vals=("v", "nunique"), med=("v", "median"), sample=("DMR_SAMPLE_TYPE_CODE", "first"), limit=("LIMIT_FREQ_OF_ANALYSIS_CODE", "first")).reset_index(); g["always"] = (g.n >= 6) & (g.same >= .9)
    print("plants with 6+ months", (g.n >= 6).sum(), "always equal", g.always.sum(), "of them values change in half the months or more", (g.always & (g.vals >= g.n / 2)).sum()); print(pd.cut(g[g.n >= 6].same, [-.01, 0, .1, .3, .5, .7, .9, .999, 1]).value_counts().sort_index().to_dict()); A = g[g.always]; print("states", A.EXTERNAL_PERMIT_NMBR.str[:2].value_counts().head(15).to_dict(), "| size, million gallons a day", A.med.describe().round(3).to_dict(), "| sample", A["sample"].value_counts().head(8).to_dict(), "| same frequency as in the permit", (A.limit.isin(["99/99", "01/01"])).mean().round(2)); print(A.sort_values("med", ascending=False).head(25).to_string()); return g


def plants(y):
    import contextlib
    with contextlib.redirect_stdout(io.StringIO()): g = look(y)
    g = g[g.n >= 6].copy(); g["strong"] = g.always & (g.vals >= g.n / 2)
    p = g.groupby("EXTERNAL_PERMIT_NMBR").agg(name=("name", "first"), months=("n", "max"), always=("always", "max"), strong=("strong", "max"), never=("same", lambda s: bool((s == 0).all())), med=("med", "max")); p["st"] = p.index.str[:2]; return p


def exam():
    a, b = plants(2025), plants(2026); S, T = a[a.strong], b[b.strong]; again = S.index.intersection(b.index); r = T.index.intersection(S.index)
    print("2026 plants", len(b), "| D1 strong", len(T), len(T) >= 90, "| D2 Illinois", (T.st == "IL").sum(), round((T.st == "IL").mean(), 3), (T.st == "IL").mean() >= .6, "| D3 again", len(r), "of", len(again), round(len(r) / len(again), 3), len(r) / len(again) >= .7, "| D4 never equal", int(b.never.sum()), round(b.never.mean(), 3), b.never.mean() >= .88, "| D5 big Illinois", ((T.st == "IL") & (T.med >= 1)).sum()); print(T.st.value_counts().to_dict()); i = b[b.st == "IL"]; print("Illinois plants", len(i), "small", (i.med < .1).sum(), i[i.med < .1].strong.sum()); a.join(b, lsuffix="_25", rsuffix="_26", how="outer").to_csv(D + "flow_plants.csv")


if __name__ == "__main__":
    if sys.argv[1] == "exam": exam()
    if sys.argv[1] == "look": pd.set_option("display.width", 230); look(int(sys.argv[2]))
    if sys.argv[1] == "pull": pull(int(sys.argv[2]))
