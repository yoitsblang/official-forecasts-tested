"""Three Connecticut tables with slips: towns that carry a neighbor's numbers, a copied year, rows that don't add up. Downloads everything from the state's sites.
python -m augur.cttables"""
import io, json, re, sys, urllib.request, numpy as np, pandas as pd
from pathlib import Path
S = "https://data.ct.gov/resource/"; C = ["fed_agi", "ct_agi", "ct_income_tax", "federal_eitc_claimed", "number_of_eitc_credits_claimed", "amount_of_eitc_claimed"]
def get(url): return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=60).read()
def table(i): return pd.read_csv(io.BytesIO(get(f"{S}{i}.csv?$limit=100000")), low_memory=False)
def rule(names):
    """number shown beside a town (list sorted without counting spaces) -> town it belongs to (spaces counted)"""
    a, b = sorted(names, key=lambda s: s.replace(" ", "")), sorted(names); return {x: y for x, y in zip(a, b) if x != y}
def original(year):
    """the tax office's own report for a year"""
    h = get(f"https://portal.ct.gov/DRS/DRS-Reports/Income-Tax-Reports/{year}-Individual-Income-Tax-Reports").decode("utf8", "replace"); u = [x for x in re.findall(r'href="([^"]+)"[^>]*>[^<]*Earned Income Tax Credit By Town', h)][0].replace("&amp;", "&")
    d = pd.read_excel(io.BytesIO(get(u)), header=None); d.index = d[0].astype(str).str.upper().str.replace(r"\s*\(.*", "", regex=True).str.strip(); d = d[[1, 2, 3, 4, 5, 6]]; d.columns = C; return d
def credits():
    T = table("4vva-amjy"); T[C] = T[C].apply(pd.to_numeric); U = sorted(set(T.town)); m = rule(U); o = original(2011).loc[U].apply(pd.to_numeric); s = T[T.tax_year == 2011].set_index("town")[C]; ok = lambda a, b: bool((np.abs(a - b) <= 1.01).all()); out = dict(towns=len(U), by_rule=len(m))
    out["2011_equal_to_original"] = sum(ok(s.loc[t], o.loc[t]) for t in U); out["2011_equal_to_the_town_the_rule_names"] = sum(ok(s.loc[t], o.loc[m[t]]) for t in m)
    out["2011"] = {t: dict(shown_is_from=m[t], credits_shown=int(s.at[t, C[4]]), credits_in_original=int(o.at[t, C[4]]), federal_dollars_shown=int(s.at[t, C[3]]), federal_dollars_in_original=int(o.at[t, C[3]])) for t in m}
    p = T.pivot_table(index="town", columns="tax_year", values=C[3]); L = np.log(p); ref = L.drop(columns=[2011, 2013]).median(axis=1); k = list(m)
    out["middle_gap_to_the_town's_other_years"] = {int(y): [round(float((L.loc[k, y] - ref[k]).abs().median()), 3), round(float(np.median(np.abs(L.loc[k, y].values - ref[[m[t] for t in k]].values))), 3)] for y in L}; return out
def people():
    d = table("jv24-edbx"); d["count"] = pd.to_numeric(d["count"]); p = d.pivot_table(index=["township", "medical_benefit_plan"], columns="year", values="count"); st = table("vcsk-xwsy").pivot_table(index="medical_benefit_plan", columns="year", values="active_recipients")
    same = {f"{a}/{b}": [int((q[a] == q[b]).sum()), len(q)] for a, b in zip(list(p), list(p)[1:]) for q in [p[[a, b]].dropna()] for q in [q[q[a] >= 100]]}; s = p.groupby(level=1).sum(); q = p[[2018, 2019]].dropna()
    pr = table("vvvu-dkxn"); pr["count"] = pd.to_numeric(pr["count"]); e = pr[pr.program_name.str.contains("MSP|Medicare Savings", case=False)].groupby(["township", "year"])["count"].sum().unstack(); m = p.xs("MSP", level=1); msp = {int(y): [int((m[y].reindex(e.index) == e[y]).sum()), int((m[y].reindex(e.index).notna() & e[y].notna()).sum())] for y in (2016, 2017, 2018, 2019, 2020)}
    return dict(medicare_savings_equal_to_the_program_table=msp, same_number_as_the_year_before=same, rows_2018_and_2019=len(q), equal=int((q[2018] == q[2019]).sum()), towns_over_state={int(y): (s[y] / st[y]).dropna().round(3).to_dict() for y in (2017, 2018, 2019, 2020)}, statewide={int(y): st[y].dropna().astype(int).to_dict() for y in (2018, 2019)})
def shots():
    a, b = table("8kid-pp5k"), table("rsry-2bcn"); g = ["school_year", "grade", "vaccine_series"]; out = []
    for v in ["number_of_schools", "total_enrollment_count", "religious_exemption_count", "medical_exemption_count"]:
        x = a[a.county_equivalent != "State"].groupby(g)[v].sum(min_count=1).rename("counties").to_frame().join(a[a.county_equivalent == "State"].set_index(g)[v].rename("state_row")).join(b[b.school_type == "All"].set_index(g)[v].rename("statewide_table")).join(b[b.school_type != "All"].groupby(g)[v].sum(min_count=1).rename("public_and_private")).reset_index()
        q = x[x[["counties", "state_row", "statewide_table", "public_and_private"]].dropna(thresh=2).nunique(axis=1).reindex(x.index, fill_value=1) > 1]; q = q.fillna(-1).groupby(["school_year", "grade", "counties", "state_row", "statewide_table", "public_and_private"]).vaccine_series.apply(list).reset_index()
        out += [dict(what=v, **{c: (None if r[c] == -1 else int(r[c]) if c in ("counties", "state_row", "statewide_table", "public_and_private") else r[c]) for c in q.columns}) for r in q.to_dict("records")]
    w = a[a.percentage_compliant > 100]; return dict(compared=len(x), places_where_the_sums_differ=out, compliance_over_100_percent=w[g + ["county_equivalent", "percentage_compliant"]].to_dict("records"))
if __name__ == "__main__":
    R = dict(tax_credits=credits(), medical_plans=people(), school_shots=shots()); p = Path("research/cttables"); p.mkdir(parents=True, exist_ok=True); (p / "count.json").write_text(json.dumps(R, indent=1), encoding="utf8"); print(json.dumps({k: {a: b for a, b in v.items() if a != "2011"} for k, v in R.items()}, indent=1)[:6000])
