"""F502: does a missing trade in a ZIP get filled? python -m augur.shopgap get|practice|exam"""
import glob, io, re, sys, zipfile
import numpy as np, pandas as pd
D = "AUGUR_DATA/zbp/"
JOIN = {"722110": "722511", "722211": "722513", "722212": "722514", "722213": "722515"}
T = {"722511": "Sit-down restaurant", "722513": "Takeout or fast food", "722515": "Coffee, bakery or snack bar", "722410": "Bar", "621210": "Dentist", "621310": "Chiropractor", "621340": "Physical or speech therapy", "621330": "Therapist's office", "621320": "Eye doctor",
     "812112": "Beauty salon", "812113": "Nail salon", "812111": "Barber", "812199": "Massage, tanning and other care", "812910": "Pet grooming and boarding", "812320": "Dry cleaner", "812310": "Laundromat", "541940": "Vet", "453910": "Pet store", "624410": "Child care",
     "713940": "Gym", "611610": "Art, music or dance lessons", "611620": "Sports lessons", "611691": "Tutoring", "811111": "Car repair", "811121": "Body shop", "811192": "Car wash", "441310": "Car parts store", "441320": "Tire shop", "445110": "Supermarket", "445120": "Convenience store",
     "445310": "Liquor store", "445210": "Butcher", "445230": "Fruit and vegetable market", "446110": "Pharmacy", "446130": "Glasses shop", "448120": "Women's clothing", "448140": "Family clothing", "448210": "Shoe store", "448310": "Jeweler", "444130": "Hardware store", "444220": "Garden center",
     "442110": "Furniture store", "442210": "Flooring store", "451110": "Sports store", "451120": "Toy or hobby shop", "453110": "Florist", "453220": "Gift shop", "453310": "Thrift shop", "541213": "Tax preparer", "812210": "Funeral home", "811490": "Other repair shop", "541921": "Photo studio", "721110": "Hotel"}
K = list(T)


def counts(y):
    with zipfile.ZipFile(f"{D}zbp{y}detail.zip") as z, z.open(z.namelist()[0]) as f:
        out = []
        for c in pd.read_csv(f, dtype=str, usecols=["zip", "naics", "est"], chunksize=500000, encoding="latin-1"):
            c["naics"] = c.naics.replace(JOIN); out.append(c[c.naics.isin(K) | c.naics.eq("------")])
    d = pd.concat(out); d["est"] = d.est.astype(int); return d.pivot_table(index="zip", columns="naics", values="est", aggfunc="sum", fill_value=0)


def irs(y):
    if y == "06":
        R = []
        for f in glob.glob(D + "irs06/2006ZipCode/*.xls"):
            x = pd.read_excel(f, header=None, usecols=[0, 2, 4, 5]); m = x[0].astype(str).str.strip().str.fullmatch(r"\d{3,5}(\.0)?"); x = x[m]
            R.append(pd.DataFrame(dict(zip=x[0].astype(str).str.replace(".0", "").str.zfill(5), h=pd.to_numeric(x[2], errors="coerce"), dep=pd.to_numeric(x[4], errors="coerce"), agi=pd.to_numeric(x[5], errors="coerce"))))
        d = pd.concat(R).dropna()
    else:
        x = pd.read_csv(f"{D}irs{y}.csv", dtype={"ZIPCODE": str}, usecols=lambda c: c.upper() in ("ZIPCODE", "N1", "NUMDEP", "A00100", "N2")); x.columns = [c.upper() for c in x.columns]
        dep = x.NUMDEP if "NUMDEP" in x else x.N2 - x.N1; d = pd.DataFrame(dict(zip=x.ZIPCODE.str.zfill(5), h=x.N1, dep=dep, agi=x.A00100))
    d = d[~d.zip.isin(["00000", "99999"])]; return d.groupby("zip").sum()


def get():
    g = pd.read_csv(zipfile.ZipFile(D + "gaz.zip").open("2020_Gaz_zcta_national.txt"), sep="\t", dtype={"GEOID": str}); g.columns = [c.strip() for c in g.columns]
    g = g.set_index("GEOID")[["ALAND_SQMI", "INTPTLAT", "INTPTLONG"]]; o = {"geo": g}
    for y in ("06", "11", "16"):
        o["c" + y] = counts(y); o["i" + y] = irs(y); print(y, o["c" + y].shape, o["c" + y].drop(columns="------").sum().sum(), len(o["i" + y]), o["i" + y].h.sum())
    pd.to_pickle(o, D + "tables.pkl")


