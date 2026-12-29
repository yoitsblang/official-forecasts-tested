"""Connecticut Medicaid drug payments against the state's own price rule (F444).  python -m augur.ctdrugs build 2025 | look 2025"""
import sys
from pathlib import Path
import numpy as np, pandas as pd
D = "AUGUR_DATA/ctdrugs/"
FEE = 10.75


def nadac():
    """per product and quarter: highest and lowest price of the weekly files, unit, brand or generic"""
    f = Path(D + "nadac.parquet")
    if f.exists(): return pd.read_parquet(f)
    O = []; w = dict(ndc="NDC", v="NADAC Per Unit", unit="Pricing Unit", cls="Classification for Rate Setting", asof="As of Date", name="NDC Description", otc="OTC"); low = lambda c: c.replace("_", " ").lower()
    for p in sorted(Path(D).glob("nadac-*.csv")):
        for d in pd.read_csv(p, usecols=lambda c: low(c) in map(str.lower, w.values()), dtype=str, chunksize=100000):
            d.columns = [next(k for k, x in w.items() if x.lower() == low(c)) for c in d]; d["v"] = pd.to_numeric(d.v); d["q"] = d.asof.str[6:] + "Q" + ((d.asof.str[:2].astype(int) + 2) // 3).astype(str); d["ndc"] = d.ndc.str.zfill(11)
            O.append(d.groupby(["ndc", "q"]).agg(hi=("v", "max"), lo=("v", "min"), unit=("unit", "last"), cls=("cls", "last"), otc=("otc", "last"), name=("name", "last")).reset_index())
    o = pd.concat(O).groupby(["ndc", "q"]).agg(hi=("hi", "max"), lo=("lo", "min"), unit=("unit", "last"), cls=("cls", "last"), otc=("otc", "last"), name=("name", "last")).reset_index(); o.to_parquet(f); return o


def sdud(y):
    f = Path(D + f"sdud{y}.parquet")
    if f.exists(): return pd.read_parquet(f)
    O = []
    for d in pd.read_csv(next(Path(D).glob(f"sdud{y}_*.csv")), dtype=str, chunksize=100000):
        d = d[(d["Utilization Type"] == "FFSU") & (d["Suppression Used"].str.lower() == "false") & (d.State != "XX")]
        O.append(pd.DataFrame(dict(st=d.State, ndc=d.NDC.str.zfill(11), q=d.Year + "Q" + d.Quarter, prod=d["Product Name"], units=pd.to_numeric(d["Units Reimbursed"]), rx=pd.to_numeric(d["Number of Prescriptions"]), paid=pd.to_numeric(d["Total Amount Reimbursed"]), med=pd.to_numeric(d["Medicaid Amount Reimbursed"]), non=pd.to_numeric(d["Non Medicaid Amount Reimbursed"]))))
    o = pd.concat(O, ignore_index=True); o.to_parquet(f); return o


def joined(y):
    s = sdud(y); n = nadac(); s["qp"] = (pd.PeriodIndex(s.q, freq="Q") - 1).astype(str)
    a = s.merge(n, on=["ndc", "q"], how="left").merge(n[["ndc", "q", "hi", "lo", "unit", "cls", "otc", "name"]].rename(columns=dict(q="qp", hi="hi0", lo="lo0", unit="u0", cls="c0", otc="o0", name="n0")), on=["ndc", "qp"], how="left")
    a["top"] = a[["hi", "hi0"]].max(axis=1); a["low"] = a[["lo", "lo0"]].min(axis=1)
    for x, z in (("unit", "u0"), ("cls", "c0"), ("otc", "o0"), ("name", "n0")): a[x] = a[x].fillna(a[z])
    a["ceil"] = a.units * a.top + FEE * a.rx; a["ratio"] = a.paid / a.ceil; a["exc"] = (a.paid - a.ceil).clip(lower=0); a["upr"] = a.units / a.rx; a["net"] = (a.paid - FEE * a.rx) / a.units
    o = a[a.st != "CT"].groupby(["ndc", "q"]).agg(n=("ratio", "size"), mratio=("ratio", "median"), mupr=("upr", "median"), mnet=("net", "median")).reset_index()
    return a.drop(columns=["u0", "c0", "o0", "n0", "hi0", "lo0", "qp"]).merge(o, on=["ndc", "q"], how="left")


def look(y):
    a = joined(y); pd.set_option("display.width", 230, "display.max_columns", 30, "display.max_colwidth", 34)
    print(a.groupby("st").agg(rows=("rx", "size"), rx=("rx", "sum"), paid=("paid", "sum")).sort_values("paid", ascending=False).round(0).head(20).to_string())
    c = a[a.st == "CT"]; print("CT quarters", c.groupby("q").agg(rows=("rx", "size"), rx=("rx", "sum"), paid=("paid", "sum"), priced=("paid", lambda v: v[c.loc[v.index, "top"].notna()].sum())).round(0).to_string())
    k = c[c.top.notna()]; print("paid / ceiling, weighted", k.paid.sum() / k.ceil.sum(), "excess all", k.exc.sum(), "share of dollars in rows at or under", k[k.ratio <= 1.0001].paid.sum() / k.paid.sum(), "under 1.1", k[k.ratio <= 1.1].paid.sum() / k.paid.sum())
    over = k[(k.ratio > 1.1) & (k.exc > 5000)]; odd = over[(over.mratio > 1.1) & (over.n >= 3)]; real = over.drop(odd.index); print("over the rule", len(over), over.exc.sum(), "| odd unit elsewhere too", len(odd), "| left", len(real), real.exc.sum()); return a, k, real


def count():
    """Connecticut 2022 to June 2026: the rule, the over-the-counter goods over three times the ceiling, the pain gel here and in other states"""
    import gc, json
    R, G = [], []
    for y in range(2022, 2027):
        a = joined(y); a = a[a.top.notna()]; g = a.groupby(["name", "q"]).top.max().rename("nmax"); R.append(a[a.st == "CT"].join(g, on=["name", "q"])); G.append(a[a.name.str.contains("DICLOFENAC SODIUM 1% GEL")][["st", "q", "ndc", "units", "rx", "paid"]]); del a; gc.collect()
    c, G = pd.concat(R), pd.concat(G); c["y"] = c.q.str[:4]; c["extra"] = c.paid - (c.units * c.nmax + FEE * c.rx)
    o = c[(c.otc == "Y") & (c.ratio > 3) & ~c.name.str.contains("NARCAN|NALOXONE")]; gel = c[c.name.str.contains("DICLOFENAC SODIUM 1% GEL")].assign(dear=lambda d: d.paid / d.units > 1); dear = set(gel[gel.dear].ndc)
    J = dict(years={y: dict(paid=round(g.paid.sum(), 2), ceiling=round(g.ceil.sum(), 2), share_under_110=round(g[g.ratio <= 1.1].paid.sum() / g.paid.sum(), 4)) for y, g in c.groupby("y")},
             otc={y: dict(rows=len(g), rx=int(g.rx.sum()), paid=round(g.paid.sum(), 2), extra=round(g.extra.sum(), 2)) for y, g in o.groupby("y")}, otc_total=dict(paid=round(o.paid.sum(), 2), extra=round(o.extra.sum(), 2), rx=int(o.rx.sum())),
             otc_by_product={k: dict(rx=int(g.rx.sum()), paid=round(g.paid.sum(), 2), extra=round(g.extra.sum(), 2)) for k, g in o.groupby("name")},
             gel_dear={q: dict(rx=int(g.rx.sum()), grams=float(g.units.sum()), paid=round(g.paid.sum(), 2), per_gram=round(g.paid.sum() / g.units.sum(), 3)) for q, g in gel[gel.dear].groupby("q")}, gel_other={q: dict(rx=int(g.rx.sum()), grams=float(g.units.sum()), paid=round(g.paid.sum(), 2), per_gram=round(g.paid.sum() / g.units.sum(), 3)) for q, g in gel[~gel.dear].groupby("q")},
             gel_dear_total=dict(rx=int(gel[gel.dear].rx.sum()), grams=float(gel[gel.dear].units.sum()), paid=round(gel[gel.dear].paid.sum(), 2), extra=round(gel[gel.dear].extra.sum(), 2)), gel_same_product_elsewhere={s: dict(rx=int(g.rx.sum()), grams=float(g.units.sum()), paid=round(g.paid.sum(), 2), per_gram=round(g.paid.sum() / g.units.sum(), 3)) for s, g in G[G.ndc.isin(dear) & (G.st != "CT")].groupby("st")})
    Path("research/ctdrugs/summary.json").write_text(json.dumps(J, indent=1)); print(json.dumps(J, indent=0)); c[["q", "ndc", "name", "otc", "units", "rx", "paid", "ceil", "ratio", "extra"]].to_parquet(D + "ct_all.parquet")


def picture():
    import json, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    J = json.loads(Path("research/ctdrugs/summary.json").read_text()); Q = sorted(J["gel_other"]); d = [J["gel_dear"].get(q, dict(paid=0))["paid"] / 1e3 for q in Q]; o = [J["gel_other"][q]["paid"] / 1e3 for q in Q]; E = J["gel_same_product_elsewhere"]; big = sorted((s for s in E if E[s]["rx"] >= 400), key=lambda s: E[s]["per_gram"]); T = J["gel_dear_total"]
    fig, (a, b) = plt.subplots(1, 2, figsize=(12, 5.4), dpi=160, gridspec_kw=dict(width_ratios=[2.1, 1])); x = range(len(Q)); a.bar(x, o, color="#94a3b8", label="Gel from all other sellers"); a.bar(x, d, bottom=o, color="#c2410c", label="The dear gel"); a.set_xticks(list(x)[::2], [q[:4] + " Q" + q[-1] for q in Q][::2], fontsize=8.5); a.yaxis.set_major_formatter(lambda v, _: f"\\${v:,.0f}k"); a.legend(frameon=False, loc="upper left"); a.spines[["top", "right"]].set_visible(False); a.set_title("What Connecticut's Medicaid paid for this pain gel, by quarter", loc="left", fontsize=12, weight="bold")
    N = dict(CA="California", NY="New York", NV="Nevada", WI="Wisconsin", MA="Massachusetts", MO="Missouri"); n = [N[s] for s in big] + ["Connecticut"]; v = [E[s]["per_gram"] * 100 for s in big] + [T["paid"] / T["grams"] * 100]; b.barh(n, v, color=["#64748b"] * len(big) + ["#c2410c"])
    for i, z in enumerate(v): b.text(z + 4, i, f"\\${z:,.0f}", va="center", fontsize=10)
    b.set_xlim(0, 300); b.set_xticks([]); b.spines[["top", "right", "bottom"]].set_visible(False); b.set_title("Same product, a 100 gram tube", loc="left", fontsize=12, weight="bold")
    fig.text(.01, .01, "Medicaid.gov State Drug Utilization Data 2022 to June 2026, prescriptions paid directly by the state. States with at least 400 prescriptions.", fontsize=8, color="#475569"); fig.tight_layout(rect=(0, .03, 1, 1)); fig.savefig("public_repo/findings/img/pain-gel.png"); print("ok")


if __name__ == "__main__":
    if sys.argv[1] == "count": count(); sys.exit()
    if sys.argv[1] == "picture": picture(); sys.exit()
    a, k, r = look(int(sys.argv[2]))
    print(r.sort_values("exc", ascending=False)[["q", "ndc", "prod", "name", "cls", "unit", "units", "rx", "paid", "non", "ceil", "exc", "ratio", "n", "mratio", "upr", "mupr"]].head(70).round(2).to_string())
