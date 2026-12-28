"""F380: jobs promised for state money in Connecticut, and jobs counted. Rules: research/ctjobs/PLAN.md. python -m augur.ctjobs"""
import io, json, re, time
from pathlib import Path
import numpy as np, pandas as pd, requests

OUT = Path(__file__).resolve().parents[1] / "research/ctjobs/audit.json"; U = "https://data.ct.gov/resource/xnw3-nytd.csv"


def load():
    d = pd.read_csv(io.BytesIO(requests.get(U, params={"$limit": 50000}, headers={"User-Agent": "ResearchClient/1.0"}, timeout=100).content), dtype=str, keep_default_na=False); num = lambda c: pd.to_numeric(d[c].str.replace(r"[$,\s]", "", regex=True), errors="coerce")
    s = d.job_obligation_status.str.strip().str.lower(); closed = d.apply(lambda r: r.astype(str).str.contains(r"\bOOB\b|out of business|bankrupt|dis+ol", case=False).any(), axis=1); d["st"] = np.select([closed, s.isin(["met", "met goal"]), s == "not met", s == "pending"], ["closed", "met", "not met", "pending"], "other")
    d["usd"] = num("grant_amount").fillna(0) + num("loan_amount").fillna(0); d["loan"] = num("loan_amount").fillna(0); d["need"] = num("per_contract_full_time_ct_jobs_to_be_retained").fillna(0) + num("per_contract_full_time_ct_jobs_to_be_created").fillna(0); d["act"] = num("actual_jobs_at_time_of_review"); d["forgiven"] = num("forgiveness_earned_if_applicable"); d["signed"] = pd.to_datetime(d.contract_execution_date, errors="coerce"); return d


def jobs(k, zero=False):
    k = k.copy(); k["act"] = k.act.where(k.st != "closed", 0) if zero else k.act; k = k[(k.need > 0) & k.act.notna()]; return dict(awards=len(k), promised=int(k.need.sum()), counted=int(k.act.sum()), share=round(k.act.sum() / k.need.sum(), 4), capped=round(np.minimum(k.act, k.need).sum() / k.need.sum(), 4), middle=round((k.act / k.need).median(), 4), missing=int((k.need - k.act).clip(lower=0).sum()), extra=int((k.act - k.need).clip(lower=0).sum()))


def checks(d):
    c = d[d.st.isin(["met", "not met", "closed"])]; f = c[c.st != "met"]; return dict(checked=len(c), usd=round(c.usd.sum()), missed=len(f), missed_share=round(len(f) / len(c), 4), missed_usd=round(f.usd.sum()), missed_usd_share=round(f.usd.sum() / c.usd.sum(), 4), closed=int((c.st == "closed").sum()))


def main():
    d = load(); R = dict(checked=time.strftime("%Y-%m-%d"), awards=len(d), usd=round(d.usd.sum()), by_status={s: [len(g), round(g.usd.sum())] for s, g in d.groupby("st")}); R["A"] = checks(d); m = d[d.st.isin(["met", "not met"])]; R["B"] = dict(as_the_state_without_closed=jobs(m), met=jobs(d[d.st == "met"]), not_met=jobs(d[d.st == "not met"]), closed_as_zero=jobs(d[d.st.isin(["met", "not met", "closed"])], True))
    x = d[(d.st == "met") & (d.need > 0) & (d.act < d.need - .5)]; R["met_below_promise"] = dict(awards=len(x), usd=round(x.usd.sum()), forgiven=round(x.forgiven.sum()), promised=int(x.need.sum()), counted=int(x.act.sum())); p = d[(d.st == "pending") & (d.signed < "2019-01-01")]; R["pending_signed_before_2019"] = dict(awards=len(p), usd=round(p.usd.sum()), before_2017=int((p.signed < "2017-01-01").sum()), usd_before_2017=round(p[p.signed < "2017-01-01"].usd.sum()))
    R["by_program"] = {n: dict(checks(g), jobs=jobs(g[g.st.isin(["met", "not met"])])) for n, g in d.groupby(np.where(d.funding_source.str.contains("Express"), "small business program", "large program"))}; R["by_size"] = {str(b): dict(checks(g), jobs=jobs(g[g.st.isin(["met", "not met"])])) for b, g in d.groupby(pd.cut(d.usd, [0, 1e5, 3e5, 1e6, 5e6, 1e9]), observed=True)}
    q = d[d.st.isin(["met", "not met", "closed"])].sort_values("need", ascending=False).drop_duplicates("company_name"); R["one_per_company"] = dict(checks(q), jobs=jobs(q[q.st != "closed"]), jobs_closed_zero=jobs(q, True)); g = d[d.st.isin(["met", "not met"]) & (d.need > 0)].assign(e=lambda z: z.act - z.need).e.sort_values(ascending=False); R["extra_from_top20"] = int(g.head(20).sum())
    e = d[d.funding_source.str.contains("Express")]; w = e[e.st == "pending"]; R["small_business_pending"] = {f"signed_before_{y}": [int((w.signed < f"{y}-01-01").sum()), round(w[w.signed < f"{y}-01-01"].usd.sum())] for y in (2015, 2016, 2017, 2018, 2019, 2020)}; R["small_business_by_year"] = {int(y): {k: int(v) for k, v in g.st.value_counts().items()} for y, g in e.groupby(e.signed.dt.year)}; z = e[e.signed.dt.year.isin([2016, 2017, 2018])]; R["signed_2016_2018"] = dict(awards=len(z), pending=int((z.st == "pending").sum()))
    json.dump(R, open(OUT, "w", encoding="utf8", newline="\n"), indent=1); [print(k, v) if not isinstance(v, dict) or k in ("A", "by_status") else (print("--", k), [print("   ", a, b) for a, b in v.items()]) for k, v in R.items()]


if __name__ == "__main__": main()
