"""F379: paid fundraisers in Connecticut's register: how much reaches the charity, and is the promised minimum kept? Rules: research/charity/PLAN.md. python -m augur.charity"""
import io, json, time
from pathlib import Path
import numpy as np, pandas as pd, requests

OUT = Path(__file__).resolve().parents[1] / "research/charity/audit.json"; U = "https://data.ct.gov/resource/q7t6-9q4w.csv"


def load():
    d = pd.read_csv(io.BytesIO(requests.get(U, params={"$limit": 100000}, headers={"User-Agent": "ResearchClient/1.0"}, timeout=100).content), dtype=str, keep_default_na=False); n = len(d); d = d.drop_duplicates(); m = len(d)
    k = d.report_number != ""; d = pd.concat([d[~k], d[k].drop_duplicates("report_number", keep="last")]).reset_index(drop=True); num = lambda c: pd.to_numeric(d[c].str.replace(r"[$,%]", "", regex=True), errors="coerce")
    d["g"], d["x"], d["k"], d["p"], d["min"] = (num(c) for c in ("gross_revenue", "campaign_expenses", "amount_retained_by_charity", "percentage_to_charity_from", "minimum_percentage_of_gross")); d["min"] = np.where(d["min"] <= 100, d["min"] / 100, np.nan)  # the column is in percent: "1" is 1 percent (the first count read it as 100, G202 caught it)
    e = pd.to_datetime(d.end_reporting_period.where(d.end_reporting_period != "", d.campaign_end_date), errors="coerce"); d["year"] = e.dt.year; return d, dict(rows=n, different=m, reports=len(d))


def share(g): return dict(reports=len(g), gross=round(g.g.sum()), kept=round(g.k.sum()), share=round(g.k.sum() / g.g.sum(), 4), middle=round((g.k / g.g).median(), 4), under_half=round((g.k < .5 * g.g).mean(), 4), under_quarter=round((g.k < .25 * g.g).mean(), 4), nothing=round((g.k <= 0).mean(), 4))


def promise(g):
    q = g[g["min"] > 0]; b = q[q.k / q.g < q["min"] - .01]; return dict(with_promise=len(q), broken=len(b), share_broken=round(len(b) / max(len(q), 1), 4), dollars_missing=round((b["min"] * b.g - b.k).sum()), gross_with_promise=round(q.g.sum()))


