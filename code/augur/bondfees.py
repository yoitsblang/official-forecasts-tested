"""F703: what California school districts pay in fees to borrow, by size. Plan: research/bondfees/PLAN.md   python -m augur.bondfees look|practice|exam"""
import sys
import numpy as np, pandas as pd
RANK = "AAA AA+ AA AA- A+ A A- BBB+ BBB BBB-".split(); MOODY = dict(zip("Aaa Aa1 Aa2 Aa3 A1 A2 A3 Baa1 Baa2 Baa3".split(), range(10)))
FEES = ["Credit Enhancement Fee", "Rating Agency Fee", "Underwriter Takedown", "Underwriter Mgmt. Fee", "Underwriter Expenses", "Financial/Municipal Advisor Fee", "Bond Counsel Fee", "Co-Bond Counsel Fee", "Disclosure Counsel Fee", "Borrower's Counsel Fee", "Trustee/Paying Agent Fee", "Placement Agent Fee", "Other Issuance Expenses"]


def load():
    d = pd.read_csv("AUGUR_DATA/caaudit/cdiac_issues.csv", low_memory=False); d = d[(d["Issuer Group"] == "K-12 School Districts") & (d["Debt Type"] == "General Obligation Bond") & d["Sold Status"].fillna("").str.contains("old", case=False)].copy()
    for c in FEES + ["Total Issuance Costs", "Principal Amount", "Refunding Amount", "TIC Interest Rate", "Taxable Amount"]: d[c] = pd.to_numeric(d[c].astype(str).str.replace(r"[$,]", "", regex=True), errors="coerce").fillna(0)
    d["sum"] = d[FEES].sum(axis=1); d["sale"] = pd.to_datetime(d["Sale Date"], errors="coerce"); d["close"] = pd.to_datetime(d["Closing/Settlement Date"], errors="coerce"); d["end"] = pd.to_datetime(d["Final Maturity Date"], errors="coerce"); return d


def sales(a, b):
    """one line per district and sale day"""
    d = load(); d = d[(d.sale >= a) & (d.sale < b) & d["Private Placement"].fillna("No").ne("Yes")]; d["cost"] = np.where(d["Total Issuance Costs"] > 0, d["Total Issuance Costs"], d["sum"]); d["ins"] = d["Enhancement Type"].eq("Insurance"); d["comp"] = d["Sale Type (Comp/Neg)"].eq("Competitive"); d["w"] = d["TIC Interest Rate"] * d["Principal Amount"]; d["years"] = (d.end - d.sale).dt.days / 365.25
    def rk(r):
        m, t = (str(r[c]).split(" ")[0].strip("()") for c in ("Moody's Rating", "S&P Rating")); v = [x for x in (MOODY.get(m), RANK.index(t) if t in RANK else None) if x is not None]; return max(v) if v else np.nan
    d["rank"] = d.apply(rk, axis=1); d["cab"] = d["Contains Capital Appreciation"].astype(str).str.lower().str.startswith("y")
    g = d.groupby(["Issuer", "sale"]).agg(p=("Principal Amount", "sum"), c=("cost", "sum"), ref=("Refunding Amount", "sum"), ins=("ins", "max"), comp=("comp", "max"), w=("w", "sum"), years=("years", "max"), n=("cost", "size"), county=("Issuer County", "first"), adv=("Financial/Municipal Advisor", "first"), und=("Lead Underwriter", "first"), law=("Bond Counsel", "first"), rank=("rank", "max"), cab=("cab", "max"), tax=("Taxable Amount", "sum")).reset_index()
    g = g[g.p >= 1e6]; none = (g.c <= 0).sum(); g = g[g.c > 0].copy(); g["ref"] = g.ref > g.p / 2; g["tic"] = g.w / g.p; g["tax"] = (g.tax / g.p).clip(0, 1); g["pct"] = 100 * g.c / g.p; g["y"] = g.sale.dt.year; return g, none


def X(g, years):
    l = np.log(g.p / 1e7); return np.column_stack([np.ones(len(g)), l, l ** 2, g.ref, g.ins] + [g.y == y for y in years[1:]]).astype(float)


