"""Impossible payments in the federal Medicaid drug file, by state (F445, part C: Virginia).  python -m augur.vadrugs years 2018 2019 ... | count | picture"""
import gc, json, sys
from pathlib import Path
import numpy as np, pandas as pd
from augur.ctdrugs import D
TIMES, OTHERS = 5, 5


def lean(y):
    """state, kind, product code, quarter, prescriptions, dollars of every row that isn't hidden"""
    f = Path(D + f"lean{y}.parquet")
    if f.exists(): return pd.read_parquet(f)
    O = []
    for d in pd.read_csv(next(Path(D).glob(f"sdud{y}_*.csv")), dtype=str, chunksize=100000, usecols=lambda c: c in ("Utilization Type", "State", "NDC", "Quarter", "Suppression Used", "Units Reimbursed", "Number of Prescriptions", "Total Amount Reimbursed")):
        d = d[(d["Suppression Used"].str.lower() == "false") & (d.State != "XX")]
        O.append(pd.DataFrame(dict(st=d.State.values, mc=(d["Utilization Type"] == "MCOU").values, ndc=pd.to_numeric(d.NDC).values.astype("int64"), q=pd.to_numeric(d.Quarter).values.astype("int8"), units=pd.to_numeric(d["Units Reimbursed"]).values, rx=pd.to_numeric(d["Number of Prescriptions"]).values.astype("float32"), paid=pd.to_numeric(d["Total Amount Reimbursed"]).values)))
    o = pd.concat(O, ignore_index=True); o["st"] = o.st.astype("category"); o = o[o.rx > 0].reset_index(drop=True); o.to_parquet(f); return o


def marked(y):
    """every row with the normal payment (median payment per prescription of the same product and quarter in all rows, 5 rows at least)"""
    a = lean(y); b = a[a.paid > 0].copy(); b["ppr"] = b.paid / b.rx; g = b.groupby(["ndc", "q"]).ppr; b["m"] = g.transform("size").astype("int16"); b["norm"] = g.transform("median") * b.rx; b["over"] = (b.m >= OTHERS) & (b.paid >= TIMES * b.norm); return a, b


def years(ys):
    for y in ys:
        a, b = marked(int(y)); k = ["st", "mc", "q"]; t = a.groupby(k, observed=True).agg(paid=("paid", "sum"), rx=("rx", "sum"), rows=("rx", "size")); o = b[b.over]; g = o.groupby(k, observed=True)
        t["over"] = g.paid.sum(); t["normal"] = g.norm.sum(); t["nover"] = g.size(); t["compared"] = b[b.m >= OTHERS].groupby(k, observed=True).paid.sum(); t = t.fillna(0).reset_index().assign(y=int(y)); t["st"] = t.st.astype(str); t["excess"] = t.over - t.normal; t.to_parquet(D + f"over{y}.parquet")
        v = o[(o.st == "VA") & o.mc].copy(); v["st"] = "VA"; v.assign(y=int(y)).to_parquet(D + f"vaover{y}.parquet"); x = t[(t.st == "VA") & t.mc]; print(y, len(a), "Virginia insurers", x[["q", "paid", "rx", "excess"]].round(0).to_dict("list"), flush=True); del a, b, o, v; gc.collect()


def count():
    """Virginia's insurer rows and all other states, by year and quarter"""
    t = pd.concat([pd.read_parquet(D + f"over{y}.parquet") for y in range(2018, 2027)]); v = t[(t.st == "VA") & t.mc]; o = t[t.st != "VA"]; R = lambda x: {k: (round(float(z), 2)) for k, z in x.items()}
    def year(x): g = x[["paid", "rx", "nover", "excess"]].sum(); return R(dict(paid=g.paid, prescriptions=g.rx, rows_over=g.nover, excess=g.excess, per_prescription=g.paid / g.rx, per_prescription_without_excess=(g.paid - g.excess) / g.rx))
    p = t.groupby(["y", "st"]).paid.sum().unstack(0); J = dict(virginia_insurers={str(y): year(g) for y, g in v.groupby("y")}, other_states={str(y): year(g) for y, g in o.groupby("y")}, virginia_quarters={f"{r.y}Q{r.q}": R(dict(paid=r.paid, excess=r.excess)) for r in v.sort_values(["y", "q"]).itertuples()}, excess_2019_2024=round(float(v[v.y.between(2019, 2024)].excess.sum()), 2), rank_of_virginia={str(y): int(p[y].rank(ascending=False)["VA"]) for y in range(2018, 2026)}, texas={str(y): round(float(p[y]["TX"]), 2) for y in range(2018, 2026)}, others_2025={f"{s} {'insurers' if m else 'state'}": R(dict(paid=g.paid.sum(), excess=g.excess.sum())) for (s, m), g in t[t.y == 2025].groupby(["st", "mc"]) if g.excess.sum() > 2e7})
    Path("research/stickerprice/virginia.json").write_text(json.dumps(J, indent=1)); print(json.dumps(J, indent=0)[:6000])


def picture():
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    J = json.loads(Path("research/stickerprice/virginia.json").read_text()); Q = J["virginia_quarters"]; q = list(Q); n = [(Q[k]["paid"] - Q[k]["excess"]) / 1e6 for k in q]; e = [Q[k]["excess"] / 1e6 for k in q]; x = range(len(q))
    fig, (a, b) = plt.subplots(1, 2, figsize=(12, 5.4), dpi=160, gridspec_kw=dict(width_ratios=[2.3, 1])); a.bar(x, n, color="#94a3b8", label="Everything else"); a.bar(x, e, bottom=n, color="#b91c1c", label="Payments at least five times normal, the part above normal"); a.set_xticks(list(x)[::4], [k[:4] for k in q][::4]); a.yaxis.set_major_formatter(lambda v, _: f"\\${v:,.0f}m"); a.legend(frameon=False, loc="upper left", fontsize=9); a.set_ylim(0, 2250); a.set_title("Drug payments Virginia's insurers show in the federal file, by quarter", loc="left", fontsize=11.5, weight="bold")
    V, O = J["virginia_insurers"]["2023"], J["other_states"]["2023"]; w = [V["per_prescription"], V["per_prescription_without_excess"], O["per_prescription_without_excess"]]; b.barh([2, 1, 0], w, color=["#b91c1c", "#94a3b8", "#475569"], height=.6); b.set_yticks([2, 1, 0], ["Virginia,\nas filed", "Virginia,\nrepaired", "Other states,\nrepaired"])
    for y, v in zip([2, 1, 0], w): b.text(v + 5, y, f"\\${v:.0f}", va="center", fontsize=11)
    b.set_xlim(0, 310); b.set_xticks([]); b.set_title("Per prescription, 2023", loc="left", fontsize=11.5, weight="bold")
    for c in (a, b): c.spines[["top", "right"]].set_visible(False)
    b.spines["bottom"].set_visible(False); fig.text(.01, .01, "Medicaid.gov State Drug Utilization Data, versions of April to November 2026. Normal = median payment per prescription for the same product and quarter in all states. 2026 has two quarters.", fontsize=8, color="#475569"); fig.tight_layout(rect=(0, .03, 1, 1)); fig.savefig("public_repo/findings/img/virginia-drug-file.png"); print("ok")


if __name__ == "__main__":
    dict(years=lambda: years(sys.argv[2:]), count=lambda: count(), picture=lambda: picture())[sys.argv[1]]()