def main():
    d, R = load(); R = dict(checked=time.strftime("%Y-%m-%d"), **R); v = d[d.g > 0].copy(); R["no_gross"] = int((~(d.g > 0)).sum()); v["fits"] = ((v.g - v.x.fillna(0) - v.k).abs() <= np.maximum(1, .01 * v.g)); R["does_not_add_up"] = int((~v.fits).sum()); R["percent_wrong"] = int(((v.k / v.g * 100 - v.p).abs() > 1).sum())
    R["all"] = share(v.dropna(subset=["k"])); f = v[v.fits]; R["adds_up"] = share(f); R["by_year"] = {int(y): share(g) for y, g in f.groupby("year") if len(g) >= 20}; R["by_method"] = {m or "not given": share(g) for m, g in f.groupby("method_of_solicitation") if len(g) >= 30}; R["by_size"] = {str(b): share(g) for b, g in f.groupby(pd.cut(f.g, [0, 1e4, 1e5, 1e6, 1e7, 1e12]), observed=True)}
    R["promise_by_report"] = promise(f); c = f.groupby("campaign_registration_no").agg(g=("g", "sum"), k=("k", "sum"), min=("min", "max"), n=("g", "size"), year=("year", "max"), minima=("min", "nunique")); R["campaigns"] = len(c); R["promise_by_campaign"] = promise(c); R["promise_by_campaign_since_2015"] = promise(c[c.year >= 2015]); R["promise_levels"] = f["min"].round(2).value_counts().head(12).to_dict()
    c["got"] = c.k / c.g; bins = dict(under_1=(0, .01), exactly_1=(.01, .010001), from_1_to_90=(.010001, .9), from_5_to_90=(.05, .9), from_10_to_90=(.1, .9), all_under_90=(0, .9), from_99=(.99, 1.01)); inside = lambda lo, hi: c[(c["min"] > 0) & (c["min"] >= lo) & (c["min"] < hi)]
    R["reads_as_percent"] = dict(reports=int(((f["min"] > .01) & (f["min"] < 1)).sum()), within_half_a_point=int(((f["min"] > .01) & (f["min"] < 1) & ((f.k / f.g - f["min"]).abs() <= .005)).sum()))
    R["minimum"] = {n: dict(promise(q), charity_lost_money=int(((q.got < q["min"] - .01) & (q.k < 0)).sum()), within_a_point=int(((q.got - q["min"]).abs() <= .01).sum()), above=int((q.got > q["min"] + .01).sum()), middle=round(q.got.median(), 4)) for n, (lo, hi) in bins.items() for q in [inside(lo, hi)]}
    R["minimum_zero"] = int((c["min"] == 0).sum()); R["minimum_one_percent_or_less"] = int(((c["min"] > 0) & (c["min"] <= .01)).sum()); q = inside(0, .9); b = q[q.got < q["min"] - .01]; m = (b["min"] * b.g - b.k).sort_values(ascending=False); R["missing_money_is_in_few"] = dict(top1=round(m.iloc[0]), top5=round(m.head(5).sum()), all=round(m.sum())); R["middle_by_campaign"] = round(c.got.median(), 4)
    r = f.k / f.g; R["page"] = dict(reports=len(f), kept=dict(nothing=int((r <= 0).sum()), under_quarter=int(((r > 0) & (r < .25)).sum()), quarter_to_half=int(((r >= .25) & (r < .5)).sum()), half_or_more=int((r >= .5).sum())), campaigns=len(c), minimum=dict(blank=int(c["min"].isna().sum()), zero=int((c["min"] == 0).sum()), one_percent_or_less=int(((c["min"] > 0) & (c["min"] <= .01)).sum()), under_quarter=int(((c["min"] > .01) & (c["min"] < .25)).sum()), quarter_or_more=int((c["min"] >= .25).sum())), since_2022=dict(campaigns=int((c.year >= 2022).sum()), one_percent_or_none=int(((c.year >= 2022) & (c["min"] <= .01)).sum())))
    big = f.groupby("paid_solicitor_name").g.sum().idxmax(); R["without_the_biggest_platform"] = share(f[f.paid_solicitor_name != big]); R["last_five_years_without_it"] = share(f[(f.paid_solicitor_name != big) & (f.year >= 2022)]); R["paid_more_than_raised"] = dict(reports=int((f.k < 0).sum()), dollars=round(-f[f.k < 0].k.sum()))
    d["end"] = pd.to_datetime(d.campaign_end_date, errors="coerce"); z = d.groupby("campaign_registration_no").agg(end=("end", "max"), g=("g", "max"), status=("campaign_status", "last")); z = z[(z.end < "2026-09-01") & ~z.status.isin(["DENIED", "PENDING", "EXPIRED APPLICATION"])]; w = z[~(z.g > 0)]; R["ended_before_september_2026"] = dict(campaigns=len(z), no_money_figures=len(w), share=round(len(w) / len(z), 4), blank=int(w.g.isna().sum()), zero=int((w.g == 0).sum()), by_year={int(y): [int(len(q)), int((~(q.g > 0)).sum())] for y, q in z.groupby(z.end.dt.year) if y >= 2010})
    t = f.groupby("paid_solicitor_name").apply(share); R["ten_biggest"] = sorted(t.tolist(), key=lambda x: -x["gross"])[:10]; json.dump(R, open(OUT, "w", encoding="utf8", newline="\n"), indent=1); [print(k, v) if not isinstance(v, dict) or k in ("all", "adds_up") or k.startswith("promise_by") else (print("--", k), [print("    ", a, b) for a, b in v.items()]) for k, v in R.items() if k != "ten_biggest"]; [print(x) for x in R["ten_biggest"]]


if __name__ == "__main__": main()
