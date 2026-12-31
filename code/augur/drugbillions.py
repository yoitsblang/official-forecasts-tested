"""F697. Lines of the federal Medicaid drug file whose columns were cut three characters early: find them, put them back together.
python -m augur.drugbillions <folder with 1991.parquet ... (kind, st, ndc, q, units, rx, usd, y)> <out>
A cut line: the prescriptions field holds two stray digits (origin unknown, evenly spread over 00 to 99) and then the prescriptions without their last three digits; the dollar field starts with those three digits and ends with the thousands of dollars.
Large ordinary lines can fit this by chance, so only state quarters with 20 or more such lines are restored (about one a quarter fits by chance elsewhere).
So prescriptions = (rx mod 10,000) x 1,000 + first digits of the dollar field; dollars = its last digits in thousands (the rest is lost)."""
import sys, json, pandas as pd, numpy as np


def cut(d):
    n = d.rx.fillna(0).round().astype("int64"); c = (d.usd.fillna(0) * 100).round().astype("int64")
    return (n % 10000 < 100) & (c % 10**7 < 20000) & ((c >= 10**7) | (n >= 10000)), n, c


def scan(F):
    G, X = [], []
    for y in range(1991, 2027):
        d = pd.read_parquet(f"{F}/{y}.parquet"); d = d[d.st != "XX"].reset_index(drop=True); b, n, c = cut(d); k = b.groupby([d.kind, d.st, d.q], observed=True).transform("sum") >= 20; chance = int((b & ~k).sum()); b = b & k; print(y, "cut", int(b.sum()), "by chance elsewhere", chance, flush=True); d["bad"] = b; d["rx2"] = np.where(b, (n % 10000) * 1000 + c // 10**7, d.rx); d["lo"] = np.where(b, (c % 10**7) * 1000., d.usd); d["n1"] = b.astype(int)
        G.append(d.groupby(["kind", "st", "y", "q"], observed=True).agg(lines=("n1", "size"), bad=("n1", "sum"), rx=("rx", "sum"), rx2=("rx2", "sum"), usd=("usd", "sum"), lo=("lo", "sum")).reset_index()); X.append(d[b])
    return pd.concat(G, ignore_index=True), pd.concat(X, ignore_index=True)


if __name__ == "__main__":
    F, O = sys.argv[1:3]; G, X = scan(F); X.to_parquet(f"{F}/cut.pq"); G.to_parquet(f"{F}/cutsum.pq"); G["hi"] = G.lo + G.bad * 999.99
    k = G[G.bad >= 20]; print(k.round(0).to_string()); r = G[(G.bad > 0) & (G.bad < 20)]; print("quarters with 1 to 19 such lines", len(r), int(r.bad.sum()), f"{(r.usd - r.lo).sum():,.0f}"); print(r.sort_values("bad", ascending=False).head(12).round(0).to_string())
    Y = G.groupby(["y", "kind"], observed=True)[["usd", "lo", "hi", "bad"]].sum().reset_index(); Y = Y[Y.y.between(2000, 2009)]; print(Y.to_string(float_format=lambda v: f"{v:,.0f}"))
    out = dict(quarters=k.assign(q=k.q.astype(int), kind=k.kind.astype(str), st=k.st.astype(str)).to_dict("records"), lines=int(X.shape[0]), dollars_shown=float(X.usd.sum()), dollars_low=float(X.lo.sum()), dollars_high=float(X.lo.sum() + 999.99 * len(X)), rx_shown=float(X.rx.sum()), rx_restored=float(X.rx2.sum()), years=Y.assign(kind=Y.kind.astype(str)).to_dict("records")); json.dump(out, open(O, "w"), indent=1, default=float); print({a: b for a, b in out.items() if a not in ("quarters", "years")})
