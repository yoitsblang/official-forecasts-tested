"""F338: a sold-out campground, when does a site open up again?   python -m augur.camp load 2019 ..."""
import sys, zipfile
from pathlib import Path
from .paths import DATA

import numpy as np
import pandas as pd

D = DATA / "camp"
USE = ["agency", "parentlocation", "park", "facilityid", "facilitystate", "facilitylatitude", "facilitylongitude", "sitetype", "usetype", "inventorytype", "productid", "startdate", "enddate", "orderdate", "numberofpeople", "totalpaid"]


def load(y):
    """The bookings of one yearly file: overnight, one campsite, as a small table."""
    z = zipfile.ZipFile(D / f"raw/r{y}.zip"); O = []
    for n in z.namelist():
        if not n.endswith(".csv"): continue
        for t in pd.read_csv(z.open(n), usecols=lambda c: c.lower() in USE, dtype=str, chunksize=400_000, encoding_errors="replace", on_bad_lines="skip"):
            t.columns = t.columns.str.lower(); t = t[t.inventorytype.eq("CAMPING") & t.usetype.eq("Overnight")]
            for c in ("startdate", "enddate"): t[c] = pd.to_datetime(t[c].str[:10], errors="coerce")
            t["orderdate"] = pd.to_datetime(t.orderdate.str[:19], errors="coerce").astype("datetime64[s]")
            for c in ("facilityid", "productid", "numberofpeople", "totalpaid", "facilitylatitude", "facilitylongitude"): t[c] = pd.to_numeric(t[c], errors="coerce")
            O.append(t.drop(columns=["inventorytype", "usetype"]).dropna(subset=["startdate", "enddate", "orderdate", "facilityid", "productid"]))
    t = pd.concat(O, ignore_index=True)
    for c in ("agency", "parentlocation", "park", "facilitystate", "sitetype"): t[c] = t[c].astype("category")
    t.to_parquet(D / f"b{y}.parquet"); print(y, len(t), t.startdate.min(), t.startdate.max(), t.orderdate.min(), t.orderdate.max(), t.facilityid.nunique(), flush=True)


DROP = "GROUP|HIKE|MANAG|BOAT|ZONE|EQUEST|HORSE|PICNIC|PARK|TRAIL|Yes"


def kinds(t):
    """What became of a booking, read from the amount paid: kept, cancelled in time ($10, or $18 with the booking fee of $8), late (plus the first night), no-show ($20 plus the first night), refunded."""
    n = t.nights.clip(1); p = t.totalpaid.fillna(0); own = ~p.round(2).isin([10, 18, 19, 20, 28]) & (p > 0); r = (p / n).where(own).groupby(t.productid).transform("median"); r = r.fillna((p / n).where(p > 0).groupby(t.productid).transform("median")); near = lambda a, c: (a - c).abs() < .6
    full = np.zeros(len(t), bool)
    for b in (0, 8): full |= (near(p, r * n + b) | near(p, r * n / 2 + b)).values
    k = np.full(len(t), "kept", object)
    for b in (0, 8):
        for m in (r, r / 2): k[near(p, 10 + b + m) & ~full] = "late"; k[near(p, 20 + b + m) & ~full] = "noshow"
    c = near(p, 10) | near(p, 18) | near(p, 19); k[c & ~full] = "cancelled"; k[c & full] = "unclear"; k[(p <= 0) & r.notna()] = "refund"; k[r.isna()] = "free"; return k


