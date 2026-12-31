"""F624: do Connecticut towns that budget a higher tax collection than their best year of five come up short?
python -m augur.townbudgets   (data.ct.gov pcg4-s5rc adopted budgets, ej6f-y2wf what was collected)"""
import json
import numpy as np, pandas as pd
D = "AUGUR_DATA/townbudgets/"


def load():
    s = lambda c: pd.to_numeric(c.astype(str).str.replace("%", ""), errors="coerce"); f = pd.read_csv(D + "ej6f-y2wf.csv", dtype=str); f["y"] = f.fiscal_year_end.str[:4].astype(int); f["n"] = f.town.str.upper().str.strip(); f["a"] = s(f.current_year_tax_collection); f["levy"] = s(f.current_year_adjusted_tax)
    b = pd.read_csv(D + "pcg4-s5rc.csv", dtype=str); b["y"] = b.fiscal_period_of_budget.astype(int); b["n"] = b.entity_name.str.upper().str.strip(); b["t"] = s(b.budgeted_tax_collection); b["tax"] = s(b.property_tax_revenue)
    for x, c in ((f, "a"), (b, "t")): x[c] = np.where(x[c] > 1.5, x[c] / 100, x[c])
    return b, f.pivot_table(index="n", columns="y", values="a"), f.pivot_table(index="n", columns="y", values="levy")


def main():
    b, A, L = load(); o = {}; Z = []
    for Y in (2022, 2023):
        q = b[b.y == Y].set_index("n"); best = A[list(range(Y - 6, Y - 1))].max(axis=1); z = pd.DataFrame(dict(t=q.t, r=A[Y], best=best, levy=L[Y])).dropna(); z = z[z.t > .5]; z["high"] = z.t > z.best + .0005; z["short"] = z.t > z.r + .0005; z["short5"] = z.t > z.r + .005; z["miss"] = (z.t - z.r).clip(lower=0) * z.levy; z["y"] = Y; Z.append(z)
    z = pd.concat(Z); g = z.groupby(["y", "high"]).agg(towns=("short", "size"), short=("short", "sum"), short5=("short5", "sum"), miss=("miss", "sum")); print(g); print(z.groupby("high")[["short", "short5"]].mean().round(3), "all", z.short.mean().round(3))
    m = z[z.short]; print("short by, percent of the levy: median", round(float(((m.t - m.r) * 100).median()), 2), "money total", round(z[z.y == 2023].miss.sum() / 1e6, 1)); top = z[(z.y == 2023)].miss.sort_values(ascending=False); print("top 5 share", round(top.head(5).sum() / top.sum(), 2))
    rng = np.random.default_rng(3); d = z.short[z.high].mean() - z.short[~z.high].mean(); sh = []
    for _ in range(4000): k = z.groupby("y").high.transform(lambda s: rng.permutation(s.values)).astype(bool); sh.append(z.short[k].mean() - z.short[~k].mean())
    print("difference", round(d, 3), "as large by chance", np.mean(np.array(sh) >= d))
    n = b[b.y == 2026].set_index("n"); best = A[[2019, 2020, 2021, 2022, 2023]].max(axis=1).reindex(n.index); h = n.t > best + .0005; print("2026 above best", int(h.sum()), "tax involved", round(n.tax[h].sum() / 1e6), "all", round(n.tax.sum() / 1e6), "extra if best year repeats, $m", round(((n.t - best) * n.tax)[h].sum() / 1e6, 1)); n.assign(high=h, best=best)[["t", "best", "high"]].to_csv("research/townbudgets/list_2026.csv")


if __name__ == "__main__": main()
