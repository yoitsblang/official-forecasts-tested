"""F381: three Connecticut files whose numbers must add up. Rules: research/ctsums/PLAN.md. python -m augur.ctsums"""
import io, json, time
from pathlib import Path
import numpy as np, pandas as pd, requests

OUT = Path(__file__).resolve().parents[1] / "research/ctsums/audit.json"


def get(i):
    d = pd.read_csv(io.BytesIO(requests.get(f"https://data.ct.gov/resource/{i}.csv", params={"$limit": 50000}, headers={"User-Agent": "ResearchClient/1.0"}, timeout=60).content), dtype=str, keep_default_na=False)
    for c in d.columns:
        n = pd.to_numeric(d[c].str.replace(r"[$,\s]", "", regex=True), errors="coerce")
        if c not in ("town_code", "distirct_code", "tax_code") and n.notna().sum() and n.notna().sum() == (d[c].str.strip() != "").sum(): d[c] = n
    return d


def schools():
    d = get("cdnr-dk6j"); d["due"] = d.reimbursement_rate * d.estimated_project_cost; d["off"] = d.estimated_grant - d.due; bad = d[(d.off.abs() > 1000) & (d.off.abs() > .01 * d.due.abs())]; hi, lo = bad[bad.off > 0], bad[bad.off < 0]
    return d, bad, dict(rows=len(d), cost=round(d.estimated_project_cost.sum()), grant=round(d.estimated_grant.sum()), off=len(bad), higher=[len(hi), round(hi.off.sum())], lower=[len(lo), round(lo.off.sum())], rate_range=[float(d.reimbursement_rate.min()), float(d.reimbursement_rate.max())], repeated_contract=int(d.contract_id.duplicated(keep=False).sum()))


def locip():
    d = get("7jif-989u"); g = get("bvx2-8ge9"); parts = [c for c in d.columns if len(c) > 2 and c[1] == "_" or c[:3] in ("aa_", "bb_")]; d[parts] = d[parts].apply(pd.to_numeric, errors="coerce").fillna(0); d = d.sort_values(["town_name", "reporting_year"]); p = d.groupby("town_name").shift(1); d["e1"] = np.where(p.reporting_year == d.reporting_year - 1, d.previous_year_carryforward - p.total_unreported_expenditures_carryforward, np.nan)
    d["e2"] = d.previous_year_carryforward + d.locip_grant_allocation_for_period - d.total_locip_municipal_amount; left = d.total_locip_municipal_amount - d.total_expenditures_for_reporting_period - d.total_unreported_expenditures_carryforward; d["e3"] = np.where(np.minimum((left - d.opm_audit_adjustment).abs(), (left + d.opm_audit_adjustment).abs()) > 1, left, 0); d["e4"] = d[parts].sum(axis=1) - d.total_expenditures_for_reporting_period; d["e5"] = (d.total_expenditures_for_reporting_period - d.total_locip_municipal_amount).clip(lower=0)
    m = d.merge(g.rename(columns={"fiscal_year": "reporting_year", "municipality_district": "town_name"})[["reporting_year", "town_name", "grant"]], how="left"); m["e6"] = m.locip_grant_allocation_for_period - m.grant
    return m, parts, dict(rows=len(d), by_year={int(y): [len(k), round(k.locip_grant_allocation_for_period.sum()), round(k.total_expenditures_for_reporting_period.sum()), round(k.total_unreported_expenditures_carryforward.sum())] for y, k in d.groupby("reporting_year")}, grants={int(y): [len(k), round(k.grant.sum())] for y, k in g.groupby("fiscal_year")}, **{e: [int((m[e].abs() > 1).sum()), round(m[e].abs().sum())] for e in ("e1", "e2", "e3", "e4", "e5", "e6")})


def pensions():
    d = get("73q3-sgr8"); t, f, n, r = (d[c] for c in ("j_6_total_pension_liability", "j_8_plan_fiduciary_net", "j_10_net_pension_liability", "j_12_funded_ratio")); d["e1"] = t - f - n; d["e2"] = np.where(t > 0, f / t - r, np.nan); d = d.sort_values(["entity_name", "c_2_plan_name", "year"]); p = d.groupby(["entity_name", "c_2_plan_name"]).shift(1); d["copied"] = (p.j_6_total_pension_liability == d.j_6_total_pension_liability) & (p.j_8_plan_fiduciary_net == d.j_8_plan_fiduciary_net) & (d.j_6_total_pension_liability > 0)
    return d, dict(rows=len(d), by_year=d.year.value_counts().sort_index().to_dict(), net_off=[int((d.e1.abs() > 1).sum()), round(d.e1.abs().sum())], share_off=int((d.e2.abs() > .01).sum()), copied=int(d.copied.sum()), odd_share=int(((r > 2) | (r < 0)).sum()))


if __name__ == "__main__":
    s, bad, a = schools(); l, parts, b = locip(); p, c = pensions(); json.dump(dict(checked=time.strftime("%Y-%m-%d"), schools=a, locip=b, pensions=c), open(OUT, "w", encoding="utf8", newline="\n"), indent=1, default=float); print(a, "\n", b, "\n", c, "\n", parts)
    pd.set_option("display.width", 250, "display.max_columns", 30, "display.max_colwidth", 34); print(bad.sort_values("off")[["contract_id", "district_name", "fiscal_year_of_award", "project_status", "reimbursement_rate", "estimated_project_cost", "estimated_grant", "due", "off"]].to_string())
    for e in ("e1", "e2", "e3", "e4", "e5", "e6"): print(e, l[l[e].abs() > 1].sort_values(e, key=abs, ascending=False)[["reporting_year", "town_name", "previous_year_carryforward", "locip_grant_allocation_for_period", "total_locip_municipal_amount", "total_expenditures_for_reporting_period", "opm_audit_adjustment", "total_unreported_expenditures_carryforward", e]].head(8).to_string())
    for q in (p.e1.abs() > 1, p.e2.abs() > .01, p.copied): print(p[q][["year", "entity_name", "c_2_plan_name", "j_6_total_pension_liability", "j_8_plan_fiduciary_net", "j_10_net_pension_liability", "j_12_funded_ratio", "e1", "e2"]].head(14).to_string())
