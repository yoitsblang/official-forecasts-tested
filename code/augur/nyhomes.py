"""Finding 207: do the numbers in New York's table of homes for older adults stand beside the right home?   python -m augur.nyhomes"""
import json, sys, urllib.request
from pathlib import Path
import numpy as np, pandas as pd
URL = "https://health.data.ny.gov/resource/h5s5-hcxg.csv?$limit=100000"
AGES = ["of_residents_age_18_55", "of_residents_age_56_65", "of_residents_age_66_80", "of_residents_age_81_plus"]
CENSUS = ["alp_end_census", "alr_end_census", "snalr_end_census"]
COLS = ["beginning_census", "end_census"] + CENSUS + ["ealr_end_census"] + AGES + ["total_admissions", "total_discharges"]

def load(f):
    f = Path(f)
    if not f.exists(): f.parent.mkdir(parents=True, exist_ok=True); urllib.request.urlretrieve(URL, f)
    d = pd.read_csv(f, dtype=str); d["q"] = d.reporting_year + "Q" + d.reporting_quarter; d["id"] = d.reporting_organization_id.str.strip().str.strip("'")
    for c in d.columns:
        if "census" in c or "residents" in c or c.startswith("total_") or "capacity" in c: d[c] = pd.to_numeric(d[c], errors="coerce")
    return d.drop_duplicates(["q", "id"]).sort_values(["q", "county", "reporting_organization"], kind="stable")

def near(x, y):
    k = (x > 0) & (y > 0)
    return (round(float((np.abs(x - y)[k] <= .15 * y[k]).mean()), 3), int(k.sum())) if k.sum() >= 15 else (None, int(k.sum()))

def column(d, q, ref, c, move=0, other=None):
    """share of homes whose number in quarter q is within 15% of their own number in quarter ref, after moving the column"""
    h = d[d.q == q]; r = d[d.q == ref].set_index("id")[other or c]
    return near(np.roll(h[c].values, move), r.reindex(h.id).values)

def main(f="data/nyhomes/acf.csv"):
    d = load(f); Q = sorted(d.q.unique()); R = dict(rows=len(d), quarters=len(Q), homes_newest=int((d.q == Q[-1]).sum()))
    ok = lambda a, b: (int(b[:4]) * 4 + int(b[-1])) - (int(a[:4]) * 4 + int(a[-1])) == 1
    R["normal"] = {c: float(np.median([v for a, b in zip(Q, Q[1:]) if ok(a, b) for v in [column(d, b, a, c)[0]] if v is not None])) for c in COLS}
    R["moved"] = []
    for q, ref, cols, m in (("2025Q3", "2025Q2", CENSUS, 1), ("2025Q4", "2025Q2", AGES, 3), ("2026Q1", "2026Q2", CENSUS, 2), ("2024Q4", "2024Q3", ["snalr_end_census"], 2)):
        for c in cols:
            best = sorted(((column(d, q, ref, c, k)[0] or 0), k) for k in range(-12, 13) if k != m)[-1]
            R["moved"].append(dict(quarter=q, column=c, rows=m, as_printed=column(d, q, ref, c), moved=column(d, q, ref, c, m), next_best=best, compared_with=ref))
    h = d[d.q == "2025Q4"]; s = h[AGES]; full = s.notna().all(axis=1) & h.end_census.notna(); tot = s.sum(axis=1)
    up = pd.DataFrame({c: np.roll(h[c].values, 3) for c in AGES}, index=h.index); fu = up.notna().all(axis=1) & h.end_census.notna()
    R["age_sum_fits_2025Q4"] = dict(as_printed=int((tot == h.end_census)[full].sum()), moved=int((up.sum(axis=1) == h.end_census)[fu].sum()), homes=int(h.end_census.notna().sum()))
    R["beds_check"] = {}
    for q, m in (("2024Q4", 2), ("2025Q3", 1), ("2026Q1", 2)):
        h = d[d.q == q]; b = h.snalr_capacity_certified.values; f_ = lambda v: int(((v > 0) & (b >= v)).sum()); v = h.snalr_end_census.values
        R["beds_check"][q] = dict(homes=int((v > 0).sum()), fits_as_printed=f_(v), fits_moved=f_(np.roll(v, m)))
    R["sideways_2024Q4"] = dict(end_is_alp=column(d, "2024Q4", "2024Q3", "end_census", 0, "alp_end_census"), alp_is_alr=column(d, "2024Q4", "2024Q3", "alp_end_census", 0, "alr_end_census"), end_as_printed=column(d, "2024Q4", "2024Q3", "end_census"))
    h = d[d.q == "2026Q1"]; k = (h.beginning_census > 0) & (h.total_admissions > 0); R["begin_is_admissions_2026Q1"] = [int((h.beginning_census == h.total_admissions)[k].sum()), int(k.sum())]
    R["end_blank_2025Q3"] = [int(d[d.q == "2025Q3"].end_census.notna().sum()), int((d.q == "2025Q3").sum())]
    a, b = (d[d.q == x].set_index("id")[COLS] for x in ("2024Q2", "2024Q3")); i = a.index.intersection(b.index); same = ((a.loc[i] == b.loc[i]) | a.loc[i].isna() | b.loc[i].isna()).all(axis=1); R["repeat_2024Q3_is_Q2"] = [int(same.sum()), len(i)]
    R["enhanced"] = {}
    for q in Q:
        h = d[d.q == q]; k = (h.ealr_end_census > 0) & (h.ealr_capacity_certified > 0)
        if k.sum(): R["enhanced"][q] = dict(homes=int(k.sum()), people_equal_beds=int((h.ealr_end_census == h.ealr_capacity_certified)[k].sum()), sum=int(h.ealr_end_census.sum()), above_whole_home=int((h.ealr_end_census > h.end_census)[k].sum()))
    R["all_residents_by_quarter"] = {q: int(d[d.q == q].end_census.sum()) for q in Q}
    Path("research/nyacf").mkdir(parents=True, exist_ok=True); Path("research/nyacf/count.json").write_text(json.dumps(R, indent=1), encoding="utf-8")
    for k, v in R.items(): print(k, v if not isinstance(v, dict) or len(v) < 14 else {a: v[a] for a in list(v)[-5:]})

if __name__ == "__main__": main(*sys.argv[1:])