def main(a, b, label):
    g, none = sales(a, b); print(f"## {label}: {len(g)} sales of {g['Issuer'].nunique()} districts, ${g.p.sum()/1e9:.1f} billion, fees ${g.c.sum()/1e6:.0f} million ({100*g.c.sum()/g.p.sum():.2f}%), {none} without fees left out\n\n| Size, $ million | Sales | Cheapest quarter | Middle | Dearest quarter | Ratio |\n|---|---|---|---|---|---|")
    for lo, hi in ((1, 5), (5, 10), (10, 25), (25, 50), (50, 100), (100, 1e4)):
        k = g[(g.p >= lo * 1e6) & (g.p < hi * 1e6)].pct; q = k.quantile([.25, .5, .75]).values; print(f"| {lo} to {hi if hi < 1e4 else 'more'} | {len(k)} | {q[0]:.2f}% | {q[1]:.2f}% | {q[2]:.2f}% | {q[2]/q[0]:.2f} |")
    ys = sorted(g.y.unique()); x = X(g, ys); beta = np.linalg.lstsq(x, np.log(g.c), rcond=None)[0]; g["r"] = np.log(g.c) - x @ beta; print(f"\nspread of the difference {g.r.std():.3f}; refunding {np.exp(beta[3])-1:+.0%}, insured {np.exp(beta[4])-1:+.0%}")
    xc = np.column_stack([x, g.comp.astype(float)]); bc = np.linalg.lstsq(xc, np.log(g.c), rcond=None)[0]; rng = np.random.default_rng(7); names = g["Issuer"].unique(); ix = {n: np.flatnonzero(g["Issuer"].values == n) for n in names}; bs = []
    for _ in range(400): i = np.concatenate([ix[n] for n in rng.choice(names, len(names))]); bs.append(np.linalg.lstsq(xc[i], np.log(g.c.values[i]), rcond=None)[0][-1])
    print(f"auction against negotiated, same size: {np.exp(bc[-1])-1:+.1%} (95%: {np.exp(np.quantile(bs,.025))-1:+.1%} to {np.exp(np.quantile(bs,.975))-1:+.1%}), {int(g.comp.sum())} auctions")
    over = np.maximum(g.c - 1.25 * np.exp(x @ beta), 0); print(f"above 1.25 times the normal price: {(over>0).sum()} sales, ${over.sum()/1e6:.1f} million, ${over.sum()/1e6/len(ys):.1f} million a year")
    m = g.sale.dt.to_period("M").astype(str); k = (g.tic > .3) & (g.tic < 12) & g.years.notna(); z = g[k].copy(); z["m"] = m[k]; cnt = z.m.map(z.m.value_counts()); z = z[cnt >= 5]; z["yr2"] = z.years ** 2; z["lp"] = np.log(z.p)
    z["comp"] = z.comp.astype(float)
    for c in ("tic", "r", "years", "yr2", "lp", "ref", "ins", "comp"): z[c] = z[c].astype(float) - z.groupby("m")[c].transform("mean")
    bb = np.linalg.lstsq(z[["r", "years", "yr2", "lp", "ref", "ins", "comp"]].values.astype(float), z.tic.values.astype(float), rcond=None)[0]; print(f"interest rate beside it ({len(z)} sales, same month, length, size): twice the normal fee goes with {bb[0]*np.log(2):+.3f} points of interest; an auction with {bb[-1]:+.3f} points"); like(g); return g