def nights(y):
    """One row per site, night and booking, in the order of booking."""
    t = pd.read_parquet(D / f"b{y}.parquet", columns=["agency", "park", "facilityid", "facilitylongitude", "sitetype", "productid", "startdate", "enddate", "orderdate", "totalpaid"]); t["nights"] = (t.enddate - t.startdate).dt.days; t = t[~t.sitetype.astype(str).str.contains(DROP, case=False) & t.nights.between(1, 30)]
    off = (t.facilitylongitude.fillna(-95) / 15).round().clip(-10, -4) + 1; t["o"] = ((t.orderdate - pd.Timestamp("2015-01-01")).dt.total_seconds() + 3600 * off).astype("int64"); t["d"] = (t.startdate - pd.Timestamp("2015-01-01")).dt.days.astype("int32"); t = t[t.o < 86400 * (t.d + t.nights)].drop_duplicates(["productid", "d", "nights", "o"]).reset_index(drop=True)   # o: local time, summer time all year
    t["k"] = pd.Categorical(kinds(t), ["kept", "cancelled", "late", "noshow", "refund", "free", "unclear"]); t[["agency", "park", "facilityid", "productid", "d", "nights", "o", "k", "totalpaid"]].to_parquet(D / f"s{y}.parquet")
    n = t.nights.values; i = np.repeat(np.arange(len(t)), n); e = np.arange(len(i)) - np.repeat(np.cumsum(n) - n, n); x = pd.DataFrame(dict(f=t.facilityid.values[i].astype("int32"), p=t.productid.values[i].astype("int64"), d=(t.d.values[i] + e).astype("int32"), o=t.o.values[i], k=t.k.cat.codes.values[i], first=e == 0, n=n[i].astype("int8")))
    x = x.sort_values(["f", "d", "p", "o"], kind="stable", ignore_index=True); same = (x.p.values[1:] == x.p.values[:-1]) & (x.d.values[1:] == x.d.values[:-1]); x["again"] = np.r_[False, same]; x["last"] = np.r_[~same, True]; x["pk"] = np.r_[-1, np.where(same, x.k.values[:-1], -1)].astype("int8"); x["lead"] = (x.d * 24 + 14 - x.o / 3600).astype("float32") / 24; x.to_parquet(D / f"n{y}.parquet"); return x


def camps(x):
    """One row per campground and night: sites, when it was full, how many came back."""
    a = x[~x.again]; a = a.sort_values(["f", "d", "o"]); g = a.groupby(["f", "d"], sort=False); c = g.agg(sites=("p", "size")).reset_index(); u = a[["f", "d", "p"]]; M = []
    for s in range(-15, 16, 5): v = u.copy(); v["d"] += s; M.append(v)                              # capacity: different sites booked in the 30 days around
    cap = pd.concat(M).drop_duplicates().groupby(["f", "d"]).size().rename("cap"); c = c.join(cap, on=["f", "d"]); a = a.merge(c, on=["f", "d"]); a["i"] = a.groupby(["f", "d"]).cumcount() + 1
    for q, nm in ((.2, "t20"), (.95, "t95")): z = a[a.i >= np.ceil(q * a.cap)].drop_duplicates(["f", "d"]).set_index(["f", "d"]).lead.rename(nm); c = c.join(z, on=["f", "d"])
    b = x[x.again]; h = b.groupby(["f", "d"]); c = c.join(pd.DataFrame({f"back{L}": b[b.lead <= L].groupby(["f", "d"]).size() for L in (60, 30, 14, 7, 3, 2, 1)} | {"back": h.size()}), on=["f", "d"]); l = x[x["last"]]; c = c.join(l[l.k.isin([1, 2])].groupby(["f", "d"]).size().rename("empty"), on=["f", "d"]).join(l[l.k == 3].groupby(["f", "d"]).size().rename("noshow"), on=["f", "d"]).join(x[x.k == 4].groupby(["f", "d"]).size().rename("refund"), on=["f", "d"]).join(x.groupby(["f", "d"]).size().rename("orders"), on=["f", "d"])
    k = [v for v in c if v.startswith("back")] + ["empty", "noshow", "refund"]; c[k] = c[k].fillna(0); c["full"] = (c.cap >= 20) & (c.t95 >= 30) & (c.refund < .3 * c.orders); c["fast"] = c.full & (c.t20 - c.t95 <= 7); return c


B = pd.Timestamp("2015-01-01"); f3 = lambda v: round(float(v), 3)


