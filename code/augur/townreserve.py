"""F540: how far the reserves of Connecticut's towns fell. python -m augur.townreserve get | look | practice | exam      Rules: research/townreserve/PLAN.md"""
import sys
from pathlib import Path
from .paths import DATA
import numpy as np, pandas as pd
D = DATA / "townreserve"; D.mkdir(exist_ok=True)


def get():
    d = pd.read_csv("https://data.ct.gov/resource/ej6f-y2wf.csv?$limit=50000", dtype=str); d.to_csv(D / "t.csv", index=False); print(len(d), d.fiscal_year_end.value_counts().sort_index().to_dict())


def table():
    d = pd.read_csv(D / "t.csv", dtype=str); n = lambda c: pd.to_numeric(d[c].str.replace(r"[$,]", "", regex=True), errors="coerce"); return pd.DataFrame(dict(town=d.town, y=pd.to_numeric(d.fiscal_year_end.str[:4]), bal=n("total_fund_balance"), un=n("unassigned"), out=n("total_expenditures_and_other"), net=n("net_change_in_fund_balance")))


def look(): t = table(); print(t.describe().to_string()); print("missing", t.isna().sum().to_dict()); t = t.sort_values(["town", "y"]); t["d"] = t.groupby("town").bal.diff(); o = (t.d - t.net).abs() / t.out > .02; print("rows that don't fit", int(o.sum()), "of", int(t.d.notna().sum())); print((t[o].assign(gap=((t.d - t.net) / t.out).round(3))).to_string())


def cases(a, b):
    t = table(); t = t[(t.bal != 0)]; B = t.pivot_table(index="town", columns="y", values="bal"); S = t.pivot_table(index="town", columns="y", values="out"); R = []
    for y in range(a, b + 1):
        k = [z for z in (y + 1, y + 2, y + 3) if z in B]; f = ((B[y].to_numpy()[:, None] - B[k].to_numpy()) / S[y].to_numpy()[:, None]); ok = np.isfinite(f).all(1); was = np.full(len(B), np.nan)
        if y - 3 in B: was = ((B[y - 3] - B[y]) / S[y - 3]).to_numpy()
        R.append(pd.DataFrame(dict(town=B.index, y=y, fall=np.maximum(f.max(1), 0), end=f[:, -1], was=was, held=(B[y] / S[y]).to_numpy()))[ok])
    return pd.concat(R, ignore_index=True)


def practice(): c = cases(2014, 2016); print(len(c), "cases; fall", {q: round(c.fall.quantile(q), 4) for q in (.5, .75, .8, .9, .95, .99)}, "never fell", round((c.fall == 0).mean(), 3), "held", c.held.quantile([.1, .25, .5, .75, .9]).round(3).tolist()); return c.fall.quantile(.9)


def exam():
    n = practice(); c = cases(2019, 2020); print("exam", len(c), {q: round(c.fall.quantile(q), 4) for q in (.5, .75, .8, .9, .95, .99)}, "never fell", round((c.fall == 0).mean(), 3)); print("B protects", round((c.fall <= n).mean(), 3), "at", round(n, 4)); t = table(); h = t[t.y == 2023].set_index("town"); r = (h.bal / h.out).dropna(); u = (h.un / h.out).dropna(); print("C held 2023", len(r), r.quantile([.1, .25, .5, .75, .9]).round(3).tolist(), "over twice", round((r > 2 * n).mean(), 3), "unassigned", u.quantile([.1, .25, .5, .75, .9]).round(3).tolist(), "over twice", round((u > 2 * n).mean(), 3), "below", int((u < n).sum())); w = c.was > 0; print("D fell before", int(w.sum()), "falls again (over 2%)", round((c.fall[w] > .02).mean(), 3), "others", round((c.fall[~w] > .02).mean(), 3)); print("Stamford", c[c.town.str.contains("STAMFORD")].round(4).to_string(), h.loc[[x for x in h.index if "STAMFORD" in x]].to_string()); print(c.sort_values("fall").tail(12).round(3).to_string())


def long():
    """the state's yearbooks (fiscal 2003 to 2013) put before the open table: town, year, balance, spending"""
    a = pd.read_csv(D / "old.csv"); t = table(); miss = sorted(set(t.town) - set(a.town)); assert len(miss) == 1; a["town"] = a.town.replace("?", miss[0]); a = a.drop_duplicates(["town", "y"], keep="last"); return pd.concat([a[["town", "y", "bal", "out"]], t[["town", "y", "bal", "out"]]])


def falls(y, h=3, t=None):
    t = long() if t is None else t; B = t.pivot_table(index="town", columns="y", values="bal"); S = t.pivot_table(index="town", columns="y", values="out"); f = (B[y].to_numpy()[:, None] - B[[y + i for i in range(1, h + 1)]].to_numpy()) / S[y].to_numpy()[:, None]; return pd.DataFrame(dict(town=B.index, y=y, fall=np.maximum(f.max(1), 0), held=(B[y] / S[y]).to_numpy()))


def recession(n=.0272):
    t = long(); c = pd.concat([falls(y, t=t) for y in (2007, 2008, 2009)]); print("cases", len(c), {q: round(c.fall.quantile(q), 4) for q in (.5, .75, .8, .9, .95, .99)}, "never fell", round((c.fall == 0).mean(), 3)); print("F protects", round((c.fall <= n).mean(), 3), "| G 90%", round(c.fall.quantile(.9), 4)); print("by start year, 90%", {y: round(falls(y, t=t).fall.quantile(.9), 4) for y in range(2003, 2021)}); print("longer, five years from 2007", falls(2007, 5, t).fall.quantile([.5, .9, .95, .99]).round(4).tolist())
    r = t.assign(r=t.bal / t.out).pivot_table(index="town", columns="y", values="r"); print("middle town held", r.median().round(3).to_dict()); g = t.groupby("y")[["bal", "out"]].sum(); print("all towns, millions", (g.bal / 1e6).round().to_dict(), "share", (g.bal / g.out).round(3).to_dict()); w = c.sort_values("fall").tail(12); print(w.round(3).to_string()); print("Stamford", r.loc["STAMFORD"].round(3).to_dict())


if __name__ == "__main__": globals()[sys.argv[1]](*sys.argv[2:])