def like(g):
    """harder look: same month, size, length, rating (insured ones apart), series, compound-interest bonds"""
    z = g[(g.tic > .3) & (g.tic < 12) & g.years.notna()].copy(); z["m"] = z.sale.dt.to_period("M").astype(str); z["rank"] = z["rank"].fillna(20).astype(int); z = z[z.m.map(z.m.value_counts()) >= 5]
    x = pd.concat([pd.get_dummies(z.m), pd.get_dummies(z["rank"]).add_prefix("r")], axis=1).astype(float); x = x.assign(l=np.log(z.p), l2=np.log(z.p) ** 2, y=z.years, y2=z.years ** 2, ref=z.ref.astype(float), ins=z.ins.astype(float), n=z.n.astype(float), cab=z.cab.astype(float), tax=z.tax, taxy=z.tax * z.years, comp=z.comp.astype(float)).values
    rng = np.random.default_rng(7)
    for nm, t in (("fees", np.log(z.c.values)), ("interest", z.tic.values.astype(float))):
        b = np.linalg.lstsq(x, t, rcond=None)[0][-1]; bs = [np.linalg.lstsq(x[i], t[i], rcond=None)[0][-1] for i in (rng.integers(0, len(z), len(z)) for _ in range(300))]; lo, hi = np.quantile(bs, [.025, .975]); print(f"like for like ({len(z)} sales, {int(z.comp.sum())} auctions), auction, {nm}: {b:+.3f} ({lo:+.3f} to {hi:+.3f})")


def both(g):
    """the same district once by auction, once negotiated: difference after month, rating, length, size, taxable share, bootstrapped by district"""
    z = g[(g.tic > .3) & (g.tic < 12) & g.years.notna()].copy(); z["m"] = z.sale.dt.to_period("Q").astype(str); k = z.groupby("Issuer").comp.transform("nunique") == 2
    x = pd.concat([pd.get_dummies(z.m), pd.get_dummies(z["rank"].fillna(20).astype(int)).add_prefix("r")], axis=1).astype(float).assign(l=np.log(z.p), y=z.years, y2=z.years ** 2, ref=z.ref.astype(float), ins=z.ins.astype(float), cab=z.cab.astype(float), tax=z.tax, comp=z.comp.astype(float))
    for nm, t in (("fees", np.log(z.c)), ("interest", z.tic.astype(float))):
        b = np.linalg.lstsq(x.values, t.values, rcond=None)[0]; e = t - x.values @ b + b[-1] * z.comp; h = pd.DataFrame({"n": z.Issuer, "c": z.comp, "e": e})[k]; q = h.groupby(["n", "c"]).e.mean().unstack(); f = (q[True] - q[False]).values; r = np.random.default_rng(7); bs = [r.choice(f, len(f)).mean() for _ in range(2000)]; print(f"same district both ways ({len(f)} districts), auction, {nm}: {f.mean():+.3f} ({np.quantile(bs,.025):+.3f} to {np.quantile(bs,.975):+.3f}), lower in {np.mean(f<0):.0%}")


def again(g0, g1):
    """claim C: first difference of a district against a later one at least a year after"""
    a = pd.concat([g0, g1]).sort_values("sale"); out = []; both(a)
    for n, h in a.groupby("Issuer"):
        h = h.reset_index(drop=True)
        for j in range(len(h) - 1, 0, -1):
            if h.sale[j] < g1.sale.min(): break
            e = h[h.sale <= h.sale[j] - pd.Timedelta(days=365)]
            if len(e): q = e.iloc[-1]; out.append((q.r, h.r[j], *[float(str(q[k]).strip().lower() == str(h[k][j]).strip().lower()) for k in ("adv", "und", "law")])); break
    o = np.array(out); print(f"\nsame district again: {len(o)} districts, correlation {np.corrcoef(o.T)[0,1]:.2f}; of the dearest quarter before, {np.mean(o[o[:,0]>=np.quantile(o[:,0],.75),1]>0):.0%} were above normal again")

    for i, k in ((2, "adviser"), (3, "underwriter"), (4, "bond counsel")):
        for v, w in ((1, "same"), (0, "changed")): q = o[o[:, i] == v]; print(f"  {w} {k}: {len(q)} districts, correlation {np.corrcoef(q[:,:2].T)[0,1]:.2f}")


if __name__ == "__main__":
    if sys.argv[1] == "practice": a = main("2018-01-01", "2020-01-01", "2018-2019"); b = main("2020-01-01", "2022-01-01", "2020-2021"); again(a, b)
    else: again(main("2018-01-01", "2022-01-01", "Practice 2018-2021"), main("2022-01-01", "2026-01-01", "Exam 2022-2025"))
