"""F401 part E: the UConn hospital's posted Aetna prices for scans, against Aetna's own file.
python -m augur.uconnaetna      (after ctprice has read the hospital's file and aetnafile has read Aetna's)"""
import json
import pandas as pd
from .ctpaid import O
from pathlib import Path

H = O.parent; OUT = Path(__file__).resolve().parent.parent / "research/ctprice"
G, C, N, M = "standard_charge|gross", "standard_charge|discounted_cash", "standard_charge|negotiated_dollar", "standard_charge|methodology"


def main():
    d = json.loads((H / "aetna/pl-4s_all.json").read_text()); r = pd.DataFrame(d["rows"]); g = {int(k) for k, v in d["gid"].items() if "uconn" in v["h"]}
    u = r[r.g.apply(lambda x: bool(g & set(x))) & r.billing_class.eq("institutional")]
    A = {c: (sorted(set(x[x.negotiated_type != "percentage"].negotiated_rate)), sorted(set(x[x.negotiated_type == "percentage"].negotiated_rate))) for c, x in u.groupby("code")}
    p = pd.read_pickle(H / "x/uconn.pkl")
    for k in (G, C, N): p[k] = pd.to_numeric(p[k], errors="coerce")
    a = p[(p.payer_name == "AETNA") & (p.plan_name == "All Products") & (p[M] == "Case Rate") & (p.setting == "Outpatient") & (p[G] > 0)].copy(); a["code"] = a["code|3"]
    a["aetna_dollar"] = a.code.map(lambda c: max(A[c][0]) if c in A and A[c][0] else None); a["aetna_percent"] = a.code.map(lambda c: A[c][1][0] if c in A and A[c][1] and not A[c][0] else None)
    a["aetna_price"] = a.aetna_dollar.fillna(a.aetna_percent * a[G] / 100).round(2); img = a.code.str[0] == "7"; near = lambda q: (q.aetna_price - q[N]).abs() <= .01 * q[N]
    f = a[img & (a[N] == 3519)]; w = f.dropna(subset=["aetna_price"]); o = a[~img]; ow = o.dropna(subset=["aetna_price"]); same = ow.apply(lambda q: any(abs(v - q[N]) <= .01 * q[N] for v in A[q.code][0]), axis=1); ratio = w[N] / w.aetna_price
    z = dict(rows=len(f), codes=int(f.code.nunique()), above_list=int((f[N] > f[G]).sum()), over_5x_list=int((f[N] > 5 * f[G]).sum()), cash_lower=int((f[C] < f[N]).sum()), in_aetna_file=len(w), same=int((near(w) & w.aetna_dollar.notna()).sum()), aetna_share=int(w.aetna_percent.notna().sum()),
             aetna_other_dollar=int((w.aetna_dollar.notna() & ~near(w)).sum()), middle_ratio=round(float(ratio.median()), 2), over_5x_aetna=int((ratio > 5).sum()), codes_same=int(w[near(w) & w.aetna_dollar.notna()].code.nunique()), codes_contradicted=int(w[~(near(w) & w.aetna_dollar.notna())].code.nunique()), codes_not_in_aetna=int(f[f.aetna_price.isna()].code.nunique()), of_ours_with_3519_in_aetna=sorted(set(u[u.negotiated_rate.round(0) == 3519].code)), other_rows_in_both=len(ow), other_rows_same=int(same.sum()))
    (OUT / "uconn_audit.json").write_text(json.dumps(z, indent=1), encoding="utf-8", newline="\n"); print(json.dumps(z))
    t = f[["code", "description", G, C, N, "aetna_dollar", "aetna_percent", "aetna_price"]].rename(columns={G: "hospital_list_price", C: "hospital_cash_price", N: "hospital_posts_for_aetna", "aetna_dollar": "aetna_file_dollar", "aetna_percent": "aetna_file_percent", "aetna_price": "aetna_file_price"}).sort_values(["code", "hospital_list_price"])
    t.to_csv(OUT / "uconn_list.csv", index=False, lineterminator="\n")
    s = p[p[N].isin([3519, 3167, 3255, 3273]) & p["code|3"].astype(str).str[0].eq("7")].groupby(["payer_name", "plan_name", N]).size(); print(s.to_string()); print(t[t.code.isin(["71046", "73100", "77067", "76700", "70450", "70551", "73721", "78815"])].to_string())


if __name__ == "__main__": main()
