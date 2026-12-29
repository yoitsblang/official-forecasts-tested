"""F470: Connecticut water, sewer and flood projects that Congress named in 2022 to 2024, against the federal grant record. Plan: research/ctnamed/PLAN.md.
python -m augur.ctnamed count. Reads AUGUR_DATA/namedmoney/{ct_all,ct_epa_fema,pdm_all,empg,pdm_f}.pkl (GAO's project list; USAspending, read December 29, 2026)."""
import json, sys
import pandas as pd

W = "AUGUR_DATA/namedmoney/"
# row number in GAO's list -> grant number on USAspending, matched by hand from holder, description and amount; None = no grant found
PAIRS = {4254: "00A01458", 4311: "00A01453", 4431: None, 4505: "00A00837", 4522: None, 4538: "00A01445", 4557: "00A01099", 4566: "00A01404", 4633: "00A01428", 4644: "00A00836", 4645: "00A01500",
         4728: "00A01484", 4729: "00A01427", 4730: "00A01429", 4731: None, 4732: "00A01467", 5035: "00A02003", 5036: "00A01467", 5037: "00A01477", 5038: "00A02012", 5039: "00A01481", 5040: "00A01446", 5041: None, 5042: "00A01483", 5043: None, 5044: "00A01433",
         6881: "00A02010", 6882: "00A02008", 6883: None, 6884: "00A02201", 6885: None, 7255: None, 7256: None, 7257: None, 7449: "00A02006", 7450: "00A02204", 7761: "00A02002"}


def count():
    c = pd.read_pickle(W + "ct_all.pkl"); e = c[c.Agency.str.contains("Environmental")].copy(); g = pd.read_pickle(W + "ct_epa_fema.pkl").set_index("Award ID"); assert set(e.index) == set(PAIRS), set(e.index) ^ set(PAIRS)
    e["grant"] = e.index.map(PAIRS); n = e[e.grant.isna()]; used = g.loc[sorted({x for x in PAIRS.values() if x})]
    r = dict(projects=len(e), money=int(e.amt.sum()), none=len(n), none_money=int(n.amt.sum()), none_by_year={int(k): [int(len(x)), int(x.amt.sum())] for k, x in n.groupby("fy")}, all_by_year={int(k): [int(len(x)), int(x.amt.sum())] for k, x in e.groupby("fy")},
             grants=len(used), granted=round(float(used["Award Amount"].sum())), paid=round(float(used["Total Outlays"].fillna(0).sum())), grants_zero_paid=int((used["Total Outlays"].fillna(0) <= 0).sum()))
    d = pd.concat([pd.read_pickle(W + "pdm_all.pkl"), pd.read_pickle(W + "empg.pkl"), pd.read_pickle(W + "pdm_f.pkl")]); d["listing"] = d["CFDA Number"].fillna(d.cf); d = d.drop_duplicates("generated_internal_id"); d["k"] = d["Award ID"].str.extract(r"-(20\d\d-PD)-")[0]
    for y in ("2022", "2023", "2024"):
        p = d[d.k == y + "-PD"]; r["flood_" + y] = dict(grants=len(p), signed=round(p["Award Amount"].sum()), paid=round(p["Total Outlays"].fillna(0).sum()), wrong_name=int((p.listing == "97.042").sum()), wrong_money=round(p[p.listing == "97.042"]["Award Amount"].sum()), ct=[[a, b, c] for a, b, c in p[p["Recipient Name"].str.startswith("EMERGENCY SERVICES AND PUBLIC")][["Award ID", "Award Amount", "Total Outlays"]].values.tolist()])
    print(json.dumps(r, indent=1)); print(n[["fy", "proj", "amt"]].to_string(max_colwidth=110)); json.dump(r, open("research/ctnamed/audit.json", "w"), indent=1)


if __name__ == "__main__" and sys.argv[1] == "count": count()