def frame(a, b, o):
    """long table: ZIP x trade, features from year a, count five years later from year b (None for today)"""
    from scipy.spatial import cKDTree
    c, i, g = o["c" + a], o["i" + a], o["geo"]; z = i.index[(i.h >= 1000)].intersection(g.index).intersection(c.index)
    al = i.index.intersection(g.index).union(c.index.intersection(g.index)); G = g.loc[al]; la, lo = np.radians(G.INTPTLAT), np.radians(G.INTPTLONG)
    P = 3959 * np.c_[np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)]; tree = cKDTree(P); q = P[al.get_indexer(z)]
    C = c.reindex(al).fillna(0)[K].to_numpy(float); H = i.h.reindex(al).fillna(0).to_numpy(float); N = {}
    for r in (3, 10):
        nb = tree.query_ball_point(q, r); N[r] = np.array([C[k].sum(0) for k in nb]), np.array([H[k].sum() for k in nb])
    me = al.get_indexer(z); X = []; rate = C[me].sum(0) / H[me].sum()
    kin = np.corrcoef(np.sqrt(C[me]).T); np.fill_diagonal(kin, 0); kin = np.where(kin >= np.sort(kin, 1)[:, [-8]], kin, 0); kin /= kin.sum(1, keepdims=True); R = np.sqrt(C[me]) @ kin.T; R3 = np.sqrt(N[3][0]) @ kin.T
    shops = C[me].sum(1); shops3 = N[3][0].sum(1); kinds = (C[me] > 0).sum(1); y1 = o["c" + b].reindex(z).fillna(0)[K].to_numpy(float) if b else np.full((len(z), len(K)), np.nan)
    for j, k in enumerate(K):
        X.append(pd.DataFrame(dict(zip=z, k=j, y0=C[me, j], y1=y1[:, j], h=H[me], inc=(i.agi / i.h).reindex(z).to_numpy(), dep=(i.dep / i.h).reindex(z).to_numpy(), est=c.reindex(z)["------"].to_numpy(float), land=G.ALAND_SQMI.reindex(z).to_numpy(),
            n3=N[3][0][:, j] - C[me, j], h3=N[3][1] - H[me], n10=N[10][0][:, j] - C[me, j], h10=N[10][1] - H[me], rate=rate[j], kin=R[:, j], kin3=R3[:, j], shops=shops, shops3=shops3, kinds=kinds)))
    x = pd.concat(X, ignore_index=True); m = x.groupby("k").inc.transform("median"); x["inc"] = x.inc / m
    x["exp"] = x.h * x.rate; x["gap"] = x.exp - x.y0; x["r10"] = x.n10 / (x.h10 * x.rate + 1); x["r3"] = x.n3 / (x.h3 * x.rate + 1); x["eh"] = x.est / x.h; x["dens"] = x.h / x.land.clip(lower=.05); return x


FE = ["k", "y0", "h", "inc", "dep", "est", "land", "n3", "h3", "n10", "h10", "exp", "gap", "r10", "r3", "eh", "dens", "rate", "kin", "kin3", "shops", "shops3", "kinds"]


def fit(x, y, seed=0):
    from sklearn.ensemble import HistGradientBoostingClassifier as M
    return M(max_iter=350, learning_rate=.05, max_leaf_nodes=31, min_samples_leaf=200, l2_regularization=5, categorical_features=[0], random_state=seed).fit(x[FE], y)


def score(t, p, name):
    from sklearn.metrics import roc_auc_score as auc
    t = t.assign(p=p, hit=t.y1 >= 1); G = [g for _, g in t.groupby("k") if 0 < g.hit.sum() < len(g)]
    a = [auc(g.hit, g.p) for g in G]; b = [auc(g.hit, g.gap) for g in G]; top = t[t.p >= t.p.quantile(.9)]
    print(name, "rows", len(t), "opened %.3f" % t.hit.mean(), "| A AUC ours %.3f | B common way %.3f (diff %.3f; worse in %d of %d trades)" % (np.mean(a), np.mean(b), np.mean(a) - np.mean(b), sum(v > w for v, w in zip(a, b)), len(a)))
    print("C top tenth opens %.3f = %.2f x; common way's top tenth %.2f x" % (top.hit.mean(), top.hit.mean() / t.hit.mean(), t[t.gap >= t.gap.quantile(.9)].hit.mean() / t.hit.mean()))
    for lo, hi in ((0, .5), (.5, 1), (1, 1.5), (1.5, 2), (2, 3), (3, 99)):
        g = t[(t.exp >= lo) & (t.exp < hi)]; print("none there, %.1f to %.1f expected: %d, opened %.3f, ours said %.3f" % (lo, hi, len(g), g.hit.mean(), g.p.mean()))
    q = t.groupby(pd.qcut(t.p, 10, duplicates="drop"), observed=True).agg(said=("p", "mean"), hit=("hit", "mean"), n=("hit", "size")); print(q.round(3).to_string()); print("E mean miss %.3f" % (q.said - q.hit).abs().mean()); return t


def over(x):
    w = x[x.y0 >= 4]; r = w.y0 / w.exp; hi, lo, mid = w[r >= 1.5], w[r <= 2 / 3], w[(r > 2 / 3) & (r < 1.5)]; f = lambda g: 100 * (g.y1.sum() / g.y0.sum() - 1); print("D change: crowded %.1f%% (%d), usual %.1f%% (%d), thin %.1f%% (%d)" % (f(hi), len(hi), f(mid), len(mid), f(lo), len(lo)))
    s = [f(lo[lo.k == k]) - f(hi[hi.k == k]) for k in range(len(K)) if (hi.k == k).sum() >= 30 and (lo.k == k).sum() >= 30]; print("  by trade thin minus crowded: median %.1f, positive in %d of %d" % (np.median(s), sum(v > 0 for v in s), len(s)))


def practice():
    """inside 2006 to 2011 only: half of the ZIPs by last digit"""
    x = frame("06", "11", pd.read_pickle(D + "tables.pkl")); print(len(x), x.zip.nunique()); h = x.zip.str[-1].astype(int) % 2 == 0; z = x.y0 == 0
    m = fit(x[z & h], x.y1[z & h] >= 1); score(x[z & ~h], m.predict_proba(x[z & ~h][FE])[:, 1], "practice"); over(x)


def exam():
    o = pd.read_pickle(D + "tables.pkl"); x = frame("06", "11", o); m = fit(x[x.y0 == 0], x.y1[x.y0 == 0] >= 1); t = frame("11", "16", o); e = t[t.y0 == 0]
    r = score(e, m.predict_proba(e[FE])[:, 1], "EXAM"); over(t); r[["zip", "k", "h", "exp", "p", "y1"]].to_parquet(D + "exam.parquet"); pd.to_pickle(m, D + "model.pkl")


if __name__ == "__main__": globals()[sys.argv[1]]()