def facts(y):
    """All counts of one fiscal year at campgrounds that were full 30 days before."""
    x = pd.read_parquet(D / f"n{y}.parquet"); c = pd.read_parquet(D / f"c{y}.parquet"); q = c[c.full].copy(); q["dow"] = (B + pd.to_timedelta(q.d, "D")).dt.dayofweek; R = dict(nights=len(q), campgrounds=int(q.f.nunique()), site_nights=int(q.sites.sum()), booked_again=f3(q.back.sum() / q.sites.sum()))
    R["at least one site came back in the last days"] = {k: f3((q[f"back{k}"] > 0).mean()) for k in (60, 30, 14, 7, 3, 2, 1)}; R["sites that came back, mean"] = {k: round(float(q[f"back{k}"].mean()), 2) for k in (60, 30, 14, 7, 3, 2, 1)}; R["fast full, last 14 and 3 days"] = [int(q.fast.sum()), f3((q[q.fast].back14 > 0).mean()), f3((q[q.fast].back3 > 0).mean())]
    R["by size, last 3 days"] = {str(i): [len(g), f3((g.back14 > 0).mean()), f3((g.back3 > 0).mean())] for i, g in q.groupby(pd.cut(q.cap, [19, 30, 50, 100, 1000]), observed=True)}; R["by weekday of the night, share of sites back in the last 14 days, chance in the last 3"] = {int(k): [f3(g.back14.sum() / g.sites.sum()), f3((g.back3 > 0).mean())] for k, g in q.groupby("dow")}
    z = x.merge(q[["f", "d", "dow"]], on=["f", "d"]); a = z[z.again]; e = a.lead.clip(0, 200).astype(int); R["days before the night"] = {int(k): round(100 * float(v), 2) for k, v in e.clip(upper=61).value_counts(normalize=True).sort_index().items()}; r = a[a.lead <= 30]; R["hour of the order, last 30 days"] = {int(k): f3(v) for k, v in ((r.o % 86400) // 3600).value_counts(normalize=True).sort_index().items()}; od = (B + pd.to_timedelta(r.o, "s")).dt.dayofweek; R["order weekday"] = {int(k): f3(v) for k, v in od.value_counts(normalize=True).sort_index().items()}
    s = r[(r.lead <= 7) & r.dow.isin([4, 5])]; R["Friday and Saturday nights, last 7 days: days before"] = {int(k): f3(v) for k, v in s.lead.astype(int).value_counts(normalize=True).sort_index().items()}; t = z[z.k.isin([1, 2])]; R["cancelled nights booked again"] = [len(t), f3(1 - t["last"].mean())]; R["never booked again after a cancellation, share of sites"] = f3(q["empty"].sum() / q.sites.sum()); R["no-show, share of sites"] = f3(q.noshow.sum() / q.sites.sum()); R["what the earlier booking was"] = {n: f3((a.pk == i).mean()) for i, n in enumerate(["kept", "cancelled", "late", "noshow", "refund", "free", "unclear"])}
    return R


def cutoff(y):
    """How many days before the night a campground stops taking bookings online: the smallest lead that at least 1% of its late bookings have."""
    s = pd.read_parquet(D / f"s{y}.parquet", columns=["facilityid", "d", "o"]); s["w"] = s.d - s.o // 86400; g = s[s.w <= 30].groupby("facilityid").w; t = g.agg(lambda v: np.sort(v.values)[int(.01 * len(v))]).clip(0, 8); return t[g.size() >= 100]


def bycut(y):
    """The same counts by the online cutoff of the year before."""
    k = cutoff(max(y - 1, 2022)); c = pd.read_parquet(D / f"c{y}.parquet"); q = c[c.full].copy(); q["cut"] = q.f.map(k); x = pd.read_parquet(D / f"n{y}.parquet", columns=["f", "d", "o", "again"]); z = x[x.again].merge(q[["f", "d", "cut"]], on=["f", "d"]); z["w"] = z.d - z.o // 86400; R = {}
    for i, g in q.groupby("cut"):
        if len(g) < 300: continue
        w = z[z.cut == i].w; v = w.clip(upper=30).value_counts(normalize=True).sort_index(); R[int(i)] = dict(nights=len(g), campgrounds=int(g.f.nunique()), back14=f3(g.back14.sum() / g.sites.sum()), chance14=f3((g.back14 > 0).mean()), chance7=f3((g.back7 > 0).mean()), chance3=f3((g.back3 > 0).mean()), empty=f3(g["empty"].sum() / g.sites.sum()), days={int(a): round(100 * float(b), 1) for a, b in v.items()}, best=int(v.drop(30, errors="ignore").idxmax()), first3=round(100 * float(v[(v.index >= i) & (v.index < i + 3)].sum()), 1))
    return R


def place(c):
    g = c[c.full].groupby("f").agg(n=("d", "size"), b=("back14", "sum"), s=("sites", "sum"), e3=("back3", lambda v: (v > 0).mean())); g["share"] = g.b / g.s; return g


def feats(c, prev):
    """What is known 30 days before the night, and the campground's own record of the years before."""
    q = c[c.full].copy(); t = B + pd.to_timedelta(q.d, "D"); q["dow"] = t.dt.dayofweek; q["mon"] = t.dt.month; p = pd.concat(prev); p = p[p.full]
    g = p.groupby("f"); m3, m14 = (p.back3 > 0).mean(), p.back14.sum() / p.sites.sum(); n = q.f.map(g.size()).fillna(0); q["pn"] = n; q["p3"] = (q.f.map(g.back3.apply(lambda v: (v > 0).sum())).fillna(0) + 5 * m3) / (n + 5); q["r14"] = (q.f.map(g.back14.sum()).fillna(0) + 100 * m14) / (q.f.map(g.sites.sum()).fillna(0) + 100); q["r3"] = (q.f.map(g.back3.sum()).fillna(0) + 100 * p.back3.sum() / p.sites.sum()) / (q.f.map(g.sites.sum()).fillna(0) + 100); q["all3"] = m3; q["lc"] = np.log(q.cap); q["e3"] = np.log(q.r3 * q.sites); q["y"] = q.back3 > 0; return q


X = ["lc", "e3", "p3", "pn", "r14", "r3", "dow", "mon", "t95", "t20"]


def forecast(train, test):
    import lightgbm as lgb
    M = [lgb.LGBMClassifier(n_estimators=150, learning_rate=.04, num_leaves=15, min_child_samples=100, subsample=.8, subsample_freq=1, colsample_bytree=.7, n_jobs=3, verbose=-1, random_state=s).fit(train[X], train.y) for s in range(3)]; w = test.copy(); w["ours"] = np.mean([m.predict_proba(w[X])[:, 1] for m in M], axis=0); return w


def judge(w, n=1000):
    L = {k: -np.where(w.y, np.log(np.clip(w[k], .01, .99)), np.log(1 - np.clip(w[k], .01, .99))) for k in ("all3", "p3", "ours")}; G = w.groupby("f").ngroup().values; m = G.max() + 1; S = {k: np.bincount(G, v, m) for k, v in L.items()}; r = np.random.default_rng(3); R = dict(nights=len(w), came=f3(w.y.mean()), said=f3(w.ours.mean()), loss={k: f3(v.mean()) for k, v in L.items()})
    for k in ("all3", "p3"): b = [(lambda i: 100 * (1 - S["ours"][i].sum() / S[k][i].sum()))(r.integers(0, m, m)) for _ in range(n)]; R[f"ours better than {k}"] = [round(100 * (1 - S["ours"].sum() / S[k].sum()), 1), *np.round(np.percentile(b, [2.5, 97.5]), 1).tolist()]
    R["bands"] = [[str(i), len(g), f3(g.ours.mean()), f3(g.y.mean())] for i, g in w.groupby(pd.cut(w.ours, np.linspace(0, 1, 6)), observed=True)]; return R


def keep(a, b):
    a, b = place(a), place(b); j = a[a.n >= 10].join(b[b.n >= 10], rsuffix="2", how="inner"); return [len(j), f3(j.share.corr(j.share2, method="spearman")), f3(j.e3.corr(j.e32, method="spearman"))]


def practice():
    import json
    c = {y: pd.read_parquet(D / f"c{y}.parquet") for y in (2022, 2023)}; a = feats(c[2022], [c[2022][lambda v: v.d % 14 < 7]]); a = a[a.d % 14 >= 7]; R = dict(facts={y: facts(y) for y in c}, cutoff={y: bycut(y) for y in c}, places=keep(c[2022], c[2023]), forecast=judge(forecast(a, feats(c[2023], [c[2022]])))); (Path(__file__).resolve().parents[1] / "research/camp/practice.json").write_text(json.dumps(R, indent=0)); print(json.dumps(R["forecast"]), R["places"]); print({k: R["facts"][2023][k] for k in ("Friday and Saturday nights, last 7 days: days before", "fast full, last 14 and 3 days", "booked_again")})


def exam():
    """Once: fiscal years 2024 and 2025."""
    import json
    for y in (2024, 2025): camps(nights(y)).to_parquet(D / f"c{y}.parquet")
    c = {y: pd.read_parquet(D / f"c{y}.parquet") for y in range(2022, 2026)}; tr = {2024: feats(c[2023], [c[2022]]), 2025: pd.concat([feats(c[2023], [c[2022]]), feats(c[2024], [c[2023]])])}; w = {y: forecast(tr[y], feats(c[y], [c[y - 1]])) for y in tr}; W = pd.concat(w.values()); W.to_parquet(D / "pred_exam.parquet")
    R = dict(facts={y: facts(y) for y in w}, cutoff={y: bycut(y) for y in w}, places={f"{y - 1} to {y}": keep(c[y - 1], c[y]) for y in w}, forecast={"both": judge(W), **{y: judge(v) for y, v in w.items()}}); (Path(__file__).resolve().parents[1] / "research/camp/exam.json").write_text(json.dumps(R, indent=0)); print(json.dumps(R))


if __name__ == "__main__":
    if sys.argv[1] == "load": [load(y) for y in sys.argv[2:]]
    if sys.argv[1] == "practice": practice()
    if sys.argv[1] == "exam": exam()
