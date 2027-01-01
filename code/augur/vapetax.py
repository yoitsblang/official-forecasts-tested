"""F724: vape liquid sold over the counter (CDC Foundation state pages) against liquid taxed per milliliter (Connecticut, gn2v-ut6b)."""
import re, json, sys
from pathlib import Path
import pandas as pd
ROOT = Path(__file__).resolve().parent.parent; MG5 = 57.4   # mg per ml at 5% (11.48 per 1%, the source's own factor)

def series(page, key):
    """Daily average of a 4-week chart series; dates are the END of each 4-week period."""
    t = Path(page).read_text(encoding="utf-8"); i = t.index(f"charts['{key}'] = {{ data: ") + len(f"charts['{key}'] = {{ data: ")
    d, _ = json.JSONDecoder().raw_decode(t[i:]); o = {}
    for y in d:
        for w in y["weeks"]: o[pd.Timestamp(f"{w['yearActual']}-{w['start'].replace('/', '-')}")] = w["total"]
    s = pd.Series(o).sort_index(); D = {}
    for e, v in s.items():
        for k in range(28): D[e - pd.Timedelta(days=k)] = v / 28
    return pd.Series(D).sort_index()

def taxed():
    e = pd.read_csv(ROOT / "research/vapetax/tax_20270101.csv"); e.columns = ["p", "m", "y", "fy", "n_liq", "ml", "tax_ml", "n_prod", "sales", "tax_prod", "tot"]
    e.index = pd.to_datetime(e.p).dt.to_period("M"); return e.sort_index()

def table(page):
    mg, pod, dis, usd = (series(page, k) for k in ("mg-sales-by-flavor-bar", "sales-by-product-type-and-flavor-prefilled", "sales-by-product-type-and-flavor-disposable", "dollar-sales-by-flavor-bar"))
    M = lambda s: s.groupby(s.index.to_period("M")).agg(["sum", "size"]); o = pd.DataFrame({n: M(s)["sum"] for n, s in dict(mg=mg, pod=pod, dis=dis, usd=usd).items()}); o["days"] = M(mg)["size"]
    o = o[o.days == o.index.days_in_month].join(taxed()[["ml", "sales", "n_liq", "n_prod"]], how="left"); o["sold"] = o.mg / MG5; o["ratio"] = o.sold / o.ml; return o

if __name__ == "__main__":
    o = table(sys.argv[1]); pd.set_option("display.width", 200)
    o["fy"] = [p.year + (p.month >= 7) for p in o.index]; g = o.dropna(subset=["ml"]).groupby("fy")[["mg", "sold", "ml", "pod", "dis", "usd", "sales"]].sum(); g["n"] = o.dropna(subset=["ml"]).groupby("fy").size()
    g["ratio"] = g.sold / g.ml; g["gap_usd_m"] = (g.sold - g.ml) * .4 / 1e6; g["ml_if_pods"] = g["pod"] * 5 * 1.8; print((g / [1e6, 1e6, 1e6, 1e6, 1e6, 1e6, 1e6, 1, 1, 1, 1e6]).round(2).to_string())
    print((o.tail(15)[["mg", "sold", "ml", "ratio", "pod", "dis"]]).round(2).to_string()); print(o.ratio.iloc[:20].round(2).to_dict())
