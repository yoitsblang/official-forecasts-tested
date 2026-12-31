"""F615: does a building that skipped its elevator's yearly test have more elevator complaints afterwards? New York City. Paper only.
python -m augur.skippedtests practice | exam"""
import json, sys
import numpy as np, pandas as pd
D = "AUGUR_DATA/skippedtests/"; OUT = "research/skippedtests/"
WIN = {2022: "2023-09-01", 2023: "2024-10-01", 2024: "2025-09-01"}      # first day after the round's violations were issued; 12 months each
UB, NB, CB = [-1, 0, 19, 49, 99, 1e9], [0, 1, 2, 4, 1e9], [-1, 0, 1, 3, 1e9]


def load():
    e = pd.read_csv("AUGUR_DATA/elevators/cat1_2026-12-30.csv", dtype=str); e = e[(e["Device Status"] == "Active") & (e["Device Type"] == "Elevator")].drop_duplicates("Device Number")
    e = e.rename(columns={"Device Number": "dev", "BIN": "bin", "Borough": "boro"}); e["bbl"] = pd.to_numeric(e.BBL, errors="coerce")
    m = pd.read_csv(D + "miss.csv", dtype=str); m["y"] = m.cycle_end_date.str[:4].astype(int); other = set(m[~m.violation_type.str.endswith("CO")].device_number)
    m = m[m.violation_type.str.endswith("CO")].drop_duplicates(["device_number", "y"]); e = e[~e.dev.isin(other)]
    c = pd.read_csv(D + "comp.csv", dtype=str).drop_duplicates("complaint_number"); c["d"] = pd.to_datetime(c.date_entered, format="%m/%d/%Y", errors="coerce")
    p = pd.read_csv(D + "pluto.csv"); p["bbl"] = p.bbl.astype(float); p = p.drop_duplicates("bbl").set_index("bbl")
    b = e.groupby("bin").agg(n=("dev", "size"), bbl=("bbl", "first"), boro=("boro", "first")); b["units"] = b.bbl.map(p.unitsres); b["nb"] = b.bbl.map(p.numbldgs); b["cls"] = b.bbl.map(p.bldgclass)
    b["u"] = b.units / b.nb.clip(lower=1)      # homes per building on the lot
    return e, m, c, b


def table(Y, e, m, c, b):
    t0 = pd.Timestamp(WIN[Y]); yr = pd.DateOffset(years=1); s = e[e.dev.isin(m[m.y == Y].device_number)].groupby("bin").size(); z = b.copy(); z["skip"] = z.index.map(s).fillna(0)
    cnt = lambda a, o: z.index.map(c[(c.d >= a) & (c.d < o)].groupby("bin").size()).fillna(0).astype(int)
    z["pre"], z["post"] = cnt(t0 - yr, t0), cnt(t0, t0 + yr); z["pre2"] = cnt(t0 - 3 * yr, t0 - yr)
    z["fu"], z["fn"], z["fc"] = pd.cut(z.u.fillna(-0.5), UB, labels=False), pd.cut(z.n, NB, labels=False), pd.cut(z.pre, CB, labels=False); z["nofile"] = z.u.isna(); return z


def ratio(z, cells, B=400, seed=1):
    g = z[z["skip"] == 0].groupby(cells).post.agg(["mean", "size"]); a = z[z["skip"] > 0].join(g, on=cells); a = a[a["size"] >= 20]
    r = a.post.sum() / a["mean"].sum(); rng = np.random.default_rng(seed); o, x = a.post.to_numpy(float), a["mean"].to_numpy(); w = rng.poisson(1, (B, len(a))); q = (w @ o) / (w @ x)
    return dict(n=len(a), seen=int(a.post.sum()), expected=round(float(a["mean"].sum()), 1), ratio=round(r, 2), lo=round(float(np.quantile(q, .025)), 2), hi=round(float(np.quantile(q, .975)), 2))


def show(z):
    H = z[z.u > 0]
    return dict(buildings=len(z), skipped=int((z["skip"] > 0).sum()), raw=[round(z[z["skip"] > 0].post.mean(), 3), round(z[z["skip"] == 0].post.mean(), 3)],
                B=ratio(z, ["fu", "fn", "nofile"]), C=ratio(z, ["fu", "fn", "nofile", "fc"]), C_homes=ratio(H, ["fu", "fn", "fc"]), C_zero_before=ratio(H[(H.pre == 0) & (H.pre2 == 0)], ["fu", "fn"]))


if __name__ == "__main__":
    e, m, c, b = load(); R = {}
    if sys.argv[1] == "practice":
        k = m[m.device_number.isin(e.dev) & m.y.between(2018, 2025)].groupby("device_number").y.nunique(); R["times_missed"] = k.value_counts().sort_index().to_dict(); A = e[e.dev.isin(k[k == 8].index)]; L = c[(c.d >= "2024-01-01")]
        R["A"] = dict(elevators=len(A), buildings=A.bin.nunique(), with_complaint_since_2024=int(A.bin.drop_duplicates().isin(L.bin).sum()), classes=b.loc[b.index.isin(A.bin)].cls.str[0].value_counts().head(8).to_dict())
        for Y in (2022, 2023): R[Y] = show(table(Y, e, m, c, b))
    if sys.argv[1] == "exam": R[2024] = show(table(2024, e, m, c, b))
    json.dump(R, open(OUT + sys.argv[1] + ".json", "w"), indent=1); print(json.dumps(R, indent=0))
